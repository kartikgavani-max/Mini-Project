import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const outputDir = path.join(root, "docs");
const renderDir = path.join(root, "artifacts", "tracker_previews");
await fs.mkdir(outputDir, { recursive: true });
await fs.mkdir(renderDir, { recursive: true });

const wb = Workbook.create();
const overview = wb.worksheets.add("Overview");
const literature = wb.worksheets.add("Literature");
const experiments = wb.worksheets.add("Experiments");
const actions = wb.worksheets.add("Actions");
const runs = wb.worksheets.add("Runs");

const navy = "#17365D";
const blue = "#D9EAF7";
const green = "#E2F0D9";
const amber = "#FFF2CC";
const red = "#F4CCCC";
const gray = "#E7E6E6";
const white = "#FFFFFF";
const font = "Aptos";

function tableStyle(sheet, headerRange, bodyRange) {
  sheet.getRange(headerRange).format = {
    fill: navy,
    font: { name: font, size: 10, bold: true, color: white },
    wrapText: true,
    verticalAlignment: "center",
  };
  sheet.getRange(headerRange).format.rowHeight = 32;
  sheet.getRange(bodyRange).format = {
    font: { name: font, size: 10, color: "#222222" },
    verticalAlignment: "top",
    wrapText: true,
  };
  sheet.getRange(`${headerRange.split(":")[0]}:${bodyRange.split(":")[1]}`).format.borders = {
    preset: "all", style: "thin", color: "#D9E2F3"
  };
  sheet.freezePanes.freezeRows(1);
  sheet.showGridLines = false;
}

