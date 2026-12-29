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
