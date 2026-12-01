# Substance

## What an expert learns

In the released data behind the paper's per-test comparison, the PBT odds ratio of about 50 is reproduced under the paper's setup but rests on dropping 19,665 PBT rows with an empty `unit` value and on pooling suites of very different size, and on 32 held-out projects a PBT and unit tests facing the same mutation have an odds ratio of 1.06 (95% project-cluster interval 0.31 to 6.81).

## Strongest objection

The within-mutation odds ratio answers a different question from the paper's. The abstract says that "on average, each property-based test finds about 50 times as many mutations as the average unit test", which is a statement about corpus averages, and the pooled odds ratio measures exactly that. Stratifying by mutation asks something else: whether a PBT catches a given mutation more often than the unit tests of its own suite. On that reading R_strat (14.0) is a change of estimand rather than an overstatement, and only R_coding (3.21) bears on the paper's number.

Reply from the same run. The corpus average itself depends on what the 19,665 empty rows mean, and the artifact does not say: on all 40 projects the pooled odds ratio is 51.20 with them dropped and 13.59 with them kept. Across the 32 held-out projects the average also tracks suite size (Spearman rho -0.907 between unit-test rows per mutation and the per-row unit kill rate, -0.613 with the PBT share of rows), so part of it reflects which suites contain PBTs. The within-mutation odds ratio is the one estimate here that the coding question cannot move (1.0514 under both codings, all 40 projects). The objection still holds for a reader who wants the corpus average: for that question this run puts the pooled odds ratio between 13.59 and 51.20 depending on the coding, and only a fresh mutation run (unrun) can say which coding is right.

## Auditor verdict

Accept, not thin (re-check after the fix round, 2026-12-01). The primary endpoint was registered and sealed before the run, and its floors are met: 779 informative mutations against a floor of 100, from 25 projects against 10. A validator that imports none of the analysis code recomputed it (85 of 85 checks, 22 of 22 planted corruptions rejected), and a clean rerun reproduced 1,662 extension fields bit for bit. Under the paper's own setup the released data give the printed Fig. 21 cells, N, 5015.334, 51.91 and 5479.835, which I checked against the paper text. The objection above is answered from the same run, and its limit is stated. The earlier C20 correction is in place: the claim now says 100 mutations for 35 of the 40 projects and 3 to 96 for the other 5. The presentation item raised in that round, the site's first screen giving the within-mutation result as the finding, is fixed: the first screen now leads with the question and the reproduction, and the within-mutation result sits in the study section as a difference in setup (final re-check, 14:14 to 14:24 IST; AUDIT.md, Ethics).
