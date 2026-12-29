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
