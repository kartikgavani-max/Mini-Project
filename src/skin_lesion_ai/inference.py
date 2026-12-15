from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import torch
from PIL import Image

from .constants import CLASS_NAMES, DISCLAIMER
from .data import image_transforms
from .explain import GradCAM, overlay_heatmap
from .training import load_checkpoint_model
from .utils import get_device


class SkinLesionPredictor:
    def __init__(self, checkpoint_path: str | Path) -> None:
        self.checkpoint_path = Path(checkpoint_path).resolve()
        self.device = get_device()
        self.model, self.checkpoint = load_checkpoint_model(
            self.checkpoint_path, device=self.device
        )
        self.model_type = self.checkpoint["model_type"]
        self.class_codes = tuple(self.checkpoint["class_codes"])
        self.config = self.checkpoint["config"]
        self.transform = image_transforms(
            int(self.config["model"]["image_size"]), training=False
        )
        self.metadata_processor = None
        if self.model_type != "image":
            recorded_path = self.checkpoint.get("metadata_preprocessor")
            path = Path(recorded_path) if recorded_path else self.checkpoint_path.parent / f"{self.model_type}_metadata_preprocessor.joblib"
            if not path.is_absolute():
                path = self.checkpoint_path.parent / path
            self.metadata_processor = joblib.load(path)

    def _metadata_tensor(self, metadata: dict[str, Any] | None) -> torch.Tensor | None:
        if self.model_type == "image":
            return None
        if metadata is None:
            metadata = {"age": np.nan, "sex": np.nan, "localization": np.nan}
        def value_or_nan(value):
            return np.nan if value is None or value == "" else value

        frame = pd.DataFrame(
            [
                {
                    "age": value_or_nan(metadata.get("age", np.nan)),
                    "sex": value_or_nan(metadata.get("sex", np.nan)),
                    "localization": value_or_nan(metadata.get("localization", np.nan)),
                }
            ]
        )
        matrix = np.asarray(self.metadata_processor.transform(frame), dtype=np.float32)
        return torch.from_numpy(matrix).to(self.device)

    def predict(
        self,
        image: Image.Image | None,
        metadata: dict[str, Any] | None = None,
        explain: bool = False,
    ) -> dict[str, Any]:
        image_tensor = None
        if self.model_type != "metadata":
            if image is None:
                raise ValueError(f"Model type {self.model_type} requires an image")
            image_tensor = self.transform(image.convert("RGB")).unsqueeze(0).to(self.device)
        metadata_tensor = self._metadata_tensor(metadata)
        with torch.inference_mode():
            if self.model_type == "image":
                logits = self.model(image_tensor)
            elif self.model_type == "metadata":
                logits = self.model(None, metadata_tensor)
            else:
                logits = self.model(image_tensor, metadata_tensor)
            probabilities = torch.softmax(logits, dim=1)[0].cpu().numpy()
        predicted_index = int(probabilities.argmax())
        predicted_code = self.class_codes[predicted_index]
        result: dict[str, Any] = {
            "predicted_index": predicted_index,
            "predicted_code": predicted_code,
            "predicted_name": CLASS_NAMES.get(predicted_code, predicted_code),
            "probabilities": {
                code: float(probabilities[index])
                for index, code in enumerate(self.class_codes)
            },
            "disclaimer": DISCLAIMER,
        }
        if explain and image is not None and self.model_type != "metadata":
            encoder = self.model.encoder if self.model_type == "image" else self.model.image_encoder
            cam = GradCAM(self.model, encoder.features[-1])
            try:
                heatmap, _ = cam.generate(
                    image_tensor,
                    metadata_tensor if self.model_type == "multimodal" else None,
                    predicted_index,
                )
                result["gradcam_overlay"] = overlay_heatmap(image, heatmap)
            finally:
                cam.close()
        return result
