# Protocol: does the per-test PBT advantage survive full coding and a within-mutation comparison?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (record in `results/freeze.json`). Before the seal, only the development slice was analysed (runs `results/baseline/run-20261201T103906`, failed and kept, and `results/baseline/run-20261201T104252`). The evaluation cohort's outcomes have not been computed (see `results/exposure-ledger.md`).

## Question

Ravi and Coblenz (OOPSLA 2025, Section 5.1, Fig. 21) report that a PBT function is about 50 times as likely as a unit-test function to catch a mutation (unit-test odds ratio 0.019; PBT odds ratio 51.91 with project coverage). How much of that ratio remains when every PBT row in the released data is counted and each PBT is compared with unit tests on the same mutation?

## Hypothesis

H1 (see IDEAS.md): R_total = OR_paper / OR_MH is at least 2 on the evaluation cohort, where OR_paper is the pooled odds ratio after dropping rows whose `unit` value is empty (the paper coding) and OR_MH is the Mantel-Haenszel odds ratio stratified by mutation with those rows kept as PBT rows (the full coding). Mechanisms, measured separately and adding exactly on the log scale: R_coding = OR_paper / OR_full_pooled and R_strat = OR_full_pooled / OR_MH.

## Data

- `results_w_cov_test.csv` from Zenodo record 16921991 (CC BY 4.0), 109,716,483 bytes, SHA-256 44605add2f4bdad480d175e4055ca50cd551a2566cb04d4a14a5acd7a4bf9cd9, unzipped from `results_w_cov_test.csv.zip` (SHA-256 220fb2fd6b906aeac22aea0e40f515d2cd1b4ef9c76d2c0627ea8bc761f0b365). 1,936,570 data rows, one per test function and mutation.
- `loc.txt` from the same artifact (40 project names), SHA-256 057676cd2ed48cbb1e6ee8f060355d8288b6c8b1fd9b75ea40e13c50197b6ee4.
- The runner refuses to start if either digest differs.
- Row coding, fixed from the development slice: `unit` is `1` for unit-test rows; PBT rows (functions `pbt_N`) carry `0` or an empty value, one code per mutation. Full coding: every row that is not `1` is a PBT row. Paper coding: rows with an empty value are dropped, as a statistics package drops a missing predictor value.

## Evaluation cohort

- Rule fixed at 10:31 IST on 2026-12-01, before any outcome row was counted: sort the 40 project names in `loc.txt` by the SHA-256 hex digest of the exact name. The first 8 are the development slice (dataclasses-json, buku, hyperlink, attrs, elm-ops-tooling, datacube-core, dc_stat_think, Harmonbot). The other 32 are the evaluation cohort.
- The development slice was used for the baseline and the discriminating-power check only. It is excluded from the primary endpoint. A whole-data secondary measure that includes it is labelled as such.

## Methods

- For each mutation s, form the 2 by 2 counts a (PBT rows killed), b (PBT rows not killed), c (unit rows killed), d (unit rows not killed), under each coding.
- OR_paper: pooled (sum a)(sum d) / ((sum b)(sum c)) under the paper coding. OR_full_pooled: the same under the full coding. OR_MH: sum(a d / n) / sum(b c / n) over mutations under the full coding.
- Interval: project-cluster bootstrap. Per-project sums of the ten sufficient statistics are resampled with multinomial weights (32 projects with replacement), 2,000 draws, PCG64 seed 20261201; 95% percentile intervals of each log ratio. Draws with a zero denominator are reported and excluded.
- Code: `src/pbt_strat/` (data.py, estimators.py, cli.py, reported.py), runner `scripts/run_extension.py` with `scripts/runner_common.py`, tests in `tests/`, environment `environment/uv.lock`.

## Control

The strongest equally informed comparison is the paper's own estimator applied to the same 32 projects and the same rows: OR_paper, and the paper's coverage-adjusted logistic model (killed on PBT indicator and project coverage, statsmodels Logit) fitted under the paper coding. Both see exactly the data the treatment estimator sees. The full-coding pooled odds ratio is the intermediate control that isolates the coding step from the stratification step.

## Primary endpoint

log R_total on the 32-project evaluation cohort with its 95% project-cluster interval. Numerical target: R_total at least 2 with the interval's lower bound above 1. Decision order (implemented in `cli.classify`, applied also to R_coding and R_strat):
1. Floors not met, or more than 5% of bootstrap draws degenerate: inconclusive.
2. Interval inside log 0.8 to log 1.25: tie.
3. Lower bound above 0 and point estimate at least log 2: inflation supported.
4. Lower bound above 0, point below log 2: inflation present but below the target.
5. Upper bound below 0: reverse.
6. Otherwise: inconclusive.

## Analysis plan

