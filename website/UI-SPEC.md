# UI spec: property-based tests and unit tests on the same mutation

Written before any markup. Every number the page shows comes from `claims.json`; this spec names claims by id instead of repeating their numbers.

## Audience and job

Readers: Michael Coblenz and readers of the paper "An Empirical Evaluation of Property-Based Testing in Python" (Ravi and Coblenz, OOPSLA), who know mutation testing and Hypothesis and check each figure against the paper. Second audience: a software engineer who wants to know whether a property-based test (PBT) catches far more mutations than a unit test.

The page has one job: show that the released data reproduce the paper's headline count (C1, C2), then show how the PBT advantage changes when each PBT is compared with unit tests on the same mutation (C4 to C8), and let the reader set any two of the computed settings side by side and export the comparison with its provenance.

## Direction

- Product: a study page that recounts one statistic from a mutation-testing paper and lets the reader compare the ways of counting it.
- Character: exact, dry, patient. It reads like a test report, not a pitch.
- World: a mutation-testing run. Every row of the released CSV is one test run against one mutated copy of a function, and the outcome is caught or not caught. The page borrows the plain vocabulary of a test summary (counts beside outcomes) and the look of printed open-source documentation (slab serif headings on grey paper).
- Moments: (1) the Fig. 21 two-by-two table on the first screen, set as the paper sets it; (2) the same-mutation rule in the study section below the statements.
- Signature: the same-mutation rule. Odds ratios sit on one log-scale rule with a "no difference" line at 1. The paper-style pooled value for the 32 held-out projects (C4) and the within-mutation value (C5) are joined by a two-leg bracket: leg one is keeping the PBT rows with an empty `unit` value, leg two is comparing within each mutation (C7), and the whole span is R_total (C6). Only the within-mutation mark carries the mustard accent.

## Type pairing

- Zilla Slab (Mozilla, SIL Open Font License), weights 500 and 600, for headings, the figures on the rule and the large finding numbers. A slab serif suits open-source documentation and reads as print at large sizes.
- Karla (variable, SIL Open Font License), weights 400 and 500, for body text, labels and controls. Its open forms hold up at 250% text.
- Code identifiers (`unit`, `pytest.raises`, `@given`) use the platform monospace stack (`ui-monospace, "SF Mono", Menlo, Consolas, monospace`). No third web font is loaded.
- Scale (rem, base 16px): 0.8125, 0.875, 1, 1.125, 1.375, 1.75, 2.25. Line height 1.6 for text, 1.15 for headings. Measure capped at 68ch. Figures use `font-variant-numeric: tabular-nums lining-nums`.

## Palette with contrast

Graphite neutrals with a slight green-grey cast, one mustard accent. Ratios from `python3 -m prt contrast website/palette.json`.

| Role | Light | Dark | Pair and ratio |
| --- | --- | --- | --- |
| Page | #f7f7f5 | #141514 | |
| Card | #ffffff | #1b1c1b | |
| Raised (selected row) | #f1eed6 | #2a2916 | |
| Primary text | #1b1c1a | #ecece8 | 15.95 on light page, 15.46 on dark page |
| Secondary text | #4f514c | #a9aaa4 | 7.49 light, 7.82 dark |
| Muted text | #686a64 | #8e8f89 | 5.11 light, 5.61 dark |
| Accent mark (rule marks, focus ring, selection bar) | #8e830b | #cbbb2e | 3.62 light page (ui), 9.32 dark page |
| Accent ink (text in accent) | #5f5806 | #d6c84a | 6.79 light page, 10.65 dark page |
| Rule and axis lines | #7f817b | #7c7e78 | at least 3 to 1 on card (ui) |

The accent covers the within-mutation mark, the selected case bar, the focus ring and the primary button outline. Nothing else is tinted. No gradients, glows or coloured shadows.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside controls 8 to 12; between rows of a list 4; between groups 16 to 24; between sections 48 to 64. Page edge 24 on phones, 32 from 48rem up, content capped at 76rem. Cards pad 24. Radii: controls 6, cards 10.

## Layout archetype

