# 1. Raw datasets

| Folder | Contents | In git? |
|---|---|---|
| `Dataset_01` … `Dataset_06` | The original downloaded files, unchanged (numbers = `DATASET_REGISTRY.csv` ids DS01–DS06). Each has a README with source, terms, role and the hash of every file. | README yes, files no |
| `Dataset_Documentation/` | Pointer to the codebooks (the CDC `.htm` codebook pages are kept next to their data in Dataset_01 and Dataset_02) | Yes |
| `Source_Links/SOURCES.md` | Official page of every dataset | Yes |
| `Licenses/LICENSES.md` | Terms of use | Yes |
| `Data_Manifests/` | Registry, download log, landing manifest, integrity check, `raw_copy_manifest.csv` (110 files: SHA-256 of every copy, checked against earlier recorded hashes) | Yes |

DS07 (BIG IDEAs Lab) was deferred and DS08 (Kaggle archives) was rejected; neither was copied. See `DATASET_ADMISSION_REPORT.md`.
