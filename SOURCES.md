# Sources

All sources fetched on 2026-12-01. Large downloads sit in `<workspace>/cache/coblenz-pbt-artifact/` and paper copies sit in `private/papers/`. Neither is redistributed by this package.

## Chosen paper and artifact

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Ravi and Coblenz, "An Empirical Evaluation of Property-Based Testing in Python", OOPSLA 2025 | https://doi.org/10.1145/3764068 (copy read: https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/OOPSLA_2025_PBT.pdf) | Proc. ACM Program. Lang. 9, OOPSLA2, Article 412; author-hosted PDF, 32 pages, SHA-256 83709fdc1abf0a9ce82c4f80dcd45d117d4889bb978b542b6913b9722b482301 | CC BY 4.0 (stated in the paper) | Full reading: method, numbers, limitations |
| Reproduction package (python-pbt-eval.zip) | https://doi.org/10.5281/zenodo.16921991 | Zenodo record 16921991, published 2025-08-21; zip MD5 e6833778b549946f5f7c8347f07fc4b3, SHA-256 3c176f3a712f631678537eb9f7fe7f1d84bf9c607bb0dfca72c614b6877519e0 | CC BY 4.0 (LICENSE.txt in the record, read; SHA-256 9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411) | Classifier code, analysis notebook, released detections and mutation results |
| mutmut fork bundled in the artifact (origin https://github.com/saviravi/mutmut.git) | `mutation-testing/mutmut/` in the zip | HEAD 8d48be9f5674fc786960ef43335ed67eef7ac024; upstream base 5b3249da76e63936764dc4693dcdadd1047d8d3e (mutmut 2.5.1) | BSD 3-Clause (LICENSE file, Copyright 2016 Anders Hovmöller) | Read the fork's diff against upstream |
| Hypothesis fork bundled in the artifact (origin https://github.com/saviravi/hypothesis.git) | `mutation-testing/hypothesis/` in the zip | HEAD 67bd0b83fb79dfd3bbf0a7958d8d966deced819c | MPL 2.0 (LICENSE.txt) | Commit messages only (500 inputs, first failing example, timing) |

## Profile pages

| Source | URL | Used for |
|---|---|---|
| Homepage (UCSD server) | https://cseweb.ucsd.edu/~mcoblenz/ | Title, email, recruiting statement, projects, teaching |
| Publications page | https://cseweb.ucsd.edu/~mcoblenz/publications/ | Paper list from 2023 on |
| CSE faculty profile | https://cse.ucsd.edu/people/faculty-profiles/michael-coblenz | Email, department address |
| OpenAlex author A5044646652 | https://api.openalex.org/authors/A5044646652 | Affiliation, ORCID, 18 works from 2023 on with co-authors |

## Candidate papers and artifacts (screening only)

| Source | URL | License as checked | Used for |
|---|---|---|---|
| RestPi, OOPSLA 2025 | https://doi.org/10.1145/3763055 | Artifact https://doi.org/10.5281/zenodo.16916395: CC BY 4.0 in Zenodo metadata; README read; VM image not downloaded | Feasibility gate |
| Autocomplete costs and benefits, FSE 2024 | https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/fse24-autocomplete.pdf | Paper CC BY 4.0; artifact https://doi.org/10.1145/3580435 not reachable by script | Gate, data availability |
| Scientific computational notebook quality, arXiv 2603.22726 v1 | https://arxiv.org/abs/2603.22726 | Related Zenodo zip https://doi.org/10.5281/zenodo.21227684: CC BY 4.0 in metadata, no LICENSE file inside | Gate |
| Formal verification and software development, OOPSLA 2025 | https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/OOPSLA_2025_Dafny.pdf | Artifact https://doi.org/10.5281/zenodo.15761040: CC BY 4.0 in metadata | Gate |
| Grounded theory of debugging, FSE 2026 | https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/fse2026-debugging.pdf | Package https://github.com/HaileyHL/grounded_theory_debugging_supplementary_material at 54ddf08: no LICENSE file found | Gate |
| Scientists and Jupyter notebooks, ICSE 2025 | https://arxiv.org/abs/2503.12309 | Supplement on IEEE, not fetched | Gate |
| Kale, arXiv 2608.26345 | https://arxiv.org/abs/2608.26345 | https://github.com/ucsd-salad/Kale at 83cb771 and https://github.com/ucsd-salad/kale-replication at f0abf6d: no LICENSE file found | Gate |
| Cellery, UIST 2026 | https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/uist26_cellery.pdf | No artifact link found in the text | Gate |
| Theory of scientific programming efficacy, ICSE 2024 | https://doi.org/10.1145/3597503.3639139 | Artifact https://doi.org/10.5281/zenodo.10558321: CC BY 4.0 in metadata | Gate |
