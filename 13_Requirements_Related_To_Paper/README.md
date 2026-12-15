# 13. Requirements related to the paper

| Folder | Contents | In git? |
|---|---|---|
| `References_PDF/` | PDFs of cited references that the project holds: 21 of 47. `REFERENCES_PDF_STATUS.csv` lists all 47 with DOI or URL. The other 26 are not held as PDF; each can be opened from its DOI. | List yes, PDFs no |
| `Zotero/` | `PulseBridge2_references.ris` and `.bib` (import into Zotero: File, Import), parsed from `12_Paper_Draft/source/refs.json`; `references_parsed.csv` shows every parsed field | Yes |
| `MMD_Files_PNG_Images/` | Mermaid sources and every PNG figure (paper, results, lineage, EDA), plus `PulseBridge2_Figures_and_Diagrams.zip` | Yes |
| `Paper_Tables/` | `PulseBridge2_All_Research_Tables.xlsx`: an Index sheet, then one sheet per table (Study A I–XI, S1, S2), each with its source file | Yes |
| `Students_Information/` | Restricted; kept outside the repository (see its README) | README only |

Rebuilt by `15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_paper_requirements.py`. The RIS/BibTeX fields are parsed by a script from the reference strings, so check them in Zotero before reuse.
