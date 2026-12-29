# yp.weight

What depending on a PyPI project would weigh: licence, dependencies, native builds, size, last release.

The answers come from the registry, never from memory:

```default
>>> from yp.weight import project_weight
>>> project_weight("httpx")["licence"]
'BSD-3-Clause'

python -m yp.weight httpx requests        # a table
python -m yp.weight --json httpx          # JSON
```

The JSON API gives the licence, the direct requirements (those without an `extra`
marker), the files of the latest release (a wheel other than a pure `none-any` one, or
no wheel at all, means a native build; of this package only, not of its dependencies) and
their upload date. `uv pip compile` resolves the transitive set; it is left `None`
(“not measured”) when `uv` is missing, the resolution fails or yields nothing usable –
never 0. The fetcher and the resolver are injectable, so tests need no network.

Exit code of the CLI is 1 when any name could not be measured at all.

### Module Attributes

| [`PURE_WHEEL`](#yp.weight.PURE_WHEEL)   | `-none-any.whl` (`py3-none-any`, `py2.py3-none-any`...).   |
|---------------------------------------------------------------|------------------------------------------------------------|

### Functions

| `format_size`(n)                                                                            |                                                                                                       |
|---------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| `main`([argv])                                                                              |                                                                                                       |
| [`project_weight`](#yp.weight.project_weight)(name, \*[, fetch, resolve]) | What depending on PyPI project `name` would weigh.                                                    |
| [`pypi_licence`](#yp.weight.pypi_licence)(info)                         | The licence as the metadata states it: SPDX expression, else a short licence field, else classifiers. |
| [`render`](#yp.weight.render)(rows)                               | A fixed-width table of [`project_weight()`](#yp.weight.project_weight) rows.        |
| [`uv_resolve`](#yp.weight.uv_resolve)(requirement, \*[, timeout])     | Names in the resolved set of `requirement` (`uv pip compile`), or None.                               |

### yp.weight.PURE_WHEEL *= re.compile('-none-any\\\\.whl$')*

`-none-any.whl` (`py3-none-any`, `py2.py3-none-any`…).

* **Type:**
  A wheel with no platform tag

### yp.weight.project_weight(name, \*, fetch=<function pypi_project_json>, resolve=<function uv_resolve>)

What depending on PyPI project `name` would weigh.

Keys: `name` (as given), `version`, `licence`, `direct` (canonical names),
`transitive` (canonical names, `None` when not measured), `native` (`True`: only
platform wheels; `False`: a pure wheel exists; `None`: no wheel, sdist only),
`size_bytes` (of the pure wheel, else the largest wheel, else the first file),
`released` (date of the latest upload), `requires_python`. On failure, a row with `error`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### yp.weight.pypi_licence(info)

The licence as the metadata states it: SPDX expression, else a short licence field, else classifiers.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### yp.weight.render(rows)

A fixed-width table of [`project_weight()`](#yp.weight.project_weight) rows.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### yp.weight.uv_resolve(requirement, `*`, timeout=120.0)

Names in the resolved set of `requirement` (`uv pip compile`), or None.

Runs without the user’s uv config and `UV_CONSTRAINT`, so local pins don’t skew the answer.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)
