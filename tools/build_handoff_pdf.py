from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Project_Implementation_and_Handoff_Report.pdf"
NAVY = colors.HexColor("#17365D")
LIGHT_BLUE = colors.HexColor("#D9EAF7")
LIGHT_GRAY = colors.HexColor("#F2F2F2")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], fontName="Times-Bold", fontSize=18, leading=22, alignment=TA_CENTER, textColor=colors.black, spaceAfter=14))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Times-Bold", fontSize=15, leading=18, textColor=colors.black, spaceBefore=10, spaceAfter=7, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Times-Bold", fontSize=12, leading=15, textColor=colors.black, spaceBefore=7, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Times-Roman", fontSize=10.5, leading=14, spaceAfter=7))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontName="Times-Roman", fontSize=9, leading=11))
styles.add(ParagraphStyle(name="CodeX", parent=styles["BodyText"], fontName="Courier", fontSize=8.3, leading=11, leftIndent=8, rightIndent=8, borderColor=colors.HexColor("#D9E2F3"), borderWidth=0.5, borderPadding=5, backColor=colors.HexColor("#F3F6F9"), spaceAfter=5))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 9)
    canvas.drawString(0.8 * inch, 0.45 * inch, "Multimodal Skin Lesion Project")
    canvas.drawRightString(letter[0] - 0.8 * inch, 0.45 * inch, str(doc.page))
    canvas.restoreState()


def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def T(headers, rows, widths):
    data = [[P(str(h), "Small") for h in headers]] + [[P(str(v), "Small") for v in row] for row in rows]
    table = Table(data, colWidths=[w * inch for w in widths], repeatRows=1, hAlign="CENTER")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B4C6E7")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(2, len(data), 2):
        commands.append(("BACKGROUND", (0, i), (-1, i), LIGHT_GRAY))
    table.setStyle(TableStyle(commands))
    return table


story = []
story += [P("Multimodal Skin Lesion Classification<br/>Implementation and Handoff Report", "ReportTitle"), P("<b>Approved mini-project, maintained project record</b><br/>Prepared 5 December 2026", "Bodyx"), Spacer(1, 10)]
story += [P("Project state", "H1x"), P(f"The complete engineering workspace is available at {ROOT}. The official HAM10000 dataset has been downloaded, audited and split without lesion leakage. All software paths have passed synthetic end-to-end validation, the Streamlit application starts successfully, and the metadata-only model has been trained on the real frozen split. The final research conclusion is not yet claimed because full image-only and multimodal training requires a suitable GPU or a long approved CPU compute window.")]
story += [T(["Area", "Verified state"], [
    ["Data", "10,015 images matched to 10,015 metadata rows; 7,470 lesions; no missing, orphan or duplicate image IDs"],
    ["Split", "Frozen lesion-level train/validation/test split; zero lesion overlap; SHA-256 recorded"],
    ["Models", "Image-only, metadata-only and multimodal implementations complete; real metadata baseline trained"],
    ["Evaluation", "Macro F1, balanced accuracy, per-class recall, ROC-AUC where valid, predictions and confusion matrices"],
    ["Explainability", "Grad-CAM implemented and smoke-tested"],
    ["Application", "Streamlit health endpoint returned HTTP 200"],
    ["Quality", "Five unit tests passed; source and scripts compiled successfully"],
], [1.35, 5.6]), Spacer(1, 8)]

story += [P("1. Approved research scope", "H1x"), P("The approved project compares image-only, metadata-only and image-plus-metadata models for seven-class skin lesion classification. The central question is whether patient metadata improves performance under the same leakage-aware evaluation protocol, and whether any gain remains when metadata is incomplete and the classes are imbalanced."), P("Research question", "H2x"), P("Under a lesion-grouped split, how do image-only, metadata-only and multimodal models compare on macro F1 and class-level recall, and how robust is the multimodal model when age, sex or lesion location is missing?"), P("Contribution boundary", "H2x"), P("The contribution is a reproducible comparison and failure analysis. It is not a claim that combining images and metadata is new, and it is not a clinical diagnostic system. Prior work already demonstrates multiple forms of multimodal fusion.")]

