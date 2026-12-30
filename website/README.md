# Site: property-based tests against unit tests, counted on the same mutation

Static site for this study. `build/project_data.py` writes `public/data.json` from the sealed run output only after checking that the validation passed, that its input hashes still match and that the path-free copies in `results/public/` match their sources; every value on the page is a display string from `claims.json`. `build/check_projection.py` compares `dist/data.json` back to `claims.json`, the run output and the public copy of the validation record, so it also runs in the public tree. `tools/check_export.py` checks a comparison exported from the setting bench.

Live website: https://harsh23kashyap.github.io/pbt-within-mutation-reanalysis/

Repository: https://github.com/Harsh23Kashyap/pbt-within-mutation-reanalysis

Presentation build: `npm ci && npx vite build && npm run preview` uses the checked-in public data. A fresh data projection with `npm run build` and `npm run check` needs the local sealed validation results, which are not included in this public checkout. The full data workflow also needs the released CSV in the shared cache, as described in `environment/README.md`. QA: `cd <toolkit>/qa && node qa.mjs <package>`.

Design: `UI-SPEC.md`, `palette.json`, `design-entry.json`; review: `UNSLOP_REVIEW.md`.
