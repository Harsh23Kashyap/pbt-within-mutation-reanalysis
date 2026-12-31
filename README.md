# Property-based tests and unit tests, compared on the same mutation

Website: https://harsh23kashyap.github.io/pbt-within-mutation-reanalysis/

Repository: https://github.com/Harsh23Kashyap/pbt-within-mutation-reanalysis

An independent reanalysis of the released data behind "An Empirical Evaluation of Property-Based Testing in Python" (Savitha Ravi and Michael Coblenz, OOPSLA 2025). The paper reports that a property-based test (PBT) catches mutations far more often than a unit test, with a per-test odds ratio of about 50. This package replays that comparison from the released per-mutation results, then measures how the number changes under a different setup: every PBT row counted, and each PBT compared only with the unit tests that ran against the same mutation.

## Question

How much of the per-test PBT odds ratio of about 50 in Section 5.1 and Fig. 21 of the paper remains when every PBT row in the released data is counted and each PBT is compared with unit tests on the same mutation?

## Findings

The data are the released `results_w_cov_test.csv`: 1,936,570 test-by-mutation rows from 40 Python projects that use Hypothesis, with a project-level coverage value on every row (two values one point apart in 11 of the 40 projects, AMENDMENT-1.md). The paper sampled 100 mutations per project. The released data hold 100 for 35 of the 40 projects and 3 to 96 for the other 5 (barva, habitipy, framewirc, dsntnn, chopsticks); in those 5, every mutation present is caught by at least one test and the count equals the project's Table 2 total.

The paper's setup, all 40 projects:
- With the paper's coding, the released data reproduce the Fig. 21 counts exactly (N = 1,916,905 test-by-mutation pairs) and the coverage-adjusted PBT odds ratio of 51.91, which the paper reads as a PBT being 52 times as likely as a unit test to catch a mutation.
- N equals the 1,936,570 released rows minus 19,665 PBT rows whose unit value is empty; those rows are 71% of the 27,660 PBT rows, and none of them is a kill.

A different setup, on 32 projects held out before any outcome was counted (1,571,885 rows, 2,946 mutations):
- Control: the paper-style pooled odds ratio is 47.7 (95% project-cluster interval 8.05 to 170.8). The paper's coverage-adjusted model on the same 32 projects gives 44.2 with the empty rows dropped and 10.4 with them kept.
- With all 19,531 PBT rows kept and each PBT compared with unit tests on the same mutation, the odds ratio is 1.06 (95% project-cluster interval 0.31 to 6.81).
- The ratio of the two, R_total, is 45.0 (95% project-cluster interval 6.37 to 121.4, 2,000 bootstrap draws), from 779 informative mutations of 2,946 in 25 of the 32 projects. The registered target (R_total at least 2, lower bound above 1) is met.
- Keeping the 12,952 PBT rows with an empty unit value accounts for a factor of 3.21 (2.07 to 4.90), and comparing within mutations for a factor of 14.0 (2.27 to 34.7).
- Within mutations the direction is not resolved: the interval 0.31 to 6.81 contains 1, and its upper bound is below 25.96, half of the paper's 51.91.

Main limit: no mutation testing was rerun, and the script that built the released CSV is not in the artifact, so the meaning of an empty unit value is inferred from the data. On all 40 projects the within-mutation odds ratio is 1.05 under both codings, so that question moves the pooled odds ratio (51.20 with the empty rows dropped, 13.59 with them kept) and not the within-mutation one.

This is a difference in setup. The paper's printed numbers reproduce with its own setup, and nothing here says its arithmetic is wrong. FINDINGS.md has every number with its source; CLAIMS.md and `claims.json` list the 21 claims and their evidence.

## What was reproduced, what was extended and measured, what the site does

- Reproduced, from the released outputs: the Fig. 21 cells, N, the likelihood-ratio chi-squared (5015.334), the coverage-adjusted model (odds ratio 51.912, chi-squared(2) 5479.835), Table 4 to 2 decimals in 12 of 12 categories, and Table 2 in 92 of 96 cells on the 32 held-out projects and 22 of 24 on the 8-project development slice. BASELINE_FIDELITY.md records the misses.
- Extended and measured: a protocol sealed before the run (PROTOCOL.md, `results/freeze.json`) fixed the cohort rule, the estimators, the primary endpoint R_total and its target. One sealed run produced `results/extension/run-20261201T105606/extension.json`.
- The site (`website/`) opens with the question, what the paper reports, and the reproduction on all 40 projects with the unit tests as the control. A later section, "Our study: the same data under a different setup", sets the paper's setup beside ours on the 32 held-out projects. It also has a setting bench with 8 computed settings drawn from the claims, a comparison picker, and an export that records the package version, the data hash and the claim ids.

## How to run

Needs uv 0.11 or later, Python 3.13 (uv installs it), Node and npm for the site. No GPU, no Docker.

1. Data: follow `environment/README.md` to download Zenodo record 16921991 and unzip `results_w_cov_test.csv`. The runners refuse inputs whose SHA-256 differs from the pinned values.
2. Environment (run from the repository root): `(cd environment && uv sync --frozen --python 3.13)`
3. Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (expected: 28 passed).
4. Validator, without writing: `environment/.venv/bin/python -B validate/validate_extension.py --dry-run` (expected: a record with `"passed": true`).
5. The runners (`scripts/run_extension.py`, `scripts/run_baseline.py`) and `validate/rerun_clean.py` check the seal through the project toolkit, which is not part of this repository (`PRT_TOOLKIT` points to it). They refuse to overwrite their first records.
6. Site: `cd website && npm ci && npx vite build && npm run preview` (binds 127.0.0.1) builds the checked-in public data for presentation. A fresh data projection with `npm run build` and `npm run check` also needs the local sealed validation results; those result files are not included in this public checkout. `python3 website/tools/check_export.py <exported file>` checks an export from the setting bench.

## Evidence labels

- separately implemented local validation: recomputed by a validator that imports none of the analysis code (85 of 85 checks, 22 of 22 planted corruptions rejected). Claims C1 to C15 and C17.
- clean rerun: reproduced bit for bit from a fresh environment built from the lockfile (443 baseline and 1,662 extension fields). Claims C16 and C18.
- released-output replay: read from the released files without rerunning mutation testing. Claims C19 and C20.
- unrun: C21, a fresh mutation-testing run on one small project.

## Limits

- No mutation testing was rerun; the coding of the 19,665 empty `unit` rows is inferred. If they are PBTs that did not run, the full coding counts too many PBT rows as misses.
- The 32 projects are the independent units, and the intervals are wide.
- Coverage is project-level in the data; nothing here adjusts for per-test coverage.
- The result covers these 40 projects only: Python and Hypothesis, 100 sampled mutations per project in the paper's design, and 3 to 96 in the released data for 5 of the 40.
- The paper-side values come from one transcription (`src/pbt_strat/reported.py`).
- The clean rerun used the same lockfile on the same machine; a cross-version rerun is unrun.

## Licenses and credits

- Code: MIT (`LICENSE`).
- Data: Ravi and Coblenz, Zenodo record 16921991, CC BY 4.0. Not redistributed here; `results/` holds counts and odds ratios derived from it. See `DATA_AND_LICENSES.md`.
- Fonts, Python packages and build tools: `THIRD_PARTY_NOTICES.md`.

Built by Harsh Kashyap.

An independent study of "An Empirical Evaluation of Property-Based Testing in Python" (Ravi and Coblenz, OOPSLA 2025); not affiliated with or endorsed by its authors.
