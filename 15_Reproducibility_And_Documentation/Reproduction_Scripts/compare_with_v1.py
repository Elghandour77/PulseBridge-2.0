"""Regression gate: the 2.0 build of 2013-2014 (pb2_h) must equal PulseBridge 1.0 (pulsebridge), table by table.

    python compare_with_v1.py  ->  writes compare_with_v1.csv next to this file; exit 1 on any difference

Checks: (1) every landing CSV and the codebook-count file byte for byte (SHA-256 in the two manifests);
(2) every Bronze, Silver and Gold table and gold.vw_ml_features: same row count, and no row in one that is not in
the other (EXCEPT both ways). Load-batch ids and load times are left out: they differ by design on every load.
"""
import csv, hashlib, sys
from pathlib import Path
import pyodbc

HERE = Path(__file__).resolve().parent
V1, V2 = r"C:\PulseBridgeData\csv", r"C:\PulseBridgeData\v2\csv_h"
SKIP = ("batch", "loaded", "_at", "run_id")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    rows, bad = [], 0
    m1 = {r["landing_file"]: r["landing_sha256"] for r in csv.DictReader(open(Path(V1) / "_manifest.csv", encoding="utf-8"))}
    m2 = {r["landing_file"]: r["landing_sha256"] for r in csv.DictReader(open(Path(V2) / "_manifest.csv", encoding="utf-8"))}
    for f in sorted(set(m1) | set(m2)):
        ok = m1.get(f) == m2.get(f)
        rows.append(["landing", f, "", "", "same bytes" if ok else "DIFFERENT"]); bad += not ok
    ok = sha(Path(V1) / "_cdc_published.csv") == sha(Path(V2) / "_cdc_published.csv")
    rows.append(["landing", "_cdc_published.csv", "", "", "same bytes" if ok else "DIFFERENT"]); bad += not ok

    cn = pyodbc.connect(r"DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\SQLEXPRESS;Trusted_Connection=yes", autocommit=True)
    c = cn.cursor()
    objs = c.execute("""SELECT s.name, o.name, o.type FROM pulsebridge.sys.objects o JOIN pulsebridge.sys.schemas s ON s.schema_id = o.schema_id
                        WHERE (o.type = 'U' AND s.name IN ('bronze', 'silver', 'gold')) OR (s.name = 'gold' AND o.type = 'V')
                        ORDER BY s.name, o.name""").fetchall()
    for sch, name, typ in objs:
        cols = [r[0] for r in c.execute(f"""SELECT c.name FROM pulsebridge.sys.columns c JOIN pulsebridge.sys.objects o ON o.object_id = c.object_id
                   JOIN pulsebridge.sys.schemas s ON s.schema_id = o.schema_id WHERE s.name = ? AND o.name = ? ORDER BY c.column_id""", sch, name)]
        keep = ", ".join(f"[{x}]" for x in cols if not any(k in x.lower() for k in SKIP))
        try:
            n1 = c.execute(f"SELECT COUNT(*) FROM pulsebridge.[{sch}].[{name}]").fetchone()[0]
            n2 = c.execute(f"SELECT COUNT(*) FROM pb2_h.[{sch}].[{name}]").fetchone()[0]
            a = c.execute(f"SELECT COUNT(*) FROM (SELECT {keep} FROM pulsebridge.[{sch}].[{name}] EXCEPT SELECT {keep} FROM pb2_h.[{sch}].[{name}]) x").fetchone()[0]
            b = c.execute(f"SELECT COUNT(*) FROM (SELECT {keep} FROM pb2_h.[{sch}].[{name}] EXCEPT SELECT {keep} FROM pulsebridge.[{sch}].[{name}]) x").fetchone()[0]
            ok = n1 == n2 and a == 0 and b == 0
            res = "identical" if ok else f"DIFFERENT: only in 1.0 {a}, only in 2.0 {b}"
        except pyodbc.Error as e:
            n1 = n2 = ""; ok = False; res = "ERROR " + str(e)[:150]
        rows.append([f"{sch} ({'view' if typ.strip() == 'V' else 'table'})", name, n1, n2, res]); bad += not ok
    with open(HERE / "compare_with_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["layer", "object", "rows_1_0", "rows_2_0", "result"]); w.writerows(rows)
    for r in rows:
        if r[0] != "landing" or "DIFF" in r[4]:
            print(f"{r[0]:14s} {r[1]:32s} {str(r[2]):>8s} {str(r[3]):>8s}  {r[4]}")
    print(f"\n{len(rows)} checks, {bad} differences")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
