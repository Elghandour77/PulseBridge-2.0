"""Build one NHANES cycle into its own 2.0 database with the 1.0 rules: extract -> Bronze -> Silver -> Gold -> ML view.

    python build_cycle.py --cycle H      # 2013-2014 -> database pb2_h   (must equal 1.0, see compare_with_v1.py)
    python build_cycle.py --cycle G      # 2011-2012 -> database pb2_g   (the Study A test cycle)

The 1.0 database `pulsebridge` is never touched. Stops on the first error; every step's output is in logs/<cycle>/.
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = r"localhost\SQLEXPRESS"
SQLCMD = r"C:\Program Files\Microsoft SQL Server\Client SDK\ODBC\170\Tools\Binn\SQLCMD.EXE"
if not os.path.exists(SQLCMD):
    SQLCMD = shutil.which("sqlcmd") or "sqlcmd"
CYCLES = {"H": dict(DB="pb2_h", CYCLE_NAME="NHANES 2013-2014", BEGIN_YEAR="2013", SFX="H", YEARS="2013-2014"),
          "G": dict(DB="pb2_g", CYCLE_NAME="NHANES 2011-2012", BEGIN_YEAR="2011", SFX="G", YEARS="2011-2012")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", choices=list(CYCLES), required=True)
    ap.add_argument("--inbox", default=str(ROOT.parent / "data" / "inbox"))
    a = ap.parse_args()
    v = CYCLES[a.cycle]
    db, landing = v["DB"], rf"C:\PulseBridgeData\v2\csv_{a.cycle.lower()}"
    logs = HERE / "logs" / a.cycle
    logs.mkdir(parents=True, exist_ok=True)
    var = " ".join(f'-v {k}="{val}"' for k, val in v.items())          # sqlcmd wants KEY="value with spaces"
    q = lambda x: f'"{x}"' if (" " in str(x) or "|" in str(x)) and not str(x).startswith('"') else str(x)

    def run(name, args):
        out = logs / f"{name}.txt"
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out.write_text(r.stdout + r.stderr, encoding="utf-8")
        if r.returncode != 0:
            print((r.stdout + r.stderr)[-3000:])
            sys.exit(f"FAILED at {name} (exit {r.returncode}); log: {out}")
        print("ok ", name)

    def sql(name, database, files):
        run(name, " ".join(q(x) for x in [SQLCMD, "-S", SERVER, "-d", database, "-E", "-b", "-I", "-f", "65001", "-W", "-s", "|"])
            + " " + var + " -i " + ",".join(q(ROOT / f) for f in files))

    def query(name, text):
        run(name, " ".join(q(x) for x in [SQLCMD, "-S", SERVER, "-d", db, "-E", "-b", "-I", "-f", "65001", "-W", "-s", "|"])
            + " " + var + ' -Q "' + text + '"')

    print(f"cycle {a.cycle} -> database {db}, landing {landing}")
    run("01_extract", [sys.executable, "-X", "utf8", str(ROOT / "02_Bronze" / "extract_cycle.py"), "--cycle", a.cycle,
                       "--inbox", a.inbox, "--landing", landing])
    run("02_drop", [SQLCMD, "-S", SERVER, "-d", "master", "-E", "-b", "-Q",
                    f"IF DB_ID('{db}') IS NOT NULL BEGIN ALTER DATABASE {db} SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE {db}; END"])
    sql("03_setup", "master", ["02_Bronze/SQL/00_setup.sql"])
    sql("04_bronze", db, ["02_Bronze/SQL/10_bronze.sql", "04_Gold/SQL/40_dictionary.sql"])
    query("05_bronze_load", f"EXEC bronze.load_bronze @landing = N'{landing}'; EXEC bronze.load_bronze @landing = N'{landing}'; EXEC bronze.check_publisher;")
    sql("06_silver", db, ["03_Silver/SQL/20_silver.sql"])
    query("07_silver_load", "EXEC silver.load_silver; EXEC audit.run_silver_gates; SELECT * FROM audit.vw_reconciliation ORDER BY ord;")
    sql("08_gold", db, ["04_Gold/SQL/30_gold.sql"])
    query("09_gold_load", "EXEC gold.load_gold; EXEC gold.load_gold; EXEC audit.run_gold_gates;")
    sql("10_dictionary", db, ["04_Gold/SQL/40_dictionary.sql"])
    sql("11_ml_view", db, ["04_Gold/SQL/50_ml.sql", "04_Gold/SQL/40_dictionary.sql"])
    print("DONE", db)


if __name__ == "__main__":
    main()
