# scripts

- `run_baseline.py`: baseline replay on the 8-project development slice. Writes `results/baseline/run-<timestamp>/`.
- `run_extension.py`: the sealed extension run on the 32-project evaluation cohort. It refuses to start if `results/freeze.json` no longer matches or if `results/extension-run.json` already exists, so the first outputs are never overwritten.
- `runner_common.py`: the shared guards (seal check, pinned input digests, write-once run directories, gzip receipts, a cleared environment).
- `public_records.py`: writes `results/public/extension-validation.json` and `results/public/rerun.json`, copies of the validation and rerun records with their local paths made relative, plus `results/public/derivation.json` with the SHA-256 of each source and copy. It exits 1 if any other value would change or if an existing copy differs. The claims and the site cite these copies, because the public release withholds the originals.

Run both with `environment/.venv/bin/python`. Inputs default to `<root>/cache/coblenz-pbt-artifact/`; `PBT_RESULTS_CSV`, `PBT_LOC_TXT` and `PRT_TOOLKIT` override the paths.