Split first screen, led by the paper (LOCAL_STATUS.json has sensitive_finding true, plan 5.8): the question and what the paper reports, the reproduction finding on all 40 projects with its denominator (C1) and the control, the unit tests counted in the same table (C2), in the left column, beside the saved example, the Fig. 21 table recounted from the released data, and one action, "Compare settings". Below it, three short statements: what was replicated, what was extended and measured, what the application does. Then the study section, "Our study: the same data under a different setup": the two setup changes in plain words, the paper-style pooled value and the within-mutation value for the 32 held-out projects (C4, C5, C6, C8) under a heading that names both setups, beside the same-mutation rule with its play control. Then the open setting bench at full width. Then seven closed disclosures in reading order: the paper, reproduction, extension, methods, limits, evidence and checks, sources and licenses. Every claim sits under a heading that names its own setting (all 40 projects, the 32 held-out projects, the 8-project development slice).

Below 56rem everything stacks in reading order: on the first screen text, the action, then the table; in the study section text, then the rule. At 200% and 250% text the case list, the evidence card and the label/value facts stack into one column (`.stack-grid`, `.pair-list`); the two-by-two table scrolls inside a named region.

## Signature visualisation

The same-mutation rule, an inline SVG drawn from `data.json`:

- Log scale with unlabelled gridlines, labelled ticks only at 1 and 100 (both claim values), the "no difference" line at 1 drawn heavier.
- Marks: a filled square for each pooled or coverage-adjusted setting, an open circle with its interval bar for the within-mutation setting.
- In the study section: two marks and the bracket. In the bench: the two chosen settings, every other computed setting as a quiet grey tick.
- The paper's coverage-adjusted value (C1) and half of it (C8) are thin reference marks, so the reader sees that the within-mutation upper bound sits below half of the paper's value.
- Text alternative: a visually hidden sentence built from the same claim strings.

## Control states

- Case list: radio buttons (native inputs, 44px rows). Default, hover (raised surface), focus (3px accent ring, 2px offset), checked (accent bar on the left and raised surface).
- Compare picker: native `select`, same focus ring. If the two choices are the same setting, the relation line says so.
- Buttons: Play, Pause, Reset on the rule; Export comparison. Primary button is primary text fill with white text; secondary is a card surface with a hairline. Disabled Pause while stopped.
- Loading: `aria-busy` status line "Loading saved results". Error: plain sentence and a Retry button. Storage: the last chosen pair is saved in `localStorage` inside try/catch; corrupt or denied storage falls back to the default pair.

## Motion

User-started, finite four-step replay of the descent on the study-section rule: (1) the pooled mark, (2) leg one, (3) leg two and the within-mutation mark, (4) the interval and the R_total bracket. 900 ms per step, pausable, reset, stops when the tab is hidden, skipped under reduced motion (the final state shows and the Play button is hidden). Opacity and colour transitions only, one easing curve (`cubic-bezier(0.2, 0, 0, 1)`), 160 ms for control feedback. No entrance motion, no looping decoration.

## Copy tone

Plain statements with denominators, sentence case, no exclamation marks, no trailing periods on labels and buttons. Claim sentences are shown exactly as written in `claims.json`. Connecting copy adds no numbers. The within-mutation result is framed as a difference in setup (coding of the empty rows, pooled against within-mutation comparison), stated in the extension, methods and limits, and never as a verdict on the paper.

## References and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: one accent used rarely, graphite surfaces, weights 400 to 600, sentence case, numbers in one format. Informed the palette roles, the type weights and the review checklist in UNSLOP_REVIEW.md.
2. The /ui skill's design-lead method and self-check: a token plan critiqued against defaults before code, the banned palette (no purple, no neon, no cream with terracotta), reading measure under 75ch, visible focus, hover never required. Informed the choice of a graphite and mustard system and the 68ch measure.
3. The paper's Fig. 21, a two-by-two table of caught and not caught for PBTs and unit tests (cells transcribed in BASELINE_FIDELITY.md): the reproduction moment keeps the paper's own two-by-two form so the cells can be checked against the figure.
4. The forest-plot convention from meta-analysis, odds ratios on a log axis with a line at 1: informed the log rule, the interval bar on the within-mutation mark and the heavier line at 1.
5. The pytest terminal summary, counts written beside outcomes: informed the copy tone of the case list, where each setting reads as a cohort, a coding and a comparison beside its value.