story += [P("2. Dataset provenance and audit", "H1x"), P('HAM10000 was obtained from the official <link href="https://doi.org/10.7910/DVN/DBW86T" color="#0563C1">Harvard Dataverse record</link>. The dataset descriptor reports 10,015 dermoscopic images covering seven common diagnostic categories; see the <link href="https://doi.org/10.1038/sdata.2018.161" color="#0563C1">Scientific Data article</link>.')]
story += [T(["Class", "Meaning", "Images"], [
    ["akiec", "Actinic keratoses / intraepithelial carcinoma", "327"], ["bcc", "Basal cell carcinoma", "514"], ["bkl", "Benign keratosis-like lesions", "1,099"], ["df", "Dermatofibroma", "115"], ["mel", "Melanoma", "1,113"], ["nv", "Melanocytic nevi", "6,705"], ["vasc", "Vascular lesions", "142"],
], [0.85, 4.95, 1.15]), Spacer(1, 7), P("The audit found 57 missing ages, while sex and localization were complete. These missing ages are retained and handled by the training-only preprocessing pipeline; they are not silently removed. The severe class imbalance means overall accuracy cannot be the primary selection measure.")]

story += [P("3. Leakage-safe split", "H1x"), P("HAM10000 can contain more than one image of the same lesion. Splitting individual images could place closely related images in both training and testing. The project therefore groups by lesion_id before stratification and saves the assignment files for every experiment."), T(["Split", "Images", "Lesions", "Purpose"], [["Train", "6,981", "5,229", "Fit model and preprocessing"], ["Validation", "1,541", "1,120", "Early stopping and selection"], ["Test", "1,493", "1,121", "Final held-out evaluation"]], [1.0, 1.0, 1.0, 3.95]), Spacer(1, 7), P("All three pairwise lesion-overlap checks returned zero. The SHA-256 fingerprint of all_splits.csv is 8963e7a72d6f5d9a066acbe9fd261e5f3d3ea13c51d65877ba2994a55688de3b. This split must remain unchanged throughout the primary comparison.")]

story += [PageBreak(), P("4. Implemented system", "H1x"), T(["Component", "Implementation"], [
    ["Image-only model", "EfficientNet-B0 feature extractor with a seven-class classifier"],
    ["Metadata-only model", "Training-fitted age imputation/scaling and one-hot categorical encoding followed by an MLP"],
    ["Multimodal model", "EfficientNet image embedding concatenated with the metadata embedding before classification"],
    ["Imbalance handling", "Optional balanced class weights or focal loss"],
    ["Missing metadata", "Explicit missing indicators plus controlled masking during robustness evaluation"],
    ["Explainability", "Grad-CAM overlays for image and multimodal checkpoints"],
    ["Demo", "Streamlit upload form with metadata fields, probabilities and research-use warning"],
], [1.55, 5.4]), Spacer(1, 8), P("The metadata preprocessor is fitted only on training records and saved with each relevant checkpoint. Image augmentation is applied only in the training loader. Every evaluation writes metrics, per-sample predictions and a confusion matrix.")]

story += [P("5. Verified results", "H1x"), P("Synthetic engineering checks", "H2x"), P("A synthetic dataset was used only to prove that data loading, preprocessing, training, evaluation, inference and Grad-CAM work together. Its model scores are not research results. All three model paths completed and produced checkpoints."), P("Real HAM10000 metadata-only baseline", "H2x"), T(["Metric", "Held-out test result"], [["Accuracy", "0.4186"], ["Balanced accuracy", "0.3061"], ["Macro F1", "0.2193"]], [3.45, 3.45]), Spacer(1, 7), P("This baseline used balanced class weights and early stopped after epoch 12. It establishes how much predictive signal is available from age, sex and anatomical location alone. It must not be compared with published numbers as if the protocols were identical.")]
fig = ROOT / "artifacts" / "figures" / "confusion_matrix_metadata_missing_0.00.png"
if fig.exists():
    im = Image(str(fig), width=5.1 * inch, height=3.9 * inch)
    im.hAlign = "CENTER"
    story += [im, P("<i>Figure 1. Confusion matrix for the held-out metadata-only baseline.</i>", "Small")]

