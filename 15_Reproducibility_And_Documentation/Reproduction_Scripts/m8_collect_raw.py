"""M8: copy the original downloaded files into 01_Raw_Datasets/Dataset_01..06 (numbers = DATASET_REGISTRY ids DS01..DS06).

    python m8_collect_raw.py

Reads only (never changes) the PulseBridge inbox: ../data/inbox/{cdc,codebooks,mortality,nhanes_steps_2011_2014,usda,fitbit}.
Writes the copies (kept out of git) and 01_Raw_Datasets/Data_Manifests/raw_copy_manifest.csv (tracked).
Where an earlier manifest recorded a hash for the same original file, the copy is checked against it.
"""
from __future__ import annotations

import csv
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INBOX = ROOT.parent / "data" / "inbox"
RAW = ROOT / "01_Raw_Datasets"
MAN = RAW / "Data_Manifests"

SETS = {
    "Dataset_01": ("NHANES 2013-2014 (cycle H), CDC NCHS", [("cdc", "*_H.XPT"), ("codebooks", "*_H.htm")]),
    "Dataset_02": ("NHANES 2011-2012 (cycle G), CDC NCHS", [("cdc", "*_G.XPT"), ("codebooks", "*_G.htm")]),
    "Dataset_03": ("Minute-level step counts for NHANES 2011-2014, PhysioNet v1.0.2", [("nhanes_steps_2011_2014/csv", "*.xz")]),
    "Dataset_04": ("NCHS public-use linked mortality files to 2019", [("mortality", "NHANES_2011_2012_MORT_2019_PUBLIC.dat"),
                                                                      ("mortality", "NHANES_2013_2014_MORT_2019_PUBLIC.dat"),
                                                                      ("mortality", "R_ReadInProgramAllSurveys.R")]),
    "Dataset_05": ("Fitbit public sample (Zenodo 53894), engineering tests only", [("fitbit", "*.zip")]),
    "Dataset_06": ("USDA FoodData Central downloads (S2 nutrition)", [("usda", "*.zip")]),
}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def known_hashes() -> dict:
    """Hashes recorded earlier for original files (landing manifest: source_sha256 of each XPT; download log)."""
    k = {}
    with open(MAN / "landing_manifest_v1.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["source_file"].startswith("cdc/"):
                k[r["source_file"].split("/")[1].upper()] = r["source_sha256"]
    with open(MAN / "downloads_2026-12-14.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k[r["file"].upper()] = r["sha256"]
    return k


def main():
    known = known_hashes()
    rows = []
    for ds, (title, pats) in SETS.items():
        out = RAW / ds
        out.mkdir(parents=True, exist_ok=True)
        for sub, pat in pats:
            for src in sorted((INBOX / sub).glob(pat)):
                dst = out / src.name
                shutil.copy2(src, dst)
                s_src, s_dst = sha256(src), sha256(dst)
                rec = known.get(src.name.upper())
                rows.append({"dataset": ds, "file": src.name, "bytes": dst.stat().st_size, "sha256": s_dst,
                             "copy_equals_source": s_src == s_dst,
                             "earlier_recorded_sha256_matches": "" if rec is None else rec == s_dst,
                             "source": f"data/inbox/{sub}"})
        print(ds, title, sum(r["dataset"] == ds for r in rows), "files")
    with open(MAN / "raw_copy_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if not r["copy_equals_source"] or r["earlier_recorded_sha256_matches"] is False]
    print(len(rows), "files copied;", sum(r["earlier_recorded_sha256_matches"] is True for r in rows), "match an earlier recorded hash;",
          len(bad), "problems", [r["file"] for r in bad])


if __name__ == "__main__":
    main()
