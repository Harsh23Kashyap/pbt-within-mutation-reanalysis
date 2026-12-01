# Baseline fidelity: per-project mutation counts on the development slice

Sections Reported, Ours and Tolerance were written on 2026-12-01 before any count was taken from `results_w_cov_test.csv`. The Verdict section was added after the run.

## Reported

Ravi and Coblenz, OOPSLA 2025, Table 2 ("Number of tests in test suite and mutations caught by project", page 412:19). Rows for the eight development-slice projects (slice rule in PROTOCOL.md and results/exposure-ledger.md: the first 8 of the 40 project names in ascending SHA-256 order):

| Project | Total Tests | Percent PBT | Mut. Found by Unit Tests | Mut. Found by PBT | Total Mut. Found |
|---|---|---|---|---|---|
| dataclasses-json | 328 | 0.30% | 47 | 0 | 47 |
| buku | 1169 | 0.09% | 20 | 0 | 20 |
| hyperlink | 115 | 7.0% | 51 | 43 | 68 |
| attrs | 1330 | 2.0% | 45 | 9 | 47 |
| elm-ops-tooling | 6 | 17% | 27 | 13 | 34 |
| datacube-core | 941 | 0.43% | 0 | 0 | 0 |
| dc_stat_think | 26 | 61.5% | 22 | 32 | 41 |
| Harmonbot | 107 | 37% | 1 | 1 | 2 |

Each project had 100 sampled mutations (Section 5.1), so each count has a denominator of 100.

Whole-data figures from Section 5.1, Table 3 and Fig. 21, used here only as an arithmetic check on the paper's own numbers (no data is read for them): unit test functions 4,671 caught and 1,904,239 not caught; PBT functions 892 caught and 7,103 not caught; N = 1,916,905; chi-squared(1) = 5015.334 (likelihood ratio, per the text); unit-test odds ratio 0.019. Coverage model: chi-squared(2) = 5479.835, PBT odds ratio 51.91, printed equation P(killed) = exp(-2.34 + 1.97 p - 0.02 c).

## Ours

- Input: the released `results_w_cov_test.csv` (109,716,483 bytes, SHA-256 44605add2f4bdad480d175e4055ca50cd551a2566cb04d4a14a5acd7a4bf9cd9), unzipped from `mutation-testing/data/results_w_cov_test.csv.zip` (SHA-256 220fb2fd6b906aeac22aea0e40f515d2cd1b4ef9c76d2c0627ea8bc761f0b365) in Zenodo record 16921991. No mutation testing is rerun; this is a released-output replay.
- Counting rule, fixed before the run: the project is the text after the first underscore of the `mutation` field and the mutation is the full field. A mutation is found by unit tests if any row with `unit == 1` has `killed? == True`, found by PBT if any row with `unit == 0` has `killed? == True`, and found in total if either holds. As a cross-check, rows with `unit == 0` should be exactly the rows with at least one category flag set; the number of rows that break this is reported.
- Test counts: distinct `function` values per mutation, split by `unit`, set beside Table 2's Total Tests and Percent PBT.
- Tooling: pandas 3.1.2 under Python 3.13.14 instead of JMP. The script that built the CSV from the raw mutmut outputs is not in the artifact, so the counts test the released CSV against Table 2, not the CSV against the raw outputs.
- Scope: 8 of 40 projects (the development slice). The other 32 projects are the evaluation cohort and are not counted at this stage.
- Arithmetic check: the likelihood-ratio chi-squared and odds ratio recomputed from the Fig. 21 counts, and the odds ratio implied by the printed coverage equation under 0/1 coding and under -1/+1 coding.

## Tolerance

- Detection counts: 24 cells (8 projects by unit, PBT and total). Within tolerance if every cell is within 1 mutation of Table 2 and at least 22 of 24 cells match exactly. The allowance of 1 is there because Table 2's own columns do not add up to the text (PBT column 471 against 467 in the text, total column 1,609 against 1,610).
- Test counts: informational only. The paper does not say how the rows were built, and Table 3 (PBT rows 0.42% of all rows) already disagrees with the 1.6% PBT share of tests in Section 5.1, so no pass mark is set in advance for this comparison.
- Arithmetic check: the recomputed chi-squared within 0.5% of 5015.334, and the recomputed unit odds ratio rounds to 0.019.
- If a detection-count cell misses its tolerance, the extension does not wait on it, because its endpoint is computed from the same CSV. The discrepancy is written here and in PROTOCOL.md under Validation scope.

## Verdict

Written after run `results/baseline/run-20261201T104252` (exit 0, 3.1 s, 364,685 rows of the 8 slice projects; receipt `receipt-baseline.json.gz` in the run directory). An earlier attempt, `run-20261201T103906`, exited 1 because the loader expected integers in `unit`; it is kept.

- Detection counts: outside tolerance. 22 of 24 cells match Table 2 exactly and 23 of 24 are within 1. The cell that misses is hyperlink's PBT column: 47 mutations found by PBT rows against 43 in Table 2; its total is 69 against 68. All other 7 projects match in all three columns. Decision: the discrepancy is reported here and in PROTOCOL.md (Validation scope). The extension goes ahead because its endpoint is computed from the same released CSV, and it does not use Table 2.
- Counting rule amendment: the rule written above assumed `unit` held only 0 and 1. It also holds empty values (6,713 slice rows, functions `pbt_N`, none killed). The detection counts above treat every row that is not `1` as a PBT row. Because no empty-coded row is a kill, counting only `0` rows as PBT gives the same 24 detection counts.
- Cross-check: rows with a category flag set should be exactly the PBT rows. On the slice, 169 PBT rows (Harmonbot 98, hyperlink 71) have no flag set; no unit row has a flag.
- Test counts (informational): distinct function names per project differ from Table 2's Total Tests, for example hyperlink 194 against 115 and dataclasses-json 398 against 328, and buku and dataclasses-json have no PBT rows although Table 2 lists 0.09% and 0.30% PBT. Names include the `unit_N` and `pbt_N` placeholders, so these counts are not a test census.
- Arithmetic check: within tolerance for the chi-squared, 5015.3342 recomputed from the Fig. 21 counts against 5015.334 printed (relative difference 4e-8). Outside tolerance for the odds ratio: the counts give a unit-test odds ratio of 0.01953, which rounds to 0.020, against 0.019 printed (PBT odds ratio 51.20). The printed coverage equation implies a PBT odds ratio of 7.17 if p is coded 0 or 1, and 51.42 if p is coded -1 or +1, against 51.91 printed.
