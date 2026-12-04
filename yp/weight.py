"""What depending on a PyPI project would weigh: licence, dependencies, native builds, size, last release.

The answers come from the registry, never from memory::

    >>> from yp.weight import project_weight  # doctest: +SKIP
    >>> project_weight("httpx")["licence"]  # doctest: +SKIP
    'BSD-3-Clause'

    python -m yp.weight httpx requests        # a table
    python -m yp.weight --json httpx          # JSON

The JSON API gives the licence, the direct requirements (those without an ``extra``
marker), the files of the latest release (a wheel other than a pure ``none-any`` one, or
no wheel at all, means a native build; of this package only, not of its dependencies) and
their upload date. ``uv pip compile`` resolves the transitive set; it is left ``None``
("not measured") when ``uv`` is missing, the resolution fails or yields nothing usable --
never 0. The fetcher and the resolver are injectable, so tests need no network.

Exit code of the CLI is 1 when any name could not be measured at all.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from collections.abc import Callable, Mapping, Sequence

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name

from yp.base import _project_details, pypi_project_json

RESOLVE_TIMEOUT_S = 120.0
LICENSE_CLASSIFIER = "License :: "
#: A wheel with no platform tag: ``-none-any.whl`` (``py3-none-any``, ``py2.py3-none-any``...).
PURE_WHEEL = re.compile(r"-none-any\.whl$")

FetchJson = Callable[
    [str], dict
]  # project name -> PyPI JSON document; raises on failure
Resolve = Callable[
    [str], "list[str] | None"
]  # requirement -> resolved names (itself included), or None


def uv_resolve(
    requirement: str, *, timeout: float = RESOLVE_TIMEOUT_S
) -> list[str] | None:
    """Names in the resolved set of ``requirement`` (``uv pip compile``), or None.

    Runs without the user's uv config and ``UV_CONSTRAINT``, so local pins don't skew the answer.
    """
    if not shutil.which("uv"):
        return None
    env = {k: v for k, v in os.environ.items() if k != "UV_CONSTRAINT"}
    try:
        out = subprocess.run(
            [
                "uv",
                "pip",
                "compile",
                "-",
                "--no-config",
                "--no-header",
                "--no-annotate",
                "-q",
            ],
            input=requirement,
            capture_output=True,
            text=True,
            check=True,
            timeout=timeout,
            env=env,
        ).stdout
    except (subprocess.SubprocessError, OSError):
        return None
    return [ln.split("==")[0].strip() for ln in out.splitlines() if "==" in ln] or None


def _direct_requirements(requires_dist: Sequence[str]) -> list[str]:
    """Canonical names of the requirements that are not behind an ``extra`` marker."""
    names = set()
    for raw in requires_dist:
        try:
            req = Requirement(raw)
        except InvalidRequirement:
            continue
        if req.marker is not None and "extra" in str(req.marker):
            continue
        names.add(str(canonicalize_name(req.name)))
    return sorted(names)


def pypi_licence(info: Mapping) -> str:
    """The licence as the metadata states it: SPDX expression, else a short licence field, else classifiers."""
    if info.get("license_expression"):
        return info["license_expression"]
    lic = (info.get("license") or "").strip()
    if lic and "\n" not in lic and len(lic) <= 60:
        return lic
    classes = [
        c.split(" :: ")[-1]
        for c in info.get("classifiers") or []
        if c.startswith(LICENSE_CLASSIFIER)
    ]
    return ", ".join(classes) or ("see LICENSE (long text)" if lic else "unknown")


def project_weight(
    name: str, *, fetch: FetchJson = pypi_project_json, resolve: Resolve = uv_resolve
) -> dict:
    """What depending on PyPI project ``name`` would weigh.

    Keys: ``name`` (as given), ``version``, ``licence``, ``direct`` (canonical names),
    ``transitive`` (canonical names, ``None`` when not measured), ``native`` (``True``: only
    platform wheels; ``False``: a pure wheel exists; ``None``: no wheel, sdist only),
    ``size_bytes`` (of the pure wheel, else the largest wheel, else the first file),
    ``released`` (date of the latest upload), ``requires_python``. On failure, a row with ``error``.
    """
    try:
        data = fetch(name)
    except (
        OSError,
        ValueError,
    ) as e:  # requests' errors are OSErrors; bad JSON is a ValueError
        return {"name": name, "error": f"PyPI: {e}"}
    if not isinstance(data, Mapping):
        return {"name": name, "error": "PyPI: unexpected response"}
    info, files = data.get("info") or {}, data.get("urls") or []
    wheels = [f for f in files if f.get("filename", "").endswith(".whl")]
    version = info.get("version")
    resolved = resolve(f"{name}=={version}" if version else name)
    me = canonicalize_name(name)
    if resolved is not None and me not in {canonicalize_name(n) for n in resolved}:
        resolved = None  # a resolved set contains the package itself; otherwise it was not really measured
    transitive = (
        None
        if resolved is None
        else sorted({str(canonicalize_name(n)) for n in resolved} - {me})
    )
    pure = next((w for w in wheels if PURE_WHEEL.search(w["filename"])), None)
    pick = (
        pure
        or max(wheels, key=lambda w: w.get("size") or 0, default=None)
        or (files[0] if files else {})
    )
    return {
        "name": name,
        "version": version,
        "licence": pypi_licence(info),
        "direct": _direct_requirements(info.get("requires_dist") or []),
        "transitive": transitive,
        "native": None if not wheels else pure is None,
        "size_bytes": pick.get("size"),
        "released": (_project_details(data)["date"] or "")[:10] or None,
        "requires_python": info.get("requires_python"),
    }


def format_size(n: int | None) -> str:
    if n is None:
        return "?"
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.0f} kB"


def render(rows: Sequence[Mapping]) -> str:
    """A fixed-width table of :func:`project_weight` rows."""
    head = [
        "name",
        "version",
        "licence",
        "direct",
        "transitive",
        "native",
        "size",
        "released",
    ]
    body = []
    for r in rows:
        if "error" in r:
            body.append([r["name"], "-", r["error"], "", "", "", "", ""])
            continue
        trans = "not measured" if r["transitive"] is None else str(len(r["transitive"]))
        native = "sdist only" if r["native"] is None else "YES" if r["native"] else "no"
        body.append(
            [
                r["name"],
                r["version"] or "?",
                r["licence"],
                str(len(r["direct"])),
                trans,
                native,
                format_size(r["size_bytes"]),
                r["released"] or "?",
            ]
        )
    widths = [max(len(str(x)) for x in col) for col in zip(head, *body)]
    line = lambda cells: "  ".join(
        str(c).ljust(w) for c, w in zip(cells, widths)
    ).rstrip()  # noqa: E731
    return "\n".join([line(head), *map(line, body)])


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rows = [
        project_weight(n, fetch=pypi_project_json, resolve=uv_resolve) for n in a.names
    ]
    print(json.dumps(rows, indent=2) if a.json else render(rows))
    return 1 if any("error" in r for r in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
