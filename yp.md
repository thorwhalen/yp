> built 2026-12-29 00:27 UTC from 8f61c6d (master) · yp 0.0.18. Details: build_info.json

# index.html.md

# yp

A mapping view to PyPI projects: look up any project’s info by name with `p['numpy']`, list all project names, and narrow the collection to a user’s projects or your own set. For more PyPI interaction tools, see also `pipoke`.

```bash
pip install yp
```

## Example usage

Get a mapping of all of `pypi` projects. The keys are the project names (there are lots!), and the values are each project’s info:

```python
>>> from yp import Pypi
>>> p = Pypi()
>>> len(p)
405120
>>> 'numpy' in p and 'dol' in p
True
>>> 'no_way_this_is_a_package' in p
False
>>> info = p['numpy']
>>> list(info)
['info', 'last_serial', 'releases', 'urls', 'vulnerabilities']

```

The project info is obtained live, making requests to the `https://pypi.python.org/pypi/{pkg_name}/json` API, but the list of all project names is taken from a local file. You should update that file regularly (but not TOO regularly!) to be in sync with pypi.org:

```python
>>> Pypi.refresh_cached_package_names()

```

If you don’t want all projects of PyPI to be the collection you’re working with, you can specify what `user` they should belong to, or explicitly give `Pypi` a collection of project names:

```python
>>> p = Pypi(user='thorwhalen1')
>>> len(p)
131
>>> p = Pypi(proj_names={'numpy', 'pandas', 'dol'})
>>> len(p)
3

```

You can do a lot more by simply using the tools of `dol` to change the mapping you want to work with in all kinds of ways!

## What would depending on a project weigh?

`yp.project_weight(name)` reads the registry (never memory) and reports the licence, the direct requirements, the transitive set (resolved with `uv pip compile`; `None`, shown as “not measured”, when it cannot be resolved – never 0), whether it needs a native build (`True` only platform wheels, `False` a pure wheel, `None` sdist only), the wheel size and the latest upload date. `fetch=` and `resolve=` are injectable, so tests need no network.

```python
>>> from yp import project_weight
>>> project_weight("httpx")["licence"]
'BSD-3-Clause'
```

From a shell: `python -m yp.weight httpx requests` (a table) or `--json`.

# Extras

`yp` ships a cached list of every PyPI project name (`yp/data/pkg_list.tsv.gz`), so name lookups are instant and offline. The cache is loaded lazily – the first lookup pays for it, `import yp` does not.

`yp.refresh_saved_pkg_name_stub()` fetches the current list and saves it to your app folder, which then takes precedence over the copy shipped with the package. (It writes there rather than into the installed package, which is read-only in many installs.) Pass `save_to=` to write elsewhere.

I also refresh the shipped copy from time to time and push the results. You can find the list (as a text file with one name per line) here: https://raw.githubusercontent.com/thorwhalen/yp/refs/heads/master/yp/data/pkg_list.txt

# Skills

`yp` ships [AI agent skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) (SKILL.md files) that teach an agent how to drive its tools. They live in `yp/data/skills/` (so they install with the package) and are mirrored into `.claude/skills/` for Claude Code.

| Skill                  | What it helps you do                                                                                                                          |
|------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| `yp-name-availability` | Find an **available** PyPI name for a new package: brainstorm → fast cached pre-filter → authoritative live check → present the free options. |
| `yp-name-cache`        | Operate the cached PyPI name index: refresh it, check names fast/offline, understand freshness & normalization caveats.                       |
| `yp-package-info`      | Fetch live PyPI info: full project JSON, a tidy digest, latest version(s), last-upload time, a user’s projects, bulk download.                |
| `yp-dependencies`      | Inspect an installed package’s dependency tree (direct/transitive, required vs installed, version conflicts).                                 |

