# Findings

Paper: Ravi and Coblenz, "An Empirical Evaluation of Property-Based Testing in Python", OOPSLA 2025. Data: the released `results_w_cov_test.csv` from Zenodo record 16921991 (CC BY 4.0), with one row per test function and mutation. It has 1,936,570 rows from 40 Python projects that use Hypothesis, with a project-level code coverage value on every row (two values one point apart in 11 of the 40 projects, AMENDMENT-1.md). The paper sampled 100 mutations per project; the released data hold 100 for 35 of the 40 projects and 3 to 96 for the other 5 (barva, habitipy, framewirc, dsntnn, chopsticks), where every mutation present is caught by at least one test and the count equals the project's Table 2 total. Question, from PROTOCOL.md: how much of the per-test PBT odds ratio of about 50 in Section 5.1 and Fig. 21 remains when every PBT row in the released data is counted and each PBT is compared with unit tests on the same mutation.

Unless a line names another source, numbers come from the sealed run `results/extension/run-20261201T105606/extension.json` (label: separately implemented local validation). `sensitive_finding` is set in LOCAL_STATUS.json. The paper's printed numbers reproduce with its own setup; the primary result describes what changes with a different setup, and it is not a claim that the paper's arithmetic is wrong.

## Primary result

The evaluation cohort is 32 of the 40 projects (1,571,885 rows and 2,946 mutations), chosen by a SHA-256 rule fixed before any outcome row was counted. On it the paper-style pooled odds ratio is 45.0 times the within-mutation odds ratio. Their ratio, R_total, is 45.0 (log 3.807), with a 95% project-cluster bootstrap interval of 6.37 to 121.4 (log 1.852 to 4.799) from 2,000 draws, 0 of them degenerate. The registered target was R_total of at least 2 with the lower bound above 1. It is met, and the registered classification is "inflation supported". The precision floors are met: 779 informative mutations (floor 100) from 25 contributing projects (floor 10). So the result is not classified inconclusive.

The control is the paper's own estimator on the same 32 projects and the same rows. All four estimates below use the same 1,552,354 unit-test rows.

| Estimate, 32 evaluation projects | PBT rows | PBT odds ratio | 95% project-cluster interval |
|---|---|---|---|
| Control: pooled, empty `unit` rows dropped (paper coding, OR_paper) | 6,579 | 47.7 | 8.05 to 170.8 |
| Control: coverage-adjusted logistic model, paper coding | 6,579 | 44.2 | not computed |
| Intermediate: pooled, every PBT row kept (full coding) | 19,531 | 14.9 | 2.38 to 55.0 |
| Within mutation: Mantel-Haenszel by mutation, full coding (OR_MH) | 19,531 | 1.06 | 0.31 to 6.81 |

R_total is the product of two factors, whose logs add exactly:
- Coding, R_coding 3.21 (2.07 to 4.90). In the cohort, 12,952 of the 19,531 PBT rows (66%) have an empty `unit` value and none of them is a kill. There are 716 PBT kills under both codings.
- Comparison, R_strat 14.0 (2.27 to 34.7), from comparing each PBT with the unit tests on the same mutation.

Both factors are classified "inflation supported".

Within mutations the direction is not resolved, because the OR_MH interval of 0.31 to 6.81 contains 1. Its upper bound is below 25.96, which is half of the paper's 51.91. By the reading registered before the run, a per-test advantage of the paper's size is not supported within mutations.

The row-independent Woolf interval for OR_paper is 43.9 to 51.9. On the log scale it is about 18 times narrower than the project-cluster interval, which treats the 32 projects as the independent units.

## The paper's numbers with its own setup (all 40 projects)

The paper's setup reproduces its printed results from the released CSV. By the rule registered in PROTOCOL.md (secondary measure 8), the coding explanation therefore counts as confirmed by released-output replay.
- Dropping the 19,665 PBT rows with an empty `unit` value leaves 1,916,905 rows, the paper's N. The dropped rows are 71% of the 27,660 PBT rows, and none of them is a kill.
- With those rows dropped, the Fig. 21 cells match exactly: PBT 892 caught and 7,103 not caught, unit tests 4,671 caught and 1,904,239 not caught. The likelihood-ratio chi-squared is 5015.334 (paper 5015.334).
- The coverage-adjusted logistic model gives a PBT odds ratio of 51.912 and chi-squared(2) of 5479.835 (paper 51.91 and 5479.835). Its coefficients (-4.316, 3.950, -0.0195) give the printed equation (-2.34, 1.97, -0.02) when the PBT indicator is coded -1/+1.
- With the empty rows kept, the pooled category odds ratios equal Table 4 to 2 decimals in 12 of 12 categories, for example exception 112.76 and inclusion 36.42. In the released data, Fig. 21 matches the coding that drops the empty rows and Table 4 matches the coding that keeps them.

Two setup choices separate the paper's number from the within-mutation one:
1. Coding. On all 40 projects the pooled odds ratio is 51.20 with the empty rows dropped and 13.59 with them kept. The within-mutation odds ratio is 1.0514 under both codings. The coding moves the pooled estimate and not the within-mutation one.
2. Comparison. The pooled odds ratio puts every test-by-mutation pair in one table, and in the cohort anonlink alone supplies 900,946 of the 1,552,354 unit-test rows. Across the 32 projects, suites with more unit-test rows per mutation have lower per-row unit kill rates (Spearman rho -0.907, p 8.7e-13) and smaller PBT shares of rows (rho -0.613, p 1.9e-4). Both correlations are negative with p below 0.05, the registered condition for the suite-size pattern. The within-mutation odds ratio compares a PBT only with the unit tests that ran against the same mutation in the same project.

