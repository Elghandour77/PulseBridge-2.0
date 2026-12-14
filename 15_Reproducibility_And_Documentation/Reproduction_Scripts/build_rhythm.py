"""Study A rhythm features -> Gold, for both cycles: run the frozen feature code (or check its saved output), then 60_rhythm.sql.

    python build_rhythm.py          # needs pb2_h and pb2_g built first (build_cycle.py)

The output CSV must have the SHA-256 recorded below: it is the pilot's output, reproduced byte for byte on 2026-12-14.
"""
import hashlib, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT.parent / "data" / "inbox" / "nhanes_steps_2011_2014" / "csv" / "nhanes_1440_scsslsteps.csv.xz"
CSV = Path(r"C:\PulseBridgeData\v2\rhythm_features.csv")
CSV_SHA = "3fe4d86ac5dbf23b7c0b1d03f7fbfe926ec944152cafc71baf4a1ea2fadbe41d"
ROWS = 14396
SQLCMD = r"C:\Program Files\Microsoft SQL Server\Client SDK\ODBC\170\Tools\Binn\SQLCMD.EXE"
CYCLES = {"pb2_h": "2013-2014", "pb2_g": "2011-2012"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    if not CSV.exists():
        subprocess.run([sys.executable, "-I", "-X", "utf8", str(ROOT / "10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py"),
                        str(SRC), str(CSV)], check=True)
    if sha(CSV) != CSV_SHA:
        sys.exit(f"{CSV}: SHA-256 differs from the recorded one; the features are not the frozen ones. Stop.")
    print("rhythm CSV ok (frozen output, 14,396 rows)")
    logs = HERE / "logs" / "rhythm"; logs.mkdir(parents=True, exist_ok=True)
    for db, years in CYCLES.items():
        cmd = (f'"{SQLCMD}" -S localhost\\SQLEXPRESS -E -b -I -f 65001 -W -s "|" -v DB="{db}" RHYTHM_CSV="{CSV}" '
               f'RHYTHM_ROWS="{ROWS}" YEARS="{years}" -i "{ROOT / "04_Gold/SQL/60_rhythm.sql"}"')
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        (logs / f"{db}.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
        print(f"== {db} ({years})")
        print("\n".join(l for l in (r.stdout + r.stderr).splitlines() if l and not set(l) <= set("-|")))
        if r.returncode:
            sys.exit(f"FAILED in {db}")
    print("DONE")


if __name__ == "__main__":
    main()
