from __future__ import annotations

import hashlib
import html
import io
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from skin_lesion_ai.constants import CLASS_CODES, CLASS_NAMES, DISCLAIMER  # noqa: E402
from skin_lesion_ai.inference import SkinLesionPredictor  # noqa: E402

st.set_page_config(
    page_title="HAM10000 Dermoscopy Research Workstation",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Exact HAM10000 standardized anatomical localization vocabulary
LOCALIZATION_OPTIONS: list[tuple[str, str | None]] = [
    ("Back", "back"),
    ("Lower extremity", "lower extremity"),
    ("Trunk", "trunk"),
    ("Upper extremity", "upper extremity"),
    ("Abdomen", "abdomen"),
    ("Face", "face"),
    ("Chest", "chest"),
    ("Foot", "foot"),
    ("Neck", "neck"),
    ("Scalp", "scalp"),
    ("Hand", "hand"),
    ("Ear", "ear"),
    ("Genital", "genital"),
    ("Acral", "acral"),
    ("Unknown (HAM10000 category)", "unknown"),
    ("Not provided (omit)", None),
]

SEX_OPTIONS: list[tuple[str, str | None]] = [
    ("Not provided (omit)", None),
    ("Female", "female"),
    ("Male", "male"),
    ("Unknown (HAM10000 category)", "unknown"),
]

CLASS_GROUP_LABELS: dict[str, str] = {
    "akiec": "Keratinocytic / Intraepithelial",
    "bcc": "Epithelial / Basal Cell",
    "bkl": "Keratinocytic / Benign-like",
    "df": "Fibrous / Histiocytic",
    "mel": "Melanocytic",
    "nv": "Melanocytic",
    "vasc": "Vascular",
}

CHECKPOINT_LABELS: dict[str, str] = {
    "best_multimodal_gpu.pt": "Multimodal Fusion — Primary (Seed 42)",
    "best_image_gpu.pt": "Image-Only EfficientNet-B0 — Primary (Seed 42)",
    "best_metadata_gpu.pt": "Metadata-Only MLP — Primary (Seed 42)",
    "best_metadata_balanced_gpu.pt": "Metadata-Only MLP — Class-Balanced (Seed 42)",
    "best_image_balanced5_gpu.pt": "Image-Only EfficientNet-B0 — Class-Balanced",
    "best_multimodal_seed7_gpu.pt": "Multimodal Fusion — Replication (Seed 7)",
    "best_image_seed7_gpu.pt": "Image-Only EfficientNet-B0 — Replication (Seed 7)",
    "best_image_seed123_gpu.pt": "Image-Only EfficientNet-B0 — Replication (Seed 123)",
    "best_image_seed123_gpu_resume2.pt": "Image-Only EfficientNet-B0 — Resumed (Seed 123)",
    "best_metadata_seed7_gpu.pt": "Metadata-Only MLP — Replication (Seed 7)",
    "best_metadata_seed123_gpu.pt": "Metadata-Only MLP — Replication (Seed 123)",
    "best_metadata.pt": "Metadata-Only MLP — CPU Baseline",
}

BENCHMARK_ROWS = [
    {"Model": "Image-only (Seed 42)", "Accuracy": "80.78%", "Bal. Acc.": "65.36%", "Macro F1": "0.6545"},
    {"Model": "Multimodal (Seed 42)", "Accuracy": "81.11%", "Bal. Acc.": "62.34%", "Macro F1": "0.6277"},
    {"Model": "Metadata-only (Seed 42)", "Accuracy": "65.71%", "Bal. Acc.": "21.92%", "Macro F1": "0.2037"},
]

st.markdown(
    """
    <style>
    :root {
        --bg-canvas: #F4F7FA;
        --bg-surface: #FFFFFF;
        --bg-subtle: #F8FAFC;
        --border-subtle: #D9E2EC;
        --border-strong: #BCCCDC;
        --text-primary: #0F172A;
        --text-secondary: #334E68;
        --text-muted: #627D98;
        --accent-navy: #0F4C81;
        --accent-teal: #0E7490;
        --tier-high-bg: #ECFDF5;
        --tier-high-fg: #065F46;
        --tier-high-bd: #A7F3D0;
        --tier-mod-bg: #FFFBEB;
        --tier-mod-fg: #92400E;
        --tier-mod-bd: #FDE68A;
        --tier-low-bg: #FFF1F2;
        --tier-low-fg: #9F1239;
        --tier-low-bd: #FECDD3;
    }

    html, body, [class*="css"] {
        font-family: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background-color: var(--bg-canvas);
        color: var(--text-primary);
    }

    [data-testid="stHeader"] {
        background: rgba(244, 247, 250, 0.85);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid var(--border-subtle);
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid var(--border-subtle);
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1420px;
    }

    /* Workstation Header Bar */
    .ws-header {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-top: 4px solid var(--accent-navy);
        border-radius: 10px;
        padding: 18px 24px;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 14px;
    }
    .ws-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--accent-teal);
        margin-bottom: 4px;
    }
    .ws-title {
        font-size: 1.55rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 4px 0;
        line-height: 1.2;
    }
    .ws-subtitle {
        font-size: 0.90rem;
        color: var(--text-muted);
        margin: 0;
    }
    .ws-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    }
    .ws-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.76rem;
        font-weight: 600;
        padding: 5px 10px;
        border-radius: 6px;
        border: 1px solid var(--border-subtle);
        background: var(--bg-subtle);
        color: var(--text-secondary);
        font-variant-numeric: tabular-nums;
    }
    .ws-pill-navy {
        background: #EFF6FF;
        border-color: #BFDBFE;
        color: #1E3A8A;
    }
    .ws-pill-warn {
        background: #FFFBEB;
        border-color: #FDE68A;
        color: #92400E;
    }

    /* Safety Disclaimer Strip */
    .safety-strip {
        background: #FFFDF7;
        border: 1px solid #F3D9A4;
        border-left: 4px solid #D97706;
        border-radius: 8px;
        padding: 10px 16px;
        margin-bottom: 18px;
        font-size: 0.84rem;
        color: #78350F;
        line-height: 1.45;
    }
    .safety-strip strong {
        color: #78350F;
    }

    /* Section Header */
    .panel-title {
        font-size: 0.80rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--text-muted);
        margin: 0 0 10px 0;
        padding-bottom: 6px;
        border-bottom: 1px solid var(--border-subtle);
    }

    /* Sidebar Spec Card */
    .spec-card {
        background: var(--bg-subtle);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        padding: 12px 14px;
        margin-top: 8px;
        margin-bottom: 12px;
        font-size: 0.83rem;
    }
    .spec-row {
        display: flex;
        justify-content: space-between;
        padding: 4px 0;
        border-bottom: 1px dashed #E2E8F0;
        gap: 8px;
    }
    .spec-row:last-child {
        border-bottom: none;
    }
    .spec-key {
        color: var(--text-muted);
        font-weight: 500;
    }
    .spec-val {
        color: var(--text-primary);
        font-weight: 600;
        text-align: right;
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 0.79rem;
    }

    /* Primary Assessment Banner */
    .result-banner {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-left: 5px solid var(--accent-navy);
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
    }
    .result-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: var(--text-muted);
        margin-bottom: 4px;
    }
    .result-class {
        font-size: 1.35rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0;
        line-height: 1.25;
    }
    .code-tag {
        display: inline-block;
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 5px;
        background: #E0F2FE;
        color: #075985;
        border: 1px solid #BAE6FD;
        vertical-align: middle;
        margin-left: 6px;
    }
    .tier-badge {
        font-size: 0.78rem;
        font-weight: 600;
        padding: 6px 12px;
        border-radius: 999px;
        white-space: nowrap;
    }
    .tier-high { background: var(--tier-high-bg); color: var(--tier-high-fg); border: 1px solid var(--tier-high-bd); }
    .tier-mod  { background: var(--tier-mod-bg);  color: var(--tier-mod-fg);  border: 1px solid var(--tier-mod-bd); }
    .tier-low  { background: var(--tier-low-bg);  color: var(--tier-low-fg);  border: 1px solid var(--tier-low-bd); }

    /* KPI Metric Tiles */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 14px;
    }
    @media (max-width: 900px) {
        .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    .kpi-tile {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        padding: 12px 14px;
    }
    .kpi-label {
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--text-muted);
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.30rem;
        font-weight: 700;
        color: var(--text-primary);
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
    }
    .kpi-sub {
        font-size: 0.75rem;
        color: var(--text-muted);
        margin-top: 3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Evidence Box */
    .evidence-card {
        background: #F0F9FF;
        border: 1px solid #BAE6FD;
        border-left: 4px solid var(--accent-teal);
        border-radius: 8px;
        padding: 13px 16px;
        margin-bottom: 14px;
        font-size: 0.89rem;
        color: var(--text-secondary);
        line-height: 1.5;
    }
    .evidence-card strong {
        color: var(--text-primary);
    }

    /* Custom Differential Probability Bars */
    .prob-table {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        padding: 10px 14px;
    }
    .prob-row {
        display: grid;
        grid-template-columns: 58px 1fr 68px;
        align-items: center;
        gap: 10px;
        padding: 8px 4px;
        border-bottom: 1px solid #EEF2F7;
    }
    .prob-row:last-child {
        border-bottom: none;
    }
    .prob-code {
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 0.76rem;
        font-weight: 700;
        text-align: center;
        padding: 3px 6px;
        border-radius: 5px;
        background: #F1F5F9;
        color: #334155;
        border: 1px solid #E2E8F0;
    }
    .prob-code-top {
        background: #0F4C81;
        color: #FFFFFF;
        border-color: #0F4C81;
    }
    .prob-meta {
        min-width: 0;
    }
    .prob-name-line {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 8px;
        margin-bottom: 4px;
    }
    .prob-name {
        font-size: 0.86rem;
        font-weight: 600;
        color: var(--text-primary);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .prob-group {
        font-size: 0.72rem;
        color: var(--text-muted);
        white-space: nowrap;
    }
    .prob-track {
        width: 100%;
        height: 8px;
        background: #E2E8F0;
        border-radius: 999px;
        overflow: hidden;
    }
    .prob-fill {
        height: 100%;
        border-radius: 999px;
        background: #64748B;
    }
    .prob-fill-top {
        background: linear-gradient(90deg, #0F4C81 0%, #0E7490 100%);
    }
    .prob-pct {
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 0.85rem;
        font-weight: 600;
        text-align: right;
        color: var(--text-primary);
        font-variant-numeric: tabular-nums;
    }

    /* Ready / Empty State Card */
    .ready-card {
        background: var(--bg-surface);
        border: 1px dashed var(--border-strong);
        border-radius: 10px;
        padding: 24px 22px;
        margin-bottom: 16px;
    }
    .ready-card h4 {
        margin: 0 0 6px 0;
        font-size: 1.05rem;
        color: var(--text-primary);
    }
    .ready-card p {
        margin: 0;
        font-size: 0.88rem;
        color: var(--text-muted);
        line-height: 1.5;
    }

    /* Specimen Meta Caption */
    .specimen-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.78rem;
        color: var(--text-muted);
        background: var(--bg-subtle);
        border: 1px solid var(--border-subtle);
        border-radius: 6px;
        padding: 6px 10px;
        margin-top: 6px;
        font-family: "JetBrains Mono", "Consolas", monospace;
    }

    /* Button refinements */
    .stButton > button[kind="primary"] {
        background-color: var(--accent-navy);
        border-color: var(--accent-navy);
        font-weight: 600;
        border-radius: 8px;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #0B3A63;
        border-color: #0B3A63;
    }
    .stButton > button {
        border-radius: 8px;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_predictor(path: str) -> SkinLesionPredictor:
    return SkinLesionPredictor(path)


@st.cache_data
def load_test_samples() -> list[dict[str, Any]]:
    """Load up to 1 representative held-out test sample per HAM10000 class if local dataset exists."""
    test_csv = ROOT / "data" / "processed" / "splits" / "test.csv"
    if not test_csv.exists():
        return []
    try:
        df = pd.read_csv(test_csv)
    except Exception:
        return []

    samples: list[dict[str, Any]] = []
    # Prefer documented examples from real_gradcam/examples.csv when available, then fill remaining classes
    preferred_ids = ["ISIC_0029081", "ISIC_0025837", "ISIC_0032468", "ISIC_0029836", "ISIC_0029028"]
    seen_classes: set[str] = set()

    for image_id in preferred_ids:
        match = df[df["image_id"] == image_id]
        if match.empty:
            continue
        row = match.iloc[0]
        img_path = Path(str(row["image_path"]))
        if not img_path.exists():
            img_path = ROOT / "data" / "raw" / "ham10000" / f"{image_id}.jpg"
        if img_path.exists() and str(row["dx"]) not in seen_classes:
            seen_classes.add(str(row["dx"]))
            samples.append(
                {
                    "image_id": str(row["image_id"]),
                    "lesion_id": str(row["lesion_id"]),
                    "dx": str(row["dx"]),
                    "age": None if pd.isna(row["age"]) else int(round(float(row["age"]))),
                    "sex": None if pd.isna(row["sex"]) else str(row["sex"]),
                    "localization": None if pd.isna(row["localization"]) else str(row["localization"]),
                    "image_path": str(img_path),
                }
            )

    for code in CLASS_CODES:
        if code in seen_classes:
            continue
        subset = df[df["dx"] == code]
        for _, row in subset.iterrows():
            image_id = str(row["image_id"])
            img_path = Path(str(row["image_path"]))
            if not img_path.exists():
                img_path = ROOT / "data" / "raw" / "ham10000" / f"{image_id}.jpg"
            if img_path.exists():
                seen_classes.add(code)
                samples.append(
                    {
                        "image_id": image_id,
                        "lesion_id": str(row["lesion_id"]),
                        "dx": code,
                        "age": None if pd.isna(row["age"]) else int(round(float(row["age"]))),
                        "sex": None if pd.isna(row["sex"]) else str(row["sex"]),
                        "localization": None if pd.isna(row["localization"]) else str(row["localization"]),
                        "image_path": str(img_path),
                    }
                )
                break
    return samples


def format_checkpoint_label(path: Path) -> str:
    if path.name in CHECKPOINT_LABELS:
        return CHECKPOINT_LABELS[path.name]
    cleaned = path.stem.replace("best_", "").replace("_", " ").title()
    return cleaned


def architecture_summary(model_type: str) -> str:
    if model_type == "image":
        return "EfficientNet-B0 CNN"
    if model_type == "metadata":
        return "Tabular MLP (64 -> 32)"
    return "EfficientNet-B0 + Tabular Fusion"


def modality_display(model_type: str) -> str:
    return {
        "image": "Image-Only",
        "metadata": "Metadata-Only",
        "multimodal": "Multimodal Fusion",
    }.get(model_type, model_type.title())


def confidence_tier(confidence: float, margin: float) -> tuple[str, str]:
    if confidence >= 0.85 and margin >= 0.20:
        return "High score separation", "tier-high"
    if confidence >= 0.60 and margin >= 0.10:
        return "Moderate score separation", "tier-mod"
    return "Low / ambiguous separation", "tier-low"


def build_evidence_summary(
    result: dict[str, Any],
    model_type: str,
    metadata: dict[str, Any],
    has_image: bool,
) -> tuple[str, list[str]]:
    ranked = sorted(result["probabilities"].items(), key=lambda item: item[1], reverse=True)
    top_code, top_prob = ranked[0]
    runner_code, runner_prob = ranked[1]
    margin = top_prob - runner_prob
    top_name = CLASS_NAMES.get(top_code, top_code)
    runner_name = CLASS_NAMES.get(runner_code, runner_code)

    if model_type == "metadata":
        summary = (
            f"The metadata-only MLP assigned the highest softmax score to <strong>{html.escape(top_name)} "
            f"({top_code.upper()})</strong> at <strong>{top_prob:.1%}</strong>, ahead of "
            f"{html.escape(runner_name)} ({runner_prob:.1%}) by {margin:.1%}. "
            f"No visual lesion features were evaluated by this checkpoint."
        )
    elif model_type == "image":
        summary = (
            f"The EfficientNet-B0 image encoder scored <strong>{html.escape(top_name)} "
            f"({top_code.upper()})</strong> highest at <strong>{top_prob:.1%}</strong>, compared with "
            f"{runner_prob:.1%} for {html.escape(runner_name)} ({margin:.1%} top-2 margin). "
            f"Recorded patient metadata does not alter image-only model outputs."
        )
    else:
        recorded_fields = [
            f"{key}={metadata[key]}"
            for key in ("age", "sex", "localization")
            if metadata.get(key) not in (None, "")
        ]
        meta_text = ", ".join(recorded_fields) if recorded_fields else "all metadata omitted (imputed)"
        summary = (
            f"The multimodal fusion network combined dermoscopic image embeddings with clinical metadata "
            f"(<code>{html.escape(meta_text)}</code>), assigning <strong>{top_prob:.1%}</strong> to "
            f"<strong>{html.escape(top_name)} ({top_code.upper()})</strong> vs. {runner_prob:.1%} for "
            f"{html.escape(runner_name)}."
        )

    bullets = [
        f"Top predicted class: {top_name} ({top_code.upper()}) — {top_prob:.2%}",
        f"Runner-up class: {runner_name} ({runner_code.upper()}) — {runner_prob:.2%}",
        f"Top-2 probability margin: {margin:.2%}",
    ]
    if has_image and result.get("gradcam_overlay") is not None:
        bullets.append("Grad-CAM attribution computed from the final EfficientNet-B0 convolutional block.")
    bullets.append("Outputs represent uncalibrated softmax model scores for research evaluation, not a clinical diagnosis.")
    return summary, bullets


def image_fingerprint(img: Image.Image | None, source_tag: str) -> str:
    if img is None:
        return f"none:{source_tag}"
    buf = io.BytesIO()
    img.resize((32, 32)).save(buf, format="PNG")
    digest = hashlib.sha1(buf.getvalue()).hexdigest()[:12]
    return f"{source_tag}:{img.width}x{img.height}:{digest}"


# --- Checkpoint Discovery ---
checkpoint_dir = ROOT / "artifacts" / "checkpoints"
checkpoints = sorted(checkpoint_dir.glob("best_*.pt"))
if not checkpoints:
    st.error("No trained checkpoint found in `artifacts/checkpoints/`. Train a model first with `scripts/train_model.py`.")
    st.stop()

default_index = next(
    (idx for idx, p in enumerate(checkpoints) if p.name == "best_multimodal_gpu.pt"),
    0,
)

# --- Sidebar: Model Registry & Reference ---
with st.sidebar:
    st.markdown('<div class="panel-title">Model Configuration</div>', unsafe_allow_html=True)
    selected_checkpoint = st.selectbox(
        "Trained checkpoint",
        checkpoints,
        index=default_index,
        format_func=format_checkpoint_label,
        help="Select a trained HAM10000 checkpoint. Input requirements adapt automatically.",
    )
    predictor = load_predictor(str(selected_checkpoint))
    image_size = int(predictor.config.get("model", {}).get("image_size", 224))

    st.markdown(
        f"""
        <div class="spec-card">
            <div class="spec-row"><span class="spec-key">Modality</span><span class="spec-val">{html.escape(modality_display(predictor.model_type))}</span></div>
            <div class="spec-row"><span class="spec-key">Architecture</span><span class="spec-val">{html.escape(architecture_summary(predictor.model_type))}</span></div>
            <div class="spec-row"><span class="spec-key">Input Size</span><span class="spec-val">{image_size} × {image_size} px</span></div>
            <div class="spec-row"><span class="spec-key">Device</span><span class="spec-val">{html.escape(str(predictor.device).upper())}</span></div>
            <div class="spec-row"><span class="spec-key">Checkpoint</span><span class="spec-val">{html.escape(selected_checkpoint.name)}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Held-out test benchmarks (Seed 42)", expanded=False):
        st.caption("Frozen HAM10000 test split (1,493 images / 1,121 lesions). Dataset-level reference only.")
        st.dataframe(pd.DataFrame(BENCHMARK_ROWS), hide_index=True, use_container_width=True)

    with st.expander("HAM10000 class taxonomy (7 classes)", expanded=False):
        taxonomy_df = pd.DataFrame(
            [
                {
                    "Code": code.upper(),
                    "Condition": CLASS_NAMES[code],
                    "Group": CLASS_GROUP_LABELS[code],
                }
                for code in CLASS_CODES
            ]
        )
        st.dataframe(taxonomy_df, hide_index=True, use_container_width=True)

    st.divider()
    st.caption("Protocol: Lesion-grouped 70/15/15 split • Macro F1 primary metric • Uncalibrated research outputs")


# --- Top Workstation Header ---
st.markdown(
    f"""
    <div class="ws-header">
        <div>
            <div class="ws-eyebrow">HAM10000 Multimodal Research Workstation &bull; Educational Prototype</div>
            <h1 class="ws-title">Dermoscopy &amp; Clinical Metadata Assessment</h1>
            <p class="ws-subtitle">Standardized 7-class skin-lesion evaluation with Grad-CAM spatial attribution</p>
        </div>
        <div class="ws-badges">
            <span class="ws-pill ws-pill-navy">{html.escape(modality_display(predictor.model_type))}</span>
            <span class="ws-pill">{html.escape(str(predictor.device).upper())}</span>
            <span class="ws-pill ws-pill-warn">Research Use Only</span>
        </div>
    </div>
    <div class="safety-strip">
        <strong>Safety &amp; Scope Notice:</strong> {html.escape(DISCLAIMER)}
    </div>
    """,
    unsafe_allow_html=True,
)


# --- Main Two-Column Workstation ---
intake_col, output_col = st.columns([1.0, 1.38], gap="large")

test_samples = load_test_samples()
image: Image.Image | None = None
image_source_name = "none"
active_sample: dict[str, Any] | None = None

with intake_col:
    st.markdown('<div class="panel-title">1. Case Intake &amp; Specimen</div>', unsafe_allow_html=True)

    with st.container(border=True):
        if predictor.model_type == "metadata":
            st.info(
                "Active checkpoint is **Metadata-Only**. Dermoscopic image input is not required and will not affect predictions."
            )

        if test_samples:
            input_mode = st.radio(
                "Case source",
                ["Upload custom image", "HAM10000 held-out test sample"],
                horizontal=True,
                label_visibility="collapsed",
            )
        else:
            input_mode = "Upload custom image"

        if input_mode == "Upload custom image":
            uploaded = st.file_uploader(
                "Dermoscopic image (JPG / JPEG / PNG)",
                type=["jpg", "jpeg", "png"],
                help="Upload a clear dermoscopic lesion image.",
            )
            if uploaded is not None:
                try:
                    image = Image.open(uploaded).convert("RGB")
                    image_source_name = uploaded.name
                except Exception as exc:
                    st.error(f"Could not read uploaded image: {exc}")
        else:
            selected_sample_id = st.selectbox(
                "Select held-out test specimen",
                [s["image_id"] for s in test_samples],
                format_func=lambda img_id: next(
                    f"{s['image_id']}  •  Site: {str(s['localization'] or 'unknown').title()}  •  Age: {s['age'] if s['age'] is not None else 'N/A'}"
                    for s in test_samples
                    if s["image_id"] == img_id
                ),
                help="Unseen test-split records from data/processed/splits/test.csv. True label is hidden by default.",
            )
            active_sample = next(s for s in test_samples if s["image_id"] == selected_sample_id)
            try:
                image = Image.open(active_sample["image_path"]).convert("RGB")
                image_source_name = active_sample["image_id"]
            except Exception as exc:
                st.error(f"Could not load sample image: {exc}")

        if image is not None:
            st.image(image, use_container_width=True)
            st.markdown(
                f'<div class="specimen-bar"><span>{html.escape(image_source_name)}</span>'
                f'<span>{image.width} × {image.height} px • RGB</span></div>',
                unsafe_allow_html=True,
            )
        elif predictor.model_type != "metadata":
            st.caption("No dermoscopic specimen loaded. Upload a JPG/PNG image or choose a held-out sample.")

    # --- Standardized Patient & Lesion Metadata ---
    with st.container(border=True):
        st.markdown("**Patient &amp; Lesion Metadata**", unsafe_allow_html=True)
        st.session_state.setdefault("meta_age_unknown", False)
        st.session_state.setdefault("meta_age_val", 50)
        st.session_state.setdefault("meta_sex_label", SEX_OPTIONS[0][0])
        st.session_state.setdefault("meta_loc_label", LOCALIZATION_OPTIONS[0][0])

        if active_sample is not None and st.session_state.get("synced_sample_id") != active_sample["image_id"]:
            st.session_state["meta_age_unknown"] = active_sample["age"] is None
            st.session_state["meta_age_val"] = active_sample["age"] if active_sample["age"] is not None else 50
            sex_match = next(
                (label for label, val in SEX_OPTIONS if val == active_sample["sex"]),
                SEX_OPTIONS[0][0],
            )
            st.session_state["meta_sex_label"] = sex_match
            loc_match = next(
                (label for label, val in LOCALIZATION_OPTIONS if val == active_sample["localization"]),
                "Unknown (HAM10000 category)",
            )
            st.session_state["meta_loc_label"] = loc_match
            st.session_state["synced_sample_id"] = active_sample["image_id"]
        elif active_sample is None and st.session_state.get("synced_sample_id") is not None:
            st.session_state["synced_sample_id"] = None

        age_col1, age_col2 = st.columns([1.2, 1])
        with age_col2:
            age_unknown = st.checkbox("Age unknown", key="meta_age_unknown")
        with age_col1:
            age_input = st.number_input(
                "Patient age (years)",
                min_value=0,
                max_value=100,
                step=1,
                disabled=age_unknown,
                key="meta_age_val",
                help="HAM10000 recorded range is 0–85 years.",
            )
        age = None if age_unknown else int(age_input)

        sex_col, loc_col = st.columns(2)
        with sex_col:
            sex_label = st.selectbox(
                "Recorded sex",
                [label for label, _ in SEX_OPTIONS],
                key="meta_sex_label",
            )
            sex_value = dict(SEX_OPTIONS)[sex_label]
        with loc_col:
            loc_label = st.selectbox(
                "Anatomical site",
                [label for label, _ in LOCALIZATION_OPTIONS],
                key="meta_loc_label",
                help="Standardized HAM10000 anatomical localization vocabulary.",
            )
            loc_value = dict(LOCALIZATION_OPTIONS)[loc_label]

        metadata = {
            "age": age,
            "sex": sex_value,
            "localization": loc_value,
        }
        if predictor.model_type == "image":
            st.caption("Note: Metadata is recorded for case export only; the Image-Only model ignores tabular fields.")

    # --- Action Controls ---
    can_predict = predictor.model_type == "metadata" or image is not None
    btn_run, btn_clear = st.columns([1.6, 1])
    with btn_run:
        run_clicked = st.button(
            "Run Assessment",
            type="primary",
            use_container_width=True,
            disabled=not can_predict,
        )
    with btn_clear:
        if st.button("Reset Result", use_container_width=True):
            st.session_state.pop("assessment_record", None)
            st.rerun()

    if not can_predict:
        st.caption("Upload or select a dermoscopic image to enable analysis.")


# --- Inference Execution ---
current_fp = image_fingerprint(image, image_source_name)
if run_clicked:
    with st.spinner("Running model inference and Grad-CAM attribution…"):
        try:
            prediction = predictor.predict(
                image,
                metadata=metadata,
                explain=predictor.model_type != "metadata",
            )
            st.session_state["assessment_record"] = {
                "result": prediction,
                "checkpoint_name": selected_checkpoint.name,
                "checkpoint_label": format_checkpoint_label(selected_checkpoint),
                "model_type": predictor.model_type,
                "device": str(predictor.device),
                "metadata": dict(metadata),
                "image_fingerprint": current_fp,
                "image_source": image_source_name,
                "image_size": (image.width, image.height) if image is not None else None,
                "has_image": image is not None,
                "sample_record": dict(active_sample) if active_sample is not None else None,
            }
        except Exception as exc:
            st.error(f"Inference failed: {exc}")


# --- Right Column: Assessment Output ---
record = st.session_state.get("assessment_record")

with output_col:
    st.markdown('<div class="panel-title">2. Assessment &amp; Model Evidence</div>', unsafe_allow_html=True)

    if not record:
        st.markdown(
            """
            <div class="ready-card">
                <h4>Ready for Case Evaluation</h4>
                <p>
                    Provide a dermoscopic image and standardized clinical metadata on the left, then select
                    <strong>Run Assessment</strong>. Results include the 7-class differential probability profile,
                    top-2 separation margin, Grad-CAM spatial attribution (for image-capable checkpoints),
                    and an exportable structured case record.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            st.markdown("**HAM10000 Reference Classes**")
            ref_df = pd.DataFrame(
                [
                    {
                        "Code": code.upper(),
                        "Classification": CLASS_NAMES[code],
                        "Category": CLASS_GROUP_LABELS[code],
                    }
                    for code in CLASS_CODES
                ]
            )
            st.dataframe(ref_df, hide_index=True, use_container_width=True)
    else:
        is_stale = (
            record["checkpoint_name"] != selected_checkpoint.name
            or (predictor.model_type != "metadata" and record["image_fingerprint"] != current_fp)
            or (predictor.model_type != "image" and record["metadata"] != metadata)
        )
        if is_stale:
            st.warning(
                "Active model checkpoint or case inputs have changed since the displayed run. "
                "Click **Run Assessment** to refresh results."
            )

        res = record["result"]
        probs: dict[str, float] = res["probabilities"]
        ranked = sorted(probs.items(), key=lambda item: item[1], reverse=True)
        top_code, top_prob = ranked[0]
        runner_code, runner_prob = ranked[1]
        margin = top_prob - runner_prob
        top_name = CLASS_NAMES.get(top_code, top_code)
        runner_name = CLASS_NAMES.get(runner_code, runner_code)
        tier_text, tier_css = confidence_tier(top_prob, margin)

        # Primary Result Banner
        st.markdown(
            f"""
            <div class="result-banner">
                <div>
                    <div class="result-eyebrow">Highest-Scoring Research Class &bull; {html.escape(record['checkpoint_label'])}</div>
                    <div class="result-class">
                        {html.escape(top_name)}
                        <span class="code-tag">{html.escape(top_code.upper())}</span>
                    </div>
                </div>
                <span class="tier-badge {tier_css}">{html.escape(tier_text)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 4 Standardized KPI Tiles
        st.markdown(
            f"""
            <div class="kpi-grid">
                <div class="kpi-tile">
                    <div class="kpi-label">Predicted Code</div>
                    <div class="kpi-value">{html.escape(top_code.upper())}</div>
                    <div class="kpi-sub">{html.escape(CLASS_GROUP_LABELS.get(top_code, ''))}</div>
                </div>
                <div class="kpi-tile">
                    <div class="kpi-label">Top Probability</div>
                    <div class="kpi-value">{top_prob:.1%}</div>
                    <div class="kpi-sub">Uncalibrated softmax</div>
                </div>
                <div class="kpi-tile">
                    <div class="kpi-label">Runner-Up</div>
                    <div class="kpi-value">{html.escape(runner_code.upper())}</div>
                    <div class="kpi-sub">{html.escape(runner_name)} ({runner_prob:.1%})</div>
                </div>
                <div class="kpi-tile">
                    <div class="kpi-label">Top-2 Margin</div>
                    <div class="kpi-value">+{margin:.1%}</div>
                    <div class="kpi-sub">{html.escape(modality_display(record['model_type']))}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        evidence_summary, evidence_bullets = build_evidence_summary(
            res,
            record["model_type"],
            record["metadata"],
            record["has_image"],
        )
        st.markdown(
            f'<div class="evidence-card"><strong>Model Evidence Summary:</strong> {evidence_summary}</div>',
            unsafe_allow_html=True,
        )

        # Output Tabs
        tab_diff, tab_cam, tab_audit = st.tabs(
            ["Differential Profile", "Visual Attribution (Grad-CAM)", "Case Record & Export"]
        )

        with tab_diff:
            rows_html: list[str] = ['<div class="prob-table">']
            for idx, (code, val) in enumerate(ranked):
                pct_width = max(0.0, min(100.0, val * 100.0))
                is_top = idx == 0
                code_cls = "prob-code prob-code-top" if is_top else "prob-code"
                fill_cls = "prob-fill prob-fill-top" if is_top else "prob-fill"
                rows_html.append(
                    f'<div class="prob-row">'
                    f'  <span class="{code_cls}">{html.escape(code.upper())}</span>'
                    f'  <div class="prob-meta">'
                    f'    <div class="prob-name-line">'
                    f'      <span class="prob-name">{html.escape(CLASS_NAMES.get(code, code))}</span>'
                    f'      <span class="prob-group">{html.escape(CLASS_GROUP_LABELS.get(code, ""))}</span>'
                    f'    </div>'
                    f'    <div class="prob-track"><div class="{fill_cls}" style="width:{pct_width:.2f}%"></div></div>'
                    f'  </div>'
                    f'  <span class="prob-pct">{val:.2%}</span>'
                    f'</div>'
                )
            rows_html.append("</div>")
            st.markdown("".join(rows_html), unsafe_allow_html=True)

        with tab_cam:
            if res.get("gradcam_overlay") is not None and image is not None:
                img_left, img_right = st.columns(2, gap="medium")
                with img_left:
                    with st.container(border=True):
                        st.markdown("**Original Dermoscopy**")
                        st.image(image, use_container_width=True)
                        st.caption(f"Source: {record['image_source']}")
                with img_right:
                    with st.container(border=True):
                        st.markdown(f"**Grad-CAM Attribution ({top_code.upper()})**")
                        st.image(res["gradcam_overlay"], use_container_width=True)
                        st.caption("Target layer: EfficientNet-B0 final convolutional block")
                st.warning(
                    "Grad-CAM highlights spatial regions that influenced the model's logit for the top class. "
                    "It does not establish clinical causality, lesion boundary segmentation, or diagnostic accuracy."
                )
            else:
                st.info(
                    "Grad-CAM spatial attribution is unavailable for metadata-only checkpoints or when no image is attached."
                )

            st.markdown("**Recorded Evidence Checklist**")
            for item in evidence_bullets:
                st.markdown(f"- {item}")

        with tab_audit:
            audit_rows = [
                {"Field": "Checkpoint", "Value": record["checkpoint_name"]},
                {"Field": "Modality", "Value": modality_display(record["model_type"])},
                {"Field": "Compute Device", "Value": record["device"].upper()},
                {"Field": "Image Source", "Value": record["image_source"]},
                {
                    "Field": "Image Resolution",
                    "Value": f"{record['image_size'][0]} × {record['image_size'][1]} px"
                    if record["image_size"]
                    else "N/A",
                },
                {
                    "Field": "Patient Age",
                    "Value": f"{record['metadata']['age']} yrs"
                    if record["metadata"]["age"] is not None
                    else "Unknown / omitted",
                },
                {"Field": "Recorded Sex", "Value": str(record["metadata"]["sex"] or "Unknown / omitted")},
                {
                    "Field": "Anatomical Site",
                    "Value": str(record["metadata"]["localization"] or "Unknown / omitted"),
                },
            ]
            st.dataframe(pd.DataFrame(audit_rows), hide_index=True, use_container_width=True)

            sample_rec = record.get("sample_record")
            if sample_rec is not None:
                with st.expander("Held-out HAM10000 ground-truth reference (test split)", expanded=False):
                    gt_code = sample_rec["dx"]
                    matched = gt_code == top_code
                    st.markdown(
                        f"- **Lesion ID:** `{sample_rec['lesion_id']}`  |  **Image ID:** `{sample_rec['image_id']}`\n"
                        f"- **Dataset Ground Truth:** `{gt_code.upper()}` — {CLASS_NAMES.get(gt_code, gt_code)}\n"
                        f"- **Model Match:** {'Exact match' if matched else f'Mismatch (predicted {top_code.upper()})'}"
                    )

            export_payload = {
                "checkpoint": record["checkpoint_name"],
                "model_type": record["model_type"],
                "device": record["device"],
                "image_source": record["image_source"],
                "metadata": record["metadata"],
                "predicted_code": top_code,
                "predicted_name": top_name,
                "top_probability": top_prob,
                "runner_up_code": runner_code,
                "runner_up_probability": runner_prob,
                "margin": margin,
                "probabilities": probs,
                "disclaimer": DISCLAIMER,
            }
            st.download_button(
                "Export Structured Case JSON",
                data=json.dumps(export_payload, indent=2),
                file_name=f"ham10000_assessment_{record['image_source']}.json",
                mime="application/json",
                use_container_width=True,
            )
