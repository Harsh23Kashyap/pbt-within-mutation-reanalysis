# validate

Written by a different agent from the analysis code, from PROTOCOL.md, the released CSV, `loc.txt` and the sealed run output.

- `validate_extension.py`: recomputes the primary endpoint, the counts and the secondary measures without importing `pbt_strat`, parsing the CSV with the standard-library csv module. It also plants corruptions and checks that each one is rejected. It writes `results/extension-validation.json` once and refuses if that file exists; `--dry-run` prints the record instead.
- `rerun_clean.py`: builds a fresh environment from `environment/uv.lock` with the uv cache disabled, reruns the baseline and extension stages with a cleared environment and compares every field by PROTOCOL.md `## Rerun tolerance`. It writes `results/rerun.json` once and refuses if that file exists.

Recorded outcomes: 85 of 85 checks passed and 22 of 22 corruptions rejected; the rerun matched on 443 baseline and 1,662 extension fields. Both records hold local paths, so the public tree carries path-free copies in `results/public/` (`scripts/public_records.py`).
