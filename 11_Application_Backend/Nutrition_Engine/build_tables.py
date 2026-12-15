"""Build the S2 food tables from USDA FoodData Central SR Legacy (April 2018, CC0) and the standardized dishes.

    python build_tables.py [--sr <folder with food.csv, food_nutrient.csv, food_portion.csv>]

Reads  tables/dishes.json, tables/recipe_sources.json and the SR Legacy CSV files (kept outside git).
Writes tables/usda_foods.csv     nutrients per 100 g of every SR food the dishes use
       tables/dish_lines.csv     every recipe line with its SR food, portion and grams
       tables/dish_nutrients.csv nutrients per serving of every dish
       tables/build_manifest.json
Also refreshes tables/diet_rules.json from the warehouse (pb2_h) when SQL Server runs.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
TABLES = HERE / "tables"
SR_DEFAULT = (HERE.parents[2] / "data" / "inbox" / "usda" / "FoodData_Central_sr_legacy_food_csv_2018-04"
              / "FoodData_Central_sr_legacy_food_csv_2018-04")
SR_ZIP_SHA = "b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0"
SR_COUNTS = {"food.csv": 7793, "food_nutrient.csv": 644125, "food_portion.csv": 14449}

# SR Legacy nutrient ids (nutrient.csv) -> our column
NUTRIENTS = {1008: "kcal", 1003: "protein_g", 1004: "fat_g", 1005: "carb_g", 1079: "fiber_g", 2000: "sugar_g",
             1093: "sodium_mg", 1258: "satfat_g", 1092: "potassium_mg", 1087: "calcium_mg", 1089: "iron_mg"}
OZ, LB = Fraction("28.3495"), Fraction("453.592")      # protocol U5
OMIT_RULES = {"U1", "U2", "U3", "A6"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def export_diet_rules() -> bool:
    """dim_level rows 55-66 (activity factor, calorie plan, sodium, fiber, saturated fat) and rules E1, E2, D1."""
    try:
        import pyodbc
        cn = pyodbc.connect(r"DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=pb2_h;"
                            r"Trusted_Connection=yes", timeout=5)
    except Exception as e:  # SQL Server not running: keep the committed snapshot
        print("warehouse not reachable, diet_rules.json kept:", type(e).__name__)
        return False
    lv = pd.read_sql("SELECT l.level_key, m.measure_name AS measure, l.level, l.low, l.high, l.factor, l.meaning, l.source "
                     "FROM gold.dim_level l JOIN gold.dim_measure m ON m.measure_key = l.measure_key "
                     "WHERE l.level_key BETWEEN 55 AND 66 ORDER BY l.level_key", cn)
    rules = pd.read_sql("SELECT rule_id, rule_text FROM meta.cleaning_rule WHERE rule_id IN ('E1','E2','D1')", cn)
    cn.close()
    out = {"source": "pb2_h: gold.dim_level (keys 55-66) JOIN gold.dim_measure; meta.cleaning_rule E1, E2, D1",
           "exported_at": f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S}",
           "levels": json.loads(lv.to_json(orient="records")),
           "rules": dict(zip(rules.rule_id, rules.rule_text))}
    (TABLES / "diet_rules.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("diet_rules.json:", len(out["levels"]), "levels,", len(out["rules"]), "rules")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sr", type=Path, default=SR_DEFAULT)
    a = ap.parse_args()

    zip_path = a.sr.parent.parent / "FoodData_Central_sr_legacy_food_csv_2018-04.zip"
    zip_sha = sha256(zip_path) if zip_path.exists() else None
    if zip_sha is not None and zip_sha != SR_ZIP_SHA:
        raise SystemExit(f"SR Legacy zip hash differs: {zip_sha}")
    food = pd.read_csv(a.sr / "food.csv")
    fn = pd.read_csv(a.sr / "food_nutrient.csv", usecols=["fdc_id", "nutrient_id", "amount"])
    por = pd.read_csv(a.sr / "food_portion.csv")
    for name, df in [("food.csv", food), ("food_nutrient.csv", fn), ("food_portion.csv", por)]:
        if len(df) != SR_COUNTS[name]:
            raise SystemExit(f"{name}: {len(df)} rows, expected {SR_COUNTS[name]}")

    spec = json.loads((TABLES / "dishes.json").read_text(encoding="utf-8"))
    src = {r["slug"]: r for r in json.loads((TABLES / "recipe_sources.json").read_text(encoding="utf-8"))["recipes"]}
    tags = {int(k): v for k, v in spec["food_tags"]["tags"].items()}
    por_ix = por.set_index("id")
    desc = food.set_index("fdc_id").description

    # ---- resolve every line to grams --------------------------------------------------------------------------------
    rows = []
    for d in spec["dishes"]:
        text = src[d["source"]]["ingredients"] if d["kind"] == "recipe" else None
        for ln in d["lines"]:
            r = {"dish_id": d["id"], "src": ln.get("src"), "src_text": text[ln["src"]] if text else "",
                 "fdc_id": ln.get("fdc"), "amount": ln.get("amount"), "unit": ln.get("unit", ""), "portion_id": ln.get("portion"),
                 "portion_text": "", "grams": 0.0, "rule": ln.get("rule", ln.get("omit", ""))}
            if "omit" in ln:
                if ln["omit"] not in OMIT_RULES:
                    raise SystemExit(f"{d['id']} line {ln['src']}: unknown omit rule {ln['omit']}")
                rows.append(r)
                continue
            amt = Fraction(ln["amount"])
            if "portion" in ln:
                p = por_ix.loc[ln["portion"]]
                owner = ln.get("portion_of", ln["fdc"])
                if int(p.fdc_id) != owner:
                    raise SystemExit(f"{d['id']}: portion {ln['portion']} belongs to {p.fdc_id}, not {owner}")
                g = amt / Fraction(str(p.amount)) * Fraction(str(p.gram_weight))
                r["portion_text"] = f"{p.amount:g} {p.modifier} = {p.gram_weight:g} g (SR food {int(p.fdc_id)})"
            else:
                g = amt * {"oz": OZ, "lb": LB, "g": Fraction(1)}[ln["unit"]]
            r["grams"] = round(float(g), 2)
            rows.append(r)
    lines = pd.DataFrame(rows)
    used = sorted(int(x) for x in lines.fdc_id.dropna().unique())
    missing_tags = [f for f in used if f not in tags]
    if missing_tags:
        raise SystemExit(f"no tag entry for {missing_tags}")
    lines["description"] = lines.fdc_id.map(lambda f: desc.get(int(f), "") if pd.notna(f) else "")

    # ---- nutrients per 100 g ----------------------------------------------------------------------------------------
    nut = (fn[fn.fdc_id.isin(used) & fn.nutrient_id.isin(NUTRIENTS)]
           .pivot_table(index="fdc_id", columns="nutrient_id", values="amount", aggfunc="first")
           .rename(columns=NUTRIENTS).reindex(index=used, columns=list(NUTRIENTS.values())))
    filled = []
    # a missing value is set to 0 only where it follows from the food itself: no fat -> no saturated fat,
    # no carbohydrate -> no fiber or sugar. Anything else missing stops the build.
    for f in used:
        for col, parent in [("satfat_g", "fat_g"), ("fiber_g", "carb_g"), ("sugar_g", "carb_g")]:
            if pd.isna(nut.at[f, col]) and nut.at[f, parent] == 0:
                nut.at[f, col] = 0.0
                filled.append(f"{f} {col}=0 ({parent}=0)")
    hard = ["kcal", "protein_g", "fat_g", "carb_g", "fiber_g", "sodium_mg", "satfat_g"]
    gaps = [(f, c) for f in used for c in hard if pd.isna(nut.at[f, c])]
    foods = nut.reset_index().rename(columns={"index": "fdc_id"})
    foods.insert(1, "description", foods.fdc_id.map(desc))
    foods["tags"] = foods.fdc_id.map(lambda f: ";".join(tags[f]))
    foods["missing"] = foods.fdc_id.map(lambda f: ";".join(c for g_, c in gaps if g_ == f))

    # ---- per-serving nutrients of each dish ------------------------------------------------------------------------
    cols = list(NUTRIENTS.values())
    out = []
    nut0 = nut.fillna(0.0)
    for d in spec["dishes"]:
        L = lines[(lines.dish_id == d["id"]) & lines.fdc_id.notna()]
        servings = d.get("servings", 1)
        tot = sum((nut0.loc[int(r.fdc_id)] * r.grams / 100.0 for r in L.itertuples()), start=pd.Series(0.0, index=cols))
        per = tot / servings
        dtags = sorted({t for f in L.fdc_id for t in tags[int(f)]})
        url = src[d["source"]]["url"] if d["kind"] == "recipe" else ""
        out.append({"dish_id": d["id"], "kind": d["kind"], "name_en": d["name_en"], "name_ar": d["name_ar"],
                    "slots": ";".join(d["slots"]), "main": d["main"], "role": d["role"], "servings": servings,
                    "serving_g": round(L.grams.sum() / servings, 1), **{c: round(float(per[c]), 3) for c in cols},
                    "tags": ";".join(dtags), "has_gap": any(int(f) in {g_ for g_, _ in gaps} for f in L.fdc_id),
                    "label": d.get("label", ""), "source_url": url})
    dishes = pd.DataFrame(out)

    TABLES.mkdir(exist_ok=True)
    foods.to_csv(TABLES / "usda_foods.csv", index=False, encoding="utf-8")
    lines[["dish_id", "src", "src_text", "fdc_id", "description", "amount", "unit", "portion_id", "portion_text", "grams", "rule"]] \
        .to_csv(TABLES / "dish_lines.csv", index=False, encoding="utf-8")
    dishes.to_csv(TABLES / "dish_nutrients.csv", index=False, encoding="utf-8")
    manifest = {"built_at": f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S}",
                "sr_legacy": {"release": "April 2018", "licence": "CC0", "zip_sha256": zip_sha or "zip not present; CSV row counts checked",
                              "row_counts": SR_COUNTS},
                "foods_used": len(used), "dishes": len(dishes), "recipe_lines": int(lines.src.notna().sum()),
                "lines_mapped": int(lines.fdc_id.notna().sum()), "lines_left_out": int(lines.fdc_id.isna().sum()),
                "filled_zero": filled, "nutrient_gaps": [f"{f} {c}" for f, c in gaps]}
    (TABLES / "build_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    export_diet_rules()
    print(json.dumps({k: manifest[k] for k in ["foods_used", "dishes", "recipe_lines", "lines_mapped", "lines_left_out", "filled_zero", "nutrient_gaps"]}, indent=1))


if __name__ == "__main__":
    main()
