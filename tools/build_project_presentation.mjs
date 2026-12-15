import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
const { Presentation, PresentationFile } = await import(pathToFileURL("C:/Users/kartik/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs").href);
const {
  makeSpeakerNotesParagraphs,
  resolvePresentationFont,
  applyPresentationChartFont,
  finalizePresentation,
} = await import(pathToFileURL("C:/Users/kartik/.codex/plugins/cache/openai-primary-runtime/presentations/26.1208.11412/skills/Presentations/container_tools/artifact_tool_utils.mjs").href);

const workspaceDir = "D:/Multimodal_Skin_Lesion_Project";
const buildDir = path.join(workspaceDir, ".ppt-build");
const outputDir = path.join(workspaceDir, "artifacts", "presentations");
const finalPath = path.join(outputDir, "Multimodal_Skin_Lesion_Project_v3.pptx");
const candidatePath = path.join(buildDir, "candidate.pptx");
const font = resolvePresentationFont({ availableFonts: ["Arial"] });

const C = {
  navy: "#11253D",
  blue: "#2D6CDF",
  teal: "#22A6A1",
  coral: "#E86A5B",
  gold: "#F2B84B",
  ink: "#17324D",
  muted: "#5E7185",
  pale: "#F4F7FA",
  line: "#D9E2EC",
  white: "#FFFFFF",
  red: "#C94242",
};

const pos = (left, top, width, height) => ({ left, top, width, height });
const lineNone = { style: "solid", fill: "none", width: 0 };

function addText(slide, text, p, style = {}, name = undefined) {
  const shape = slide.shapes.add({
    ...(name ? { name } : {}), geometry: "textbox", position: p, fill: "none", line: lineNone,
  });
  shape.text = text;
  shape.text.style = { fontFamily: font, color: C.ink, fontSize: "18pt", ...style };
  return shape;
}

function addBox(slide, p, fill, radius = 0) {
  return slide.shapes.add({
    geometry: radius ? "roundRect" : "rect", position: p, fill, line: { style: "solid", fill, width: 0 },
  });
}

function addRule(slide, y, x = 72, w = 1136, color = C.line) {
  slide.shapes.add({ geometry: "line", position: { left: x, top: y, width: w, height: 0 }, line: { style: "solid", fill: color, width: 1.5 } });
}

function addFooter(slide, source, n) {
  addRule(slide, 682, 72, 1136, C.line);
  addText(slide, source, pos(72, 688, 990, 18), { fontSize: "9pt", color: C.muted, italic: true });
  addText(slide, String(n), pos(1180, 686, 28, 20), { fontSize: "10pt", color: C.muted, align: "right" });
}

function addTitle(slide, title, subtitle, n, source) {
  addText(slide, title, pos(72, 44, 1136, 44), { fontSize: "29pt", bold: true, color: C.navy }, "Title");
  if (subtitle) addText(slide, subtitle, pos(72, 92, 1136, 34), { fontSize: "15pt", color: C.muted }, "Subtitle");
  addFooter(slide, source, n);
}

function addNotes(slide, cues, sources) {
  slide.speakerNotes.text = makeSpeakerNotesParagraphs({ cues, sources });
}

async function imageBlob(file) {
  const bytes = await fs.readFile(file);
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
}

async function addImage(slide, file, p, alt = "Project visual") {
  slide.images.add({ blob: await imageBlob(file), contentType: "image/png", alt, fit: "contain", position: p });
}

function addMetric(slide, value, label, x, y, color = C.blue) {
  addText(slide, value, pos(x, y, 180, 48), { fontSize: "30pt", bold: true, color });
  addText(slide, label, pos(x, y + 50, 180, 44), { fontSize: "13pt", color: C.muted });
}

function addBarChart(slide, data, p) {
  const max = 0.8;
  addRule(slide, p.top + p.height - 42, p.left + 42, p.width - 60, C.muted);
  addRule(slide, p.top + 12, p.left + 42, 0, C.muted);
  data.forEach((d, i) => {
    const bw = 105;
    const gap = 82;
    const h = (d.value / max) * (p.height - 80);
    const x = p.left + 95 + i * (bw + gap);
    const y = p.top + p.height - 42 - h;
    addBox(slide, pos(x, y, bw, h), d.color);
    addText(slide, d.value.toFixed(4), pos(x - 12, y - 30, bw + 24, 22), { fontSize: "12pt", bold: true, color: C.ink, align: "center" });
    addText(slide, d.label, pos(x - 25, p.top + p.height - 28, bw + 50, 22), { fontSize: "13pt", color: C.ink, align: "center" });
  });
  addText(slide, "0.0", pos(p.left, p.top + p.height - 54, 35, 18), { fontSize: "10pt", color: C.muted, align: "right" });
  addText(slide, "0.8", pos(p.left, p.top + 4, 35, 18), { fontSize: "10pt", color: C.muted, align: "right" });
}

