"""Offline tests for yp.weight: fetcher and resolver are injected."""

import yp.weight as dw


def _pypi(info, files):
    return lambda url: {"info": info, "urls": files}


PURE = {"filename": "x-1.0-py3-none-any.whl", "size": 50_000, "upload_time": "2026-01-02T00:00:00"}
NATIVE = {"filename": "x-1.0-cp312-cp312-manylinux_2_17_x86_64.whl", "size": 9_000_000, "upload_time": "2026-01-03T00:00:00"}
SDIST = {"filename": "x-1.0.tar.gz", "size": 80_000, "upload_time": "2026-01-01T00:00:00"}


def test_pure_package_light_and_measured():
    info = {"version": "1.0", "license_expression": "MIT", "requires_dist": ["anyio>=4", "idna; python_version<'4'", "rich ; extra == 'cli'"]}
    r = dw.project_weight("x", fetch=_pypi(info, [PURE, SDIST]), resolve=lambda req: ["x", "anyio", "idna", "sniffio"])
    assert r["licence"] == "MIT" and r["direct"] == ["anyio", "idna"]  # the extra is left out
    assert r["transitive"] == ["anyio", "idna", "sniffio"] and r["native"] is False
    assert r["size_bytes"] == 50_000 and r["released"] == "2026-01-02"


def test_native_wheels_are_native_and_sdist_only_is_unknown():
    info = {"version": "1.0", "license": "BSD"}
    assert dw.project_weight("x", fetch=_pypi(info, [NATIVE, SDIST]), resolve=lambda r: ["x"])["native"] is True
    r = dw.project_weight("x", fetch=_pypi(info, [SDIST]), resolve=lambda r: ["x"])
    assert r["native"] is None and "sdist only" in dw.render([r])
    py36 = {"filename": "x-1.0-py36-none-any.whl", "size": 1, "upload_time": "2020-01-01"}
    assert dw.project_weight("x", fetch=_pypi(info, [py36]), resolve=lambda r: ["x"])["native"] is False


def test_the_package_itself_is_not_its_own_dependency():
    r = dw.project_weight("typing_extensions", fetch=_pypi({"version": "4"}, [PURE]), resolve=lambda r: ["typing-extensions"])
    assert r["transitive"] == []


def test_unresolvable_is_not_measured_never_zero():
    r = dw.project_weight("x", fetch=_pypi({"version": "1"}, [PURE]), resolve=lambda r: None)
    assert r["transitive"] is None
    assert "not measured" in dw.render([r])


def test_licence_fallbacks():
    assert dw.pypi_licence({"license_expression": "Apache-2.0"}) == "Apache-2.0"
    assert dw.pypi_licence({"license": "MIT"}) == "MIT"
    long_text = {"license": "Copyright...\nPermission is hereby granted", "classifiers": ["License :: OSI Approved :: MIT License"]}
    assert dw.pypi_licence(long_text) == "MIT License"
    assert dw.pypi_licence({}) == "unknown"


def test_registry_failure_is_an_error_row():
    def boom(url):
        raise OSError("down")
    r = dw.project_weight("x", fetch=boom, resolve=lambda r: [])
    assert "error" in r and "down" in dw.render([r])


def test_direct_requirements_are_canonical_and_extras_are_dropped():
    info = {"version": "1", "requires_dist": ["Typing_Extensions>=4", "typing-extensions", "baz@ https://x/y.whl",
                                              "rich;extra=='cli'", "tqdm ; extra == \"x\" and python_version>'3'"]}
    r = dw.project_weight("x", fetch=_pypi(info, [PURE]), resolve=lambda q: ["x"])
    assert r["direct"] == ["baz", "typing-extensions"]


def test_empty_or_selfless_resolution_is_not_measured():
    f = _pypi({"version": "1"}, [PURE])
    assert dw.project_weight("x", fetch=f, resolve=lambda q: [])["transitive"] is None
    assert dw.project_weight("x", fetch=f, resolve=lambda q: ["other"])["transitive"] is None


def test_non_mapping_response_is_an_error_row():
    assert "error" in dw.project_weight("x", fetch=lambda u: [], resolve=lambda q: [])


def test_cp_none_any_wheel_is_pure_and_platform_wheels_report_largest():
    cp = {"filename": "x-1-cp312-none-any.whl", "size": 7, "upload_time": "2026-01-01"}
    assert dw.project_weight("x", fetch=_pypi({}, [cp]), resolve=lambda q: ["x"])["native"] is False
    small = {**NATIVE, "size": 1_000}
    assert dw.project_weight("x", fetch=_pypi({}, [small, NATIVE]), resolve=lambda q: ["x"])["size_bytes"] == 9_000_000


def test_uv_resolve_parses_and_survives_failures(monkeypatch):
    import subprocess

    class Done:
        stdout = "idna==3.7\nHTTPX==0.1\n"

    monkeypatch.setattr(dw.shutil, "which", lambda n: "/usr/bin/uv")
    monkeypatch.setattr(dw.subprocess, "run", lambda *a, **k: Done())
    assert dw.uv_resolve("httpx") == ["idna", "HTTPX"]
    Done.stdout = "garbage"
    assert dw.uv_resolve("httpx") is None

    def boom(*a, **k):
        raise subprocess.CalledProcessError(1, "uv")

    monkeypatch.setattr(dw.subprocess, "run", boom)
    assert dw.uv_resolve("httpx") is None
    monkeypatch.setattr(dw.shutil, "which", lambda n: None)
    assert dw.uv_resolve("httpx") is None


def test_main_exit_code_and_json(capsys, monkeypatch):
    info = {"version": "1", "license_expression": "MIT"}
    monkeypatch.setattr(dw, "pypi_project_json", lambda n: {"info": info, "urls": [PURE]})
    monkeypatch.setattr(dw, "uv_resolve", lambda q: ["x"])
    assert dw.main(["--json", "x"]) == 0
    assert '"licence": "MIT"' in capsys.readouterr().out
