"""M8: fill the delivery folders 02-08 and 15/Environment from the live warehouse (pb2_h = NHANES 2013-14, pb2_g = 2011-12).

    python m8_fill_folders.py          (Anaconda Python; needs SQL Server Express with both databases, and Node for the Word files)

Everything written here is read from the databases, from meta.* / audit.* and from files already in the repository.
Nothing is typed in by hand except the plain-language headings. Outputs:
  02_Bronze, 03_Silver, 04_Gold:  CSV/<db>/<table>.csv (out of git), Exported_SQL/schema_<db>.sql, csv_export_manifest.csv
  05_Flatten_Gold_Dataset:        CSV/<db>/vw_ml_features.csv (out of git), Data_Dictionary/study_a_dictionary.csv + .md
  06_Data_Lineage:                Source_to_Gold_Mapping/*.csv, Lineage_Diagrams/*.mmd + *.png, Word_Reports/*.docx
  07_Descriptive_Reports:         Data_Dictionaries/*.csv, Gold_Feature_Descriptions/*.csv, PulseBridge2_Gold_Descriptive_Report.docx
  08_Reports_About_Gold:          Source_Analysis, Semantic_Layer, Join_Relationships, Business_Rules (Markdown + CSV)
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd
import pyodbc

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DBS = {"pb2_h": "NHANES 2013-2014", "pb2_g": "NHANES 2011-2012"}
LAYER_DIR = {"bronze": ROOT / "02_Bronze", "silver": ROOT / "03_Silver", "gold": ROOT / "04_Gold"}
TMP = HERE / "logs"; TMP.mkdir(exist_ok=True)


def conn(db):
    return pyodbc.connect(f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER=localhost\\SQLEXPRESS;DATABASE={db};Trusted_Connection=yes")


def q(db, sql):
    with conn(db) as c:
        return pd.read_sql(sql, c)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        out.append("| " + " | ".join("" if pd.isna(v) else str(v).replace("|", "/").replace("\n", " ") for v in r) + " |")
    return "\n".join(out)


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def docx(spec: dict, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    sp = TMP / (out.stem + ".json")
    sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["node", str(HERE / "docx_from_spec.js"), str(sp), str(out)], check=True)


# ---------------------------------------------------------------- 1. CSV exports and schema DDL per layer
OBJ_SQL = """SELECT s.name sch, o.name obj, RTRIM(o.type) typ FROM sys.objects o JOIN sys.schemas s ON s.schema_id = o.schema_id
             WHERE o.type IN ('U','V') AND s.name = '{s}' ORDER BY o.type DESC, o.name"""
COL_SQL = """SELECT c.name col, t.name typ, c.max_length len, c.precision prec, c.scale scale, c.is_nullable nul
             FROM sys.columns c JOIN sys.types t ON t.user_type_id = c.user_type_id
             WHERE c.object_id = OBJECT_ID('{s}.{o}') ORDER BY c.column_id"""


def coltype(r):
    if r.typ in ("varchar", "nvarchar", "char", "nchar", "varbinary"):
        n = "max" if r.len == -1 else (r.len // 2 if r.typ.startswith("n") else r.len)
        return f"{r.typ}({n})"
    if r.typ in ("decimal", "numeric"):
        return f"{r.typ}({r.prec},{r.scale})"
    return r.typ


def export_layers():
    man = []
    for layer, d in LAYER_DIR.items():
        rows = []
        for db, label in DBS.items():
            objs = q(db, OBJ_SQL.format(s=layer))
            ddl = [f"-- Schema of the {layer} layer in database {db} ({label}), generated from the system catalog by",
                   "-- 15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_fill_folders.py. The build scripts are in ../SQL.", ""]
            for o in objs.itertuples():
                cols = q(db, COL_SQL.format(s=layer, o=o.obj))
                if o.typ == "U":
                    pk = q(db, f"""SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id
                                  JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                                  WHERE i.is_primary_key=1 AND i.object_id=OBJECT_ID('{layer}.{o.obj}') ORDER BY ic.key_ordinal""")
                    fk = q(db, f"""SELECT pc.name col, OBJECT_SCHEMA_NAME(f.referenced_object_id)+'.'+OBJECT_NAME(f.referenced_object_id) ref, rc.name refcol
                                  FROM sys.foreign_key_columns f JOIN sys.columns pc ON pc.object_id=f.parent_object_id AND pc.column_id=f.parent_column_id
                                  JOIN sys.columns rc ON rc.object_id=f.referenced_object_id AND rc.column_id=f.referenced_column_id
                                  WHERE f.parent_object_id=OBJECT_ID('{layer}.{o.obj}')""")
                    lines = [f"    {c.col} {coltype(c)}{'' if c.nul else ' NOT NULL'}" for c in cols.itertuples()]
                    if len(pk):
                        lines.append(f"    PRIMARY KEY ({', '.join(pk.name)})")
                    lines += [f"    FOREIGN KEY ({f.col}) REFERENCES {f.ref} ({f.refcol})" for f in fk.itertuples()]
                    ddl += [f"CREATE TABLE {layer}.{o.obj} (", ",\n".join(lines), ");", ""]
                else:
                    ddl += [q(db, f"SELECT OBJECT_DEFINITION(OBJECT_ID('{layer}.{o.obj}')) d").d[0].strip(), "GO", ""]
                # CSV export of the data (kept out of git; manifest tracked)
                data = q(db, f"SELECT * FROM {layer}.[{o.obj}]")
                p = d / "CSV" / db / f"{o.obj}.csv"
                p.parent.mkdir(parents=True, exist_ok=True)
                data.to_csv(p, index=False, encoding="utf-8", lineterminator="\n")
                rows.append(dict(database=db, cycle=label, object=f"{layer}.{o.obj}", kind="table" if o.typ == "U" else "view",
                                 rows=len(data), columns=data.shape[1], file=f"CSV/{db}/{o.obj}.csv", sha256=sha(p)))
            write(d / "Exported_SQL" / f"schema_{db}.sql", "\n".join(ddl))
        pd.DataFrame(rows).to_csv(d / "csv_export_manifest.csv", index=False, lineterminator="\n")
        man += rows
        print(layer, len(rows), "objects exported")
    return pd.DataFrame(man)


# ---------------------------------------------------------------- 2. Flatten Gold dataset
def flatten():
    d = ROOT / "05_Flatten_Gold_Dataset"
    for db in DBS:
        x = q(db, "SELECT * FROM gold.vw_ml_features")
        p = d / "CSV" / db / "vw_ml_features.csv"; p.parent.mkdir(parents=True, exist_ok=True)
        x.to_csv(p, index=False, lineterminator="\n")
    # dictionary of the Study A snapshot: role of every column, read from study_a.py and the Gold dictionary
    src = (ROOT / "10_ML_DL_AI_Models" / "Evaluation" / "study_a.py").read_text(encoding="utf-8")
    ns = {}
    exec(re.search(r"BASE, BODY = .*?\nXGB_BLOCKS", src, re.S).group(0).rsplit("\n", 1)[0], ns)
    exec(re.search(r"OUTCOMES = \[.*?\]", src, re.S).group(0), ns)
    gd = (ROOT / "04_Gold" / "Gold_Dictionary" / "vw_study_a.md").read_text(encoding="utf-8")
    mean = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r"^\| \d+ \| `([^`]+)` \| [^|]+ \| ([^|]+) \| ([^|]+) \|", gd, re.M)}
    role = {}
    for blk in ("BASE", "BODY", "WATCH", "RHYTHM", "FOOD"):
        for c in ns[blk]:
            role[c] = f"predictor ({blk.lower()} block)"
    for c in ns["OUTCOMES"]:
        role[c] = "target (outcome)"
    role.update({"n_days": "predictor (M5 only: valid days)", "cycle": "identifier", "person_id": "identifier", "SEQN": "identifier",
                 "RIDRETH3": "subgroup only (never a predictor)", "WTMEC2YR": "survey weight (descriptive only)"})
    rows = []
    snaps = {"2013-14": ROOT / "05_Flatten_Gold_Dataset/Final_Datasets/study_a_2013_2014.csv",
             "2011-12": ROOT / "05_Flatten_Gold_Dataset/Final_Datasets/study_a_2011_2012.csv"}
    S = {k: pd.read_csv(v) for k, v in snaps.items()}
    for c in S["2013-14"].columns:
        u, m = mean.get(c, ("—", "Added by study_a.py from the DEMO file" if c in ("SEQN", "RIDRETH3", "WTMEC2YR") else ""))
        rows.append(dict(column=c, role=role.get(c, "not used by the models (told_* questions feed the hidden-case outcomes)"),
                         unit=u.strip(), meaning=m.strip(), non_null_2013_14=int(S["2013-14"][c].notna().sum()),
                         non_null_2011_12=int(S["2011-12"][c].notna().sum())))
    dd = pd.DataFrame(rows)
    dd.to_csv(d / "Data_Dictionary" / "study_a_dictionary.csv", index=False, lineterminator="\n")
    files = pd.DataFrame([dict(file=f"Final_Datasets/{p.name}", rows=len(S[k]), columns=S[k].shape[1], sha256=sha(p)) for k, p in snaps.items()])
    write(d / "Data_Dictionary" / "README.md", "\n\n".join([
        "# Flattened Gold dataset: the exact files given to the Study A models",
        "One row per person. Built from `gold.vw_study_a` (see `04_Gold/Gold_Dictionary/vw_study_a.md`); `study_a.py` adds `SEQN`, "
        "`RIDRETH3` and `WTMEC2YR` from the DEMO files. The 2013–14 file trains the models; the 2011–12 file is the one-shot test set.",
        md_table(files),
        "`CSV/<database>/vw_ml_features.csv` is the 1.0 flat modelling view for each cycle, exported from the database.",
        "## Targets and predictors",
        f"Predictor blocks and targets are read from `10_ML_DL_AI_Models/Evaluation/study_a.py` (frozen protocol). "
        f"Targets: {', '.join(ns['OUTCOMES'])}. Their definitions are rules H1–H4, K2, M1 and O2 in `08_Reports_About_Gold/Business_Rules`.",
        md_table(dd)]))
    print("flatten: dictionary of", len(dd), "columns")


# ---------------------------------------------------------------- 3. Lineage
def lineage():
    d = ROOT / "06_Data_Lineage"
    meas = q("pb2_h", "SELECT * FROM meta.measure ORDER BY measure")
    land = q("pb2_h", "SELECT * FROM meta.landing_file ORDER BY load_order")
    rules = q("pb2_h", "SELECT * FROM meta.cleaning_rule ORDER BY rule_id")
    rows = []
    for m in meas.itertuples():
        bt = re.findall(r"bronze\.(\w+)", m.comes_from)
        files = [land.loc[land.bronze_table == "bronze." + b, ["landing_file", "cdc_file", "source_id"]].values.tolist() for b in bt]
        files = [f[0] for f in files if f]
        rule_ids = re.findall(r"rule ([A-Z]\d)", m.comes_from)
        rule_ids += {"food record": ["F1", "F2"], "watch": ["W1", "W2", "W6", "A1"]}.get(m.measured_by, [])
        rows.append(dict(measure=m.measure, name=m.measure_name, unit=m.unit, measured_by=m.measured_by,
                         source=" + ".join(sorted({f[2] for f in files})) or "derived",
                         original_file=" + ".join(f"{f[1][:-2]}_H/_G.XPT" if f[1] else f[0] for f in files) or f"derived from {m.comes_from}",
                         bronze=m.comes_from, silver="silver.checkup" if m.in_checkup else ("silver.watch_day" if m.measured_by == "watch" else
                                                                                         "silver.food_day" if m.measured_by == "food record" else "—"),
                         gold=("gold.fact_checkup (+ gold.person_summary)" if m.in_checkup else "gold.person_summary"),
                         rules=" ".join(rule_ids + (["C1", "C2", "L1"] if m.in_checkup else []))))
    mp = pd.DataFrame(rows)
    # outcomes and Study A additions
    extra = [
        ("t_diabetes / hidden_high_sugar", "derived", "GHB, DIQ", "silver.checkup + silver.person", "gold.person_summary -> vw_ml_features", "L1 P4 H1"),
        ("t_high_cholesterol", "derived", "TCHOL, BPQ", "silver.checkup + silver.person", "gold.person_summary -> vw_ml_features", "L1 P5 H2"),
        ("t_high_bp", "derived", "BPX, BPQ", "silver.checkup + silver.person", "gold.person_summary -> vw_ml_features", "C3 L2 P5 H3"),
        ("t_kidney_disease", "derived", "BIOPRO, ALB_CR, KIQ_U", "silver.checkup + silver.person", "gold.person_summary -> vw_ml_features", "C4 K2 P6 H4"),
        ("t_metabolic_syndrome", "derived", "BMX, TRIGLY, HDL, BPX, GLU", "silver.checkup", "gold.person_summary -> vw_ml_features", "M1"),
        ("t_died", "NCHS", "NHANES_<cycle>_MORT_2019_PUBLIC.dat", "silver.outcome", "gold.fact_outcome -> vw_ml_features", "O1 O2"),
        ("rhythm features (12)", "PHYSIONET", "nhanes_1440_scsslsteps.csv.xz", "bronze.physionet_rhythm_features", "gold.person_rhythm -> vw_study_a",
         "frozen code 10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py"),
    ]
    ex = pd.DataFrame([dict(measure=a, name="", unit="", measured_by="", source=b, original_file=c, bronze="", silver=s, gold=g, rules=r)
                       for a, b, c, s, g, r in extra])
    full = pd.concat([mp, ex], ignore_index=True)
    full.to_csv(d / "Source_to_Gold_Mapping" / "source_to_gold_mapping.csv", index=False, lineterminator="\n")
    land.to_csv(d / "Source_to_Gold_Mapping" / "landing_to_bronze.csv", index=False, lineterminator="\n")

    # diagrams: Mermaid source + PNG drawn with matplotlib (no Mermaid renderer is installed here)
    mmd = """flowchart LR
  subgraph S[Sources]
    CDC[CDC NHANES XPT files<br/>2013-14 and 2011-12]
    PN[PhysioNet minute steps]
    NCHS[NCHS mortality .dat]
    GL[Guideline table<br/>cited rows]
  end
  L[Landing CSV<br/>hash-checked manifest]
  B[(bronze<br/>text, as delivered)]
  SV[(silver<br/>typed, cleaned, rejects logged)]
  G[(gold<br/>star schema + person_summary)]
  R[gold.person_rhythm]
  V[gold.vw_study_a]
  F[05 Final_Datasets<br/>frozen CSV snapshots]
  M[Study A models<br/>train 2013-14, test 2011-12 once]
  T[S1 trust layer]
  N[S2 meal planner<br/>+ USDA SR Legacy]
  APP[App 2.0]
  CDC --> L --> B
  NCHS --> L
  GL --> B
  PN --> B
  B -->|C, F, K, O, P, W rules| SV -->|A, D, E, H, K, L, M rules| G
  B --> R --> V
  G --> V --> F --> M
  G --> T --> APP
  G -->|levels 55-66, rules E1 E2 D1| N --> APP
