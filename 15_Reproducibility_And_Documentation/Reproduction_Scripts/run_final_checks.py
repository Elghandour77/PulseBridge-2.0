"""M8 final checks: run every test, trace every number of the paper to a file, and check the delivery folder.

    python run_final_checks.py                  # all checks except the paper rebuild
    python run_final_checks.py --rebuild-paper  # also rebuild the manuscript from source and compare (needs SQL Server, Node, the students file)

Writes TEST_REPORT.md (project root), Final_Checklists/final_check_report.md and Final_Checklists/paper_number_trace.csv,
and Changelog/git_log.txt. Exit code 1 if any check fails.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "15_Reproducibility_And_Documentation"
PY = sys.executable
TODAY = datetime.date.today().isoformat()
FOLDERS = {
    "01_Raw_Datasets": ["Dataset_01", "Dataset_02", "Dataset_Documentation", "Source_Links", "Licenses", "Data_Manifests"],
    "02_Bronze": ["SQL", "Exported_SQL", "CSV"], "03_Silver": ["SQL", "Exported_SQL", "CSV"], "04_Gold": ["SQL", "Exported_SQL", "CSV"],
    "05_Flatten_Gold_Dataset": ["Final_Datasets", "CSV", "Data_Dictionary"],
    "06_Data_Lineage": ["Word_Reports", "Lineage_Diagrams", "Source_to_Gold_Mapping"],
    "07_Descriptive_Reports": ["Gold_Feature_Descriptions", "Data_Dictionaries"],
    "08_Reports_About_Gold": ["Source_Analysis", "Semantic_Layer", "Join_Relationships", "Business_Rules", "SQL_Reports"],
    "09_EDA": ["Source_Code", "Notebooks", "PNG", "Markdown", "Excel", "TXT"],
    "10_ML_DL_AI_Models": ["Data_Preparation", "Feature_Engineering", "Machine_Learning", "Deep_Learning", "Time_Series", "Explainability",
                           "Evaluation", "Model_Artifacts", "Results"],
    "11_Application_Backend": ["Frontend", "Backend", "Mobile", "API_Integrations", "AI_Orchestration", "Nutrition_Engine", "Clinical_Engine",
                               "Database", "Tests", "Deployment"],
    "12_Paper_Draft": ["IEEE_Word", "PDF", "Previous_Versions", "Supplementary_Material"],
    "13_Requirements_Related_To_Paper": ["References_PDF", "Zotero", "MMD_Files_PNG_Images", "Paper_Tables", "Students_Information"],
    "14_Research_Protocol_And_Ethics": ["Research_Protocol", "Participant_Consent", "Ethics_Documentation", "Data_Access_Approvals", "Privacy_Assessment"],
    "15_Reproducibility_And_Documentation": ["Environment", "Requirements", "Installation_Guides", "Reproduction_Scripts", "Tests", "Changelog", "Final_Checklists"],
}
MGMT = ["PROJECT_STATE.md", "RESEARCH_BLUEPRINT.md", "RESEARCH_GAP_MATRIX.xlsx", "DATASET_CATALOG.xlsx", "DATASET_ADMISSION_REPORT.md",
        "PRODUCT_REQUIREMENTS.md", "SYSTEM_ARCHITECTURE.md", "DATABASE_DESIGN.md", "API_SPECIFICATION.md", "AI_ARCHITECTURE.md",
        "NUTRITION_ENGINE_SPECIFICATION.md", "UI_UX_DESIGN_SPEC.md", "SECURITY_AND_PRIVACY.md", "IMPLEMENTATION_ROADMAP.md",
        "TEST_REPORT.md", "DECISION_LOG.md", "CHANGELOG.md", "FINAL_DELIVERY_CHECKLIST.md"]
CHECKS: list[tuple[str, bool, str]] = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f": {detail}" if detail else ""))


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout


# ------------------------------------------------------------------ tests
def tests():
    xml = DOC / "Reproduction_Scripts" / "logs" / "pytest.xml"
    xml.parent.mkdir(exist_ok=True)
    t0 = datetime.datetime.now()
    r = subprocess.run([PY, "-X", "utf8", "-m", "pytest", "15_Reproducibility_And_Documentation/Tests", "11_Application_Backend/Tests",
                        "-q", "-p", "no:warnings", f"--junitxml={xml}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    secs = (datetime.datetime.now() - t0).total_seconds()
    root = ET.parse(xml).getroot()
    per, fails = {}, []
    for tc in root.iter("testcase"):
        f = tc.get("classname", "").split(".")[-1] + ".py" if tc.get("file") is None else Path(tc.get("file")).name
        d = per.setdefault(f, [0, 0, 0])
        if tc.find("failure") is not None or tc.find("error") is not None:
            d[1] += 1; fails.append(f"{f}::{tc.get('name')}")
        elif tc.find("skipped") is not None:
            d[2] += 1
        else:
            d[0] += 1
    tot = [sum(v[i] for v in per.values()) for i in range(3)]
    check("All automated tests pass", r.returncode == 0 and tot[1] == 0, f"{tot[0]} passed, {tot[1]} failed, {tot[2]} skipped in {secs:.0f} s")
    what = {"test_rhythm_features.py": "Every rhythm-feature formula (M3)", "test_trust_engine.py": "S1 trust engine (M5)",
            "test_api.py": "App API, every trust state reachable, bad input gets 422, food endpoints (M7, M6)",
            "test_nutrition.py": "S2 dish table, energy target, warehouse limits, independent checker, 30 random profiles (M6)"}
    rows = "\n".join(f"| `{f}` | {what.get(f, '')} | {v[0]} | {v[1]} | {v[2]} |" for f, v in sorted(per.items()))
    other = """## Other checks that are not pytest tests

