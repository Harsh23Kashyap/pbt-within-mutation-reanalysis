# src/pbt_strat

The analysis package. It reads the released per-mutation CSV and `loc.txt` and writes one JSON file per stage.

- `data.py`: loads the CSV, applies the SHA-256 slice rule (development slice of 8 projects, evaluation cohort of 32) and builds per-mutation 2 by 2 counts.
- `estimators.py`: pooled, Mantel-Haenszel and logistic odds ratios, and the project-cluster bootstrap.
- `reported.py`: numbers printed in the paper, kept for comparison only.
- `cli.py`: `python -m pbt_strat.cli baseline|extension --csv <csv> --loc <loc.txt> --out <file>`. `baseline` reads only the slice; `extension` reads the evaluation cohort.

Run it through `scripts/`, which check the seal and the input digests first. PROTOCOL.md defines every estimate.
