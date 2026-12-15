from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Project_Implementation_and_Handoff_Report.docx"
BLUE = "17365D"
LIGHT_BLUE = "D9EAF7"
LIGHT_GRAY = "F2F2F2"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=90, bottom=90, end=90) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_hyperlink(paragraph, text: str, url: str) -> None:
    part = paragraph.part
    rel_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(color)
    r_pr.append(underline)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(r_pr)
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.add_run("Multimodal Skin Lesion Project")
    tab = OxmlElement("w:ptab")
    for attribute, value in (("alignment", "right"), ("relativeTo", "margin"), ("leader", "none")):
        tab.set(qn("w:" + attribute), value)
    paragraph.add_run()._r.append(tab)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def add_table(document, headers, rows, widths=None):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    header = table.rows[0]
    header._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i, label in enumerate(headers):
        cell = header.cells[i]
        cell.text = str(label)
        set_cell_shading(cell, BLUE)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            set_cell_margins(cells[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if row_index % 2:
                set_cell_shading(cells[i], LIGHT_GRAY)
            for p in cells[i].paragraphs:
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9.5)
        if widths:
            for i, width in enumerate(widths):
                cells[i].width = Inches(width)
    document.add_paragraph()
    return table


def add_bullets(document, items):
    for item in items:
        p = document.add_paragraph(style="List Bullet")
        p.add_run(item)


def add_command(document, command: str) -> None:
    p = document.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(command)
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    p.style = document.styles["Normal"]
    set_p_shading = OxmlElement("w:shd")
    set_p_shading.set(qn("w:fill"), "F3F6F9")
    p._p.get_or_add_pPr().append(set_p_shading)


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles
for style_name in ("Normal", "Title", "Heading 1", "Heading 2", "List Bullet", "List Number"):
    style = styles[style_name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
styles["Normal"].font.size = Pt(11)
styles["Normal"].paragraph_format.line_spacing = 1.1
styles["Normal"].paragraph_format.space_after = Pt(6)
styles["Title"].font.size = Pt(18)
styles["Title"].font.bold = True
styles["Title"].font.color.rgb = RGBColor(0, 0, 0)
for border in styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")
styles["Heading 1"].font.size = Pt(15)
styles["Heading 1"].font.bold = True
styles["Heading 1"].font.color.rgb = RGBColor(0, 0, 0)
styles["Heading 1"].paragraph_format.keep_with_next = True
styles["Heading 2"].font.size = Pt(12)
styles["Heading 2"].font.bold = True
styles["Heading 2"].font.color.rgb = RGBColor(0, 0, 0)
styles["Heading 2"].paragraph_format.keep_with_next = True

add_page_number(section.footer.paragraphs[0])

title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.add_run("Multimodal Skin Lesion Classification\nImplementation and Handoff Report")
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.add_run("Approved mini-project, maintained project record\n").bold = True
subtitle.add_run("Prepared 5 December 2026")
doc.add_paragraph()

doc.add_heading("Project state", level=1)
doc.add_paragraph(
    f"The complete engineering workspace is available at {ROOT}. "
    "The official HAM10000 dataset has been downloaded, audited and split without lesion leakage. "
    "All software paths have passed synthetic end-to-end validation, the Streamlit application starts successfully, "
    "and the metadata-only model has been trained on the real frozen split. The final research conclusion is not yet "
    "claimed because full image-only and multimodal training requires a suitable GPU or a long approved CPU compute window."
)
add_table(doc, ["Area", "Verified state"], [
    ["Data", "10,015 images matched to 10,015 metadata rows; 7,470 lesions; no missing, orphan or duplicate image IDs"],
    ["Split", "Frozen lesion-level train/validation/test split; zero lesion overlap; SHA-256 recorded"],
    ["Models", "Image-only, metadata-only and multimodal implementations complete; real metadata baseline trained"],
    ["Evaluation", "Macro F1, balanced accuracy, per-class recall, ROC-AUC where valid, predictions and confusion matrices"],
    ["Explainability", "Grad-CAM implemented and smoke-tested"],
    ["Application", "Streamlit health endpoint returned HTTP 200"],
    ["Quality", "Five unit tests passed; source and scripts compiled successfully"],
], [1.4, 5.7])

doc.add_heading("1. Approved research scope", level=1)
doc.add_paragraph(
    "The approved project compares image-only, metadata-only and image-plus-metadata models for seven-class skin lesion "
    "classification. The central question is whether patient metadata improves performance under the same leakage-aware "
    "evaluation protocol, and whether any gain remains when metadata is incomplete and the classes are imbalanced."
)
doc.add_heading("Research question", level=2)
doc.add_paragraph(
    "Under a lesion-grouped split, how do image-only, metadata-only and multimodal models compare on macro F1 and "
    "class-level recall, and how robust is the multimodal model when age, sex or lesion location is missing?"
)
doc.add_heading("Contribution boundary", level=2)
doc.add_paragraph(
    "The contribution is a reproducible comparison and failure analysis. It is not a claim that combining images and "
    "metadata is new, and it is not a clinical diagnostic system. Prior work already demonstrates multiple forms of multimodal fusion."
)

doc.add_heading("2. Dataset provenance and audit", level=1)
p = doc.add_paragraph("HAM10000 was obtained from the official ")
add_hyperlink(p, "Harvard Dataverse record", "https://doi.org/10.7910/DVN/DBW86T")
p.add_run(". The dataset descriptor reports 10,015 dermoscopic images covering seven common diagnostic categories; see the ")
add_hyperlink(p, "Scientific Data article", "https://doi.org/10.1038/sdata.2018.161")
p.add_run(".")
add_table(doc, ["Class code", "Meaning", "Images"], [
    ["akiec", "Actinic keratoses / intraepithelial carcinoma", "327"],
    ["bcc", "Basal cell carcinoma", "514"],
    ["bkl", "Benign keratosis-like lesions", "1,099"],
    ["df", "Dermatofibroma", "115"],
    ["mel", "Melanoma", "1,113"],
    ["nv", "Melanocytic nevi", "6,705"],
    ["vasc", "Vascular lesions", "142"],
], [1.1, 4.5, 1.1])
doc.add_paragraph(
    "The audit found 57 missing ages, while sex and localization were complete. These missing ages are retained and handled "
    "by the training-only preprocessing pipeline; they are not silently removed. The severe class imbalance means overall "
    "accuracy cannot be the primary selection measure."
)

doc.add_heading("3. Leakage-safe split", level=1)
doc.add_paragraph(
    "HAM10000 can contain more than one image of the same lesion. Splitting individual images could place closely related "
    "images in both training and testing. The project therefore groups by lesion_id before stratification and saves the "
    "assignment files for every experiment."
)
add_table(doc, ["Split", "Images", "Unique lesions", "Purpose"], [
    ["Train", "6,981", "5,229", "Fit model and preprocessing"],
    ["Validation", "1,541", "1,120", "Early stopping and model selection"],
    ["Test", "1,493", "1,121", "One final held-out evaluation"],
], [1.2, 1.1, 1.3, 3.4])
doc.add_paragraph(
    "All three pairwise lesion-overlap checks returned zero. The SHA-256 fingerprint of all_splits.csv is "
    "8963e7a72d6f5d9a066acbe9fd261e5f3d3ea13c51d65877ba2994a55688de3b. This split must remain unchanged "
    "throughout the primary comparison."
)

doc.add_heading("4. Implemented system", level=1)
add_table(doc, ["Component", "Implementation"], [
    ["Image-only model", "EfficientNet-B0 feature extractor with a seven-class classifier"],
    ["Metadata-only model", "Training-fitted age imputation/scaling and one-hot categorical encoding followed by an MLP"],
    ["Multimodal model", "EfficientNet image embedding concatenated with the metadata embedding before classification"],
    ["Imbalance handling", "Optional balanced class weights or focal loss"],
    ["Missing metadata", "Explicit missing indicators plus controlled masking during robustness evaluation"],
    ["Explainability", "Grad-CAM overlays for image and multimodal checkpoints"],
    ["Demo", "Streamlit upload form with metadata fields, probability display and research-use warning"],
], [1.6, 5.5])
doc.add_paragraph(
    "The metadata preprocessor is fitted only on training records and saved with each relevant checkpoint. Image augmentation "
    "is applied only in the training loader. Every evaluation writes metrics, per-sample predictions and a confusion matrix."
)

doc.add_heading("5. Verified results", level=1)
doc.add_heading("Synthetic engineering checks", level=2)
doc.add_paragraph(
    "A synthetic dataset was used only to prove that data loading, preprocessing, training, evaluation, inference and Grad-CAM "
    "work together. Its model scores are not research results. All three model paths completed and produced checkpoints."
)
doc.add_heading("Real HAM10000 metadata-only baseline", level=2)
add_table(doc, ["Metric", "Held-out test result"], [
    ["Accuracy", "0.4186"],
    ["Balanced accuracy", "0.3061"],
    ["Macro F1", "0.2193"],
], [3.2, 3.2])
doc.add_paragraph(
    "This baseline used balanced class weights and early stopped after epoch 12. It establishes how much predictive signal is "
    "available from age, sex and anatomical location alone. It must not be compared with published numbers as if the protocols were identical."
)
figure = ROOT / "artifacts" / "figures" / "confusion_matrix_metadata_missing_0.00.png"
if figure.exists():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(figure), width=Inches(5.4))
    cap = doc.add_paragraph("Figure 1. Confusion matrix for the held-out metadata-only baseline.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True

doc.add_heading("6. Experiments still required", level=1)
doc.add_paragraph(
    "The software is complete, but the scientific comparison is incomplete until the following runs use the same frozen split. "
    "A CUDA-capable GPU is strongly recommended because full EfficientNet training on this CPU-only machine would be slow."
)
add_table(doc, ["ID", "Experiment", "Required output"], [
    ["E04", "Image-only EfficientNet-B0", "Macro F1, per-class recall, balanced accuracy, confusion matrix"],
    ["E06", "Multimodal concatenation model", "Same metrics under the identical split"],
    ["E07-E09", "25%, 50% and 75% metadata masking", "Change in macro F1 and affected classes"],
    ["E10", "Balanced weights versus focal loss", "Minority-class recall and macro F1"],
    ["E11", "Multiple random seeds", "Mean, standard deviation and confidence interval"],
    ["E12", "Grad-CAM failure review", "Representative correct and incorrect cases with limitations"],
], [0.8, 3.2, 3.0])

doc.add_heading("7. Reproduction commands", level=1)
doc.add_paragraph(f"Run commands from {ROOT} after activating the virtual environment.")
add_command(doc, r".\.venv\Scripts\Activate.ps1")
add_command(doc, r"python scripts\audit_dataset.py --config configs\default.yaml")
add_command(doc, r"python scripts\create_splits.py --config configs\default.yaml")
add_command(doc, r"python scripts\train_model.py --config configs\default.yaml --model image --class-weighting balanced")
add_command(doc, r"python scripts\train_model.py --config configs\default.yaml --model metadata --class-weighting balanced")
add_command(doc, r"python scripts\train_model.py --config configs\default.yaml --model multimodal --class-weighting balanced")
add_command(doc, r"python scripts\evaluate_model.py --config configs\default.yaml --model multimodal --missingness-sweep")
add_command(doc, r"python -m streamlit run app\streamlit_app.py")
add_command(doc, r"python -m pytest -q")

doc.add_heading("8. Deliverable map", level=1)
add_table(doc, ["Location", "Purpose"], [
    ["README.md", "Start here: scope, quick start and current verified state"],
    ["configs/", "Default and smoke-test settings"],
    ["src/skin_lesion_ai/", "Reusable data, model, training, evaluation, inference and explanation modules"],
    ["scripts/", "Dataset, split, training and evaluation entry points"],
    ["app/streamlit_app.py", "Demonstration application"],
    ["data/processed/splits/", "Frozen comparison split and fingerprint manifest"],
    ["artifacts/", "Checkpoints, metrics, predictions, figures and logs"],
    ["docs/Project_Research_Experiment_Tracker.xlsx", "Literature, experiments, actions and run register"],
    ["tests/", "Automated unit tests"],
], [2.6, 4.4])

doc.add_heading("9. Review and safety notes", level=1)
add_bullets(doc, [
    "Do not describe the application as a diagnostic tool or use it for patient decisions.",
    "Do not change the frozen split between compared models.",
    "Do not select a model using test data; use validation data and evaluate the test set only at the end.",
    "Do not report synthetic smoke metrics as project performance.",
    "Report class-level behaviour and uncertainty, not overall accuracy alone.",
    "State that dataset composition and skin-tone representation limit generalization.",
    "Keep the report conclusion provisional until image-only and multimodal runs are complete.",
])

doc.add_heading("10. Literature anchors", level=1)
references = [
    ("Tschandl, Rosendahl and Kittler (2018), HAM10000 dataset descriptor", "https://doi.org/10.1038/sdata.2018.161"),
    ("Yap, Yolland and Tschandl (2018), multimodal skin lesion classification", "https://doi.org/10.1111/exd.13777"),
    ("Tang et al. (2021), FusionM4Net", "https://doi.org/10.1016/j.media.2021.102307"),
    ("Dong et al. (2022), dermoscopy with clinical metadata", "https://doi.org/10.1016/j.compbiomed.2022.106321"),
    ("Comparative multimodal analysis on HAM10000 (2025)", "https://doi.org/10.3389/frai.2025.1608837"),
    ("Adaptive class rebalancing and metadata fusion (2026)", "https://doi.org/10.3389/fmed.2026.1841617"),
]
for label, url in references:
    p = doc.add_paragraph(style="List Bullet")
    add_hyperlink(p, label, url)

doc.add_paragraph()
closing = doc.add_paragraph()
closing.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = closing.add_run("End of maintained handoff report")
run.italic = True

doc.save(OUT)
print(OUT)