Install one into an agent host with [`gh skill`](https://github.com/github/gh-skill):

```bash
gh skill install thorwhalen/yp yp-name-availability
```


# api.html.md

# API reference

| [`yp`](_autosummary/yp.html.md#module-yp)   | A mapping view of pypi   |
|-----------------------------------------------------------------|--------------------------|


# _autosummary/yp.html.md

# yp

A mapping view of pypi

### Modules

| [`base`](_autosummary/yp.base.html.md#module-yp.base)     | Base functionality of yp                                                                                |
|--------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|
| [`deps`](_autosummary/yp.deps.html.md#module-yp.deps)     | Tools for getting dependencies info.                                                                    |
| [`tools`](_autosummary/yp.tools.html.md#module-yp.tools)   | A medley of yp-derived tools for working with pypi                                                      |
| [`util`](_autosummary/yp.util.html.md#module-yp.util)     | Utils for yp                                                                                            |
| [`weight`](_autosummary/yp.weight.html.md#module-yp.weight) | What depending on a PyPI project would weigh: licence, dependencies, native builds, size, last release. |


# _autosummary/yp.base.html.md

# yp.base

Base functionality of yp

### Module Attributes

| [`PKG_LIST_FILENAME`](_autosummary/yp.base.html.md#yp.base.PKG_LIST_FILENAME)                | gzipped TSV of `pkg_name<TAB>pkg_stub` lines, where the tab and stub are omitted for the ~96% of projects whose stub equals their name.   |
|-----------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| [`pkg_names_package_filepath`](_autosummary/yp.base.html.md#yp.base.pkg_names_package_filepath)       | Seed copy shipped inside the installed distribution (read-only in most installs).                                                         |
| [`pkg_names_user_filepath`](_autosummary/yp.base.html.md#yp.base.pkg_names_user_filepath)          | Where `refresh_saved_pkg_name_stub` writes; takes precedence when it exists.                                                              |
| [`pkg_names_legacy_pickle_filepath`](_autosummary/yp.base.html.md#yp.base.pkg_names_legacy_pickle_filepath) | Pre-0.0.12 pickle cache, still read when no gzipped TSV is found.                                                                         |
| [`pkg_name_stub`](_autosummary/yp.base.html.md#yp.base.pkg_name_stub)                    | Mapping of every PyPI project name to its normalized stub.                                                                                |

### Functions

| `asis`(x)                                                                                    |                                                                                                  |
|----------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| [`get_updated_pkg_name_stub`](_autosummary/yp.base.html.md#yp.base.get_updated_pkg_name_stub)()                 | Get `{pkg_name: pkg_stub}` data from pypi                                                        |
| [`info_of_pkg_from_web`](_autosummary/yp.base.html.md#yp.base.info_of_pkg_from_web)(pkg_name)              | Get dict of information for a pkg_name                                                           |
| [`pypi_project_json`](_autosummary/yp.base.html.md#yp.base.pypi_project_json)(name, \*[, timeout])      | The JSON API document of PyPI project `name`.                                                    |
| [`refresh_saved_pkg_name_stub`](_autosummary/yp.base.html.md#yp.base.refresh_saved_pkg_name_stub)([verbose, ...]) | Update the `{pkg_name: pkg_stub}` stored data with a fresh call to `get_updated_pkg_name_stub`.  |
| [`return_sentinel_on_exception`](_autosummary/yp.base.html.md#yp.base.return_sentinel_on_exception)([...])         | Decorates a function so it will return a sentinel (default None) instead of raising an exception |
| [`slurp_user_projects_info`](_autosummary/yp.base.html.md#yp.base.slurp_user_projects_info)(user, \*[, ...])   | The list of projects that `user` owns or maintains on PyPI.                                      |
| [`xmlrpc_user_packages`](_autosummary/yp.base.html.md#yp.base.xmlrpc_user_packages)(user, \*[, timeout])   | `[(role, name), ...]` for the projects `user` owns or maintains on PyPI.                         |

### Classes

| [`CachedPkgNameStub`](_autosummary/yp.base.html.md#yp.base.CachedPkgNameStub)([mapping])                      | The `{pkg_name: pkg_stub}` mapping of every project on PyPI, loaded lazily.   |
|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| [`Pypi`](_autosummary/yp.base.html.md#yp.base.Pypi)(\*[, info_extractor, proj_names, user, ...]) | Get a mapping of all of `pypi` projects.                                      |

### Exceptions

| [`MissingPackageNamesError`](_autosummary/yp.base.html.md#yp.base.MissingPackageNamesError)   | Raised when yp's cached list of PyPI project names cannot be found or read.   |
|-----------------------------------------------------------------------------|-------------------------------------------------------------------------------|

### *class* yp.base.CachedPkgNameStub(mapping=None)

Bases: [`Mapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)

The `{pkg_name: pkg_stub}` mapping of every project on PyPI, loaded lazily.

Reading the cache is deferred to first use, so `import yp` stays cheap and,
more importantly, never fails because of a missing data file: a missing cache
raises `MissingPackageNamesError` – with an actionable message – only if and
when the names are actually needed.

```pycon
>>> stub = CachedPkgNameStub()
>>> 'numpy' in stub
True
>>> stub['scikit-learn']
'scikit-learn'
>>> len(stub) > 100_000
True
```

#### *property* is_loaded

Whether the cache has been read yet.

#### *property* mapping

The underlying `dict`, read from cache on first access.

#### update_cache(mapping)

Replace the in-memory contents, keeping this object’s identity.

Rebinding the module global instead would leave every `from yp import
pkg_name_stub` pointing at the stale mapping.

### *exception* yp.base.MissingPackageNamesError

Bases: [`FileNotFoundError`](https://docs.python.org/3/builtins/exceptions.html#FileNotFoundError)

Raised when yp’s cached list of PyPI project names cannot be found or read.

Previously this condition was swallowed, which left `pkg_name_stub` undefined
and surfaced downstream as a bare `ImportError: cannot import name
'pkg_name_stub'` – with no hint as to the real cause.

### yp.base.PKG_LIST_FILENAME *= 'pkg_list.tsv.gz'*

gzipped TSV of `pkg_name<TAB>pkg_stub` lines, where the
tab and stub are omitted for the ~96% of projects whose stub equals their name.
That keeps the copy shipped in the distribution at ~4MB, against ~27MB for the
equivalent pickle, and avoids unpickling data at import time.

* **Type:**
  Canonical cache file

### *class* yp.base.Pypi(`*`, info_extractor=None, proj_names=None, user=None, strict_getitem=False)

Bases: `KvReader`

Get a mapping of all of `pypi` projects.

```pycon
>>> p = Pypi()
```

The keys of this mapping are the project names. There are lots!

```pycon
>>> len(p)
405120
>>> 'numpy' in p and 'dol' in p
True
>>> 'no_way_this_is_a_package' in p
False
```

The values of the mapping are the corresponding project’s info, which is a
nested dict of good stuff.

```pycon
>>> info = p['numpy']
>>> {'info', 'last_serial', 'releases', 'urls'}.issubset(info)
True
```

#### TIP
To only get the info you want, you’ll

The project info is obtained, live, making requests to the
`https://pypi.python.org/pypi/{pkg_name}/json` API,
but the list of all project names is actually taken from a local file.
You should update that file regularly (but not TOO regularly!) to be in sync
with pypi.org. To do so, do this:

```pycon
>>> Pypi.refresh_cached_package_names()
```

If, on the other hand, you don’t want all projects of Pypi to be the collection
you’re working with, you can specify what `user` they should belong to:

```pycon
>>> p = Pypi(user='thorwhalen1')
>>> len(p)
131
```

You can also explicitly give `Pypi` a collection of projects you want to work
with:

```pycon
>>> p = Pypi(proj_names={'numpy', 'pandas', 'dol'})
>>> len(p)
3
```

You can do a lot more by simply using the tools of `dol` to change the mapping
you want to work with in all kinds of ways!

#### *static* live_is_available(pkg_name)

Check if a package name is available, live (directly on pypi, not a
cache). Returns `True` iff the name is free to register.

Uses the PyPI JSON API as the authoritative signal (404 => free,
200 => taken), which is more reliable than scraping the HTML project
page (that can return a soft 200 for non-existent names in some network
environments). PyPI normalizes names per PEP 503, so separator/case
variants of a taken name correctly report as unavailable.

#### pkg_has_pypi_page(pkg_name)

Return True iff `pkg_name` has a project on PyPI (i.e. the name is
taken). Uses the authoritative JSON API (see `_pkg_exists_on_pypi`).

#### *classmethod* refresh_cached_package_names()

Download and save a fresh copy of pypi’s package names

#### *classmethod* with_fresh_cached_package_names()

Download and save a fresh copy of pypi’s package names

### yp.base.get_updated_pkg_name_stub()

Get `{pkg_name: pkg_stub}` data from pypi

* **Returns:**
  `{pkg_name: pkg_stub, ...}` dict

### yp.base.info_of_pkg_from_web(pkg_name)

Get dict of information for a pkg_name

* **Parameters:**
  **pkg_name**
* **Returns:**

### yp.base.pkg_name_stub *= CachedPkgNameStub(<834011 names>)*

Mapping of every PyPI project name to its normalized stub. Loaded on first use.

### yp.base.pkg_names_legacy_pickle_filepath *= PosixPath('/home/runner/work/yp/yp/yp/data/pkg_list.p')*

Pre-0.0.12 pickle cache, still read when no gzipped TSV is found.

### yp.base.pkg_names_package_filepath *= PosixPath('/home/runner/work/yp/yp/yp/data/pkg_list.tsv.gz')*

Seed copy shipped inside the installed distribution (read-only in most installs).

### yp.base.pkg_names_user_filepath *= PosixPath('/home/runner/.config/yp/pkg_list.tsv.gz')*

Where `refresh_saved_pkg_name_stub` writes; takes precedence when it exists.

### yp.base.pypi_project_json(name, `*`, timeout=30)

The JSON API document of PyPI project `name`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### yp.base.refresh_saved_pkg_name_stub(verbose=True, `*`, save_to=None, write_text_file=True)

Update the `{pkg_name: pkg_stub}` stored data with a fresh call to
`get_updated_pkg_name_stub`.

The refreshed copy is written to the user’s app folder by default, not into the
installed package, which is read-only in many installs.

* **Parameters:**
  * **save_to** – Where to write the gzipped TSV cache.
    Defaults to `pkg_names_user_filepath`.
  * **write_text_file** – Also write a plain `pkg_list.txt` of the names, one per
    line, alongside `save_to`.

### yp.base.return_sentinel_on_exception(caught_exceptions=(<class 'Exception'>, ), sentinel=None)

Decorates a function so it will return a sentinel (default None) instead of
raising an exception

### yp.base.slurp_user_projects_info(user, \*, with_details=False, cache_results=True, refresh=False, user_packages=<function xmlrpc_user_packages>, project_json=<function pypi_project_json>, max_workers=8)

The list of projects that `user` owns or maintains on PyPI.

Each record has `name`, `href` (the project’s PyPI page) and `role`
(`'owner'` or `'maintainer'`). With `with_details=True` it also has
`description` (the summary), `version` and `date` (upload time of the
last release), fetched concurrently from the JSON API: one request per project,
so expect some seconds for an account with hundreds of projects.

If `cache_results` is True (the default), results are cached on disk, in
`slurp_user_projects_info.user_projects_info_cache_folder`.
If `refresh` is True, the cache is refreshed.
A cache is refetched when details are asked for and any of its records lacks
them: written without details, by an older version, or after a failed fetch.

`user_packages` (`user -> [(role, name), ...]`) and `project_json`
(`name -> dict`) are the transports; the defaults call PyPI.

```pycon
>>> infos = slurp_user_projects_info('thorwhalen1')
>>> sorted(infos[0])
['href', 'name', 'role']
```

### yp.base.xmlrpc_user_packages(user, `*`, timeout=30)

`[(role, name), ...]` for the projects `user` owns or maintains on PyPI.

Calls PyPI’s XML-RPC `user_packages` method, the only official way to list an
account’s projects (deprecated by PyPI but still answered). The HTML user page
(`https://pypi.org/user/{user}/`) answers scripts with a JavaScript challenge,
so it cannot be used.

```pycon
>>> xmlrpc_user_packages('thorwhalen1')[:2]
[['Owner', 'accompy'], ['Owner', 'aix']]
```


# _autosummary/yp.deps.html.md

# yp.deps

Tools for getting dependencies info.

### Examples

Simple usage:

```pycon
>>> sorted(package_dependencies("bs4", format="names"))
['beautifulsoup4', 'soupsieve', 'typing_extensions']
```

More involved:

```pycon
>>> d = package_dependencies_tree('bs4')
>>> assert d == [
...     {
...         'package': {
...             'key': 'beautifulsoup4',
...             'package_name': 'beautifulsoup4',
...             'installed_version': '4.13.3',
...         },
...         'dependencies': [
...             {
...                 'key': 'soupsieve',
...                 'package_name': 'soupsieve',
...                 'installed_version': '2.6',
...                 'required_version': '>1.2',
...             },
...             {
...                 'key': 'typing-extensions',
...                 'package_name': 'typing_extensions',
...                 'installed_version': '4.12.2',
...                 'required_version': '>=4.0.0',
...             },
...         ],
...     },
...     {
...         'package': {'key': 'bs4', 'package_name': 'bs4', 'installed_version': '0.0.2'},
...         'dependencies': [
...             {
...                 'key': 'beautifulsoup4',
...                 'package_name': 'beautifulsoup4',
...                 'installed_version': '4.13.3',
...                 'required_version': 'Any',
...             }
...         ],
...     },
...     {
...         'package': {
...             'key': 'soupsieve',
...             'package_name': 'soupsieve',
...             'installed_version': '2.6',
...         },
...         'dependencies': [],
...     },
...     {
...         'package': {
...             'key': 'typing-extensions',
...             'package_name': 'typing_extensions',
...             'installed_version': '4.12.2',
...         },
...         'dependencies': [],
...     },
... ]
```

```pycon
>>> info_by_key, flat_deps = parse_pipdeptree(d)
>>> assert info_by_key == {
...     'beautifulsoup4': {'package_name': 'beautifulsoup4', 'installed_version': '4.13.3'},
...     'bs4': {'package_name': 'bs4', 'installed_version': '0.0.2'},
...     'soupsieve': {'package_name': 'soupsieve', 'installed_version': '2.6'},
...     'typing-extensions': {
...         'package_name': 'typing_extensions',
...         'installed_version': '4.12.2',
...     },
... }
>>> assert flat_deps == {
...     'beautifulsoup4': {'soupsieve': '>1.2', 'typing-extensions': '>=4.0.0'},
...     'bs4': {'beautifulsoup4': 'Any'},
...     'soupsieve': {},
...     'typing-extensions': {},
... }
```

```pycon
>>> nested_tree = build_nested_deps("bs4")
>>> assert nested_tree == {
...     'beautifulsoup4': {
...         'required_version': 'Any',
...         'dependencies': {
...             'soupsieve': {'required_version': '>1.2', 'dependencies': {}},
...             'typing-extensions': {'required_version': '>=4.0.0', 'dependencies': {}},
...         },
...     }
... }
```

### Functions

| [`build_nested_deps`](_autosummary/yp.deps.html.md#yp.deps.build_nested_deps)(package_key[, flat_deps])        | Recursively build a nested dict of dependencies for `package_key`.   |
|-----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| [`package_dependencies`](_autosummary/yp.deps.html.md#yp.deps.package_dependencies)(package_key[, format, ...])   | Return the dependencies of `package_key` in one of three formats:    |
| [`package_dependencies_tree`](_autosummary/yp.deps.html.md#yp.deps.package_dependencies_tree)(package_name, \*[, ...]) | Fetches raw dependency data from pipdeptree for a specific package.  |
| [`parse_pipdeptree`](_autosummary/yp.deps.html.md#yp.deps.parse_pipdeptree)(data)                             | Turn pipdeptree JSON (list of PackageInfo dicts) into                |

### yp.deps.build_nested_deps(package_key, flat_deps=None)

Recursively build a nested dict of dependencies for `package_key`.
Each node is { dep_key: {“required_version”:…, “dependencies”: {…}}, … }

### yp.deps.package_dependencies(package_key, format='names', `*`, flat_deps=None, info_by_key=None, include_transitive=True, include_details=False, only_include_problematic_versions=False)

Return the dependencies of `package_key` in one of three formats:

format=”names”            -> [“dep1”, “dep2”, …]
format=”names_with_req”   -> [“dep1>=1.2.0”, “dep2<0.5”, …]
format=”tuples”           -> [(“dep1”, “>=”, “1.2.0”), (“dep2”, “<”, “0.5”), …]

When include_details=True, returns a list of dicts instead:

```default
[{"package_name":…, "required_version":…, "installed_version":…}, …]
```

- package_key: the package key whose deps you want
- flat_deps: output of parse_pipdeptree (dict pkg_key → {dep_key: req_str,…})
- info_by_key: output of parse_pipdeptree (dict pkg_key → installed/info)
- include_transitive: whether to include transitive (indirect) dependencies
- include_details: whether to return detailed information about each dependency
- only_include_problematic_versions: when True, only include dependencies where installed version
  doesn’t satisfy the required version (only used when include_details=True)

```pycon
>>> sorted(package_dependencies("bs4", format="names"))
['beautifulsoup4', 'soupsieve', 'typing_extensions']
```

### yp.deps.package_dependencies_tree(package_name, `*`, return_none_if_package_not_installed=False)

Fetches raw dependency data from pipdeptree for a specific package.

* **Parameters:**
  **package_name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The name of the installed package to inspect.
* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)
* **Returns:**
  List of package data from pipdeptree.
* **Raises:**
  * [**CalledProcessError**](https://docs.python.org/3/library/subprocess.html#subprocess.CalledProcessError) – If pipdeptree command fails
  * [**JSONDecodeError**](https://docs.python.org/3/library/json.html#json.JSONDecodeError) – If parsing JSON output fails
  * [**FileNotFoundError**](https://docs.python.org/3/builtins/exceptions.html#FileNotFoundError) – If pipdeptree is not installed

### yp.deps.parse_pipdeptree(data)

Turn pipdeptree JSON (list of PackageInfo dicts) into

> 1. info_by_key:  { pkg_key: {“package_name”:…, “installed_version”:…}, … }
> 2. flat_deps:    { pkg_key: {dep_key: required_version, …}, … }


# _autosummary/yp.tools.html.md

# yp.tools

A medley of yp-derived tools for working with pypi

### Functions

| `download_packages_info`(package_names, ...[, ...])                                            |                                                                                        |
|------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| `extract_main_info`(pkg_info_dict)                                                             |                                                                                        |
| [`latest_release_upload_datetime`](_autosummary/yp.tools.html.md#yp.tools.latest_release_upload_datetime)(releases_data) | Gets the upload_time of the first item of the latest release from the 'releases' data. |
| [`recent_versions`](_autosummary/yp.tools.html.md#yp.tools.recent_versions)(package_names[, egress])      | Get the most recent version for each package.                                          |

### yp.tools.latest_release_upload_datetime(releases_data)

Gets the upload_time of the first item of the latest release from the ‘releases’ data.

* **Parameters:**
  **releases_data** ([`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)) – A dictionary representing the ‘releases’ value from a PyPI info JSON.
* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)
* **Returns:**
  A string representing the ‘upload_time’ of the first file of the latest release,
  or None if the input is empty or malformed.

### yp.tools.recent_versions(package_names, egress=None)

Get the most recent version for each package.

```pycon
>>> recent_versions(['numpy', 'pandas', 'dol'])
{'numpy': '1.26.4', 'pandas': '2.1.4', 'dol': '0.2.51'}
```


# _autosummary/yp.util.html.md

# yp.util

Utils for yp

### Functions

| `dpath`([path])   |    |
|-------------------|----|
| `ppath`([path])   |    |


# _autosummary/yp.weight.html.md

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

| [`PURE_WHEEL`](_autosummary/yp.weight.html.md#yp.weight.PURE_WHEEL)   | `-none-any.whl` (`py3-none-any`, `py2.py3-none-any`...).   |
|---------------------------------------------------------------|------------------------------------------------------------|

### Functions

| `format_size`(n)                                                                            |                                                                                                       |
|---------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| `main`([argv])                                                                              |                                                                                                       |
| [`project_weight`](_autosummary/yp.weight.html.md#yp.weight.project_weight)(name, \*[, fetch, resolve]) | What depending on PyPI project `name` would weigh.                                                    |
| [`pypi_licence`](_autosummary/yp.weight.html.md#yp.weight.pypi_licence)(info)                         | The licence as the metadata states it: SPDX expression, else a short licence field, else classifiers. |
| [`render`](_autosummary/yp.weight.html.md#yp.weight.render)(rows)                               | A fixed-width table of [`project_weight()`](_autosummary/yp.weight.html.md#yp.weight.project_weight) rows.        |
| [`uv_resolve`](_autosummary/yp.weight.html.md#yp.weight.uv_resolve)(requirement, \*[, timeout])     | Names in the resolved set of `requirement` (`uv pip compile`), or None.                               |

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

A fixed-width table of [`project_weight()`](_autosummary/yp.weight.html.md#yp.weight.project_weight) rows.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### yp.weight.uv_resolve(requirement, `*`, timeout=120.0)

Names in the resolved set of `requirement` (`uv pip compile`), or None.

Runs without the user’s uv config and `UV_CONSTRAINT`, so local pins don’t skew the answer.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)


# ai-agents.html.md

# For AI agents

`yp` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `yp-dependencies`

Dependency-analysis tooling for the yp package. Use this skill to inspect the dependency tree of an INSTALLED Python package via yp’s pipdeptree-backed helpers: list direct and transitive dependencies, get required vs installed versions, find packages whose installed version violates a requirement, and build a nested dependency tree. Trigger when the user asks “what does package X depend on”, “show the dependency tree of X”, “which of X’s deps are out of spec / have version conflicts”, “list transitive dependencies”, or wants to reason about an installed environment’s dependency graph. Operates on the currently installed environment, not on live PyPI.

```bash
gh skill install thorwhalen/yp yp-dependencies --agent claude-code
```

Source: [`yp/data/skills/yp-dependencies`](https://github.com/thorwhalen/yp/tree/HEAD/yp/data/skills/yp-dependencies) (bundled with the pip package).

### `yp-name-availability`

PyPI name-finding tooling for the yp package. Use this skill to help a user find an AVAILABLE PyPI package name: the user describes what their package does, you brainstorm candidate names, filter them fast against yp’s cached PyPI name index, then confirm the survivors with a live PyPI check and present the free options. Trigger whenever the user wants to name a new package/project or library, asks “is  available/taken on PyPI”, “what should I call my package”, “find an available pip name”, “check if this package name is free”, “suggest names for a project that does X”, or is otherwise picking a distribution name to publish to PyPI. Covers brainstorming, the cheap cached pre-filter, the authoritative live check, and the exact way to present results. For inspecting a name that already EXISTS use yp-package-info; for maintaining the cached index itself use yp-name-cache.

```bash
gh skill install thorwhalen/yp yp-name-availability --agent claude-code
```

Source: [`yp/data/skills/yp-name-availability`](https://github.com/thorwhalen/yp/tree/HEAD/yp/data/skills/yp-name-availability) (bundled with the pip package).

### `yp-name-cache`

Cached PyPI name-index tooling for the yp package. Use this skill to maintain and understand yp’s local snapshot of every PyPI project name: refresh it from pypi.org, learn where it is stored, how current it is, its normalization caveats, and how the fast offline membership primitive works. Trigger when the user wants to “refresh/update the PyPI package list”, “rebuild the name cache”, “how do I update yp’s package names”, “how current/fresh is the cached name list”, “where does yp store the package names”, or asks how yp’s cached membership check works under the hood. For actually finding or deciding on an available name (brainstorm, filter, present free options) use yp-name-availability; this skill maintains and explains the underlying index.

```bash
gh skill install thorwhalen/yp yp-name-cache --agent claude-code
```

Source: [`yp/data/skills/yp-name-cache`](https://github.com/thorwhalen/yp/tree/HEAD/yp/data/skills/yp-name-cache) (bundled with the pip package).

### `yp-package-info`

PyPI package-info tooling for the yp package. Use this skill to fetch live details about PyPI projects through yp’s mapping interface: full project JSON, a tidy digest (version, summary, license, home page, declared requirements (requires_dist), last upload size/time), the latest version of one or many packages, and a PyPI user’s list of projects. Trigger when the user asks “what version is X on PyPI”, “get info/metadata for package X”, “what’s the latest release of these packages”, “when was X last updated”, “summary/license/home page of X”, “list all projects by PyPI user Y”, or wants to bulk-download package metadata. The values come live from the PyPI JSON API. Assumes the package already EXISTS: to check whether a name is FREE to publish use yp-name-availability; for an installed package’s resolved dependency tree or version conflicts use yp-dependencies.

```bash
gh skill install thorwhalen/yp yp-package-info --agent claude-code
```

Source: [`yp/data/skills/yp-package-info`](https://github.com/thorwhalen/yp/tree/HEAD/yp/data/skills/yp-package-info) (bundled with the pip package).

The bundled skills are also on disk after `pip install yp`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://thorwhalen.github.io/yp/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`yp.md`](https://thorwhalen.github.io/yp/yp.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://thorwhalen.github.io/yp/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-29 00:27 UTC** from commit 8f61c6d on branch master, for **yp 0.0.18** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 8f61c6d06f4b9b8880f7d5bdc32a862faefdd545 |
| Branch              | master                                   |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/yp         |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/yp                                                                 |
| Run          | 52416656575                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 8f61c6d06f4b9b8880f7d5bdc32a862faefdd545 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.36  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #87356b                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.18, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/yp && cd yp
git checkout 8f61c6d06f4b9b8880f7d5bdc32a862faefdd545
pip install "epythet==0.2.36"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