// Overview: decision and status dashboard.
overview.getRange("A1:H1").merge();
overview.getRange("A1").values = [["Multimodal Skin Lesion Classification — Project Control Centre"]];
overview.getRange("A1:H1").format = {
  fill: navy,
  font: { name: font, size: 18, bold: true, color: white },
  horizontalAlignment: "center",
  verticalAlignment: "center",
};
overview.getRange("A1:H1").format.rowHeight = 36;
overview.getRange("A3:B10").values = [
  ["Approved project", "Multimodal Skin Lesion Classification Using Dermoscopic Images and Patient Metadata"],
  ["Primary research question", "Under a leakage-aware lesion-grouped split, how do image-only, metadata-only and multimodal models compare, and how robust is the multimodal model to missing metadata and class imbalance?"],
  ["Dataset", "HAM10000 — 10,015 dermoscopic images, seven diagnostic categories"],
  ["Primary metric", "Macro F1-score; report per-class recall, balanced accuracy, ROC-AUC (when valid) and confusion matrix"],
  ["Split rule", "Group by lesion_id before stratification; never allow images of one lesion across train/validation/test"],
  ["Safety boundary", "Educational research prototype only; not a clinical diagnostic device"],
  ["Project folder", "E:\\Multimodal_Skin_Lesion_Project"],
  ["Last tracker update", new Date("2026-12-05T00:00:00")],
];
overview.getRange("A3:A10").format = { fill: blue, font: { name: font, bold: true, color: navy }, wrapText: true };
overview.getRange("B3:B10").format = { font: { name: font, size: 10 }, wrapText: true, verticalAlignment: "top" };
overview.getRange("A3:B10").format.borders = { preset: "all", style: "thin", color: "#B4C6E7" };
overview.getRange("B10").format.numberFormat = "yyyy-mm-dd";
overview.getRange("D3:E3").values = [["Control metric", "Current value"]];
overview.getRange("D4:D10").values = [["Literature records"], ["Papers fully read"], ["Experiments completed"], ["Experiments pending"], ["Actions completed"], ["Open actions"], ["Recorded runs"]];
overview.getRange("E4:E10").formulas = [
  ["=COUNTA(Literature!A2:A200)"],
  ["=COUNTIF(Literature!K2:K200,\"Fully read\")"],
  ["=COUNTIF(Experiments!G2:G100,\"Complete\")"],
  ["=COUNTIF(Experiments!G2:G100,\"Planned\")+COUNTIF(Experiments!G2:G100,\"Blocked\")"],
  ["=COUNTIF(Actions!F2:F200,\"Complete\")"],
  ["=COUNTIF(Actions!F2:F200,\"Not started\")+COUNTIF(Actions!F2:F200,\"In progress\")+COUNTIF(Actions!F2:F200,\"Blocked\")"],
  ["=COUNTA(Runs!A2:A200)"],
];
overview.getRange("D3:E3").format = { fill: navy, font: { name: font, bold: true, color: white } };
overview.getRange("D4:D10").format = { fill: gray, font: { name: font, bold: true } };
overview.getRange("D3:E10").format.borders = { preset: "all", style: "thin", color: "#B4C6E7" };
overview.getRange("D12:E12").values = [["Milestone", "Evidence / next gate"]];
overview.getRange("D13:E18").values = [
  ["Repository scaffold", "Complete — code, configs, scripts, tests and app created"],
  ["Synthetic end-to-end validation", "Complete — all three model paths and Grad-CAM passed"],
  ["Official dataset", "Complete — 10,015 images matched; no missing, orphan or duplicate image IDs"],
  ["Full experiments", "Metadata baseline complete; image-only and multimodal training need a GPU/compute window"],
  ["Robustness and explanation", "Run missingness sweep and Grad-CAM failure-case review"],
  ["Final review package", "Replace result placeholders only after real held-out test results exist"],
];
overview.getRange("D12:E12").format = { fill: navy, font: { name: font, bold: true, color: white } };
overview.getRange("D13:D18").format = { fill: blue, font: { name: font, bold: true } };
overview.getRange("D12:E18").format.wrapText = true;
overview.getRange("D12:E18").format.borders = { preset: "all", style: "thin", color: "#B4C6E7" };
overview.getRange("A12:B12").values = [["Decision rule", "Interpretation"]];
overview.getRange("A13:B16").values = [
  ["Multimodal macro F1 > image-only", "Report improvement with confidence intervals/seeds; do not overclaim clinical value"],
  ["No reliable improvement", "Report the negative result and analyze class-level or metadata-dependent effects"],
  ["Performance collapses with missing metadata", "Treat robustness as the main finding and recommend explicit missingness handling"],
  ["Data leakage or split violation detected", "Invalidate affected results, repair the split and rerun all compared models"],
];
overview.getRange("A12:B12").format = { fill: navy, font: { name: font, bold: true, color: white } };
overview.getRange("A13:A16").format = { fill: amber, font: { name: font, bold: true } };
overview.getRange("A12:B16").format.wrapText = true;
overview.getRange("A12:B16").format.borders = { preset: "all", style: "thin", color: "#B4C6E7" };
overview.getRange("A1:H18").format.font.name = font;
overview.getRange("A:A").format.columnWidth = 26;
overview.getRange("B:B").format.columnWidth = 66;
overview.getRange("C:C").format.columnWidth = 3;
overview.getRange("D:D").format.columnWidth = 28;
overview.getRange("E:E").format.columnWidth = 54;
overview.getRange("F:H").format.columnWidth = 3;
overview.freezePanes.freezeRows(1);
overview.showGridLines = false;

