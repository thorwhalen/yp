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
