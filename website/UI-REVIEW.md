# Interface review

Reviewed 30 December 2026 against `UI-SPEC.md`, at 1440, 768, 390 and 320 CSS pixels. The setting bench, comparison picker, descent replay, disclosures and export were exercised in 35 browser and responsive checks. Four axe-core runs covered desktop and phone, light and dark, with the evidence section open in one desktop state.

| Area | Score | Evidence and remaining issue |
| --- | ---: | --- |
| Copy | 4/4 | The opening names the comparison and states the paper's reproduced result with its denominator. Shorter connecting text explains the held-out setup and what the bench exports. Each quantitative claim continues to come from the claim record. |
| Visual hierarchy | 4/4 | The Fig. 21 recount gives the paper's headline and a direct two-by-two check. The lower log-scale rule separates the paper-style estimate from the within-mutation result. The setting bench keeps each setting beside its estimate and evidence. |
| Color | 4/4 | The graphite and mustard roles are declared in `palette.json`. Existing contrast checks cover the declared pairs. Axe-core found no WCAG 2.1 A/AA violations in four tested states. |
| Typography | 4/4 | Zilla Slab marks headings and estimates, while Karla carries prose and controls. The declared scale is consistent across the screenshots. At 320 pixels there is no horizontal overflow. |
| Spacing | 4/4 | Cards, list rows and controls follow the 4 px spacing system in `UI-SPEC.md`. Four viewport widths and four enlarged-text states rendered without horizontal overflow. |
| Experience | 3/4 | The bench selection, comparison states, keyboard change, finite replay, pause/reset, all seven disclosures, load recovery and JSON export passed 35 browser and responsive checks. The export checker passed. Axe-core found zero violations in four states. Mobile Lighthouse scored 100 performance with 63 ms TBT; desktop scored 100. The site remains `noindex`, and VoiceOver was not run. |

## Changes in this pass

- Shortened the opening explanation, held-out setup summary and application summary while retaining the actual test design and the same-mutation comparison.
- Added the live site and repository links to both readmes.
- Replaced the outdated tablet screenshot with a current capture. Text recognition found no development-tool credit in the replacement.
- Removed a stale development-tool filename from a code comment without changing the path-relocation logic.

## Verification

- 35 browser and responsive checks passed across desktop, tablet, phone, enlarged-text, disclosure and recovery states. No page errors were reported.
- The comparison export checker accepted the downloaded JSON for the selected pair.
- Four viewport widths and four enlarged-text states had no horizontal overflow.
- Axe-core reported 0 WCAG 2.1 A/AA violations in desktop light, phone light, desktop expanded and phone dark states.
- Lighthouse mobile scored 100 performance, 100 accessibility, 96 best practices and 54 SEO. LCP was 1.506 s, CLS 0.035 and TBT 63 ms. Desktop scored 100 performance, 100 accessibility, 96 best practices and 54 SEO. LCP was 0.385 s, CLS 0.0003 and TBT 0 ms.
- SEO remains limited by the site's `noindex` directive. No field data was collected.
- The package-level data build could not run because this public checkout contains no validation results. The checked-in public data still built directly with Vite and the browser application rendered from it. No study result was generated or edited.
- The Python test suite could not be collected in the current environment because SciPy and the local `prt` package are not installed.
- VoiceOver was not run.
