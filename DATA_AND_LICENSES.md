# Data and licenses

## Input data (not redistributed)

- Source: reproduction package for "An Empirical Evaluation of Property-Based Testing in Python" (Savitha Ravi and Michael Coblenz, OOPSLA 2025), Zenodo record 16921991, https://doi.org/10.5281/zenodo.16921991, published 2025-08-21.
- License: CC BY 4.0 (the record's LICENSE.txt was read).
- Files read: `python-pbt-eval/mutation-testing/data/results_w_cov_test.csv.zip` (the per-mutation results, SHA-256 of the unzipped CSV 44605add2f4bdad480d175e4055ca50cd551a2566cb04d4a14a5acd7a4bf9cd9) and `python-pbt-eval/mutation-testing/data/loc.txt` (SHA-256 057676cd2ed48cbb1e6ee8f060355d8288b6c8b1fd9b75ea40e13c50197b6ee4). The runners refuse to start if either digest differs.
- This package ships none of the artifact's files. `environment/README.md` gives the download and unzip commands.

## Derived data in this package

- `results/` holds counts, odds ratios, intervals and run records computed from the files above. They are derived from CC BY 4.0 data and carry the same credit: Ravi and Coblenz, Zenodo record 16921991.
- `src/pbt_strat/reported.py` holds numbers printed in the paper (Table 2, Table 4, Fig. 21), transcribed for comparison. The paper is CC BY 4.0 as stated in it.
- The paper PDF is not redistributed.

## Code and site

- Code in `src/`, `scripts/`, `tests/`, `validate/` and `website/` (source, build and check scripts): MIT, see `LICENSE`.
- Fonts bundled in the built site, Python packages and build tools: see `THIRD_PARTY_NOTICES.md`.
