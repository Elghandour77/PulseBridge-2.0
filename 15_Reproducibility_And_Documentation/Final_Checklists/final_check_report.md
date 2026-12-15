# Final check report
**Run:** 2026-12-15 by `run_final_checks.py`. **Result: 13 of 13 checks pass.**

| Check | Result | Detail |
|---|---|---|
| All automated tests pass | PASS | 84 passed, 0 failed, 0 skipped in 258 s |
| Every computed number used by the text appears in the built manuscript | PASS | 64 numbers placed by build_paper.py from the locked result files and the databases; missing: [] |
| Every number typed into the manuscript text is traced | PASS | 143 literals: {'in a source file': 29, 'year or cycle label': 70, 'count in a check file': 9, 'from the cited reference': 24, 'PulseBridge version': 10, 'rounded value in a result file': 1}; untraced: [] |
| Manuscript rebuilt from source is identical | PASS | numbers True, text True, tables True, figures True (container bytes differ only by zip timestamps) |
| Every required folder exists and is filled | PASS | 74 folders; empty: [] |
| All 18 project management files exist | PASS | missing: [] |
| Every result has a RESULTS_LOCK | PASS | study_a, trust, nutrition |
| Study A snapshots still match the hashes in its RESULTS_LOCK | PASS | matched: ['study_a_2011_2012.csv', 'study_a_2013_2014.csv'] |
| Raw dataset copies match their manifest | PASS | 110 files re-hashed; mismatches: [] |
| No file over 20 MB in git | PASS | [] |
| No raw data, model binary or students file in git | PASS | [] |
| No AI-tool names in tracked files | PASS | [] |
| No co-author or AI attribution in the git history | PASS |  |

## How the paper's numbers are traced

- **Computed numbers (64).** `12_Paper_Draft/source/build_paper.py` reads them from the locked result files (`10_ML_DL_AI_Models/Results/study_a`, `study_a_dryrun`), the frozen snapshots and both databases, and places them into the text; none is typed by hand. The list with values is `12_Paper_Draft/source/build/numbers.json`.
- **Tables and figures.** Built by the same script from the same files (`Supplementary_Material/`).
- **Numbers typed in the text (143).** Each one is listed in `paper_number_trace.csv` with its kind and source file.
- **Rebuild test.** With `--rebuild-paper`, the manuscript is rebuilt from source and compared with the delivered one.
