# Paper selection: Michael Coblenz (UC San Diego)

Checked 2026-12-01. Sources: OpenAlex author A5044646652 (18 works from 2023 on), his publications page, the Zenodo API, the papers' own text, and LICENSE files where they exist. The pre-screen file `tracker/eligibility/michael-coblenz-ucsd.json` does not exist, so nothing here rests on a pre-screen. The records available to this stage name no paper that the professor named or offered. The three workbook papers are candidates 2, 3 and 5.

Rules for this package: CPU-only Apple laptop (ARM), free tools, no Docker, no new participants, and a released artifact whose computational part can be rerun and extended. Feasibility gate fields: authorship, access, artifact, data, compute fit, scale. Substance scores: scientific value /30, centrality /25, headroom /20, scale invariance /15, application and fit /10.

## 1. An Empirical Evaluation of Property-Based Testing in Python (chosen)

- Venue, year: Proc. ACM Program. Lang. 9, OOPSLA2, Article 412, October 2025. DOI https://doi.org/10.1145/3764068
- Authors: Savitha Ravi, Michael Coblenz. He is author 2 of 2 (last). Both list University of California San Diego on page 1 of the paper and in OpenAlex.
- Open access: https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/OOPSLA_2025_PBT.pdf (32 pages; the paper states a CC BY 4.0 license).
- Code and data: Zenodo record 16921991, https://doi.org/10.5281/zenodo.16921991 (python-pbt-eval.zip, 54,452,980 bytes, MD5 matches Zenodo). LICENSE.txt read: Creative Commons Attribution 4.0 International. Bundled forks keep their own licenses: the mutmut fork has a BSD 3-Clause LICENSE (Copyright 2016 Anders Hovmöller); the Hypothesis fork's LICENSE.txt says MPL 2.0.
- Data: the corpus is listed as metadata (426 repositories and commit hashes), not as code. The artifact also holds classifier output for the corpus (original_detections.csv: 7,125 assertion rows from 290 repositories, counted locally) and for the test set (387 rows from 10 repositories), plus per-mutation results for 40 projects (results_w_cov_test.csv, 109.7 MB unzipped) and parameter-sweep records. The underlying GitHub projects keep their own licenses. Clones of them stay in `cache/` or `private/` and are not redistributed.
- Ethics and data governance: no human participants. The CSVs name public GitHub owners and repositories only.
- Gate: authorship pass; access pass; artifact pass; data pass; compute fit pass for the analysis replay and the static classifier (pure Python, pip packages such as python-scalpel and pandas). A fresh mutation run costs 1 to 5 hours per project for 100 mutations according to the artifact README, so a fresh run has to use one small project and a smaller mutation sample; the runtime here is unmeasured (unrun). Scale pass: the per-test comparison and the inputs-to-detection curve are computed per mutation and per test, so the direction can be checked on a subset of the 40 projects.
- Scores: scientific value 25, centrality 23, headroom 17, scale invariance 12, application and fit 9. Total 86/100.

## 2. RestPi: Path-Sensitive Type Inference for REST APIs

- Venue, year: Proc. ACM Program. Lang., OOPSLA 2025. DOI https://doi.org/10.1145/3763055
<!-- slopscan-ignore: ai-vocab (the next line names the co-author Jeffrey S. Foster) -->
- Authors: Mark W. Aldrich, Kyla H. Levin, Michael Coblenz, Jeffrey S. Foster. He is author 3 of 4; OpenAlex lists UC San Diego for him.
- Open access: the DOI (PACMPL is open access) and a PDF link on his publications page.
- Code and data: Zenodo record 16916395, CC BY 4.0 per the Zenodo metadata. The record has no separate LICENSE file, and I did not download the 34,751.9 MB VirtualBox disk image, so no LICENSE file inside it was read. Its README states it "requires an x86_64 system with roughly 40GB of available disk space" and "there is no ARM support", with each benchmark in a Docker container.
- Gate: authorship pass; access pass; artifact present; compute fit fail (ARM laptop, Docker not allowed, image is over ten times the 3 GB package budget).
- Scores: scientific value 24, centrality 19, headroom 12, scale invariance 8, application and fit 1. Total 64/100. Gate failed.

## 3. An Analysis of the Costs and Benefits of Autocomplete in IDEs