- Independent unit: the project (32 clusters). Mutations are nested in projects and test functions in mutations; neither is treated as independent for inference.
- Clustering: project-cluster bootstrap as in Methods. Row-independent Woolf intervals are reported beside it only to show the difference.
- Discriminating-power check, development slice (run `results/baseline/run-20261201T104252`): synthetic cohorts of 32 projects drawn with replacement from the 8 slice projects, 2,000 draws, seed 20261202. The paper's ordering is shown: the log OR_paper interval is 3.71 to 4.95, above 0. The registered resolution rule, a half-width of at most 0.47 (log 2 minus log 1.25), failed: the log R_total half-width is 1.14 at 32 projects and 1.39 at 24. That rule assumed effects near the margins. The projected interval for log R_total, 3.18 to 5.46, crosses none of the decision boundaries (0, log 1.25, log 2), and the same holds for log R_coding (1.34 to 2.58) and log R_strat (1.42 to 3.30). Design change before the seal: resolution now means the projected interval lies inside one decision region, which it does. A second change came from the same slice: the primary endpoint was planned as R_strat alone and became R_total with both components, after the slice showed the empty `unit` coding (6,713 PBT rows, none killed).
- Minimum detectable effect: the projected standard error of log R_total is about 1.14 / 1.96 = 0.58, so at 80% power and two-sided 5% the design detects log R_total of 1.63 or more (R_total about 5.1). For the within-mutation odds ratio, the projected log interval is -0.67 to 0.97, standard error about 0.42, detectable log odds ratio about 1.17 (OR_MH about 3.2). The slice estimates are R_total 70.8 and OR_MH 1.006.
- Informative-strata floor (the analogue of a discordant-pair floor): at least 100 mutations with both test types present and at least one kill and one survivor, and at least 10 projects contributing to the Mantel-Haenszel sums. Otherwise inconclusive. The slice had 129 such mutations from 5 projects.
- Equivalence margin for a tie: 0.8 to 1.25 on the ratio scale.
- Within-mutation ordering, read from the OR_MH interval: above 1 means PBTs still catch more per function within a mutation; below 1 means unit tests do; otherwise unresolved. A derived reading, fixed now: if the OR_MH interval's upper bound is below 25.96 (half of 51.91), the paper-sized per-test advantage is not supported within mutations.
- Seeds: 20261201 for the primary bootstrap, 20261202 for the slice projection.
- Inconclusive: any case in rule 1 or 6 above; a run that fails or cannot read its pinned inputs.

## Secondary measures

1. R_coding and R_strat with their intervals and classifications.
2. Mantel-Haenszel odds ratio stratified by project instead of mutation (full coding).
3. Mechanism checks across the 32 projects: Spearman correlation of log unit rows per mutation with the per-row unit kill rate, and with the PBT share of rows; the suite-size pattern holds if both are negative with p below 0.05.
4. Per-project Haldane-corrected log odds ratios and a sign test.
5. Leave-one-project-out change in log R_total; the largest absolute change and its project.
6. The 12 category odds ratios, pooled and within mutation, under both codings, with the number of projects that supply each category's kills, beside Table 4.
7. The coverage-adjusted logistic model under both codings (evaluation cohort) and under the paper coding (all 40 projects), beside 51.91 and chi-squared(2) = 5479.835.
8. Whole-data reconciliation (all 40 projects, including the slice): 2 by 2 counts under both codings against N = 1,916,905 and the Fig. 21 counts. If the paper coding reproduces Fig. 21 exactly, the coding explanation in GAP.md counts as confirmed by released-output replay; if not, R_coding is reported as a property of the released CSV only.
9. Table 2 detection counts for the 32 evaluation projects.

## Costs

- The slice baseline read 364,685 rows in 1.7 s and finished in 3.1 s (receipt in the baseline run directory). The extension reads about 1.57 million evaluation rows, then all 1.94 million rows once more for the whole-data measures, and fits four logistic models. Estimate, not measured: under 5 minutes of CPU and under 3 GB of memory on this laptop. It runs through `python3 -m prt heavy`.
- No network, no model inference, no paid service.

## Rerun tolerance

The analysis is deterministic: fixed seeds, one BLAS thread, a fixed input digest. A clean rerun with the same lockfile must reproduce every point estimate to a relative difference of 1e-9 and every bootstrap bound exactly. With a different numpy or pandas version, bootstrap bounds may move by at most 1% relative; larger moves are a rerun mismatch to be reported.

## Failure handling

- `scripts/run_extension.py` refuses to start if the seal is missing or broken, if `results/extension-run.json` exists, or if an input digest differs. Outputs open in exclusive mode, and each run gets a new directory.
- The analysis process runs with a cleared environment (no credentials, PATH limited to system directories) and leaves a gzip receipt with its command, exit code, time, stdout, stderr and input digests.
- A failed run keeps its directory, logs and receipt. A correction is written as `AMENDMENT-<n>.md` before any rerun and uses a new run directory; the first record is never edited.
- If a value outside the registered codes appears in `unit` or `killed?` on the evaluation cohort, the run fails closed and the case goes to an amendment.

## Validation scope

- Released-output replay plus new analysis. It does not rerun mutation testing, so it cannot test whether the released CSV matches the raw mutmut outputs: the script that built the CSV is missing.
- The full coding assumes that empty-coded PBT rows are functions that ran and passed. The raw outputs list only failing functions per mutation, so they cannot tell a passing PBT from one that did not run. If the authors' build script treated empty rows as not run, the full coding overstates PBT survivors and R_coding must be read with that caveat.
- Baseline fidelity is partial: 22 of 24 Table 2 cells on the slice match exactly, but hyperlink's PBT column is 47 against 43 in the table (BASELINE_FIDELITY.md).
- The result covers these 40 projects, 100 sampled mutations each, Python and Hypothesis only. Coverage is project-level in the data; nothing here adjusts for per-test coverage.
- A separately implemented validator is not part of this stage (unrun).

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- A separately implemented validator under `validate/` (not written).
- A fresh mutmut run on one small project to check the coding of empty `unit` rows against real test outcomes (1 to 5 hours per project per the artifact README; command not prepared).
- The exception-detector fix and the RQ3 seed spread (IDEAS.md candidates 4 and 5).
