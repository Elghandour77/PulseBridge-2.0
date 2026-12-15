# 04. Gold layer

| Folder | Contents | In git? |
|---|---|---|
| `SQL/` | The build scripts, run once per cycle database | Yes |
| `Exported_SQL/schema_pb2_h.sql`, `schema_pb2_g.sql` | Every table (columns, keys) and view of this layer, generated from the system catalog | Yes |
| `CSV/<database>/<table>.csv` | Every table and view of this layer exported as CSV, per cycle | No (rebuilt from the database) |
| `csv_export_manifest.csv` | Rows, columns and SHA-256 of every CSV export | Yes |
| `Gold_Dictionary/` | Column dictionary of the 2.0 Gold objects | Yes |
Exports: `15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_fill_folders.py`. Quality reports: `08_Reports_About_Gold/Source_Analysis/`.
