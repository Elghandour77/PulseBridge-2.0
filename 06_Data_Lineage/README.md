# 6. Data lineage

| Folder | Contents |
|---|---|
| `Word_Reports/PulseBridge2_Data_Lineage.docx` | Lineage report: diagrams, source-to-Gold mapping, all rules, Bronze-to-Silver row reconciliation of both cycles |
| `Lineage_Diagrams/` | `01_warehouse_lineage` and `02_feature_lineage`, each as Mermaid source (`.mmd`) and PNG |
| `Source_to_Gold_Mapping/` | `source_to_gold_mapping.csv` (every measure and outcome: original file, Bronze column, Silver table, Gold table, rules) and `landing_to_bronze.csv` |

Generated from the warehouse metadata by `15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_fill_folders.py`.
