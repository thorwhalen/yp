#!/usr/bin/env python3
"""What depending on a PyPI project would weigh: licence, dependencies, native builds, size, last release.

The answers come from the registry, never from memory::

    >>> from yp.weight import project_weight  # doctest: +SKIP
    >>> project_weight("httpx")["licence"]  # doctest: +SKIP
    'BSD-3-Clause'

    python -m yp.weight httpx requests        # a table
    python -m yp.weight --json httpx          # JSON

The JSON API gives the licence, the direct requirements (extras left out), the files
of the latest release (a wheel other than ``py3-none-any``, or no wheel at all, means a
native build; of this package only, not of its dependencies) and their upload date; ``uv pip compile`` resolves the transitive set (left
"not measured" when ``uv`` is missing or the resolution fails, never 0). The fetcher and
the resolver are injectable, so tests need no network.

Standard library only. Exit code 1 when any name could not be measured at all.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping, Sequence

PYPI_JSON = "https://pypi.org/pypi/{name}/json"
TIMEOUT_S = 15.0
USER_AGENT = "yp/weight (https://github.com/thorwhalen/yp)"
PURE_WHEEL = re.compile(r"-py\d*(?:\.py\d*)*-none-any\.whl$")
LICENSE_CLASSIFIER = "License :: "

FetchJson = Callable[[str], dict]  # url -> parsed JSON; raises on failure
Resolve = Callable[[str], "list[str] | None"]  # requirement -> resolved names (itself included), or None


def fetch_json(url: str, *, timeout: float = TIMEOUT_S) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def uv_resolve(requirement: str) -> list[str] | None:
    """Names in the resolved set of ``requirement`` (``uv pip compile``), or None when it can't be resolved."""
    if not shutil.which("uv"):
        return None
    try:
        out = subprocess.run(
            ["uv", "pip", "compile", "-", "--no-header", "--no-annotate", "-q"],
            input=requirement, capture_output=True, text=True, check=True, timeout=120,
        ).stdout
    except (subprocess.SubprocessError, OSError):
        return None
    return [ln.split("==")[0].strip().lower() for ln in out.splitlines() if "==" in ln]


def _pep503(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirement_name(req: str) -> str:
    return re.split(r"[\s;<>=!~\[(]", req.strip(), maxsplit=1)[0].lower()


def pypi_licence(info: Mapping) -> str:
    """The licence as the metadata states it: SPDX expression, else a short licence field, else classifiers."""
    if info.get("license_expression"):
        return info["license_expression"]
    lic = (info.get("license") or "").strip()
    if lic and "\n" not in lic and len(lic) <= 60:
        return lic
    classes = [c.split(" :: ")[-1] for c in info.get("classifiers") or [] if c.startswith(LICENSE_CLASSIFIER)]
    return ", ".join(classes) or ("see LICENSE (long text)" if lic else "unknown")


def project_weight(name: str, *, fetch: FetchJson = fetch_json, resolve: Resolve = uv_resolve) -> dict:
    """What depending on PyPI package ``name`` would weigh."""
    try:
        data = fetch(PYPI_JSON.format(name=name))
    except (urllib.error.URLError, OSError, ValueError) as e:
        return {"name": name, "error": f"PyPI: {e}"}
    info, files = data.get("info") or {}, data.get("urls") or []
    direct = sorted({_requirement_name(r) for r in info.get("requires_dist") or [] if "extra ==" not in r})
    wheels = [f for f in files if f.get("filename", "").endswith(".whl")]
    resolved = resolve(f"{name}=={info.get('version')}" if info.get("version") else name)
    transitive = None if resolved is None else sorted({_pep503(n) for n in resolved} - {_pep503(name)})
    pick = next((w for w in wheels if PURE_WHEEL.search(w["filename"])), wheels[0] if wheels else (files[0] if files else {}))
    return {
        "name": name,
        "version": info.get("version"),
        "licence": pypi_licence(info),
        "direct": direct,
        "transitive": transitive,
        # True: only platform wheels; None: no wheel at all (an sdist may or may not compile)
        "native": None if not wheels else not any(PURE_WHEEL.search(w["filename"]) for w in wheels),
        "size_bytes": pick.get("size"),
        "released": (max((f.get("upload_time", "") for f in files), default="") or "")[:10] or None,
        "requires_python": info.get("requires_python"),
    }


def format_size(n: int | None) -> str:
    if n is None:
        return "?"
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.0f} kB"


def render(rows: Sequence[Mapping]) -> str:
    head = ["name", "version", "licence", "direct", "transitive", "native", "size", "released"]
    body = []
    for r in rows:
        if "error" in r:
            body.append([r["name"], "-", r["error"], "", "", "", "", ""])
            continue
        trans = "not measured" if r["transitive"] is None else str(len(r["transitive"]))
        native = "sdist only" if r["native"] is None else "YES" if r["native"] else "no"
        body.append([r["name"], r["version"] or "?", r["licence"], str(len(r["direct"])), trans, native, format_size(r["size_bytes"]), r["released"] or "?"])
    widths = [max(len(str(x)) for x in col) for col in zip(head, *body)]
    line = lambda cells: "  ".join(str(c).ljust(w) for c, w in zip(cells, widths)).rstrip()  # noqa: E731
    return "\n".join([line(head), *map(line, body)])


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rows = [project_weight(n) for n in a.names]
    print(json.dumps(rows, indent=2) if a.json else render(rows))
    return 1 if any("error" in r for r in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
