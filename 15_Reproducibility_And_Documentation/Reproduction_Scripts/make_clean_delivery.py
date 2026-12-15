"""Build the clean delivery copy: exactly the twelve items of the course delivery sheet, and only files that were used.

    python make_clean_delivery.py      -> ..\\..\\..\\PulseBridge_2.0_Clean\\ and PulseBridge_2.0_Clean.zip next to the repository

Left out on purpose: empty placeholder folders, the app, the 1.0 manuscript, the unexecuted notebook, the paper build
sources, the R read-in program and the USDA Foundation archive (neither was used), and every README of the working copy.
"""
import csv
import hashlib
import io
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT.parent
OUT = BASE / "PulseBridge_2.0_Clean"
LANDING = Path("C:/PulseBridgeData/landing")
STUDENTS = BASE / "team" / "PulseBridge_Students.xlsx"
R = lambda *p: ROOT.joinpath(*p)


def put(src, dst):
    dst = OUT / dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def tree(src, dst, pattern="*"):
    for p in sorted(Path(src).rglob(pattern)):
        if p.is_file() and p.name != "README.md" and not p.name.startswith((".", "~$")) and "__pycache__" not in p.parts:
            put(p, Path(dst) / p.relative_to(src))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


if OUT.exists():
    sys.exit(f"{OUT} exists; remove it first")

# 01 Raw datasets: the files the pipeline read, as CSV where the source is CSV
raw = "01_Raw_Datasets"
for p in sorted(LANDING.glob("nhanes_*_h.csv")):
    put(p, f"{raw}/NHANES_2013_2014/{p.name}")
for p in sorted(LANDING.glob("nhanes_*_g.csv")):
    put(p, f"{raw}/NHANES_2011_2012/{p.name}")
put(LANDING / "cdc_codebook.csv", f"{raw}/NHANES_Codebook/cdc_codebook.csv")
for p in sorted(R("01_Raw_Datasets", "Dataset_04").glob("*.dat")):
    put(p, f"{raw}/NHANES_Linked_Mortality_2019/{p.name}")
put(R("01_Raw_Datasets", "Dataset_03", "nhanes_1440_scsslsteps.csv.xz"), f"{raw}/PhysioNet_Minute_Steps/nhanes_1440_scsslsteps.csv.xz")
for z in sorted(R("01_Raw_Datasets", "Dataset_05").glob("mturkfitbit_export_*.zip")):
    period = z.stem.replace("mturkfitbit_export_", "")
    with zipfile.ZipFile(z) as zf:
        for m in zf.namelist():
            if m.endswith(("dailyActivity_merged.csv", "sleepDay_merged.csv")):
                d = OUT / raw / "Fitbit_Zenodo" / f"{period}_{Path(m).name}"
                d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(zf.read(m))
with zipfile.ZipFile(R("01_Raw_Datasets", "Dataset_06", "FoodData_Central_sr_legacy_food_csv_2018-04.zip")) as zf:
    for m in zf.namelist():
        if Path(m).name in ("food.csv", "food_nutrient.csv", "food_portion.csv"):
            d = OUT / raw / "USDA_SR_Legacy" / Path(m).name
            d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(zf.read(m))
src_links = R("01_Raw_Datasets", "Source_Links", "SOURCES.md").read_text(encoding="utf-8")
lic = R("01_Raw_Datasets", "Licenses", "LICENSES.md").read_text(encoding="utf-8")
(OUT / raw / "SOURCES_AND_LICENSES.md").write_text(src_links.rstrip() + "\n\n" + lic, encoding="utf-8")

# 02-04 Bronze, Silver, Gold: build SQL, exported schema, exported CSV
for layer in ("02_Bronze", "03_Silver", "04_Gold"):
    tree(R(layer, "SQL"), f"{layer}/SQL")
    tree(R(layer, "Exported_SQL"), f"{layer}/Exported_SQL")
    tree(R(layer, "CSV"), f"{layer}/CSV")
    put(R(layer, "csv_export_manifest.csv"), f"{layer}/CSV/csv_export_manifest.csv")
