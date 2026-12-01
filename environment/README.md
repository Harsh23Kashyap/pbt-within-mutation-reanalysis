# Environment setup on a fresh machine

Needs uv (0.11 or later) and a network connection for the first install. No Docker, no GPU.

1. Get the artifact. Download `python-pbt-eval.zip` from https://doi.org/10.5281/zenodo.16921991 into `<root>/cache/coblenz-pbt-artifact/`, check its SHA-256 (3c176f3a712f631678537eb9f7fe7f1d84bf9c607bb0dfca72c614b6877519e0) and unzip it there.
2. Unzip the per-mutation results:
   `mkdir -p <root>/cache/coblenz-pbt-artifact/unzipped && unzip -o <root>/cache/coblenz-pbt-artifact/python-pbt-eval/mutation-testing/data/results_w_cov_test.csv.zip results_w_cov_test.csv -d <root>/cache/coblenz-pbt-artifact/unzipped`
3. Build the environment from the lockfile:
   `cd <package>/environment && uv sync --frozen --python 3.13`
4. Check it: `cd <package> && environment/.venv/bin/python -m pytest -q tests` (28 tests).

`<root>` is the folder that holds `projects/`, `toolkit/` and `cache/`. The runners find the inputs there by default; `PBT_RESULTS_CSV`, `PBT_LOC_TXT` and `PRT_TOOLKIT` override the paths. The runners refuse to start if an input's SHA-256 differs from the value pinned in `scripts/runner_common.py`.

Runs:
- Baseline on the development slice: `environment/.venv/bin/python scripts/run_baseline.py`
- Sealed extension: `environment/.venv/bin/python scripts/run_extension.py` (checks `results/freeze.json` first). On the original laptop both go through `python3 -m prt heavy -- <command>` from the toolkit folder.