function addLineChart(slide, series, p) {
  const max = 0.7, min = 0, plotLeft = p.left + 52, plotTop = p.top + 18, plotW = p.width - 82, plotH = p.height - 78;
  for (let j = 0; j <= 7; j++) {
    const y = plotTop + plotH - (j / 7) * plotH;
    addRule(slide, y, plotLeft, plotW, j === 0 ? C.muted : C.line);
    addText(slide, (j / 10).toFixed(1), pos(p.left, y - 8, 42, 18), { fontSize: "10pt", color: C.muted, align: "right" });
  }
  ["0%", "10%", "20%", "30%"].forEach((label, i) => addText(slide, label, pos(plotLeft + i * (plotW / 3) - 18, plotTop + plotH + 12, 36, 20), { fontSize: "12pt", color: C.ink, align: "center" }));
  series.forEach((ser) => {
    const pts = ser.values.map((v, i) => ({ x: plotLeft + i * (plotW / 3), y: plotTop + plotH - (v / max) * plotH }));
    pts.forEach((pt, i) => {
      slide.shapes.add({ geometry: "ellipse", position: pos(pt.x - 6, pt.y - 6, 12, 12), fill: ser.color, line: { style: "solid", fill: C.white, width: 1 } });
      if (i < pts.length - 1) slide.shapes.add({ geometry: "line", position: { left: pt.x, top: pt.y, width: pts[i + 1].x - pt.x, height: pts[i + 1].y - pt.y }, line: { style: "solid", fill: ser.color, width: 3 } });
    });
    addBox(slide, pos(p.left + p.width - 130, plotTop + series.indexOf(ser) * 28, 12, 12), ser.color);
    addText(slide, ser.name, pos(p.left + p.width - 108, plotTop - 3 + series.indexOf(ser) * 28, 105, 18), { fontSize: "11pt", color: C.ink });
  });
}

