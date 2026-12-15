from __future__ import annotations

CLASS_CODES = ("akiec", "bcc", "bkl", "df", "mel", "nv", "vasc")

CLASS_NAMES = {
    "akiec": "Actinic keratoses and intraepithelial carcinoma",
    "bcc": "Basal cell carcinoma",
    "bkl": "Benign keratosis-like lesion",
    "df": "Dermatofibroma",
    "mel": "Melanoma",
    "nv": "Melanocytic nevus",
    "vasc": "Vascular lesion",
}

REQUIRED_METADATA_COLUMNS = (
    "lesion_id",
    "image_id",
    "dx",
    "age",
    "sex",
    "localization",
)

DISCLAIMER = (
    "Educational research prototype only. This system is not clinically validated and must "
    "not be used for diagnosis, treatment decisions, or emergency medical guidance."
)

