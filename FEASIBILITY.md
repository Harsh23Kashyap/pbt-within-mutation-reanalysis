# Feasibility

Checked 2026-12-01 on this laptop (Apple silicon, macOS, CPU only).

## Tools

| Tool | Version | Source |
|---|---|---|
| Python | 3.13.14 | uv-managed CPython |
| uv | 0.11.31 | Homebrew |
| numpy | 2.5.5 | PyPI wheel, pinned in `environment/uv.lock` |
| pandas | 3.1.2 | same |
| scipy | 1.18.1 | same |
| statsmodels | 0.15.0 | same |
| pytest | 9.2.0 | same |

Lockfile: `environment/uv.lock` (SHA-256 cfd7e9852967a44cc9f1216b22b0fe653c39d2a01654e73ec0c5117ae32f9032), 19 packages resolved from `environment/pyproject.toml` (SHA-256 3f38c9564306c4a8dd6715f91ffec087d98453557772a455349041ee404f124e). No npm packages and no release binaries are used.

## Install commands actually used

```
cd environment
UV_CACHE_DIR=<workspace>/cache/uv uv lock --python 3.13
UV_CACHE_DIR=<workspace>/cache/uv uv sync --frozen --python 3.13
```

Both finished in under 2 seconds from the shared wheel cache. The virtual environment is 223 MB.

## Pinned inputs

| Input | Location | SHA-256 |
|---|---|---|
| `python-pbt-eval.zip` (Zenodo 16921991) | `cache/coblenz-pbt-artifact/` | 3c176f3a712f631678537eb9f7fe7f1d84bf9c607bb0dfca72c614b6877519e0 |
| `results_w_cov_test.csv.zip` | inside the zip, `mutation-testing/data/` | 220fb2fd6b906aeac22aea0e40f515d2cd1b4ef9c76d2c0627ea8bc761f0b365 |
| `results_w_cov_test.csv` | `cache/coblenz-pbt-artifact/unzipped/` | 44605add2f4bdad480d175e4055ca50cd551a2566cb04d4a14a5acd7a4bf9cd9 |
| `loc.txt` | inside the zip, `mutation-testing/data/` | 057676cd2ed48cbb1e6ee8f060355d8288b6c8b1fd9b75ea40e13c50197b6ee4 |

## Preflight results

- `environment/.venv/bin/python -m pytest -q tests`: 28 passed (estimators, slice rule, coding, decomposition, runner guards, and smoke runs of the baseline and extension code paths on a synthetic CSV).
- Baseline run on the development slice, `results/baseline/run-20261201T104252`: exit 0, 3.1 s, 364,685 rows. The first attempt, `results/baseline/run-20261201T103906`, exited 1 because the loader expected integers in `unit` and found empty values; it is kept.
- Disk: 14 GB free at the start of the stage; this package's working data is under 300 MB (environment plus results); the unzipped CSV (110 MB) sits in the shared cache.
- Not feasible in this time box: a fresh mutation run (the artifact README estimates 1 to 5 hours per project for 100 mutations) and per-test coverage. Both are listed as unrun in PROTOCOL.md.