async function build() {
  await fs.mkdir(buildDir, { recursive: true });
  await fs.mkdir(outputDir, { recursive: true });
  const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });

  // 1 Cover
  {
    const s = presentation.slides.add();
    s.background.fill = C.navy;
    addBox(s, pos(0, 0, 650, 720), C.navy);
    await addImage(s, path.join(workspaceDir, "artifacts/figures/real_gradcam/correct_ISIC_0029081_mel_as_mel.png"), pos(650, 0, 630, 720), "Grad-CAM overlay on a dermoscopic lesion image");
    addBox(s, pos(650, 0, 630, 720), "#11253D66");
    addText(s, "MINI-PROJECT PRESENTATION", pos(72, 86, 500, 24), { fontSize: "13pt", bold: true, color: C.gold, charSpacing: 1.5 });
    addText(s, "Multimodal Skin Lesion Classification", pos(72, 145, 520, 150), { fontSize: "36pt", bold: true, color: C.white });
    addText(s, "Comparing dermoscopic images, clinical metadata, and explainable AI on HAM10000", pos(72, 330, 500, 82), { fontSize: "19pt", color: "#D9E6F2" });
    addText(s, "Educational research prototype • not clinically validated", pos(72, 600, 510, 26), { fontSize: "13pt", italic: true, color: "#C9D8E6" });
    addText(s, "2026", pos(72, 642, 100, 22), { fontSize: "12pt", color: C.gold });
    addNotes(s, ["Introduce the project as a controlled comparison of three model inputs."], ["Source: docs/FINAL_REPORT.md; visual: artifacts/figures/real_gradcam/correct_ISIC_0029081_mel_as_mel.png"]);
  }

  // 2 Scope
  {
    const s = presentation.slides.add();
    s.background.fill = C.white;
    addTitle(s, "The project tests whether metadata adds value to image evidence", "A transparent baseline comparison comes before more complex fusion methods", 2, "Source: docs/PROJECT_PLAN.md and docs/REVIEW_NOTES.md");
    addText(s, "Research question", pos(72, 160, 280, 28), { fontSize: "16pt", bold: true, color: C.blue });
    addText(s, "Can age, recorded sex, and anatomical localization improve seven-class lesion classification when combined with dermoscopic images?", pos(72, 198, 330, 140), { fontSize: "22pt", bold: true, color: C.navy });
    const xs = [470, 735, 1000];
    const labels = ["Image-only", "Metadata-only", "Multimodal"];
    const desc = ["EfficientNet-B0 learns visual features from dermoscopic images", "MLP uses age, sex, and localization", "Concatenates image and metadata features before classification"];
    const colors = [C.blue, C.gold, C.teal];
    for (let i = 0; i < 3; i++) {
      addBox(s, pos(xs[i], 172, 220, 260), C.pale, 14);
      addBox(s, pos(xs[i], 172, 220, 12), colors[i]);
      addText(s, labels[i], pos(xs[i] + 20, 208, 180, 30), { fontSize: "18pt", bold: true, color: C.navy });
      addText(s, desc[i], pos(xs[i] + 20, 264, 180, 108), { fontSize: "14pt", color: C.muted });
    }
    addText(s, "Primary metric: macro F1, because the seven classes are highly imbalanced", pos(470, 490, 660, 34), { fontSize: "17pt", bold: true, color: C.coral });
    addNotes(s, ["The central design choice is to compare all models on the same frozen split and prioritize macro F1 over raw accuracy."], ["Source: docs/PROJECT_PLAN.md; docs/EXPERIMENT_PROTOCOL.md"]);
  }

  // 3 Dataset
  {
    const s = presentation.slides.add();
    s.background.fill = C.white;
    addTitle(s, "The data protocol protects the evaluation from lesion-level leakage", "HAM10000 was audited before training and split by lesion group", 3, "Source: docs/FINAL_REPORT.md and data/processed/splits/SPLIT_MANIFEST.md");
    addMetric(s, "10,015", "images and metadata rows", 72, 165, C.blue);
    addMetric(s, "7,470", "lesion groups", 300, 165, C.teal);
    addMetric(s, "1,493", "untouched test images", 528, 165, C.coral);
    addMetric(s, "0", "lesion overlap across splits", 756, 165, C.gold);
    addBox(s, pos(72, 330, 1050, 170), C.pale, 16);
    const steps = ["Audit", "Group by lesion_id", "70% train", "15% validation", "15% test"];
    const stepColors = [C.navy, C.blue, C.teal, C.gold, C.coral];
    for (let i = 0; i < steps.length; i++) {
      const x = 108 + i * 205;
      addBox(s, pos(x, 382, 155, 58), stepColors[i], 12);
      addText(s, steps[i], pos(x + 8, 400, 139, 22), { fontSize: "15pt", bold: true, color: C.white, align: "center" });
      if (i < steps.length - 1) addText(s, "→", pos(x + 162, 398, 38, 24), { fontSize: "22pt", bold: true, color: C.muted, align: "center" });
    }
    addText(s, "No missing, orphan, or duplicate image records were found in the audit.", pos(72, 550, 900, 30), { fontSize: "17pt", color: C.ink });
    addNotes(s, ["Explain why group-based splitting matters: multiple photographs can represent the same lesion."], ["Source: docs/FINAL_REPORT.md; data/processed/dataset_audit.json"]);
  }

  // 4 Pipeline
  {
    const s = presentation.slides.add();
    s.background.fill = C.pale;
    addTitle(s, "One reproducible pipeline supports all three model variants", "The comparison changes the input branch, not the held-out test set", 4, "Source: README.md and docs/EXPERIMENT_PROTOCOL.md");
    addBox(s, pos(72, 158, 300, 330), C.white, 16);
    addText(s, "Inputs", pos(100, 188, 220, 28), { fontSize: "18pt", bold: true, color: C.navy });
    addText(s, "Dermoscopic image\n\nAge\nRecorded sex\nLocalization", pos(100, 240, 220, 190), { fontSize: "20pt", color: C.ink });
    addBox(s, pos(450, 158, 300, 330), C.white, 16);
    addText(s, "Feature learning", pos(480, 188, 240, 28), { fontSize: "18pt", bold: true, color: C.navy });
    addText(s, "EfficientNet-B0\n\nMetadata MLP\n\nFeature concatenation", pos(480, 240, 240, 190), { fontSize: "20pt", color: C.ink });
    addBox(s, pos(828, 158, 300, 330), C.white, 16);
    addText(s, "Evaluation", pos(858, 188, 220, 28), { fontSize: "18pt", bold: true, color: C.navy });
    addText(s, "Same frozen test split\n\nAccuracy\nBalanced accuracy\nMacro F1\nGrad-CAM", pos(858, 240, 220, 210), { fontSize: "19pt", color: C.ink });
    addText(s, "→", pos(382, 286, 54, 42), { fontSize: "35pt", bold: true, color: C.blue, align: "center" });
    addText(s, "→", pos(760, 286, 54, 42), { fontSize: "35pt", bold: true, color: C.teal, align: "center" });
    addNotes(s, ["The pipeline is deliberately simple enough to audit: shared data handling, model-specific input branches, and common metrics."], ["Source: README.md; src/skin_lesion_ai/models.py; src/skin_lesion_ai/evaluation.py"]);
  }

  // 5 Results
  {
    const s = presentation.slides.add();
    s.background.fill = C.white;
    addTitle(s, "Image-only leads on macro F1", "Multimodal leads on raw accuracy in the seed-42 held-out comparison", 5, "Source: docs/FINAL_REPORT.md and docs/reports/gpu_model_comparison_report.md");
    addBarChart(s, [{ label: "Metadata", value: 0.2037, color: C.gold }, { label: "Image", value: 0.6545, color: C.blue }, { label: "Multimodal", value: 0.6277, color: C.teal }], pos(72, 164, 610, 380));
    addText(s, "Macro F1", pos(220, 555, 300, 24), { fontSize: "15pt", bold: true, color: C.navy, align: "center" });
    addBox(s, pos(760, 168, 390, 360), C.pale, 16);
    addText(s, "Held-out metrics", pos(795, 198, 300, 28), { fontSize: "18pt", bold: true, color: C.navy });
    const rows = [
      ["Metadata-only", "65.71%", "21.92%", "20.37%"],
      ["Image-only", "80.78%", "65.36%", "65.45%"],
      ["Multimodal", "81.11%", "62.34%", "62.77%"],
    ];
    addText(s, "Model                 Accuracy   Bal. acc.   Macro F1", pos(795, 248, 330, 24), { fontSize: "11pt", bold: true, color: C.muted });
    rows.forEach((r, i) => addText(s, r.join("     "), pos(795, 292 + i * 58, 330, 34), { fontSize: "13pt", bold: i > 0, color: i === 1 ? C.blue : C.ink }));
    addText(s, "Conclusion: metadata fusion did not improve the prespecified primary metric in this run.", pos(760, 565, 390, 48), { fontSize: "14pt", bold: true, color: C.coral });
    addNotes(s, ["Lead with the decision-relevant result: image-only has the highest macro F1. Multimodal has only a marginal accuracy advantage."], ["Source: docs/FINAL_REPORT.md, Primary held-out comparison"]);
  }

  // 6 Robustness
  {
    const s = presentation.slides.add();
    s.background.fill = C.white;
    addTitle(s, "Performance declines steadily as metadata becomes less reliable", "Controlled masking at evaluation time tested 0%, 10%, 20%, and 30% missingness", 6, "Source: docs/reports/missing_metadata_robustness_report.md");
    addLineChart(s, [{ name: "Multimodal", values: [0.6277, 0.6161, 0.6027, 0.5939], color: C.teal }, { name: "Metadata-only", values: [0.2037, 0.1957, 0.1862, 0.1758], color: C.gold }], pos(72, 165, 720, 390));
    addBox(s, pos(850, 188, 300, 280), C.pale, 16);
    addMetric(s, "−3.38 pts", "multimodal macro F1 at 30% masking", 885, 225, C.teal);
    addMetric(s, "−2.79 pts", "metadata-only macro F1 at 30% masking", 885, 350, C.gold);
    addText(s, "Image evidence keeps multimodal performance substantially higher at every masking level.", pos(850, 500, 300, 70), { fontSize: "15pt", bold: true, color: C.ink });
    addNotes(s, ["This is a controlled robustness test, not a claim that missing fields are missing at random in deployment."], ["Source: docs/reports/missing_metadata_robustness_report.md"]);
  }

  // 7 Imbalance
  {
    const s = presentation.slides.add();
    s.background.fill = C.pale;
    addTitle(s, "Class weighting improves minority-sensitive metrics at a clear accuracy cost", "Single-seed metadata-only experiment with inverse-frequency balanced cross-entropy", 7, "Source: docs/reports/class_imbalance_metadata_report.md");
    addBox(s, pos(72, 168, 490, 350), C.white, 16);
    addText(s, "Metadata-only baseline", pos(108, 208, 360, 28), { fontSize: "19pt", bold: true, color: C.navy });
    addMetric(s, "65.71%", "accuracy", 108, 270, C.blue);
    addMetric(s, "21.92%", "balanced accuracy", 300, 270, C.gold);
    addMetric(s, "20.37%", "macro F1", 108, 400, C.coral);
    addBox(s, pos(620, 168, 490, 350), C.white, 16);
    addText(s, "Balanced metadata", pos(656, 208, 360, 28), { fontSize: "19pt", bold: true, color: C.navy });
    addMetric(s, "41.86%", "accuracy", 656, 270, C.blue);
    addMetric(s, "30.63%", "balanced accuracy", 848, 270, C.teal);
    addMetric(s, "21.44%", "macro F1", 656, 400, C.coral);
    addText(s, "Tradeoff: the model gives rare classes more weight, improving balance while lowering overall accuracy.", pos(72, 560, 1000, 36), { fontSize: "17pt", bold: true, color: C.ink });
    addNotes(s, ["Use this slide to explain why accuracy alone can reward the dominant nevus class."], ["Source: docs/reports/class_imbalance_metadata_report.md"]);
  }

  // 8 Explainability
  {
    const s = presentation.slides.add();
    s.background.fill = C.white;
    addTitle(s, "Grad-CAM makes visual focus inspectable", "The review paired correct predictions with representative high-confidence failures; highlighted regions are not clinical explanations", 8, "Source: docs/reports/gradcam_failure_case_review.md and artifacts/figures/real_gradcam/examples.csv");
    await addImage(s, path.join(workspaceDir, "artifacts/figures/failure_cases/incorrect_ISIC_0028760_mel_as_nv.png"), pos(72, 166, 330, 250), "Grad-CAM failure example");
    await addImage(s, path.join(workspaceDir, "artifacts/figures/real_gradcam/correct_ISIC_0029081_mel_as_mel.png"), pos(465, 166, 330, 250), "Grad-CAM correct example");
    await addImage(s, path.join(workspaceDir, "artifacts/figures/real_gradcam/failure_ISIC_0029028_mel_as_nv.png"), pos(858, 166, 330, 250), "Grad-CAM representative failure");
    addText(s, "Correct example", pos(72, 430, 330, 26), { fontSize: "15pt", bold: true, color: C.teal, align: "center" });
    addText(s, "Correct example", pos(465, 430, 330, 26), { fontSize: "15pt", bold: true, color: C.teal, align: "center" });
    addText(s, "Failure example", pos(858, 430, 330, 26), { fontSize: "15pt", bold: true, color: C.coral, align: "center" });
    addText(s, "Most frequent held-out confusion: melanoma predicted as nevus (63 cases). High-confidence errors included confidence above 99%.", pos(72, 510, 1050, 48), { fontSize: "18pt", bold: true, color: C.navy });
    addNotes(s, ["Grad-CAM highlights influential regions but does not prove causality or clinical correctness."], ["Source: docs/FINAL_REPORT.md; artifacts/figures/failure_cases/case_manifest.csv"]);
  }

  // 9 App
  {
    const s = presentation.slides.add();
    s.background.fill = C.pale;
    addTitle(s, "The Streamlit demo exposes the trained workflow", "The app is designed for research demonstration, with an explicit safety disclaimer", 9, "Source: app/streamlit_app.py and README.md");
    addBox(s, pos(72, 165, 500, 355), C.white, 16);
    addText(s, "Run in VS Code terminal", pos(108, 205, 390, 30), { fontSize: "19pt", bold: true, color: C.navy });
    addText(s, "cd D:\\Multimodal_Skin_Lesion_Project\n.\\.venv-gpu\\Scripts\\Activate.ps1\npython -m streamlit run app\\streamlit_app.py", pos(108, 270, 410, 130), { fontSize: "17pt", color: C.ink });
    addText(s, "Open http://localhost:8501", pos(108, 450, 400, 28), { fontSize: "17pt", bold: true, color: C.blue });
    const flow = ["Select checkpoint", "Upload image", "Enter metadata", "Classify + view Grad-CAM"];
    flow.forEach((t, i) => {
      const x = 670 + (i % 2) * 230, y = 210 + Math.floor(i / 2) * 150;
      addBox(s, pos(x, y, 190, 86), i === 3 ? C.teal : C.navy, 12);
      addText(s, t, pos(x + 12, y + 24, 166, 40), { fontSize: "15pt", bold: true, color: C.white, align: "center" });
    });
    addText(s, "Research-only disclaimer remains visible in the app.", pos(670, 520, 440, 28), { fontSize: "16pt", bold: true, color: C.coral });
    addNotes(s, ["This is a local demonstration of the completed pipeline, not a diagnostic product."], ["Source: app/streamlit_app.py; README.md"]);
  }

  // 10 Conclusion
  {
    const s = presentation.slides.add();
    s.background.fill = C.navy;
    addText(s, "Conclusion", pos(72, 56, 1136, 44), { fontSize: "29pt", bold: true, color: C.white }, "Title");
    addText(s, "The completed protocol supports a cautious, reproducible finding", pos(72, 108, 1136, 35), { fontSize: "17pt", color: "#C9D8E6" }, "Subtitle");
    addBox(s, pos(72, 180, 1080, 135), "#1F3B5C", 16);
    addText(s, "Image-only leads on macro F1.", pos(108, 220, 1000, 38), { fontSize: "24pt", bold: true, color: C.white });
    addText(s, "Multimodal fusion leads on raw accuracy, but metadata did not improve the selected primary metric.", pos(108, 268, 990, 28), { fontSize: "15pt", color: "#D9E6F2" });
    addText(s, "What the project establishes", pos(72, 375, 460, 28), { fontSize: "18pt", bold: true, color: C.gold });
    addText(s, "• Leakage-aware dataset protocol\n• Shared held-out comparison\n• Robustness and imbalance evidence\n• Explainable examples and working app", pos(72, 420, 500, 150), { fontSize: "18pt", color: C.white });
    addText(s, "What remains open", pos(700, 375, 400, 28), { fontSize: "18pt", bold: true, color: C.gold });
    addText(s, "• External validation\n• Calibration\n• More scheduled seeds\n• Clinical applicability", pos(700, 420, 420, 150), { fontSize: "18pt", color: C.white });
    addText(s, "Educational research prototype • not for diagnosis or treatment decisions", pos(72, 650, 900, 24), { fontSize: "13pt", italic: true, color: "#C9D8E6" });
    addText(s, "10", pos(1168, 686, 40, 20), { fontSize: "10pt", color: "#C9D8E6", align: "right" });
    addNotes(s, ["Close by separating what was measured from what would require future validation."], ["Source: docs/FINAL_REPORT.md, Limitations and conclusion"]);
  }

  // Export previews and candidate
  for (const [i, slide] of presentation.slides.items.entries()) {
    const png = await presentation.export({ slide, format: "png", scale: 1 });
    await fs.writeFile(path.join(buildDir, `slide-${String(i + 1).padStart(2, "0")}.png`), new Uint8Array(await png.arrayBuffer()));
  }
  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(candidatePath);

  const result = await finalizePresentation({
    requestedContentSlideCount: 9,
    workspaceDir,
    candidatePath,
    finalPath,
    pythonExecutable: "C:/Users/kartik/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",
    integrityValidatorPath: "C:/Users/kartik/.codex/plugins/cache/openai-primary-runtime/presentations/26.1208.11412/skills/Presentations/container_tools/inspect_presentation_package_integrity.py",
    layoutValidatorPath: "C:/Users/kartik/.codex/plugins/cache/openai-primary-runtime/presentations/26.1208.11412/skills/Presentations/container_tools/inspect_presentation_layout_geometry.py",
    layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-bullet-geometry", "--cover-role", "cover"],
    fontPolicy: { basis: "design", families: [font] },
    verifyArtifactToolImport: true,
    receiptPath: path.join(buildDir, "validation-v3.json"),
  });
  console.log(JSON.stringify({ finalPath, result }, null, 2));
}

build().catch((error) => { console.error(error); process.exitCode = 1; });
