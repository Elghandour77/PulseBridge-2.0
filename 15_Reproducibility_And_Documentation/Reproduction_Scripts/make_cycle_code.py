"""Write the PulseBridge 2.0 pipeline code from the FROZEN 1.0 code (git tag v1.0-frozen), by exact, counted substitutions only.

    python make_cycle_code.py

Why: Study A needs the 2011-12 cycle cleaned by exactly the same rules as 2013-14. Every change against 1.0 is listed
below with the number of times it must occur; if the 1.0 text differs, the script stops instead of guessing.
The only changes: the database name, the cycle's file suffix, the mortality file and two description strings.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]                      # PULSEBRIDGE_2.0
WAREHOUSE = ROOT.parent / "warehouse"
TAG = "v1.0-frozen"


def frozen(path):
    return subprocess.run(["git", "-C", str(WAREHOUSE), "show", f"{TAG}:{path}"], check=True,
                          capture_output=True).stdout.decode("utf-8")


def sub(text, old, new, count, where):
    n = text.count(old)
    if n != count:
        raise SystemExit(f"{where}: expected {count} x {old!r}, found {n}. 1.0 changed; stop.")
    return text.replace(old, new)


SQL = {  # 1.0 file -> (2.0 file, [(old, new, expected count)])
    "2_sql/00_setup.sql": ("02_Bronze/SQL/00_setup.sql", [
        ("pulsebridge", "$(DB)", 5),
        ("'NHANES 2013-2014'", "'$(CYCLE_NAME)'", 1),
        ("BeginYear=2013", "BeginYear=$(BEGIN_YEAR)", 1),
        ("_H',", "_$(SFX)',", 16)]),
    "2_sql/10_bronze.sql": ("02_Bronze/SQL/10_bronze.sql", [("USE pulsebridge;", "USE $(DB);", 1)]),
    "2_sql/20_silver.sql": ("03_Silver/SQL/20_silver.sql", [("USE pulsebridge;", "USE $(DB);", 1)]),
    "2_sql/30_gold.sql": ("04_Gold/SQL/30_gold.sql", [
        ("USE pulsebridge;", "USE $(DB);", 1),
        ("examined in 2013-2014", "examined in $(YEARS)", 1)]),
    "2_sql/40_dictionary.sql": ("04_Gold/SQL/40_dictionary.sql", [("USE pulsebridge;", "USE $(DB);", 1)]),
    "2_sql/50_ml.sql": ("04_Gold/SQL/50_ml.sql", [("USE pulsebridge;", "USE $(DB);", 1)]),
}

EXTRACT = [  # 1_extract/extract.py -> 02_Bronze/extract_cycle.py
    ('    ap.add_argument("--landing", default=r"C:\\PulseBridgeData\\csv")\n',
     '    ap.add_argument("--landing", default=r"C:\\PulseBridgeData\\csv")\n'
     '    ap.add_argument("--cycle", choices=["H", "G"], required=True)     # 2.0: H = 2013-2014, G = 2011-2012\n', 1),
    ('MORT_FILE = "NHANES_2013_2014_MORT_2019_PUBLIC.dat"\n',
     'MORT_FILE = "NHANES_2013_2014_MORT_2019_PUBLIC.dat"\n'
     'MORT_FILES = {"H": "NHANES_2013_2014_MORT_2019_PUBLIC.dat", "G": "NHANES_2011_2012_MORT_2019_PUBLIC.dat"}   # 2.0\n'
     'CYCLE_LABEL = {"H": "CDC NHANES 2013-2014", "G": "CDC NHANES 2011-2012"}                                   # 2.0\n', 1),
    ('        src = inbox / "cdc" / f"{name}.XPT"\n',
     '        name = name[:-2] + "_" + a.cycle                                  # 2.0: the file of the chosen cycle\n'
     '        src = inbox / "cdc" / f"{name}.XPT"\n', 1),
    ('        if name == "DEMO_H":\n', '        if name.startswith("DEMO_"):\n', 1),
    ('manifest.append([out, "CDC NHANES 2013-2014",', 'manifest.append([out, CYCLE_LABEL[a.cycle],', 1),
    ('    src = inbox / "mortality" / MORT_FILE\n',
     '    MORT_FILE = MORT_FILES[a.cycle]                                         # 2.0\n'
     '    src = inbox / "mortality" / MORT_FILE\n', 1),
]


def main():
    for old, (new, subs) in SQL.items():
        t = frozen(old)
        for o, n, c in subs:
            t = sub(t, o, n, c, old)
        assert "pulsebridge" not in t, f"{old}: a database name is left"
        (ROOT / new).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / new).write_text(f"-- PulseBridge 2.0: generated from {TAG}:warehouse/{old} by make_cycle_code.py. Do not edit; edit the generator.\n"
                                + t, encoding="utf-8", newline="")
        print("wrote", new)
    t = frozen("1_extract/extract.py")
    for o, n, c in EXTRACT:
        t = sub(t, o, n, c, "extract.py")
    t = '"""PulseBridge 2.0: generated from v1.0-frozen:warehouse/1_extract/extract.py by make_cycle_code.py (adds --cycle H|G).\n\n' + t[3:]
    (ROOT / "02_Bronze/extract_cycle.py").write_text(t, encoding="utf-8", newline="")
    (ROOT / "02_Bronze/guidelines.csv").write_bytes(subprocess.run(["git", "-C", str(WAREHOUSE), "show", f"{TAG}:1_extract/guidelines.csv"],
                                                                  check=True, capture_output=True).stdout)
    print("wrote 02_Bronze/extract_cycle.py, 02_Bronze/guidelines.csv")


if __name__ == "__main__":
    main()
