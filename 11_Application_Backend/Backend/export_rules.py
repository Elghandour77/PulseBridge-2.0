"""Write the trust-layer rules (meta.measure ranges + gold.dim_level levels) from pb2_h to rules_snapshot.json.

The app reads this file only when SQL Server is not running. It holds warehouse metadata, no person data.
    python export_rules.py
"""
import datetime, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Clinical_Engine"))
import trust_engine as te  # noqa: E402


def main():
    r = te.load_rules("pb2_h")
    out = {"source": "pb2_h: meta.measure, gold.dim_level JOIN gold.dim_measure",
           "exported_at": f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S}",
           "plausible": {k: list(v) for k, v in r.plausible.items()},
           "comes_from": r.comes_from,
           "units": r.units,
           "levels": json.loads(r.levels.to_json(orient="records"))}
    (HERE / "rules_snapshot.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(out["plausible"]), "ranges,", len(out["levels"]), "levels")


if __name__ == "__main__":
    main()