story += [PageBreak(), P("6. Experiments still required", "H1x"), P("The software is complete, but the scientific comparison is incomplete until the following runs use the same frozen split. A CUDA-capable GPU is strongly recommended because full EfficientNet training on this CPU-only machine would be slow."), T(["ID", "Experiment", "Required output"], [
    ["E04", "Image-only EfficientNet-B0", "Macro F1, per-class recall, balanced accuracy, confusion matrix"],
    ["E06", "Multimodal concatenation", "Same metrics under the identical split"],
    ["E07-E09", "25%, 50% and 75% metadata masking", "Change in macro F1 and affected classes"],
    ["E10", "Balanced weights versus focal loss", "Minority-class recall and macro F1"],
    ["E11", "Multiple random seeds", "Mean, standard deviation and confidence interval"],
    ["E12", "Grad-CAM failure review", "Representative correct and incorrect cases with limitations"],
], [0.8, 2.75, 3.4]), Spacer(1, 8)]

story += [P("7. Reproduction commands", "H1x"), P(f"Run commands from {ROOT} after activating the virtual environment.")]
for command in [
    r".\.venv\Scripts\Activate.ps1",
    r"python scripts\audit_dataset.py --config configs\default.yaml",
    r"python scripts\create_splits.py --config configs\default.yaml",
    r"python scripts\train_model.py --config configs\default.yaml --model image --class-weighting balanced",
    r"python scripts\train_model.py --config configs\default.yaml --model metadata --class-weighting balanced",
    r"python scripts\train_model.py --config configs\default.yaml --model multimodal --class-weighting balanced",
    r"python scripts\evaluate_model.py --config configs\default.yaml --model multimodal --missingness-sweep",
    r"python -m streamlit run app\streamlit_app.py",
    r"python -m pytest -q",
]:
    story.append(P(command, "CodeX"))

story += [PageBreak(), P("8. Deliverable map", "H1x"), T(["Location", "Purpose"], [
    ["README.md", "Scope, quick start and current verified state"], ["configs/", "Default and smoke-test settings"], ["src/skin_lesion_ai/", "Data, model, training, evaluation, inference and explanation modules"], ["scripts/", "Dataset, split, training and evaluation entry points"], ["app/streamlit_app.py", "Demonstration application"], ["data/processed/splits/", "Frozen comparison split and fingerprint manifest"], ["artifacts/", "Checkpoints, metrics, predictions, figures and logs"], ["docs/Project_Research_Experiment_Tracker.xlsx", "Literature, experiments, actions and run register"], ["tests/", "Automated unit tests"],
], [2.65, 4.3]), Spacer(1, 8)]

story += [P("9. Review and safety notes", "H1x")]
for item in [
    "Do not describe the application as a diagnostic tool or use it for patient decisions.",
    "Do not change the frozen split between compared models.",
    "Do not select a model using test data; use validation data and evaluate the test set only at the end.",
    "Do not report synthetic smoke metrics as project performance.",
    "Report class-level behaviour and uncertainty, not overall accuracy alone.",
    "State that dataset composition and skin-tone representation limit generalization.",
    "Keep the report conclusion provisional until image-only and multimodal runs are complete.",
]:
    story.append(P("- " + item))

story += [P("10. Literature anchors", "H1x")]
refs = [
    ("Tschandl, Rosendahl and Kittler (2018), HAM10000 dataset descriptor", "https://doi.org/10.1038/sdata.2018.161"),
    ("Yap, Yolland and Tschandl (2018), multimodal skin lesion classification", "https://doi.org/10.1111/exd.13777"),
    ("Tang et al. (2021), FusionM4Net", "https://doi.org/10.1016/j.media.2021.102307"),
    ("Dong et al. (2022), dermoscopy with clinical metadata", "https://doi.org/10.1016/j.compbiomed.2022.106321"),
    ("Comparative multimodal analysis on HAM10000 (2025)", "https://doi.org/10.3389/frai.2025.1608837"),
    ("Adaptive class rebalancing and metadata fusion (2026)", "https://doi.org/10.3389/fmed.2026.1841617"),
]
for label, url in refs:
    story.append(P(f'- <link href="{url}" color="#0563C1">{label}</link>'))
story += [Spacer(1, 10), P("<i>End of maintained handoff report</i>", "Small")]

doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch, topMargin=0.7 * inch, bottomMargin=0.7 * inch, title="Multimodal Skin Lesion Classification - Implementation and Handoff Report", author="Project Team")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