const litRows = [
  ["L01", 2018, "The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions", "Tschandl; Rosendahl; Kittler", "Scientific Data", "10.1038/sdata.2018.161", "HAM10000", "Dermoscopic images + metadata", "Dataset basis; 10,015 images and seven classes", "Use official labels; group by lesion_id", "Abstract checked", "High", "https://www.nature.com/articles/sdata2018161"],
  ["L02", 2018, "Multimodal skin lesion classification using deep learning", "Yap; Yolland; Tschandl", "Experimental Dermatology", "10.1111/exd.13777", "Private multimodal cohort", "Dermoscopy + macroscopic image + metadata", "Late fusion can help, but metadata contribution may be small", "Motivates controlled unimodal vs multimodal ablation", "Abstract checked", "High", "https://onlinelibrary.wiley.com/doi/10.1111/exd.13777"],
  ["L03", 2021, "FusionM4Net: A multi-stage multi-modal learning algorithm for multi-label skin lesion classification", "Tang et al.", "Medical Image Analysis", "10.1016/j.media.2021.102307", "Seven-point checklist", "Clinical + dermoscopic images + metadata", "Two-stage feature- and decision-level fusion", "Shows fusion architecture is not itself novel", "Abstract checked", "High", "https://pubmed.ncbi.nlm.nih.gov/34861602/"],
  ["L04", 2022, "Learning from dermoscopic images in association with clinical metadata for skin lesion segmentation and classification", "Dong et al.", "Computers in Biology and Medicine", "10.1016/j.compbiomed.2022.106321", "ISIC 2019+2020", "Dermoscopy + clinical metadata", "Cross-modality collaborative feature exploration", "Closest method family; compare scope and evaluation carefully", "Abstract checked", "High", "https://pubmed.ncbi.nlm.nih.gov/36463792/"],
  ["L05", 2024, "ISAFusionNet: Involution and soft attention based deep multi-modal fusion network for multi-label skin lesion classification", "Not yet extracted", "Computers & Electrical Engineering", "10.1016/j.compeleceng.2024.109966", "To verify in full text", "Multiple images/modalities", "Hybrid soft-attention fusion", "Read for architecture comparison, not direct HAM10000 claim", "To read", "Medium", "https://www.sciencedirect.com/science/article/pii/S0045790624008917"],
  ["L06", 2025, "Comparative analysis of multimodal architectures for effective skin lesion detection using clinical and image data", "Not yet extracted", "Frontiers in Artificial Intelligence", "10.3389/frai.2025.1608837", "HAM10000", "Dermoscopy + age/sex/site", "Compares multimodal configurations on HAM10000", "Very close study; inspect split protocol and leakage risk", "Abstract checked", "High", "https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1608837/full"],
  ["L07", 2025, "Fusion of metadata and dermoscopic images for melanoma detection: Deep learning and feature importance analysis", "Ahmad; Ahmed; Chehri; Jeon", "Information Fusion", "10.1016/j.inffus.2025.103304", "SIIM-ISIC", "Dermoscopy + age/sex/site", "Feature-level fusion and feature importance", "Supports failure/importance analysis; binary task differs", "Abstract checked", "High", "https://www.sciencedirect.com/science/article/pii/S156625352500377X"],
  ["L08", 2026, "Adaptive class rebalancing and spatial-aware metadata fusion for long-tailed skin lesion classification", "Ma; Han; Liu", "Frontiers in Medicine", "10.3389/fmed.2026.1841617", "To confirm", "Image + clinical metadata", "Jointly addresses imbalance and fusion", "Directly informs class-weight/focal-loss comparison", "Abstract checked", "High", "https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2026.1841617/full"],
  ["L09", 2026, "Multimodal classification of skin lesions based on lightweight gated low-rank hyper-fusion network", "Not yet extracted", "Frontiers in Digital Health", "10.3389/fdgth.2026.1947161", "HAM10000", "Dermoscopy + age/sex/site", "Lightweight gated fusion and interpretability", "Recent closest paper; verify patient/lesion grouping in full", "Abstract checked", "High", "https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2026.1947161/full"],
  ["L10", 2026, "TabFusion: Lightweight early fusion of tabular and image data with graph-convolutional neural networks for skin cancer detection", "Not yet extracted", "Knowledge-Based Systems", "Verify from publisher", "To confirm", "Clinical image + metadata", "Early fusion with lightweight graph components", "Use only after full-text bibliographic verification", "To read", "Medium", "https://www.sciencedirect.com/science/article/pii/S0950705126009196"],
  ["L11", 2024, "Self-contrastive Feature Guidance Based Multidimensional Collaborative Network of metadata and image features for skin disease classification", "Not yet extracted", "Pattern Recognition", "Verify from publisher", "PAD-UFES-20", "Clinical image + rich metadata", "Self-contrastive multimodal collaboration", "Relevant for modality interaction; dataset differs", "To read", "Medium", "https://www.sciencedirect.com/science/article/pii/S003132032400493X"],
  ["L12", 2024, "A Unified Multi-Task Learning Model with Joint Reverse Optimization for Simultaneous Skin Lesion Segmentation and Diagnosis", "Al-Masni et al.", "Bioengineering", "10.3390/bioengineering11111173", "ISIC 2016; PH2", "Dermoscopic images", "Multi-task classification and segmentation", "Supporting context only; not a metadata-fusion baseline", "Abstract checked", "Low", "https://pubmed.ncbi.nlm.nih.gov/39593832/"],
];
literature.getRange("A1:M1").values = [["ID", "Year", "Title", "Authors", "Venue", "DOI", "Dataset", "Modalities", "Main contribution", "Relevance / gap note", "Reading status", "Priority", "Source URL"]];
literature.getRange(`A2:M${litRows.length + 1}`).values = litRows;
tableStyle(literature, "A1:M1", `A2:M${litRows.length + 1}`);
literature.getRange("B2:B200").format.numberFormat = "0";
literature.getRange("K2:K200").dataValidation = { rule: { type: "list", values: ["To read", "Abstract checked", "Fully read"] } };
literature.getRange("L2:L200").dataValidation = { rule: { type: "list", values: ["High", "Medium", "Low"] } };
literature.getRange("M2:M200").format.font = { name: font, color: "#0563C1", underline: "single" };
const litWidths = [9,8,54,26,28,28,22,30,46,48,18,12,56];
litWidths.forEach((w, i) => literature.getRangeByIndexes(0, i, litRows.length + 1, 1).format.columnWidth = w);
literature.getRange(`A2:M${litRows.length + 1}`).format.rowHeight = 58;