The paper reads its odds ratio as a corpus average; the abstract says that "on average, each property-based test finds about 50 times as many mutations as the average unit test". The within-mutation odds ratio answers a different question: whether a PBT catches a given mutation more often than the unit tests that ran against it. SUBSTANCE.md raises this as an objection and gives the reply from the same run.

## Other secondary measures (32 evaluation projects)

- The coverage-adjusted logistic model gives a PBT odds ratio of 44.2 with the empty rows dropped and 10.4 with them kept.
- The Mantel-Haenszel odds ratio stratified by project instead of mutation (full coding) is 0.574.
- Per-project Haldane-corrected log odds ratios: 17 of 25 projects are positive, sign test p 0.108.
- Leaving out any one project moves log R_total by at most 0.626 (dropping anonlink). The lowest leave-one-out point estimate of R_total is about 24.
- Table 2 detection counts match in 92 of 96 cells, and 93 of 96 are within 1.

## Checks on the run

- A separately written validator, `validate/validate_extension.py`, imports none of the analysis code and parses the CSV with the standard-library csv module. It passed 85 of 85 checks and rejected 22 of 22 planted corruptions (`results/extension-validation.json`; public copy without local paths in `results/public/`). It recomputed log R_total as 3.806838439302166 and reproduced the bootstrap interval to a relative tolerance of 1e-12.
- Clean rerun (label: clean rerun): a fresh environment built from `environment/uv.lock` with `uv sync --frozen --no-cache` (Python 3.13.14) reproduced all 443 baseline fields and all 1,662 extension fields bit for bit. One field, `seconds_to_load`, was excluded (`results/rerun.json`; public copy in `results/public/`).
- The sealed run's input digests equal the pinned ones, and `python3 -m prt check-seal` passes.

## What failed

- Baseline fidelity is outside tolerance on one cell (BASELINE_FIDELITY.md, label: clean rerun). On the 8-project development slice, 22 of 24 Table 2 cells match exactly. The hyperlink project's PBT column gives 47 mutations against 43 in Table 2, and its total gives 69 against 68.
- In the evaluation cohort, 4 of 96 Table 2 cells differ: dpath-python PBT 40 against 13 and total 63 against 53, h2 PBT 4 against 8, hissp PBT 1 against 0.
- Baseline arithmetic check (BASELINE_FIDELITY.md): the Fig. 21 counts give a unit-test odds ratio of 0.01953, which rounds to 0.020. The paper prints 0.019.
- The first baseline attempt, `results/baseline/run-20261201T103906`, exited 1 because the loader expected integers in `unit`. It is kept.
- The registered resolution rule of the design check failed on the slice: the projected log R_total half-width was 1.14 at 32 projects, against a rule of at most 0.47. Before the seal the rule was changed to "the projected interval lies inside one decision region", which held (3.18 to 5.46). Also before the seal, the primary endpoint was changed from R_strat alone to R_total after the slice showed the empty `unit` coding. PROTOCOL.md records both changes.
- The within-mutation direction is unresolved (see the primary result).

## Limits

- No mutation testing was rerun, and the script that built the released CSV is not in the artifact. The meaning of an empty `unit` value is inferred from the data (label: released-output replay). The full coding treats these rows as PBTs that ran and did not catch the mutation. If the authors' build script treated them as PBTs that did not run, the full coding counts too many PBT rows as misses, and R_coding and the full-coding pooled estimates must be read with that caveat. On all 40 projects the within-mutation odds ratio is the same under both codings.
- The validator found that the 19,665 empty-coded rows have 16 fields, so the `unit` field is absent from them. Reading it as absent or as an empty string gives the same coding.
- The 32 projects are the independent units, and the intervals are wide: R_total 6.37 to 121.4, OR_MH 0.31 to 6.81.
- Coverage is project-level in the data. Nothing here adjusts for per-test coverage.
- The result covers these 40 projects only: Python and Hypothesis, 100 sampled mutations per project in the paper's design, and 3 to 96 in the released data for 5 of the 40.
- The paper-side values (Table 2, Table 4, Fig. 21) come from one transcription, in `src/pbt_strat/reported.py` and BASELINE_FIDELITY.md. The validator took them from the output file and did not re-read the PDF.
- `flag_unit_mismatch_rows` has no definition in PROTOCOL.md. The validator's inferred definition (PBT rows with no category flag) reproduces it in 32 of 32 projects.
- The clean rerun used the same lockfile on the same laptop, so the cross-version clause of the rerun tolerance (bootstrap bounds within 1%) was not exercised.

## Unrun

- A fresh mutmut run on one small project (barva, datatyping or fuzzywuzzy) to check the coding of empty `unit` rows against real test outcomes. The artifact README estimates 1 to 5 hours per project for 100 mutations. No command is prepared, and the run must go through `python3 -m prt heavy`.
- An independent transcription of Table 2, Table 4 and Fig. 21 from the PDF.
- A cross-version rerun with a different numpy or pandas version. No command is prepared.
- IDEAS.md candidates 4 and 5: the exception-detector fix and the RQ3 seed spread.