- Venue, year: Proc. ACM Softw. Eng. 1, FSE, Article 58, July 2024. DOI https://doi.org/10.1145/3660765
- Authors: Shaokang Jiang, Michael Coblenz. He is author 2 of 2; both UC San Diego in OpenAlex.
- Open access: https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/fse24-autocomplete.pdf (23 pages, CC BY 4.0 per the paper).
- Code and data: the paper's Data Availability section points to an ACM Digital Library artifact, https://doi.org/10.1145/3580435 ("A replication package, data from the study, and analysis scripts"). The ACM Digital Library blocks scripted downloads, so the license was not read.
- Ethics and data governance: a between-subjects experiment (N=32) with an eye tracker. Before any reuse, the consent terms and anonymization of the released recordings would have to be read. Not done here because the artifact was not reachable.
- Gate: authorship pass; access pass; artifact license unverified (fail for now); compute fit pass for re-analysis only; scale: N=32 is fixed, and new participants are not allowed.
- Scores: scientific value 20, centrality 20, headroom 9, scale invariance 4, application and fit 5. Total 58/100.

## 4. A Study of Scientific Computational Notebook Quality

- Venue, year: arXiv 2603.22726 v1, 24 March 2026.
- Authors: Shun Kashiwa, Ayla Kurdak, Savitha Ravi, Ridhi Srikanth, Angel Thakur, Sonia Chandra, Jonathan Truong, Michael Coblenz. He is author 8 of 8; all list UC San Diego.
- Open access: https://arxiv.org/pdf/2603.22726 (24 pages).
- Code and data: the paper says the collection and analysis scripts are supplemental material and that "The corpus itself is not included, as it contains code that is not licensed for redistribution". A Zenodo record by four of the same authors, "Replication Package for 'Code Clones and Mutation in Scientific Programs: An Empirical Study'" (https://doi.org/10.5281/zenodo.21227684, CC BY 4.0 per metadata), holds an 88,174-byte zip of scripts with no LICENSE file inside. The paper text I searched does not link this record, so the match is an inference from authors and contents.
- Gate: authorship pass; access pass; artifact partial (scripts only, link to the paper not confirmed); data fail for now (518 repositories must be re-downloaded from Zenodo and GitHub, total size unknown); compute fit unknown.
- Scores: scientific value 20, centrality 18, headroom 15, scale invariance 9, application and fit 5. Total 67/100.

## 5. On the Impact of Formal Verification on Software Development

- Venue, year: Proc. ACM Program. Lang., OOPSLA 2025. DOI https://doi.org/10.1145/3763181
- Authors: Eric Mugnier, Yuanyuan Zhou, Ranjit Jhala, Michael Coblenz. He is author 4 of 4 (UC San Diego in OpenAlex).
- Open access: https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/OOPSLA_2025_Dafny.pdf (27 pages).
- Code and data: Zenodo record 15761040, CC BY 4.0 per metadata, two PDFs (Codebook.pdf, Interview_materials.pdf). No transcripts and no code.
- Ethics and data governance: interviews with 14 Dafny users; only the codebook and interview materials are public, which is the right release for interview data.
- Gate: authorship pass; access pass; artifact has no computational part (fail); new interviews are not allowed.
- Scores: scientific value 21, centrality 20, headroom 6, scale invariance 2, application and fit 3. Total 52/100. Gate failed.

## 6. A Grounded Theory of Debugging in Professional Software Engineering Practice

- Venue, year: Proc. ACM Softw. Eng., FSE 2026 (ACM SIGSOFT Distinguished Paper Award per his homepage). DOI https://doi.org/10.1145/3797077, arXiv 2602.11435.
- Authors: Haolin Li, Michael Coblenz. He is author 2 of 2 (UC San Diego).
- Open access: https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/fse2026-debugging.pdf (22 pages).
- Code and data: a "partial replication package" at https://github.com/HaileyHL/grounded_theory_debugging_supplementary_material (default branch main, HEAD 54ddf08). LICENSE and LICENSE.md at the root of main return HTTP 404, so it counts as unlicensed.
- Gate: authorship pass; access pass; artifact unlicensed and qualitative (observations of 7 developers and 5 live-coding streamers on 17 tasks); compute fit fail (nothing computational to rerun).
- Scores: scientific value 22, centrality 21, headroom 5, scale invariance 2, application and fit 2. Total 52/100. Gate failed.

## 7. How Scientists Use Jupyter Notebooks: Goals, Quality Attributes, and Opportunities

- Venue, year: ICSE 2025. DOI https://doi.org/10.1109/ICSE55347.2025.00232, arXiv 2503.12309.
- Authors: Ruanqianqian (Lisa) Huang, Savitha Ravi, Michael He, Boyu Tian, Sorin Lerner, Michael Coblenz. He is author 6 of 6 (UC San Diego).
- Open access: https://arxiv.org/pdf/2503.12309 (13 pages).
- Code and data: the paper places codes and a replication package in the paper supplement on IEEE; not fetched, license not read.
- Gate: authorship pass; access pass; observational study of 20 scientists, qualitative; compute fit fail.
- Scores: scientific value 19, centrality 18, headroom 5, scale invariance 2, application and fit 2. Total 46/100. Gate failed.

## 8. Kale: A Transformation-Safe Spreadsheet System

- Venue, year: arXiv 2608.26345, 2026.
- Authors: 14 authors; Michael Coblenz is author 1 of 14 (UC San Diego).
- Open access: https://arxiv.org/pdf/2608.26345 (25 pages).
- Code and data: system at https://github.com/ucsd-salad/Kale (HEAD 83cb771), user-study replication package at https://github.com/ucsd-salad/kale-replication (HEAD f0abf6d). Neither has LICENSE, LICENSE.md, LICENSE.txt or COPYING at the root of main, and neither README states a license, so both count as unlicensed and could be used only in `private/`.
- Ethics and data governance: the replication repository holds user-study data with no license; derived results could not be published.
- Gate: authorship pass; access pass; license fail; compute fit not checked further.
- Scores: scientific value 20, centrality 22, headroom 10, scale invariance 4, application and fit 2. Total 58/100. Gate failed.

## 9. Cellery: Gradual, Composable Structure for Spreadsheets

- Venue, year: UIST 2026. DOI https://doi.org/10.1145/3830398.3830625
- Authors: Jacob Yim, Sathwika Peechara, Brian Hempel, Michael Coblenz. He is author 4 of 4 (UC San Diego).
- Open access: https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/uist26_cellery.pdf (16 pages).
- Code and data: the extracted text has no code or data availability statement and no repository link.
- Gate: authorship pass; access pass; artifact fail.
- Scores: scientific value 19, centrality 20, headroom 6, scale invariance 2, application and fit 1. Total 48/100. Gate failed.

## 10. A Theory of Scientific Programming Efficacy

- Venue, year: ICSE 2024. DOI https://doi.org/10.1145/3597503.3639139
- Authors: Elizaveta Pertseva, Melinda Chang, Ulia Zaman, Michael Coblenz. He is author 4 of 4 (UC San Diego).
- Open access: the DOI (ACM Digital Library PDF; not fetched because the ACM Digital Library blocks scripts).
- Code and data: Zenodo record 10558321, CC BY 4.0 per metadata: README.pdf, a code system (docx), interview questions, and an anonymized demographics survey (xlsx).
- Gate: authorship pass; artifact has no computational part (fail).
- Scores: scientific value 18, centrality 18, headroom 4, scale invariance 2, application and fit 2. Total 44/100. Gate failed.

## Why the winner won

Candidate 1 is the only paper of the ten that passes every gate field. It is a recent OOPSLA paper on which he is last author, in his testing and developer-tools area, with a CC BY 4.0 artifact (54 MB) that includes the classifier code, the per-mutation results and the parameter-sweep records. Its computational claims can be replayed on a CPU from released files in minutes, and a fresh mutation run on one small project uses pip tools only (runtime unmeasured, unrun). It also leaves concrete headroom that can be tested without new participants:
- The statistics treat about 1.9 million test-by-mutation pairs as independent.
- Coverage is controlled only at the project level.
- The parameter sweep ran once per mutation.
- The classifier's exception-raising detector appears to miss `pytest.raises` blocks (a reading of the code, not yet tested).

Candidate 2 (RestPi) has comparable scientific value but cannot run on this machine. Candidate 4 is the closest runner-up but its corpus must be rebuilt from scratch.