const experimentRows = [
  ["E01", "Synthetic smoke — metadata-only", "metadata", "configs/smoke.yaml", 42, 1, "Complete", "Pipeline integrity only", "artifacts/checkpoints/metadata_smoke.pt", "Not a scientific result"],
  ["E02", "Synthetic smoke — image-only", "image", "configs/smoke.yaml", 42, 1, "Complete", "Pipeline integrity only", "artifacts/checkpoints/image_smoke.pt", "Not a scientific result"],
  ["E03", "Synthetic smoke — multimodal", "multimodal", "configs/smoke.yaml", 42, 1, "Complete", "Pipeline integrity only", "artifacts/checkpoints/multimodal_smoke.pt", "Not a scientific result"],
  ["E04", "HAM10000 image-only baseline", "image", "configs/default.yaml", 42, 25, "Planned", "Macro F1 + per-class recall", "TBD", "Use GPU; frozen split is ready"],
  ["E05", "HAM10000 metadata-only baseline", "metadata", "configs/default.yaml", 42, 12, "Complete", "Test macro F1 0.2193", "artifacts/checkpoints/best_metadata.pt", "Balanced class weights; early stopped at epoch 12"],
  ["E06", "HAM10000 multimodal concat", "multimodal", "configs/default.yaml", 42, 25, "Planned", "Macro F1 + per-class recall", "TBD", "Primary comparison; use GPU"],
  ["E07", "Missing metadata — 25%", "multimodal", "configs/default.yaml", 42, 0, "Planned", "Delta macro F1", "TBD", "Evaluate without retraining first"],
  ["E08", "Missing metadata — 50%", "multimodal", "configs/default.yaml", 42, 0, "Planned", "Delta macro F1", "TBD", "Evaluate without retraining first"],
  ["E09", "Missing metadata — 75%", "multimodal", "configs/default.yaml", 42, 0, "Planned", "Delta macro F1", "TBD", "Evaluate without retraining first"],
  ["E10", "Class imbalance strategy comparison", "multimodal", "configs/default.yaml", 42, 25, "Planned", "Macro F1; minority recall", "TBD", "Compare class weights and focal loss"],
];
experiments.getRange("A1:J1").values = [["ID", "Experiment", "Model", "Config", "Seed", "Epochs", "Status", "Primary output", "Checkpoint / evidence", "Notes"]];
experiments.getRange(`A2:J${experimentRows.length + 1}`).values = experimentRows;
tableStyle(experiments, "A1:J1", `A2:J${experimentRows.length + 1}`);
experiments.getRange("G2:G100").dataValidation = { rule: { type: "list", values: ["Planned", "Running", "Complete", "Blocked"] } };
experiments.getRange("A:A").format.columnWidth = 9;
experiments.getRange("B:B").format.columnWidth = 38;
experiments.getRange("C:C").format.columnWidth = 15;
experiments.getRange("D:D").format.columnWidth = 23;
experiments.getRange("E:F").format.columnWidth = 10;
experiments.getRange("G:G").format.columnWidth = 14;
experiments.getRange("H:H").format.columnWidth = 28;
experiments.getRange("I:I").format.columnWidth = 42;
experiments.getRange("J:J").format.columnWidth = 42;
experiments.getRange(`A2:J${experimentRows.length + 1}`).format.rowHeight = 44;

