# Exposure ledger

Every look at the mutation-outcome data before the seal, in time order. Times are IST on 2026-12-01.

Slice rule, fixed at 10:31 before any outcome row was counted: sort the 40 project names in `mutation-testing/data/loc.txt` by the SHA-256 hex digest of the exact name and take the first 8 as the development slice. Result: dataclasses-json, buku, hyperlink, attrs, elm-ops-tooling, datacube-core, dc_stat_think, Harmonbot. The other 32 projects form the evaluation cohort.

| When | What was seen | Projects | Outcome information exposed |
|---|---|---|---|
| Stages 1 to 3 | Row counts of `original_detections.csv` (7,125) and `original_testset_detections.csv` (387) | corpus and classifier test set, not the mutation data | none for the endpoint |
| Before this stage | The paper's Table 2 (mutations found per project by unit tests and by PBTs), Table 3, Table 4 and Fig. 21 (whole-data pooled 2 by 2 counts) | all 40 | project-level counts and the pooled per-test table for all 40 projects are public in the paper; the within-mutation comparison is not |
| 10:28 | Header of `results_w_cov_test.csv`, its first 4 data rows, and its line count (1,936,571 lines, so 1,936,570 data rows) | aiosmtplib (evaluation cohort) for the 4 rows | mutation `0_aiosmtplib`: one unit test row killed and three `unit_N` rows not killed; no PBT row seen |
| 10:28 | Headers and first rows of `tested_detections.csv`, `mut_stats.csv` (category odds ratios as published), `total_tests.csv`, `project_sizes_lines.csv`, `corr_table.csv`, `loc.txt` | all 40 (test counts and sizes only) | none beyond what the paper prints |
| 10:39 and 10:42 | Baseline runs (the first failed on the `unit` column) | development slice | full outcome data of the 8 projects |
| 10:39 to 10:41 | Value sets of `unit` and the category flags, kills by `unit` code, codes per mutation | development slice | full; this showed the empty `unit` coding and led to the design change in PROTOCOL.md |
| 10:41 | File names in `raw_data/raw_outputs/` (one per project, all 40) and the first 1,200 characters of `hyperlink_mutations.txt` | development slice (hyperlink) | failing functions for mutations 0 and 1 of hyperlink |

The loaders parse the CSV in chunks and drop rows outside the slice before any count; the failed 10:39 attempt stopped while parsing the first chunk, before any count. Outcomes of the 32 evaluation-cohort projects beyond the four rows listed above were not computed or printed before the seal. The sealed runner is the first code that computes the endpoint on them.
