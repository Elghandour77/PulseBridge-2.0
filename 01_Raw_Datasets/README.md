# 1. Raw datasets

| Folder | Contents | In git? |
|---|---|---|
| `Dataset_01` … `Dataset_06` | The original downloaded files, unchanged (numbers = `DATASET_REGISTRY.csv` ids DS01–DS06). Each has a README with source, terms, role and the hash of every file. | README yes, files no |
| `Dataset_01/CSV`, `Dataset_02/CSV` | The same NHANES files as CSV, one per source table (24 for 2013–14 incl. the codebook table, 22 for 2011–12). These are the exact landing files the warehouse loads; all 46 match the SHA-256 in `Data_Manifests/landing_manifest_v1.csv`. Datasets 03–06 are already CSV or text inside their original archives. | No (size) |
| `Dataset_Documentation/` | Pointer to the codebooks (the CDC `.htm` codebook pages are kept next to their data in Dataset_01 and Dataset_02) | Yes |
| `Source_Links/SOURCES.md` | Official page of every dataset | Yes |
| `Licenses/LICENSES.md` | Terms of use | Yes |
| `Data_Manifests/` | Registry, download log, landing manifest, integrity check, `raw_copy_manifest.csv` (110 files: SHA-256 of every copy, checked against earlier recorded hashes) | Yes |

DS07 (BIG IDEAs Lab) was deferred and DS08 (Kaggle archives) was rejected; neither was copied. See `DATASET_ADMISSION_REPORT.md`.