const actionRows = [
  ["A01", "Create reproducible repository structure", "Engineering", "Team", new Date("2026-12-05"), "Complete", "E:\\Multimodal_Skin_Lesion_Project", "Unit tests and smoke test"],
  ["A02", "Verify official HAM10000 file manifest", "Data", "Data lead", new Date("2026-12-05"), "Complete", "2.58 GiB official manifest", "Harvard Dataverse DOI verified"],
  ["A03", "Download and audit official dataset", "Data", "Data lead", new Date("2026-12-05"), "Complete", "data/raw + dataset_audit.json", "10,015/10,015 images matched"],
  ["A04", "Create and freeze lesion-grouped splits", "Data", "Data lead", new Date("2026-12-05"), "Complete", "data/processed/splits", "Zero lesion overlap; SHA-256 recorded"],
  ["A05", "Read the five closest papers in full", "Research", "Literature lead", null, "Not started", "Literature sheet", "L02, L03, L04, L06, L09"],
  ["A06", "Train three primary baselines", "Modelling", "Model lead", null, "In progress", "E04-E06 checkpoints", "Metadata complete; image models need GPU"],
  ["A07", "Run missingness and imbalance experiments", "Evaluation", "Evaluation lead", null, "Blocked", "E07-E10 metrics", "Depends on E06"],
  ["A08", "Review Grad-CAM examples and failure cases", "Explainability", "Evaluation lead", null, "Blocked", "artifacts/figures", "Use correct and incorrect examples"],
  ["A09", "Prepare Review 1 slides and speaking notes", "Documentation", "Presentation lead", null, "Not started", "docs/review_1", "Use approved question and literature gap"],
  ["A10", "Prepare final report and demo", "Documentation", "Team", null, "Not started", "docs/final + Streamlit", "Only insert verified held-out metrics"],
];
actions.getRange("A1:H1").values = [["ID", "Action", "Workstream", "Owner", "Due date", "Status", "Evidence / output", "Acceptance criterion"]];
actions.getRange(`A2:H${actionRows.length + 1}`).values = actionRows;
tableStyle(actions, "A1:H1", `A2:H${actionRows.length + 1}`);
actions.getRange("E2:E200").format.numberFormat = "yyyy-mm-dd";
actions.getRange("F2:F200").dataValidation = { rule: { type: "list", values: ["Not started", "In progress", "Complete", "Blocked"] } };
actions.getRange("A:A").format.columnWidth = 9;
actions.getRange("B:B").format.columnWidth = 44;
actions.getRange("C:C").format.columnWidth = 18;
actions.getRange("D:D").format.columnWidth = 20;
actions.getRange("E:E").format.columnWidth = 14;
actions.getRange("F:F").format.columnWidth = 15;
actions.getRange("G:G").format.columnWidth = 42;
actions.getRange("H:H").format.columnWidth = 42;
actions.getRange(`A2:H${actionRows.length + 1}`).format.rowHeight = 44;