"""
    write(d / "Lineage_Diagrams" / "01_warehouse_lineage.mmd", mmd)
    mmd2 = "flowchart LR\n" + "\n".join(
        f"  {re.sub(r'[^A-Za-z0-9]', '_', r.measure)}[\"{r.original_file}\"] --> {re.sub(r'[^A-Za-z0-9]', '_', r.measure)}_s[\"{r.silver}\"] --> {re.sub(r'[^A-Za-z0-9]', '_', r.measure)}_g[\"{r.measure}<br/>{r.gold}\"]"
        for r in full.itertuples())
    write(d / "Lineage_Diagrams" / "02_feature_lineage.mmd", mmd2)

    def box(ax, x, y, w, h, text, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec="#333333", lw=1))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)

    def arrow(ax, a, b):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color="#333333", lw=1))

    fig, ax = plt.subplots(figsize=(13, 5.6)); ax.set_xlim(0, 13); ax.set_ylim(0, 5.6); ax.axis("off")
    srcs = [("CDC NHANES XPT\n2013-14, 2011-12", 4.6), ("NCHS mortality\n.dat files", 3.5), ("PhysioNet\nminute steps", 2.4), ("Guideline table\n(cited rows)", 1.3)]
    for t, y in srcs:
        box(ax, 0.1, y, 1.8, 0.8, t, "#e8eef7")
    box(ax, 2.4, 3.6, 1.5, 0.9, "Landing CSV\nhash manifest", "#f2f2f2")
    box(ax, 4.4, 2.6, 1.6, 1.2, "bronze\ntext, as delivered\n21 files", "#f4e3d3")
    box(ax, 6.5, 2.6, 1.6, 1.2, "silver\ntyped, cleaned\nrejects logged", "#e3e3e3")
    box(ax, 8.6, 2.6, 1.7, 1.2, "gold\nstar schema +\nperson_summary", "#f7e9b5")
    box(ax, 8.6, 0.7, 1.7, 0.9, "gold.person_rhythm\n(frozen code)", "#f7e9b5")
    box(ax, 10.8, 4.3, 2.1, 0.8, "vw_study_a -> frozen\nCSV -> Study A", "#d9ead3")
    box(ax, 10.8, 3.0, 2.1, 0.8, "S1 trust layer", "#d9ead3")
    box(ax, 10.8, 1.7, 2.1, 0.8, "S2 meal planner\n+ USDA SR Legacy", "#d9ead3")
    box(ax, 10.8, 0.4, 2.1, 0.8, "App 2.0\n(Arabic / English)", "#d0e0e3")
    arrow(ax, (1.9, 5.0), (2.4, 4.2)); arrow(ax, (1.9, 3.9), (2.4, 3.9))
    arrow(ax, (1.9, 2.8), (4.4, 3.0)); arrow(ax, (1.9, 1.7), (4.4, 2.8)); arrow(ax, (3.9, 4.0), (4.4, 3.5))
    arrow(ax, (6.0, 3.2), (6.5, 3.2)); arrow(ax, (8.1, 3.2), (8.6, 3.2)); arrow(ax, (5.2, 2.6), (8.6, 1.2))
    arrow(ax, (10.3, 3.6), (10.8, 4.6)); arrow(ax, (10.3, 1.15), (10.8, 4.35)); arrow(ax, (10.3, 3.2), (10.8, 3.4)); arrow(ax, (10.3, 2.8), (10.8, 2.1))
    arrow(ax, (11.85, 3.0), (11.85, 2.5)); arrow(ax, (11.85, 1.7), (11.85, 1.2))
    ax.text(6.25, 3.95, "rules C F K O P W", ha="center", fontsize=7.5, color="#444444")
    ax.text(8.35, 3.95, "rules A D E H K L M", ha="center", fontsize=7.5, color="#444444")
    ax.set_title("PulseBridge 2.0 data lineage: source files to warehouse layers to results", fontsize=11)
    fig.tight_layout(); fig.savefig(d / "Lineage_Diagrams" / "01_warehouse_lineage.png", dpi=200); plt.close(fig)

    k = full[full.measure.isin(["sugar_hba1c", "systolic_bp", "egfr", "urine_acr", "steps", "sodium", "t_kidney_disease", "t_died", "rhythm features (12)"])]
    fig, ax = plt.subplots(figsize=(13, 0.75 * len(k) + 0.8)); ax.set_xlim(0, 13); ax.set_ylim(0, 0.75 * len(k) + 0.3); ax.axis("off")
    for i, r in enumerate(k.itertuples()):
        y = 0.75 * (len(k) - 1 - i) + 0.1
        box(ax, 0.1, y, 3.0, 0.55, r.original_file[:44], "#e8eef7")
        box(ax, 3.6, y, 3.0, 0.55, (r.silver or "-")[:40], "#e3e3e3")
        box(ax, 7.1, y, 3.2, 0.55, f"{r.measure}\n{r.gold[:36]}", "#f7e9b5")
        ax.text(10.5, y + 0.27, "rules: " + r.rules[:40], va="center", fontsize=7.5)
        arrow(ax, (3.1, y + 0.27), (3.6, y + 0.27)); arrow(ax, (6.6, y + 0.27), (7.1, y + 0.27))
    ax.set_title("Feature lineage for key measures and outcomes (full list: Source_to_Gold_Mapping/source_to_gold_mapping.csv)", fontsize=10)
    fig.tight_layout(); fig.savefig(d / "Lineage_Diagrams" / "02_feature_lineage.png", dpi=200); plt.close(fig)

    rec = {db: q(db, "SELECT * FROM audit.vw_reconciliation ORDER BY ord") for db in DBS}
    blocks = [{"h1": "1. What this report covers"},
              {"p": "This report traces every important feature of PulseBridge 2.0 from the original public file to the Gold table and the analysis "
                    "files. All tables below are generated from the warehouse metadata (meta.measure, meta.landing_file, meta.cleaning_rule, "
                    "audit.vw_reconciliation) by m8_fill_folders.py, so the report matches the databases pb2_h (NHANES 2013-2014) and pb2_g (2011-2012)."},
              {"img": {"path": str(d / "Lineage_Diagrams" / "01_warehouse_lineage.png"), "width": 620, "ratio": 5.6 / 13,
                       "caption": "Figure 1. Warehouse lineage (Mermaid source: Lineage_Diagrams/01_warehouse_lineage.mmd)."}},
              {"h1": "2. Source files and their landing tables"},
              {"table": {"head": ["#", "Landing file", "Bronze table", "Source", "CDC file", "Contents"], "widths": [3, 14, 16, 7, 7, 30],
                         "rows": land.fillna("").astype(str).values.tolist()}},
              {"h1": "3. Source-to-Gold mapping of every measure and outcome"},
              {"table": {"head": ["Measure", "Unit", "Original file", "Bronze source", "Silver", "Gold", "Rules"], "widths": [10, 6, 10, 18, 8, 12, 6],
                         "rows": full[["measure", "unit", "original_file", "bronze", "silver", "gold", "rules"]].fillna("").astype(str).values.tolist()}},
              {"img": {"path": str(d / "Lineage_Diagrams" / "02_feature_lineage.png"), "width": 620, "ratio": (0.75 * len(k) + 0.8) / 13,
                       "caption": "Figure 2. Feature lineage for key measures and outcomes."}},
              {"h1": "4. Transformation rules"},
              {"table": {"head": ["Rule", "Layer", "Table", "Action", "Rule text"], "widths": [4, 6, 10, 6, 40],
                         "rows": rules[["rule_id", "layer", "table_name", "action", "rule_text"]].astype(str).values.tolist()}},
              {"h1": "5. Lineage of the flattened Gold dataset (the files given to the models)"},
              {"p": "Every column of 05_Flatten_Gold_Dataset/Final_Datasets/study_a_*.csv, with its role in the models and the source file, "
                    "Gold table and rules it comes from (from the mapping in section 3)."},
              {"table": {"head": ["Column", "Role", "Unit", "Original file", "Gold source", "Rules"], "widths": [10, 12, 6, 14, 14, 8],
                         "rows": flat_rows(full)}},
              {"h1": "6. Row reconciliation, Bronze to Silver"},
              {"p": "Every Bronze row is accounted for: kept in Silver, not applicable, outside the study (age 20-79), duplicate, or rejected with a "
                    "logged reason. A balance of 0 means nothing was lost."}]
    for db, r in rec.items():
        blocks += [{"h2": f"{DBS[db]} ({db})"},
                   {"table": {"head": ["Bronze", "Silver", "Bronze rows", "Silver rows", "Not appl.", "Out of study", "Dup.", "Rejected", "Balance"],
                              "widths": [14, 16, 6, 6, 6, 6, 4, 5, 5],
                              "rows": r[["bronze_table", "silver_table", "bronze_rows", "silver_rows", "not_applicable", "out_of_study",
                                         "duplicates", "rejected", "balance"]].astype(str).values.tolist()}}]
    docx({"title": "PulseBridge 2.0: Data Lineage Report", "subtitle": "From the public source files to the Gold layer and the analysis files", "blocks": blocks},
         d / "Word_Reports" / "PulseBridge2_Data_Lineage.docx")
    bad = {db: int((r.balance != 0).sum()) for db, r in rec.items()}
    print("lineage:", len(full), "mapped features; reconciliation rows with balance != 0:", bad)
    return full, rules, rec


FLAT_TO_MEASURE = {"bmi": "bmi", "waist_cm": "waist", "avg_steps": "steps", "steps_sd": "steps", "weekend_ratio": "steps", "min_steps": "steps",
                   "avg_sleep_hours": "sleep_hours", "sodium_mg": "sodium", "fiber_per_1000kcal": "fiber_per_1000kcal", "sat_fat_pct": "sat_fat_pct",
                   "sugar_hba1c": "sugar_hba1c", "cholesterol": "cholesterol", "hdl": "hdl", "egfr": "egfr", "urine_acr": "urine_acr",
                   "hemoglobin": "hemoglobin", "systolic_bp": "systolic_bp", "diastolic_bp": "diastolic_bp",
                   "t_diabetes": "t_diabetes / hidden_high_sugar", "t_high_cholesterol": "t_high_cholesterol", "t_high_bp": "t_high_bp",
                   "t_kidney_disease": "t_kidney_disease", "t_metabolic_syndrome": "t_metabolic_syndrome", "t_died": "t_died",
                   "t_low_hdl": "hdl", "t_anemia": "hemoglobin"}
RHYTHM_COLS = {"n_days", "peak30", "peak1", "min_100", "min_1_19", "active_min", "IS", "IV", "RA", "M10_start", "L5_start",
               "first_step_hour_sd", "day_profile_corr"}


def flat_rows(full):
    dd = pd.read_csv(ROOT / "05_Flatten_Gold_Dataset" / "Data_Dictionary" / "study_a_dictionary.csv")
    m = full.set_index("measure")
    out = []
    for r in dd.itertuples():
        key = "rhythm features (12)" if r.column in RHYTHM_COLS else FLAT_TO_MEASURE.get(r.column)
        if key in m.index:
            x = m.loc[key]
            out.append([r.column, r.role, str(r.unit), x.original_file, x.gold, x.rules])
        elif r.column in ("age", "male"):
            out.append([r.column, r.role, str(r.unit), "DEMO_H/_G.XPT", "gold.dim_person", "range check (Business_Rules)"])
        elif r.column in ("kcal_eaten", "sugar_g", "carbs_pct", "protein_pct"):
            out.append([r.column, r.role, str(r.unit), "DR1TOT_H/_G.XPT", "gold.fact_food_day", "F1 F2"])
        elif r.column.startswith("told_"):
            out.append([r.column, r.role, str(r.unit), "DIQ/BPQ/KIQ_U _H/_G.XPT", "gold.person_summary", "-"])
        elif r.column in ("cycle", "person_id"):
            out.append([r.column, r.role, str(r.unit), "DEMO_H/_G.XPT", "gold.dim_person", "-"])
        elif r.column in ("SEQN", "RIDRETH3", "WTMEC2YR"):
            out.append([r.column, r.role, str(r.unit), "DEMO_H/_G.XPT", "added by study_a.py", "-"])
        else:
            out.append([r.column, r.role, str(r.unit), "see meaning", "gold.vw_ml_features", str(r.meaning)[:60]])
    return out


# ---------------------------------------------------------------- 4. Descriptive reports (Gold)
def descriptive():
    d = ROOT / "07_Descriptive_Reports"
    dic = q("pb2_h", "SELECT * FROM audit.vw_dictionary ORDER BY layer_order, table_name, column_id")
    dic.to_csv(d / "Data_Dictionaries" / "warehouse_dictionary_all_layers.csv", index=False, lineterminator="\n")
    meas = q("pb2_h", "SELECT * FROM meta.measure ORDER BY measure")
    lev = q("pb2_h", """SELECT l.level_key, m.measure, l.level, l.severity, l.sex, l.low, l.high, l.age_from, l.age_to, l.factor, l.meaning, l.source
                        FROM gold.dim_level l JOIN gold.dim_measure m ON m.measure_key = l.measure_key ORDER BY l.level_key""")
    meas.to_csv(d / "Gold_Feature_Descriptions" / "measures_units_and_sources.csv", index=False, lineterminator="\n")
    lev.to_csv(d / "Gold_Feature_Descriptions" / "guideline_levels.csv", index=False, lineterminator="\n")
    g = dic[dic.layer == "gold"]
    counts = {db: q(db, """SELECT o.name tbl, SUM(p.rows) n FROM sys.objects o JOIN sys.partitions p ON p.object_id=o.object_id AND p.index_id IN (0,1)
                           WHERE SCHEMA_NAME(o.schema_id)='gold' AND o.type='U' GROUP BY o.name""").set_index("tbl").n for db in DBS}
    grain = {"dim_person": "one row per person (NHANES adults 20-79 and Fitbit users)", "dim_measure": "one row per measure",
             "dim_level": "one row per guideline level (cited source on every row)", "dim_weekday": "one row per weekday",
             "dim_dataset": "one row per dataset", "fact_checkup": "one row per person and measured result",
             "fact_food_day": "one row per person with a reliable 24-hour food record", "fact_watch_day": "one row per person and day of wear",
             "fact_outcome": "one row per person linked to the death records", "person_summary": "one row per person: averages, levels, hidden cases",
             "person_rhythm": "one row per NHANES person with 3 or more valid minute-level days (2.0 addition)"}
    tabs = pd.DataFrame([dict(table=f"gold.{t}", grain=grain.get(t, ""), rows_2013_14=int(counts["pb2_h"].get(t, 0)),
                              rows_2011_12=int(counts["pb2_g"].get(t, 0)), columns=int((g.table_name == t).sum()))
                         for t in g.table_name.unique() if t in counts["pb2_h"].index])
    tabs.to_csv(d / "Gold_Feature_Descriptions" / "gold_tables.csv", index=False, lineterminator="\n")
    g.to_csv(d / "Gold_Feature_Descriptions" / "gold_columns.csv", index=False, lineterminator="\n")
    blocks = [{"h1": "1. Purpose"},
              {"p": "This document explains every Gold table, every column, every unit and every business definition of the PulseBridge 2.0 warehouse. "
                    "It is generated from audit.vw_dictionary, meta.measure and gold.dim_level, so it always matches the databases."},
              {"h1": "2. Gold tables"},
              {"table": {"head": ["Table", "Grain", "Rows 2013-14", "Rows 2011-12", "Columns"], "widths": [12, 30, 7, 7, 5],
                         "rows": tabs.astype(str).values.tolist()}},
              {"h1": "3. Measures and units"},
              {"table": {"head": ["Measure", "Name", "Unit", "Measured by", "Plausible range", "Comes from"], "widths": [8, 14, 7, 7, 8, 22],
                         "rows": [[m.measure, m.measure_name, m.unit, m.measured_by,
                                   "" if pd.isna(m.plausible_low) else f"{m.plausible_low:g}-{m.plausible_high:g}", m.comes_from] for m in meas.itertuples()]}},
              {"h1": "4. Every Gold column"}]
    for t in g.table_name.unique():
        x = g[g.table_name == t]
        blocks += [{"h2": f"gold.{t}"}, {"table": {"head": ["#", "Column", "Type", "Meaning"], "widths": [3, 12, 6, 40],
                                                    "rows": x[["column_id", "column_name", "data_type", "meaning"]].astype(str).values.tolist()}}]
    blocks += [{"h1": "5. Business definitions: guideline levels"},
               {"p": "A value belongs to a level when it is at least the low limit and below the high limit (rule L1). Every row cites its source."},
               {"table": {"head": ["Key", "Measure", "Level", "Sex", "Low", "High", "Meaning", "Source"], "widths": [3, 8, 7, 3, 4, 4, 16, 20],
                          "rows": lev[["level_key", "measure", "level", "sex", "low", "high", "meaning", "source"]].fillna("").astype(str).values.tolist()}}]
    docx({"title": "PulseBridge 2.0: Gold Layer Descriptive Report", "subtitle": "Every table, column, unit and business definition", "blocks": blocks},
         d / "PulseBridge2_Gold_Descriptive_Report.docx")
    print("descriptive:", len(g), "gold columns,", len(tabs), "tables")
    return tabs, lev


# ---------------------------------------------------------------- 5. Reports about Gold
def about_gold(rules, rec):
    d = ROOT / "08_Reports_About_Gold"
    src = q("pb2_h", "SELECT * FROM meta.source")
    land = q("pb2_h", "SELECT * FROM meta.landing_file ORDER BY load_order")
    ex = {db: q(db, "SELECT * FROM audit.extract_manifest") for db in DBS}
    gates = {db: q(db, "SELECT layer, gate_id, check_text, expected, actual, passed FROM audit.quality_gate WHERE batch_id = "
                       "(SELECT TOP 1 batch_id FROM audit.quality_gate ORDER BY checked_at DESC) ORDER BY gate_row") for db in DBS}
    rej = {db: q(db, "SELECT bronze_table, rule_id, LEFT(reason, 90) reason, COUNT(*) n FROM silver.reject_log GROUP BY bronze_table, rule_id, LEFT(reason, 90) ORDER BY n DESC") for db in DBS}
    parts = ["# Source analysis", "Generated by `m8_fill_folders.py` from meta.source, meta.landing_file, audit.extract_manifest, "
             "audit.vw_reconciliation and audit.quality_gate of both databases.", "## Sources", md_table(src),
             "## Landing files", md_table(land)]
    for db in DBS:
        e = ex[db]
        parts += [f"## {DBS[db]} ({db})", f"### Extract manifest ({len(e)} files)", md_table(e.drop(columns=[c for c in e.columns if "sha" in c.lower()], errors="ignore")),
                  "### Bronze to Silver reconciliation", md_table(rec[db]),
                  f"### Quality gates of the latest build: {int(gates[db].passed.sum())} of {len(gates[db])} passed", md_table(gates[db])]
    write(d / "Source_Analysis" / "source_analysis.md", "\n\n".join(parts))
    for db in DBS:
        gates[db].to_csv(d / "Source_Analysis" / f"quality_gates_{db}.csv", index=False, lineterminator="\n")

    views = q("pb2_h", """SELECT v.name, OBJECT_DEFINITION(v.object_id) d FROM sys.views v WHERE SCHEMA_NAME(v.schema_id) = 'gold' ORDER BY v.name""")
    bus = q("pb2_h", "SELECT * FROM gold.vw_bus_matrix")
    sp = ["# Semantic layer", "The Gold layer is a star schema: four fact tables share conformed dimensions (bus matrix below). "
          "The views are the semantic layer: each answers one business question and is the only way the reports, models and app read Gold.",
          "## Bus matrix (gold.vw_bus_matrix)", md_table(bus), "## Views"]
    for v in views.itertuples():
        head = [l.strip("- ").strip() for l in v.d.strip().splitlines() if l.strip().startswith("--")][:3]
        sp += [f"### gold.{v.name}", " ".join(head) or "(no header comment)", "```sql", v.d.strip(), "```"]
    write(d / "Semantic_Layer" / "semantic_layer.md", "\n\n".join(sp))

    fk = q("pb2_h", """SELECT OBJECT_SCHEMA_NAME(f.parent_object_id)+'.'+OBJECT_NAME(f.parent_object_id) child_table, pc.name child_column,
                       OBJECT_SCHEMA_NAME(f.referenced_object_id)+'.'+OBJECT_NAME(f.referenced_object_id) parent_table, rc.name parent_column
                       FROM sys.foreign_key_columns f JOIN sys.columns pc ON pc.object_id=f.parent_object_id AND pc.column_id=f.parent_column_id
                       JOIN sys.columns rc ON rc.object_id=f.referenced_object_id AND rc.column_id=f.referenced_column_id ORDER BY 1, 2""")
    fk.to_csv(d / "Join_Relationships" / "foreign_keys.csv", index=False, lineterminator="\n")
    chk = []
    for db in DBS:
        for r in fk.itertuples():
            n = q(db, f"""SELECT COUNT(*) n FROM {r.child_table} c LEFT JOIN {r.parent_table} p ON p.{r.parent_column} = c.{r.child_column}
                          WHERE c.{r.child_column} IS NOT NULL AND p.{r.parent_column} IS NULL""").n[0]
            chk.append(dict(database=db, join=f"{r.child_table}.{r.child_column} -> {r.parent_table}.{r.parent_column}", orphan_rows=int(n)))
    chk = pd.DataFrame(chk)
    chk.to_csv(d / "Join_Relationships" / "orphan_check.csv", index=False, lineterminator="\n")
    write(d / "Join_Relationships" / "join_relationships.md", "\n\n".join([
        "# Join relationships",
        "Every join in the warehouse is a declared foreign key. Facts join to dimensions on surrogate keys; across layers, rows join on the "
        "business key `person_id` (dataset + original id, rule P1). NHANES people and Fitbit users are never joined to each other, and the two "
        "cycles live in separate databases (pb2_h, pb2_g), so no person is merged across datasets.",
        "## Declared foreign keys", md_table(fk),
        f"## Orphan check (run live): {int(chk.orphan_rows.sum())} orphan rows in {len(chk)} checks", md_table(chk)]))

    rules.to_csv(d / "Business_Rules" / "cleaning_rules.csv", index=False, lineterminator="\n")
    br = ["# Business rules", "All rules live in `meta.cleaning_rule` (both databases hold the same rules) and are applied by the SQL in "
          "`02_Bronze/SQL`, `03_Silver/SQL` and `04_Gold/SQL`. Guideline levels with their cited sources are in "
          "`07_Descriptive_Reports/Gold_Feature_Descriptions/guideline_levels.csv`.", md_table(rules)]
    for db in DBS:
        br += [f"## Rows rejected by the rules, {DBS[db]} ({db})", md_table(rej[db])]
        rej[db].to_csv(d / "Business_Rules" / f"rejects_by_rule_{db}.csv", index=False, lineterminator="\n")
    write(d / "Business_Rules" / "business_rules.md", "\n\n".join(br))
    print("about gold: gates", {db: f"{int(g.passed.sum())}/{len(g)}" for db, g in gates.items()}, "orphans", int(chk.orphan_rows.sum()))


# ---------------------------------------------------------------- 6. Environment
def environment():
    import importlib.metadata as md
    import platform
    pk = ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "matplotlib", "pyodbc", "openpyxl", "fastapi", "uvicorn", "pydantic",
          "pytest", "httpx", "Pillow", "pyreadstat", "statsmodels", "joblib"]
    vers = {}
    for p in pk:
        try:
            vers[p] = md.version(p)
        except md.PackageNotFoundError:
            pass
    sqlv = q("pb2_h", "SELECT @@VERSION v").v[0].splitlines()[0]
    node = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    dx = json.loads((ROOT / "12_Paper_Draft/source/node_modules/docx/package.json").read_text(encoding="utf-8"))["version"]
    env = ROOT / "15_Reproducibility_And_Documentation"
    write(env / "Requirements" / "requirements.txt", "# Python packages used by PulseBridge 2.0, pinned to the versions it was built and tested with\n" +
          "\n".join(f"{k}=={v}" for k, v in vers.items()))
    write(env / "Environment" / "ENVIRONMENT.md", "\n\n".join([
        "# Software environment (read from this machine by `m8_fill_folders.py`)",
        md_table(pd.DataFrame([
            ("Operating system", f"{platform.system()} {platform.release()} ({platform.version()})"),
            ("Python", f"{platform.python_version()} (Anaconda)"),
            ("Database", sqlv), ("ODBC driver", "ODBC Driver 17 for SQL Server"),
            ("Node.js", node), ("docx (npm, paper and reports)", dx),
            ("Microsoft Word", "used only to turn the manuscript .docx into PDF (12_Paper_Draft/source/make_pdf.ps1)")], columns=["Component", "Version"])),
        "## Python packages", md_table(pd.DataFrame(sorted(vers.items()), columns=["Package", "Version"])),
        "Not installed and not used: OR-Tools (the meal planner uses HiGHS through SciPy instead; see the S2 protocol)."]))
    print("environment:", len(vers), "packages")


if __name__ == "__main__":
    export_layers()
    flatten()
    full, rules, rec = lineage()
    descriptive()
    about_gold(rules, rec)
    environment()
