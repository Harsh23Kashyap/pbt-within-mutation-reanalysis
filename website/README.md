# Site: property-based tests against unit tests, counted on the same mutation

Static site for this study. `build/project_data.py` writes `public/data.json` from the sealed run output only after checking that the validation passed, that its input hashes still match and that the path-free copies in `results/public/` match their sources; every value on the page is a display string from `claims.json`. `build/check_projection.py` compares `dist/data.json` back to `claims.json`, the run output and the public copy of the validation record, so it also runs in the public tree. `tools/check_export.py` checks a comparison exported from the setting bench.

Build: `npm ci && npm run build && npm run check`. The data step needs the released CSV in the shared cache (command in `environment/README.md`). QA: `cd <toolkit>/qa && node qa.mjs <package>`.

Design: `UI-SPEC.md`, `palette.json`, `design-entry.json`; review: `UNSLOP_REVIEW.md`.