put(R("02_Bronze", "extract_cycle.py"), "02_Bronze/SQL/extract_cycle.py")
put(R("02_Bronze", "guidelines.csv"), "02_Bronze/SQL/guidelines.csv")
tree(R("04_Gold", "Gold_Dictionary"), "04_Gold/Gold_Dictionary")
put(R("04_Gold", "gold_dictionary_v2.py"), "04_Gold/Gold_Dictionary/gold_dictionary_v2.py")

# 05 Flatten Gold dataset: the model input
tree(R("05_Flatten_Gold_Dataset", "Final_Datasets"), "05_Flatten_Gold_Dataset")
put(R("05_Flatten_Gold_Dataset", "Data_Dictionary", "study_a_dictionary.csv"), "05_Flatten_Gold_Dataset/study_a_dictionary.csv")

# 06 Data lineage (Word), 07 Descriptive report (Word), 08 Reports about Gold
put(R("06_Data_Lineage", "Word_Reports", "PulseBridge2_Data_Lineage.docx"), "06_Data_Lineage/PulseBridge2_Data_Lineage.docx")
tree(R("06_Data_Lineage", "Lineage_Diagrams"), "06_Data_Lineage/Lineage_Diagrams")
tree(R("06_Data_Lineage", "Source_to_Gold_Mapping"), "06_Data_Lineage/Source_to_Gold_Mapping")
put(R("07_Descriptive_Reports", "PulseBridge2_Gold_Descriptive_Report.docx"), "07_Descriptive_Report/PulseBridge2_Gold_Descriptive_Report.docx")
tree(R("07_Descriptive_Reports", "Gold_Feature_Descriptions"), "07_Descriptive_Report/Gold_Feature_Descriptions")
tree(R("07_Descriptive_Reports", "Data_Dictionaries"), "07_Descriptive_Report/Data_Dictionaries")
for sub in ("Source_Analysis", "Semantic_Layer", "Join_Relationships", "Business_Rules", "SQL_Reports"):
    tree(R("08_Reports_About_Gold", sub), f"08_Reports_About_Gold/{sub}")

# 09 EDA: code and its exported outputs
for sub in ("Source_Code", "PNG", "Markdown", "Excel", "TXT"):
    tree(R("09_EDA", sub), f"09_EDA/{sub}")

# 10 Models: code with results, one folder per model
m = "10_ML_DL_AI_Models"
put(R(m, "Evaluation", "study_a.py"), f"{m}/Study_A_Risk_Models/Code/study_a.py")
put(R(m, "Evaluation", "study_a_figures.py"), f"{m}/Study_A_Risk_Models/Code/study_a_figures.py")
put(R(m, "Feature_Engineering", "rhythm_features_frozen.py"), f"{m}/Study_A_Risk_Models/Code/rhythm_features_frozen.py")
put(R("14_Research_Protocol_And_Ethics", "Research_Protocol", "STUDY_A_PREREGISTRATION.md"), f"{m}/Study_A_Risk_Models/STUDY_A_PREREGISTRATION.md")
tree(R(m, "Results", "study_a"), f"{m}/Study_A_Risk_Models/Results/test_2011_2012")
tree(R(m, "Results", "study_a_dryrun"), f"{m}/Study_A_Risk_Models/Results/internal_2013_2014")
put(next(R(m, "Model_Artifacts").glob("*.joblib")), f"{m}/Study_A_Risk_Models/Model/" + next(R(m, "Model_Artifacts").glob("*.joblib")).name)
put(R("11_Application_Backend", "Clinical_Engine", "trust_engine.py"), f"{m}/S1_Trust_Layer/Code/trust_engine.py")
put(R(m, "Evaluation", "trust_eval.py"), f"{m}/S1_Trust_Layer/Code/trust_eval.py")
put(R(m, "Evaluation", "trust_figures.py"), f"{m}/S1_Trust_Layer/Code/trust_figures.py")
tree(R(m, "Results", "trust"), f"{m}/S1_Trust_Layer/Results/test")
tree(R(m, "Results", "trust_dryrun"), f"{m}/S1_Trust_Layer/Results/internal")
put(R("11_Application_Backend", "Nutrition_Engine", "meal_planner.py"), f"{m}/S2_Nutrition_Engine/Code/meal_planner.py")
put(R("11_Application_Backend", "Nutrition_Engine", "build_tables.py"), f"{m}/S2_Nutrition_Engine/Code/build_tables.py")
put(R(m, "Evaluation", "nutrition_eval.py"), f"{m}/S2_Nutrition_Engine/Code/nutrition_eval.py")
tree(R("11_Application_Backend", "Nutrition_Engine", "tables"), f"{m}/S2_Nutrition_Engine/Tables")
tree(R(m, "Results", "nutrition"), f"{m}/S2_Nutrition_Engine/Results")

