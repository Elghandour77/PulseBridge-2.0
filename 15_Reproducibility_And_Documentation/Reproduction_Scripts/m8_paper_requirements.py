"""M8: fill 13_Requirements_Related_To_Paper and 12_Paper_Draft/Previous_Versions from files already in the project.

    python m8_paper_requirements.py

- References_PDF (out of git): the PDFs of 2.0 references that the project already holds (read-only copies from
  ../reference_pdfs and the 1.0 SUBMISSION folder). REFERENCES_PDF_STATUS.csv (tracked) lists every reference and whether its PDF is held.
- Zotero: PulseBridge2_references.ris and .bib, parsed from 12_Paper_Draft/source/refs.json (the list the manuscript cites).
- MMD_Files_PNG_Images: every Mermaid source and PNG figure of 2.0, plus one ZIP of them all.
- Paper_Tables: one Excel workbook, one sheet per research table (Study A tables I-XI, S1 trust, S2 nutrition).
- 12_Paper_Draft/Previous_Versions (out of git): the PulseBridge 1.0 manuscript, copied read-only from SUBMISSION.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PB = ROOT.parent
R13 = ROOT / "13_Requirements_Related_To_Paper"
REFS = json.loads((ROOT / "12_Paper_Draft/source/refs.json").read_text(encoding="utf-8"))
RES = ROOT / "10_ML_DL_AI_Models" / "Results"


def pdfs():
    have = {}
    for d in (PB / "reference_pdfs", PB / "SUBMISSION" / "13_Reference_PDFs"):
        for f in d.glob("*.pdf"):
            have.setdefault(re.sub(r"^\[\d+\]\s*", "", f.stem), f)
    out = R13 / "References_PDF"; out.mkdir(exist_ok=True)
    rows = []
    for k, text in REFS.items():
        doi = re.search(r"doi: (\S+?)\.?$", text)
        url = re.search(r"Available: (\S+)", text)
        if k in have:
            shutil.copy2(have[k], out / f"{k}.pdf")
        rows.append(dict(key=k, pdf_held=k in have, file=f"References_PDF/{k}.pdf" if k in have else "",
                         doi=doi.group(1) if doi else "", url=url.group(1) if url else "", reference=text))
    pd.DataFrame(rows).to_csv(R13 / "REFERENCES_PDF_STATUS.csv", index=False, lineterminator="\n")
    print("references:", len(rows), "cited;", sum(r["pdf_held"] for r in rows), "PDFs held")
    return rows


def parse(k, t):
    """Split an IEEE reference string into fields. Fields that cannot be found are left empty, never guessed."""
    m = re.match(r"(?P<au>.+?), “(?P<ti>.+?),” (?P<rest>.*)", t)
    d = dict(key=k, authors="", title="", container="", volume="", issue="", pages="", year="", doi="", url="", kind="JOUR")
    if m:
        d["authors"], d["title"], rest = m.group("au"), m.group("ti").rstrip(","), m.group("rest")
        if rest.startswith("in "):
            d["kind"] = "CONF"; rest = rest[3:]
        d["container"] = rest.split(",")[0]
    else:                                           # books and reports without a quoted title
        a = t.split(",", 1)
        d["authors"], d["title"], d["kind"] = a[0], a[1].split(".")[0].strip() if len(a) > 1 else "", "BOOK"
    for f, pat in (("volume", r"vol\. ([\w.]+)"), ("issue", r"no\. ([\w. ]+?),"), ("pages", r"pp?\. ([\w–-]+)"),
                   ("doi", r"doi: (\S+?)\.?$"), ("url", r"Available: (\S+)")):
        x = re.search(pat, t)
        d[f] = x.group(1) if x else ""
    y = re.findall(r"\b(19\d\d|20\d\d)\b", re.split(r"doi:|Available:", t)[0])   # the year of the citation, not one inside a DOI or URL
    d["year"] = y[-1] if y else ""
    d["authors"] = re.sub(r",? and ", ", ", d["authors"])
    return d


def zotero():
    out = R13 / "Zotero"; out.mkdir(exist_ok=True)
    P = [parse(k, t) for k, t in REFS.items()]
    ris, bib = [], []
    for d in P:
        ris += [f"TY  - {d['kind']}"] + [f"AU  - {a.strip()}" for a in d["authors"].split(",") if a.strip() and a.strip() != "et al."]
        ris += [f"TI  - {d['title']}", f"T2  - {d['container']}" if d["container"] else "", f"PY  - {d['year']}",
                f"VL  - {d['volume']}" if d["volume"] else "", f"IS  - {d['issue']}" if d["issue"] else "",
                f"SP  - {d['pages']}" if d["pages"] else "", f"DO  - {d['doi']}" if d["doi"] else "", f"UR  - {d['url']}" if d["url"] else "",
                f"N1  - Cite key {d['key']}", "ER  - ", ""]
        typ = {"JOUR": "article", "CONF": "inproceedings", "BOOK": "misc"}[d["kind"]]
        fld = {"author": " and ".join(a.strip() for a in d["authors"].split(",") if a.strip()), "title": d["title"],
               ("booktitle" if typ == "inproceedings" else "journal"): d["container"], "volume": d["volume"], "number": d["issue"],
               "pages": d["pages"], "year": d["year"], "doi": d["doi"], "url": d["url"]}
        bib.append(f"@{typ}{{{d['key']},\n" + ",\n".join(f"  {k} = {{{v}}}" for k, v in fld.items() if v) + "\n}\n")
    (out / "PulseBridge2_references.ris").write_text("\n".join(l for l in ris if l != "" or True), encoding="utf-8")
    (out / "PulseBridge2_references.bib").write_text("\n".join(bib), encoding="utf-8")
    pd.DataFrame(P).to_csv(out / "references_parsed.csv", index=False, lineterminator="\n")
    print("zotero:", len(P), "references;", sum(1 for d in P if d["doi"]), "with DOI")


def figures():
    out = R13 / "MMD_Files_PNG_Images"; out.mkdir(exist_ok=True)
    src = [*(ROOT / "06_Data_Lineage" / "Lineage_Diagrams").glob("*.*"),
           *(ROOT / "12_Paper_Draft" / "source" / "build").glob("Fig*.png"),
           *(RES / "study_a" / "figures").glob("*.png"), *(RES / "trust" / "figures").glob("*.png"),
           *(ROOT / "09_EDA" / "PNG").glob("*.png")]
    names = []
    for f in src:
        tag = {"Lineage_Diagrams": "lineage", "build": "paper", "PNG": "eda"}.get(f.parent.name, f.parent.parent.name)
        dst = out / f"{tag}_{f.name}"
        shutil.copy2(f, dst); names.append(dst)
    with zipfile.ZipFile(out / "PulseBridge2_Figures_and_Diagrams.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in names:
            z.write(f, f.name)
    print("figures:", len(names), "files zipped")


def tables():
    out = R13 / "Paper_Tables"; out.mkdir(exist_ok=True)
    x = pd.read_excel(ROOT / "12_Paper_Draft/Supplementary_Material/PulseBridge2_StudyA_Tables.xlsx", sheet_name=None, header=None)
    extra = {"S1 trust summary": RES / "trust/summary.csv", "S1 trust metrics": RES / "trust/metrics.csv",
             "S1 reliability by state": RES / "trust/reliability_by_state.csv", "S1 risk coverage": RES / "trust/risk_coverage.csv",
             "S2 nutrition summary": RES / "nutrition/summary.csv", "S2 binding constraints": RES / "nutrition/binding.csv",
             "S2 runs": RES / "nutrition/runs.csv"}
    with pd.ExcelWriter(out / "PulseBridge2_All_Research_Tables.xlsx") as xw:
        idx = [("Study A " + k, "12_Paper_Draft/Supplementary_Material/PulseBridge2_StudyA_Tables.xlsx") for k in x]
        idx += [(k, str(v.relative_to(ROOT)).replace("\\", "/")) for k, v in extra.items()]
        pd.DataFrame(idx, columns=["sheet", "source file"]).to_excel(xw, sheet_name="Index", index=False)
        for k, v in x.items():
            v.to_excel(xw, sheet_name=("Study A " + k)[:31], index=False, header=False)
        for k, p in extra.items():
            pd.read_csv(p).to_excel(xw, sheet_name=k[:31], index=False)
    print("tables:", len(idx), "sheets")


def previous():
    out = ROOT / "12_Paper_Draft" / "Previous_Versions"
    src = PB / "SUBMISSION" / "12_Paper_Latest"
    for f in ("PulseBridge_Manuscript.docx", "PulseBridge_Manuscript.pdf"):
        shutil.copy2(src / f, out / f"PulseBridge1.0_{f}")
    print("previous versions: 1.0 manuscript copied")


if __name__ == "__main__":
    pdfs(); zotero(); figures(); tables(); previous()