const runRows = [
  ["R001", new Date("2026-12-05T00:00:00"), "metadata", "synthetic_smoke", 42, "cpu", "Pass", "artifacts/checkpoints/metadata_smoke.pt", "One-epoch end-to-end pipeline validation"],
  ["R002", new Date("2026-12-05T00:00:00"), "image", "synthetic_smoke", 42, "cpu", "Pass", "artifacts/checkpoints/image_smoke.pt", "One-epoch end-to-end pipeline validation"],
  ["R003", new Date("2026-12-05T00:00:00"), "multimodal", "synthetic_smoke", 42, "cpu", "Pass", "artifacts/checkpoints/multimodal_smoke.pt", "One-epoch end-to-end pipeline validation"],
  ["R004", new Date("2026-12-05T00:00:00"), "multimodal_gradcam", "synthetic_smoke", 42, "cpu", "Pass", "artifacts/figures/smoke/gradcam_smoke.png", "Overlay generated; probability sum verified"],
  ["R005", new Date("2026-12-05T00:00:00"), "metadata", "HAM10000 frozen test", 42, "cpu", "Macro F1 0.2193", "artifacts/checkpoints/best_metadata.pt", "Balanced weights; early stopping at epoch 12"],
];
runs.getRange("A1:I1").values = [["Run ID", "Date", "Model", "Dataset", "Seed", "Device", "Result", "Artifact", "Notes"]];
runs.getRange(`A2:I${runRows.length + 1}`).values = runRows;
tableStyle(runs, "A1:I1", `A2:I${runRows.length + 1}`);
runs.getRange("B2:B200").format.numberFormat = "yyyy-mm-dd";
runs.getRange("A:A").format.columnWidth = 10;
runs.getRange("B:B").format.columnWidth = 14;
runs.getRange("C:C").format.columnWidth = 24;
runs.getRange("D:D").format.columnWidth = 20;
runs.getRange("E:E").format.columnWidth = 10;
runs.getRange("F:G").format.columnWidth = 12;
runs.getRange("H:H").format.columnWidth = 50;
runs.getRange("I:I").format.columnWidth = 46;
runs.getRange(`A2:I${runRows.length + 1}`).format.rowHeight = 40;

// Conditional status cues — labels remain explicit, so color is not the only encoding.
experiments.getRange("G2:G100").conditionalFormats.addCustom('=G2="Complete"', { fill: green, font: { color: "#006100" } });
actions.getRange("F2:F200").conditionalFormats.addCustom('=F2="Complete"', { fill: green, font: { color: "#006100" } });

wb.recalculate();

for (const name of ["Overview", "Literature", "Experiments", "Actions", "Runs"]) {
  const preview = await wb.render({ sheetName: name, autoCrop: "all", scale: 0.85, format: "png" });
  await fs.writeFile(path.join(renderDir, `${name.toLowerCase()}.png`), new Uint8Array(await preview.arrayBuffer()));
}

const inspect = await wb.inspect({ kind: "table", range: "Overview!A1:E18", include: "values,formulas", tableMaxRows: 20, tableMaxCols: 8 });
await fs.writeFile(path.join(renderDir, "overview_inspect.ndjson"), inspect.ndjson, "utf8");

const xlsx = await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(path.join(outputDir, "Project_Research_Experiment_Tracker.xlsx"));
console.log(`Created ${path.join(outputDir, "Project_Research_Experiment_Tracker.xlsx")}`);