# 11 Paper draft (IEEE Word, with the PDF made from it)
put(R("12_Paper_Draft", "IEEE_Word", "PulseBridge2_StudyA_Manuscript.docx"), "11_Paper_Draft/PulseBridge2_StudyA_Manuscript.docx")
put(R("12_Paper_Draft", "PDF", "PulseBridge2_StudyA_Manuscript.pdf"), "11_Paper_Draft/PulseBridge2_StudyA_Manuscript.pdf")

# 12 Requirements related to the paper
q = "12_Requirements_Related_To_Paper"
md = R("12_Paper_Draft", "source", "manuscript.md").read_text(encoding="utf-8")
cited = set(re.findall(r"@([a-z0-9_]+)", md))
for p in sorted(R("13_Requirements_Related_To_Paper", "References_PDF").glob("*.pdf")):
    if p.stem in cited:
        put(p, f"{q}/References_PDF/{p.name}")
for p in R("13_Requirements_Related_To_Paper", "Zotero").glob("PulseBridge2_references.*"):
    put(p, f"{q}/Zotero/{p.name}")
figs = sorted(R("12_Paper_Draft", "source", "build").glob("Fig0*.png"))
(OUT / q / "MMD_Files_PNG_Images").mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(OUT / q / "MMD_Files_PNG_Images" / "PulseBridge2_Paper_Figures.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in figs:
        z.write(p, p.name)
from openpyxl import load_workbook
wb = load_workbook(R("13_Requirements_Related_To_Paper", "Paper_Tables", "PulseBridge2_All_Research_Tables.xlsx"))
for name in list(wb.sheetnames):
    if name.startswith(("S1 ", "S2 ")):
        del wb[name]
del wb["Index"]                                   # its paths point into the working copy
for ws in wb.worksheets:
    ws.title = ws.title.replace("Study A ", "")     # sheet = table number in the paper
wb.properties.creator = wb.properties.lastModifiedBy = "PulseBridge team"
(OUT / q / "Paper_Tables").mkdir(parents=True, exist_ok=True)
wb.save(OUT / q / "Paper_Tables" / "PulseBridge2_Paper_Tables.xlsx")
put(STUDENTS, f"{q}/Students_Information/PulseBridge_Students.xlsx")

# index of every file with its hash
files = sorted(p for p in OUT.rglob("*") if p.is_file())
with open(OUT / "FILE_LIST.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["file", "bytes", "sha256"])
    for p in files:
        w.writerow([p.relative_to(OUT).as_posix(), p.stat().st_size, sha(p)])
print(f"{len(files)} files; cited reference PDFs held: {len(list((OUT / q / 'References_PDF').glob('*.pdf')))}; "
      f"paper figures: {len(figs)}; paper table sheets: {len(wb.sheetnames)}")