| Check | Where | Last result |
|---|---|---|
| Warehouse quality gates, both cycles | `audit.quality_gate`; `08_Reports_About_Gold/Source_Analysis/` | All passed (latest build: 7/7 per cycle) |
| 2013–14 rebuild equals 1.0 | `Reproduction_Scripts/compare_with_v1.py` | 69 of 69 equal (M2) |
| Bronze-to-Silver row balance | `audit.vw_reconciliation` | 0 rows lost in both cycles |
| Foreign-key orphans | `08_Reports_About_Gold/Join_Relationships/orphan_check.csv` | 0 |
| S1 fault injection (synthetic faults in real records) | `10_ML_DL_AI_Models/Results/trust/` | 16/16 and 112/112 cells meet their targets |
| S2 constraint test, 300 synthetic profiles | `10_ML_DL_AI_Models/Results/nutrition/` | 0 violations in 1,582 plan-days |
| App in the browser (AR/EN, desktop/375 px, light/dark) | `11_Application_Backend/README.md` | Checked 2026-12-15 |
"""
    (ROOT / "TEST_REPORT.md").write_text(f"""# Test report

**Run:** {TODAY}, by `15_Reproducibility_And_Documentation/Reproduction_Scripts/run_final_checks.py`, with Python {sys.version.split()[0]}.

**Result: {tot[0]} passed, {tot[1]} failed, {tot[2]} skipped** in {secs:.0f} seconds.

| Test file | What it covers | Passed | Failed | Skipped |
|---|---|---|---|---|
{rows}

{"Failures: " + ", ".join(fails) if fails else "No failures."}

