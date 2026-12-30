# Unslop review

Checklist: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. The direction came first and sits in UI-SPEC.md. The site was built against it, so the review ran in polish mode: fix only what the audit finds and keep the palette, type and layout.

## Fix round after the final verifier: the first screen leads with the paper

The final verifier found that the first screen headlined the sensitive finding (47.7 beside 1.06, with C5 and C6 under it), against plan section 5.8 and the framing in LOCAL_STATUS.json. The first screen now carries the question, what the paper reports, the reproduction on all 40 projects (C1) with the unit tests as the control (C2), the Fig. 21 table as the saved example, and one action. The 32-project comparison (C4, C5, C6, C8) and the same-mutation rule moved to a new section below the statements, "Our study: the same data under a different setup", whose first paragraph names the two setup changes. The statements now give C15 for what was replicated and a plain description of what was extended.

Screens looked at, 3 image reads: the QA step screenshot meant for the first screen (it was taken after the pause step had scrolled the page, so it showed the study section and its rule), the top 900 px of `desktop-home.png`, and one composite of the top 3,600 px of `tablet-text-200.png` beside the top 7,200 px of `phone-text-250.png` in two strips.

| Sign (signs.md group) | Where | Fix |
| --- | --- | --- |
| Big empty gap beside content (Spacing: balanced rhythm) | First screen at 1440 by 900: the table card sat centred beside the left column with about 290 px of empty page above it | The question spans both columns and the two figures moved into the card above the table. Measured after the change: the card (372 px tall) starts 58 px below the top of the left column (489 px) and ends 59 px above its bottom |
| Cut-off text (not a signs.md row) | Phone at 250% text: the table caption scrolled with the table and was cut at the region edge | The table title is a paragraph above the scroll region and names the table through `aria-labelledby`; measured with no clipping at 390 px and 250% |
| QA step that did not test what its name says | The first-screen step ran after the playback steps | It now runs first, so its screenshot is the top of the page |

Checked by script, not as images, after the last two builds: the boxes above at 1440 by 900, 390 by 844, 390 at 250% text and 768 at 200% text; the text of every element in the first viewport holds no 47.7, 1.06 or R_total in all four; the rendered page with every disclosure open shows 236 number tokens and none outside the claims. No screenshot of the final build was opened, since the stage allows 3.

## Screens looked at

QA run 4 (first full pass, 44 of 44 checks): `qa/screenshots/desktop-home.png` in full, `phone-text-250.png` cut into 1,800 px strips (hero, finding, hero legend), `tablet-text-200.png` (control, rule, legend, play controls). QA run 6 (the final run): `desktop-dark.png`, top 1,300 px. Reports from runs 1 to 5 are in `qa/history/`.

The phone capture at 250% text is 28,834 px tall, and the page is that tall (`scrollHeight` 28,834, bench at 13,576 px, disclosures at 25,840 px), so the second hero in the thumbnail is a downscaling effect, not repeated content.

## Signs found and fixed

| Sign (signs.md group) | Where | Fix |
| --- | --- | --- |
| Two filled primary buttons on the first screen (Landing pages: more than one primary action) | "Compare settings" and "Play the descent" | Play is now a secondary button; "Compare settings" is the one primary action on the first screen |
| Accent used where it means nothing (Surfaces: every element highlighted) | Border of the "What the claims say about this pair" block | Neutral rule colour; the accent now marks only the within-mutation result, the selected setting and focus |
| An unexplained mark in the chart (Components: chart noise) | Open circle on the hero rule where the two legs meet, a value no claim states | Removed; the tick in the leg bracket marks the split |
| Copy error (Copy) | Hero legend lowercased "PBT" to "pbt" | Only the first letter is lowercased now |
| Off-grid value (Spacing: arbitrary values) | Legend glyph offset `0.3rem` (4.8 px) | `0.25rem` (4 px), which also centres the 16 px glyph on a 24 px line |
| Edges out of line (Spacing) | Footer text 8 px left of the content column from 48rem up | Footer uses the same 32 px gutter as the content |

Layout fixes found by QA before the review: grid columns sized to their content pushed the page sideways at phone and tablet widths (now `minmax(0, 1fr)`); rem-based gutters grew with the text and squeezed columns at 250% (gutters are now px); a visually hidden heading tripped the narrow-column check (replaced by an `aria-label`); "reproduction" overflowed a phone h2 at 250% (smaller h2, h3 and summary sizes below 40rem).

## Checklist

- Direction written and followed: yes, five lines in UI-SPEC.md.
- 4px grid, equal things equal: yes; case rows share one height and gap, cards share 24 px padding.
- One neutral ramp, three text roles, one accent: graphite ramp; primary, secondary and muted text; mustard accent #8e830b for marks (3.62 to 1 on the light page) and #5f5806 for accent text (6.79 to 1).
- No gradients, glows, coloured shadows or blobs: none.
- No emoji: none. Icons: legend glyphs are inline SVG at 16 px in the text colour roles.
- Type: Zilla Slab 500 and 600, Karla 400 and 500; no uppercase tracked labels, no italic, no negative tracking.
- Copy: no exclamation marks, no trailing periods on headings, labels or buttons, no greeting, no claims that cannot be checked; every number comes from `claims.json` (rendered-text scan after opening every disclosure: 0 numbers outside the claims, one licence version on the allow list).
- Numbers: claim strings exactly, tabular figures.
- Radii: controls 6, cards 10.
- Row states: selected setting has a raised surface and an accent bar; keyboard focus has a 3 px accent ring; group headings read apart from rows.
- First screen (fix round): the question, what the paper reports, the reproduction finding with its denominator (N = 1,916,905), the control (the unit tests in the same table), the saved example (the Fig. 21 table) and one action. No 47.7, 1.06 or R_total in the first viewport at 1440 by 900, at 390 by 844, or with enlarged text.
- Motion: one user-started, finite replay; opacity and colour transitions only; one easing curve; nothing loops.
- Template check: the rule, the two legs and the setting names belong to this study; swapping in another product name would leave a page about odds ratios of property-based tests.

## Not fixed

- The compare picker truncates long setting names in its closed state on desktop. The full name shows when the list opens and in the "Compared" heading below it.
- No screen-reader session (VoiceOver or NVDA) and no usability test with people; the QA report lists both as unverified.

## Follow-up, 2026-12-30

- The lede now introduces the paper's mutation-testing comparison in two direct sentences. The held-out summary and application description were shortened without changing the research design, claim values or stated limits.
- Root and site readmes now link to the live page and repository.
- Replaced the outdated tablet screenshot with a capture from the current build. It no longer shows a credit that had already been removed from the website.
- The case selector, comparison picker, replay, keyboard path, all seven disclosures, load recovery and export were exercised. 35 browser and responsive checks passed. Four axe-core states had zero WCAG 2.1 A/AA violations.
- Lighthouse mobile scored 100 performance, 100 accessibility and 96 best practices. TBT was 63 ms in the final lab run. Desktop performance was 100. The review records the results without treating the lab score as field data.
- SEO remains 54 because the site retains `noindex`. The package-level data builder could not run because validation result files are absent from the public checkout; the checked-in public data rendered in the direct Vite build.
- VoiceOver remains untested.
