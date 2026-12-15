# Final delivery checklist (M8)

The automatic part is run by `15_Reproducibility_And_Documentation/Reproduction_Scripts/run_final_checks.py --rebuild-paper`. Its latest output is `15_Reproducibility_And_Documentation/Final_Checklists/final_check_report.md`; the table below quotes it.

## Checked automatically

| # | Item | Result |
|---|---|---|
| 1 | All automated tests pass | See `TEST_REPORT.md` |
| 2 | Every computed number in the paper is read from a file by `build_paper.py` and appears in the built manuscript | See the report |
| 3 | Every number typed into the paper text is traced (protocol, build report, check file, cited reference, result file, or a year/version) | `Final_Checklists/paper_number_trace.csv` |
| 4 | The manuscript rebuilt from source is identical in numbers, text, tables and figures | See the report |
| 5 | All 74 required subfolders exist and are filled | See the report |
| 6 | All 18 project management files exist | See the report |
| 7 | Every result has a `RESULTS_LOCK`; the Study A snapshots still match its hashes | See the report |
| 8 | All 110 raw files match `raw_copy_manifest.csv` | See the report |
| 9 | No raw data, model binary, students file or file over 20 MB in git | See the report |
| 10 | No AI-tool names in tracked files; no co-author line in the git history | See the report |

## Checked by hand (2026-12-15)

| # | Item | Result |
|---|---|---|
| 11 | Word reports (lineage, Gold descriptive) open and render | Converted to PDF with Word: 7 and 11 pages; pages looked at |
| 12 | Lineage and EDA figures readable, no overlapping labels | Looked at; legend moved and a cut axis labelled after the first look |
| 17 | Raw folder holds the data as CSV (as the delivery sheet asks) | 46 NHANES CSVs in `Dataset_01/CSV`, `Dataset_02/CSV`; hashes match the landing manifest |
| 18 | Data lineage report covers the flattened Gold dataset column by column | Section 5 of `PulseBridge2_Data_Lineage.docx` (10 pages) |
| 13 | App runs; Food screen shows the locked test report | Checked in the browser |
| 14 | Paper author block has no placeholders left | Checked in the built `.docx` |
| 15 | Negative results are reported, not hidden | Study A H1 not confirmed; S1 risk ordering failed; S2 vegetarians 0/45, wheat allergy 8/24, > 3,000 kcal 0/8 |
| 16 | Synthetic data is labelled wherever it is used | S1 faults and S2 profiles, in results, app and README |

## Open items (not done; for the team leader or the supervisor)

| # | Item | Why it is open |
|---|---|---|
| O1 | Does the university need its own ethics approval for secondary analysis of public data? | Only the supervisor can confirm |
| O2 | Students workbook | Done: placed in `13_…/Students_Information` of the delivery folder, kept out of git |
| O3 | 26 of 47 cited references are not held as PDF | Listed with DOI in `13_…/REFERENCES_PDF_STATUS.csv`; download needs permission and may need library access |
| O4 | EDA notebook saved without outputs | The Jupyter kernel failed to start here; the same code ran with Python |
| O5 | No clinician review, no usability study | Out of scope for 2.0; in `IMPLEMENTATION_ROADMAP.md` |
| O6 | S2 vegetarian gap | Needs more vegetarian main dishes from published recipes |
| O7 | Nothing is pushed to GitHub | Push only when the team leader says so |
