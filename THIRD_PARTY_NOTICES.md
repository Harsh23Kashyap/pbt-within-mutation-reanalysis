# Third-party notices

## Data

- Reproduction package for "An Empirical Evaluation of Property-Based Testing in Python" by Savitha Ravi and Michael Coblenz, Zenodo record https://doi.org/10.5281/zenodo.16921991, CC BY 4.0. The analysis reads its released `results_w_cov_test.csv` and `loc.txt` from the shared cache. This package does not redistribute those files; the site shows counts and odds ratios computed from them, with credit to the authors.

## Fonts bundled in website/dist

- Zilla Slab, npm package `@fontsource/zilla-slab` 5.3.0. Copyright 2017, The Mozilla Foundation. SIL Open Font License, Version 1.1. The licence text ships in `website/node_modules/@fontsource/zilla-slab/LICENSE`.
- Karla, npm package `@fontsource-variable/karla` 5.3.0. Copyright 2019 The Karla Project Authors (https://github.com/googlefonts/karla). SIL Open Font License, Version 1.1. The licence text ships in `website/node_modules/@fontsource-variable/karla/LICENSE`.

## Python packages (installed from environment/uv.lock, not redistributed)

- numpy 2.5.5 (BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0, from its package metadata), pandas 3.1.2 (BSD-3-Clause), statsmodels 0.15.0 (BSD-3-Clause), pytest 9.2.0 (MIT).
- scipy 1.18.1: licence text in its installed dist-info (copyright Enthought, Inc. and the SciPy Developers).

## Build tools (not copied into the package)

- Vite 7.3.8, MIT licence. Its small module loader code is part of the built JavaScript.
- TypeScript 5.9.3, Apache License 2.0, used for type checking only.

## Design reference

- Unslop by Damir Sokolovsky (@heydamir, https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its SKILL.md and references/signs.md were used as the review checklist for the site, recorded in `website/UNSLOP_REVIEW.md`. No Unslop code or text is copied into the site.
