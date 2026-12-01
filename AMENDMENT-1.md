# Amendment 1: mutation counts and coverage values in the released data

Dated 2026-12-01, after the stage-17 audit. PROTOCOL.md stays exactly as sealed (`results/freeze.json`). This file corrects one line of its `## Validation scope`. The analysis code and every result stay as they were, and nothing was rerun.

## What the sealed text says

"The result covers these 40 projects, 100 sampled mutations each, Python and Hypothesis only. Coverage is project-level in the data; nothing here adjusts for per-test coverage."

## What the released data hold

- The paper sampled 100 mutations per project. The released CSV holds 100 for 35 of the 40 projects and fewer for the other 5: barva 3, habitipy 16, framewirc 37, dsntnn 94 and chopsticks 96. That is 3,746 mutations in all, not 4,000. In each of the 5, every mutation present is caught by at least one test, and the count equals the project's total in the paper's Table 2. The artifact does not say whether the CSV leaves out surviving mutations for these projects or whether their runs produced fewer mutations (not checked).
- 29 of the 40 projects carry one coverage value on all their rows. The other 11 carry two values one point apart: aiosmtplib, anonlink, cloudformation-cli-python-plugin, dpath-python, dvrip, framewirc, h2, hissp, hpack, Harmonbot and hyperlink. No row lacks a coverage value.

Both points come from the per-project `mutations` and `coverage_values` fields in `results/extension/run-20261201T105606/extension.json` (`/secondary/table2_evaluation/projects`, the 32 evaluation projects) and `results/baseline/run-20261201T104252/baseline.json` (`/projects`, the 8 slice projects), and `coverage_missing` (0) in the extension output's data-quality records.

## Effect on the results

- The reproduction does not change, because the paper's own counts come from the same rows.
- The within-mutation odds ratio does not depend on mutations that no test catches: such a mutation adds nothing to the Mantel-Haenszel sums.
- The pooled estimates, and so R_total, would include more not-caught rows if surviving mutations are missing from the 5 projects. All 5 are in the 32-project evaluation cohort. This effect is not measured.
- The coverage-adjusted logistic model reads the coverage value row by row (`logistic_with_coverage` in `src/pbt_strat/cli.py`), so the 11 two-value projects entered the fits as recorded. "Project-level" in the sealed text holds to within one point.

## Where the correction applies

- Claim C20 in `claims.json` and `CLAIMS.md`, and the site, which shows C20 word for word.
- README.md and FINDINGS.md.
- GAP.md (`## Demonstrated`) and BASELINE_FIDELITY.md (`## Reported`) give the paper's design of 100 mutations per project. For the released data, read them with the counts above.