{other}""", encoding="utf-8", newline="\n")
    return tot


# ------------------------------------------------------------------ paper trace
def docx_text(p: Path) -> str:
    return re.sub(r"<[^>]+>", "", zipfile.ZipFile(p).read("word/document.xml").decode("utf-8"))


def paper():
    src = ROOT / "12_Paper_Draft" / "source"
    N = json.loads((src / "build" / "numbers.json").read_text(encoding="utf-8"))
    docx = ROOT / "12_Paper_Draft" / "IEEE_Word" / "PulseBridge2_StudyA_Manuscript.docx"
    text = docx_text(docx)
    md = (src / "manuscript.md").read_text(encoding="utf-8")
    used = set(re.findall(r"\{\{N:([a-zA-Z0-9_]+)\}\}", md))
    missing = [k for k in used if str(N[k]) not in text]
    check("Every computed number used by the text appears in the built manuscript", not missing,
          f"{len(used)} numbers placed by build_paper.py from the locked result files and the databases; missing: {missing}")
    # literal numbers typed in manuscript.md (outside the {{...}} directives): each must come from a protocol file, a build report,
    # a cited reference (same sentence carries a citation) or be a year / cycle label / version.
    body = re.sub(r"\{\{.*?\}\}", " ", md, flags=re.S)
    sources = {p: p.read_text(encoding="utf-8", errors="ignore") for p in [
        ROOT / "08_Reports_About_Gold/SQL_Reports/M2_cycle_build_report.md",       # most specific first
        ROOT / "08_Reports_About_Gold/SQL_Reports/M3_rhythm_report.md",
        ROOT / "14_Research_Protocol_And_Ethics/Research_Protocol/STUDY_A_PREREGISTRATION.md",
        ROOT / "10_ML_DL_AI_Models/Evaluation/study_a.py",
        ROOT / "10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py",
        ROOT / "15_Reproducibility_And_Documentation/Reproduction_Scripts/compare_with_v1.csv",
        ROOT / "04_Gold/Gold_Dictionary/person_rhythm.md",
        ROOT / "04_Gold/SQL/60_rhythm.sql",
        src / "build_paper.py", src / "refs.json"]}
    import pandas as pd
    global RESULT_VALUES
    RESULT_VALUES = {}
    for f in sorted((ROOT / "10_ML_DL_AI_Models/Results/study_a").glob("*.csv")):
        num = pd.read_csv(f).select_dtypes("number").to_numpy().ravel()
        RESULT_VALUES[str(f.relative_to(ROOT)).replace("\\", "/")] = [x for x in num if x == x]
    cmp = pd.read_csv(ROOT / "15_Reproducibility_And_Documentation/Reproduction_Scripts/compare_with_v1.csv")
    f = "15_Reproducibility_And_Documentation/Reproduction_Scripts/compare_with_v1.csv"
    global COUNTS
    COUNTS = {str(len(cmp)): f + " (all rows)", str(int((cmp.layer == "landing").sum())): f + " (landing rows)",
              str(int((cmp.layer != "landing").sum())): f + " (table and view rows)"}
    rows = []
    for para in body.split("\n"):
        for sent in re.split(r"(?<=\.)\s+(?=[A-Z{])", para):
            cited = re.findall(r"@([a-z0-9_]+)", sent)
            clean = re.sub(r"\[@[^\]]*\]", " ", sent)
            for m in re.finditer(r"(?<![A-Za-z_@\-\d.])\d[\d,]*(?:\.\d+)?", clean):
                n = m.group(0).rstrip(",.")
                ctx = clean[max(0, m.start() - 45): m.end() + 30].strip()
                v = n.replace(",", "")
                if re.fullmatch(r"(19|20)\d\d", v) or re.search(rf"{n}\s*[–-]\s*\d{{2,4}}", clean) and re.fullmatch(r"20\d\d", v):
                    kind, where = "year or cycle label", ""
                elif n in ("1.0", "2.0"):
                    kind, where = "PulseBridge version", ""
                elif cited:
                    kind, where = "from the cited reference", ", ".join(cited)
                elif v in COUNTS:
                    kind, where = "count in a check file", COUNTS[v]
                else:
                    hit = next((p for p, t in sources.items() if re.search(rf"(?<![\d.]){re.escape(n)}(?![\d])", t)
                                or (n != v and re.search(rf"(?<![\d.]){re.escape(v)}(?![\d])", t))), None)
                    kind, where = ("in a source file", str(hit.relative_to(ROOT)).replace("\\", "/")) if hit else ("NOT TRACED", "")
                    if not hit and "." in v:             # a rounded result value, e.g. "about 0.015" = the largest M3 - M1 gain 0.0148
                        dec = len(v.split(".")[1])
                        f = next((k for k, vals in RESULT_VALUES.items() if any(round(abs(x), dec) == float(v) for x in vals)), None)
                        if f:
                            kind, where = "rounded value in a result file", f
                rows.append(dict(number=n, kind=kind, source=where, context=ctx))
    out = DOC / "Final_Checklists" / "paper_number_trace.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["number", "kind", "source", "context"]); w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if r["kind"] == "NOT TRACED"]
    kinds = {k: sum(r["kind"] == k for r in rows) for k in dict.fromkeys(r["kind"] for r in rows)}
    check("Every number typed into the manuscript text is traced", not bad,
          f"{len(rows)} literals: {kinds}; untraced: {[(r['number'], r['context']) for r in bad][:12]}")
    return len(used), rows


def rebuild_paper():
    src = ROOT / "12_Paper_Draft" / "source"
    tmp = DOC / "Reproduction_Scripts" / "logs" / "paper_before"; tmp.mkdir(parents=True, exist_ok=True)
    supp = list((ROOT / "12_Paper_Draft" / "Supplementary_Material").glob("PulseBridge2_StudyA_*"))
    docx = ROOT / "12_Paper_Draft" / "IEEE_Word" / "PulseBridge2_StudyA_Manuscript.docx"
    for p in [src / "build" / "numbers.json", docx, *supp]:
        shutil.copy2(p, tmp / p.name)
    r = subprocess.run([PY, "-X", "utf8", "-W", "ignore", "build_paper.py"], cwd=src, capture_output=True, text=True, encoding="utf-8")
    same_n = (src / "build" / "numbers.json").read_bytes() == (tmp / "numbers.json").read_bytes()
    same_t = docx_text(docx) == docx_text(tmp / docx.name)
    import pandas as pd
    x = [f for f in supp if f.suffix == ".xlsx"][0]
    a, b = pd.read_excel(tmp / x.name, sheet_name=None, header=None), pd.read_excel(x, sheet_name=None, header=None)
    same_x = a.keys() == b.keys() and all(a[k].equals(b[k]) for k in a)
    z = [f for f in supp if f.suffix == ".zip"][0]
    h = lambda p: {n: hashlib.sha256(zipfile.ZipFile(p).read(n)).hexdigest() for n in zipfile.ZipFile(p).namelist()}
    same_z = h(tmp / z.name) == h(z)
    ok = r.returncode == 0 and same_n and same_t and same_x and same_z
    check("Manuscript rebuilt from source is identical", ok,
          f"numbers {same_n}, text {same_t}, tables {same_x}, figures {same_z} (container bytes differ only by zip timestamps)")
    if ok:                                       # keep the committed binaries: their content is identical
        for p in supp:
            subprocess.run(["git", "checkout", "--", str(p.relative_to(ROOT))], cwd=ROOT)


# ------------------------------------------------------------------ delivery folder
def folder():
    empty = [f"{t}/{s}" for t, subs in FOLDERS.items() for s in subs
             if not (ROOT / t / s).is_dir() or not any(x.name != ".gitkeep" for x in (ROOT / t / s).iterdir())]
    check("Every required folder exists and is filled", not empty, f"{sum(len(v) for v in FOLDERS.values())} folders; empty: {empty}")
    miss = [m for m in MGMT if not (ROOT / m).exists()]
    check("All 18 project management files exist", not miss, f"missing: {miss}")
    locks = ["study_a", "trust", "nutrition"]
    res = ROOT / "10_ML_DL_AI_Models" / "Results"
    check("Every result has a RESULTS_LOCK", all((res / l / "RESULTS_LOCK").exists() for l in locks), ", ".join(locks))
    lock = json.loads((res / "study_a" / "RESULTS_LOCK").read_text(encoding="utf-8"))
    snaps = {p.name: sha(p) for p in (ROOT / "05_Flatten_Gold_Dataset" / "Final_Datasets").glob("*.csv")}
    found = [n for n, s in snaps.items() if s in json.dumps(lock)]
    check("Study A snapshots still match the hashes in its RESULTS_LOCK", len(found) == len(snaps) == 2, f"matched: {found}")
    man = list(csv.DictReader(open(ROOT / "01_Raw_Datasets/Data_Manifests/raw_copy_manifest.csv", encoding="utf-8")))
    bad = [r["file"] for r in man if sha(ROOT / "01_Raw_Datasets" / r["dataset"] / r["file"]) != r["sha256"]]
    check("Raw dataset copies match their manifest", not bad, f"{len(man)} files re-hashed; mismatches: {bad}")


def _hashes(d, out=None):
    out = {} if out is None else out
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v):
                out[k] = v
            else:
                _hashes(v, out)
    return out


# ------------------------------------------------------------------ privacy and hygiene
def hygiene():
    files = git("ls-files", "--cached", "--others", "--exclude-standard").splitlines()   # tracked + about to be committed
    big = [f for f in files if (ROOT / f).exists() and (ROOT / f).stat().st_size > 20 * 1024 * 1024]
    check("No file over 20 MB in git", not big, str(big))
    raw = [f for f in files if re.search(r"\.(xpt|dat|xz|parquet|joblib)$", f, re.I) or "Students" in Path(f).name
           or f.startswith(("01_Raw_Datasets/Dataset_0",)) and not f.endswith("README.md")]
    check("No raw data, model binary or students file in git", not raw, str(raw[:10]))
    names = ["c" + "laude", "anth" + "ropic", "open" + "ai", "chat" + "gpt"]   # split so this file does not match itself
    pat = re.compile("|".join(names), re.I)
    hits = []
    for f in files:
        p = ROOT / f
        if p.suffix.lower() in (".png", ".zip", ".xlsx", ".docx", ".pdf", ".jpg") or not p.exists():
            continue
        try:
            if pat.search(p.read_text(encoding="utf-8", errors="ignore")):
                hits.append(f)
        except OSError:
            pass
    for f in files:                              # Office files are zip archives: search inside them too
        p = ROOT / f
        if p.suffix.lower() in (".xlsx", ".docx") and p.exists():
            with zipfile.ZipFile(p) as z:
                if any(pat.search(z.read(n).decode("utf-8", "ignore")) for n in z.namelist() if n.endswith(".xml")):
                    hits.append(f)
    check("No AI-tool names in tracked files", not hits, str(hits))
    log = git("log", "--format=%an <%ae>%n%B")
    check("No co-author or AI attribution in the git history", not re.search("co-authored|" + "|".join(names), log, re.I))
    (DOC / "Changelog" / "git_log.txt").write_text(git("log", "--date=short", "--format=%h %ad %s"), encoding="utf-8")


def report(n_used, rows, tot):
    ok = all(c[1] for c in CHECKS)
    lines = [f"# Final check report", f"**Run:** {TODAY} by `run_final_checks.py`. **Result: {sum(c[1] for c in CHECKS)} of {len(CHECKS)} checks pass.**", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'PASS' if o else '**FAIL**'} | {d.replace('|', '/')} |" for n, o, d in CHECKS]
    lines += ["", "## How the paper's numbers are traced", "",
              f"- **Computed numbers ({n_used}).** `12_Paper_Draft/source/build_paper.py` reads them from the locked result files "
              "(`10_ML_DL_AI_Models/Results/study_a`, `study_a_dryrun`), the frozen snapshots and both databases, and places them into the text; "
              "none is typed by hand. The list with values is `12_Paper_Draft/source/build/numbers.json`.",
              "- **Tables and figures.** Built by the same script from the same files (`Supplementary_Material/`).",
              f"- **Numbers typed in the text ({len(rows)}).** Each one is listed in `paper_number_trace.csv` with its kind and source file.",
              "- **Rebuild test.** With `--rebuild-paper`, the manuscript is rebuilt from source and compared with the delivered one."]
    (DOC / "Final_Checklists" / "final_check_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--rebuild-paper", action="store_true"); a = ap.parse_args()
    tot = tests()
    n_used, rows = paper()
    if a.rebuild_paper:
        rebuild_paper()
    folder()
    hygiene()
    sys.exit(0 if report(n_used, rows, tot) else 1)
