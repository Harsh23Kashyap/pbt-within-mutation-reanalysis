# Extension ideas

## Candidates

1. Within-mutation comparison of PBT and unit-test functions. Mantel-Haenszel odds ratio stratified by mutation against the paper's pooled odds ratio, with a project-cluster bootstrap. Cost: minutes on released data. Tests weakness 2 and 3 in GAP.md.
2. Coding audit of PBT rows. Rebuild the paper's 2 by 2 table under two codings of the `unit` column (empty values kept as PBT rows, or dropped) and check which one reproduces N = 1,916,905 and the Fig. 21 counts. Cost: minutes. Tests weakness 1.
3. Category odds ratios within mutation. Repeat candidate 1 for each of the 12 categories and count how many projects supply the kills behind each odds ratio, starting with exception raising (112.76). Cost: minutes. Few projects may carry the rare categories, so intervals will be wide.
4. Exception-detector fix. Add `with pytest.raises(...)` and `with self.assertRaises(...)` to the classifier and recount exception tests in the 40 tested projects. Cost: cloning 40 repositories at the recorded commits and installing python-scalpel; hours; unrun.
5. Seed spread of the RQ3 inputs-to-detection curve. Rerun the 500-input sweep with several Hypothesis seeds on one small project (barva or datatyping). Cost: a fresh mutation run, 1 to 5 hours per project per the README; unrun.
6. Per-test coverage. Record which lines each test covers and use it in place of the project-level percentage. Cost: a coverage-instrumented rerun of every suite; unrun and out of the time box.

## Novelty check

Searched on 2026-12-01 in about 10 minutes through OpenAlex: works citing DOI 10.1145/3764068 (9 found) and keyword searches for test-suite size, mutation scores and property-based testing. Closest five:

- Oliveira, Corgozinho, Rocha and Valente, "Property-based testing in Python: empirical insights", Empirical Software Engineering 2026, https://doi.org/10.1007/s10664-026-10953-w. Abstract read: property categories and Hypothesis constructs in 367 PBTs, Stack Overflow posts. No reanalysis of mutation outcomes in the abstract.
- Wauters, Opdebeeck and De Roover, "On the Evolution of Python Test Cases into Property-based Tests", ICST 2026, https://doi.org/10.1109/icst69053.2026.00062. Abstract read: 257 evolved tests, change patterns and coverage changes. Different question.
- Canedo, "Oracles That Cannot Fail: Anchoring and the Expectation That Moves With the Fault", arXiv 2608.17214, https://doi.org/10.48550/arxiv.2608.17214. Abstract read: oracle anchoring measured on one simulator with 366 mutants. Different subject.
- "Coverage is not strongly correlated with test suite effectiveness", ICSE 2014, https://doi.org/10.1145/2568225.2568271. Title and OpenAlex record only (576 citations); content not read, authors not checked here.
- "Are mutation scores correlated with real fault detection?", ICSE 2018, https://doi.org/10.1145/3180155.3180183. Title and OpenAlex record only (160 citations); content not read, authors not checked here.

Full texts were not read in the time box, so the claim is limited to this: none of the five abstracts or titles reanalyzes Ravi and Coblenz's released per-test data, stratifies their comparison by mutation, or examines how their PBT rows were coded. Candidates 1 and 2 are new as far as this search reaches.

## Chosen hypothesis

Candidates 1 and 2 combined, with candidate 3 as a secondary measure.

H1: the paper-style pooled odds ratio for PBT against unit-test functions overstates the within-mutation odds ratio by a factor R_total of at least 2, through two mechanisms that the design separates exactly (log R_total = log R_coding + log R_strat):
- coding: rows with an empty `unit` value are PBT functions that ran and did not catch the mutation; dropping them as missing predictor values raises the PBT kill rate (R_coding = pooled odds ratio with them dropped divided by pooled odds ratio with them kept);
- pooling: unit-test rows come mostly from large suites with low per-test kill rates, so the pooled table confounds test type with suite size (R_strat = pooled odds ratio with all rows divided by the Mantel-Haenszel odds ratio stratified by mutation).

Outcomes that can be told apart (rules in PROTOCOL.md): R_total supported or not; R_coding and R_strat each above 1, inside the 0.8 to 1.25 tie band, or unresolved; and separately whether the within-mutation odds ratio still favours PBTs (interval above 1), favours unit tests (interval below 1), or is unresolved. The suite-size mechanism also predicts two rank correlations across projects, both negative: suite size against the unit-test kill rate per row, and suite size against the PBT share of rows. If R_strat is above 1 while those correlations are not negative, the inflation is real but suite size does not explain it.
