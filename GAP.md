# Gap analysis: per-test effectiveness of property-based tests (Ravi and Coblenz, OOPSLA 2025)

Evidence labels follow the package standard. Numbers from the paper are quoted with their table or figure; numbers computed here say how.

## Demonstrated

- RQ2 claim: on a per-test basis, a property-based test (PBT) function is about 50 times as likely as a unit-test function to catch a mutation. Data: 40 Python projects from the Boa February 2022 snapshot, 100 sampled mutmut mutations each (4,000 in all), every test function run on every mutation, 100 Hypothesis inputs per PBT. Fig. 21 counts: PBT functions 892 caught and 7,103 not caught; unit-test functions 4,671 caught and 1,904,239 not caught; N = 1,916,905. Statistic: JMP nominal logistic regression, chi-squared(1) = 5015.334, unit-test odds ratio 0.019; with project coverage added, PBT odds ratio 51.91.
- Assumptions the analysis makes: every test-by-mutation pair is an independent observation; projects can be pooled into one 2 by 2 table; coverage enters only as one percentage per project.
- Category results (Table 4): exception raising (odds ratio 112.76), inclusion (36.42) and type checking (19.44) lead, each against all other tests.
- At project level the paper also reports that unit tests found 1,365 of 4,000 mutations and PBTs 467 (Section 5.1, Table 2).

## Reproducible here

- Released-output replay is possible because the artifact (Zenodo 16921991, CC BY 4.0) ships `results_w_cov_test.csv`, one row per test function and mutation (1,936,570 data rows). The script that built it from the raw mutmut outputs is not in the artifact.
- Actual local execution on the development slice (8 of 40 projects, 364,685 rows; run `results/baseline/run-20261201T104252`): 22 of 24 Table 2 detection cells match exactly; hyperlink's PBT column gives 47 against 43 in Table 2.
- Authored diagnostic from the paper's own numbers: the likelihood-ratio chi-squared recomputed from the Fig. 21 counts is 5015.3342 against 5015.334 printed, so the Fig. 21 counts are the table the paper tested.
- Not reproducible here: a fresh mutation run (1 to 5 hours per project per the artifact README; unrun) and per-test coverage (never recorded in the artifact).

## Weakness

1. Coding of PBT rows (actual local execution, development slice). The `unit` column is `1` for unit-test rows and either `0` or empty for PBT rows. On the slice, 6,713 PBT rows have an empty value and none of them is a kill; 1,416 have `0`, of which 176 are kills. Inside one mutation every PBT row carries the same code, and the 407 empty-coded mutations on the slice contain no PBT kill. A statistics package drops rows with a missing predictor. The slice alone holds 8,129 PBT rows, more than the 7,995 PBT rows Fig. 21 reports for all 40 projects, which fits the empty rows being dropped. Dropping them keeps the PBT kills and removes PBT survivors, so the PBT kill rate rises. Whole-data confirmation is part of the sealed run (unrun).
2. Pooling across suites of very different size. Unit-test rows come mostly from large suites (anonlink alone lists 9,058 tests of 21,572), where any one test is unlikely to fail on a given mutation, while PBT rows come more often from small suites. A pooled odds ratio then mixes the test type with suite size. On the slice, the pooled odds ratio with all PBT rows is 11.1 and the Mantel-Haenszel odds ratio stratified by mutation is 1.006 (project-cluster bootstrap interval 0.29 to 13.8).
3. Independence. About 1.9 million pairs share mutations and projects, so the paper's p-values and intervals are too narrow. Row-independent and project-cluster intervals are set side by side in the sealed run.
4. Two printed numbers do not agree with each other (authored diagnostic): the coverage equation P(killed) = exp(-2.34 + 1.97 p - 0.02 c) with p coded 0 or 1 implies a PBT odds ratio of exp(1.97) = 7.17, not 51.91; with JMP's default -1/+1 coding for a two-level factor it implies exp(3.94) = 51.42. The Fig. 21 counts give a unit-test odds ratio of 0.0195, printed as 0.019.
5. Already known from reading (stages 1 to 3), not tested here: the exception detector likely misses `with pytest.raises(...)`; Table 2's PBT column sums to 471 against 467 in the text.

## Prior work

- The paper itself names rare-event bias in logistic regression for the exception category and gives R squared values of 0 to 0.02, but it does not stratify by project or mutation, does not report cluster-robust intervals, and does not discuss the coding of PBT rows.
- Two older papers on suite size and mutation detection came up by keyword search and were not read in this stage, so only their titles are used: "Coverage is not strongly correlated with test suite effectiveness" (ICSE 2014, https://doi.org/10.1145/2568225.2568271) and "Are mutation scores correlated with real fault detection?" (ICSE 2018, https://doi.org/10.1145/3180155.3180183). Whether either one treats test type or stratifies by mutation is unchecked.
- Later work citing the paper (OpenAlex lists 9 citing works on 2026-12-01; abstracts of the three closest read, full texts not read): Oliveira et al., "Property-based testing in Python: empirical insights" (Empirical Software Engineering 2026, https://doi.org/10.1007/s10664-026-10953-w) classifies 367 PBTs from 244 projects; Wauters, Opdebeeck and De Roover (ICST 2026, https://doi.org/10.1109/icst69053.2026.00062) study 257 unit tests that evolved into PBTs and their coverage; Canedo (arXiv 2608.17214) measures oracle anchoring on 366 mutants. None of the three abstracts reanalyzes the released per-test mutation data.

## Outcomes

- Useful: on the 32-project evaluation cohort, the paper-style pooled odds ratio exceeds the within-mutation, all-rows odds ratio by a factor whose project-cluster interval lies above 2 (pre-registered in PROTOCOL.md), with the factor split into the coding part and the pooling part. A useful negative is also possible: if the within-mutation odds ratio stays above 1 with an interval clear of 1, the paper's ordering survives and only its size is in question.
- Tie: the interval of the factor lies inside 0.8 to 1.25, meaning the paper's pooled estimate is not inflated by either mechanism.
- Failure: the floors in PROTOCOL.md are not met (fewer than 100 informative mutations or 10 contributing projects), or the whole-data paper coding does not reproduce Fig. 21, in which case the coding explanation is dropped and only the pooling part is reported.
