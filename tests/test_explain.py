from __future__ import annotations

import numpy as np
from PIL import Image

from skin_lesion_ai.explain import overlay_heatmap


def test_overlay_heatmap_preserves_image_size() -> None:
    image = Image.new("RGB", (80, 60), color=(180, 140, 120))
    heatmap = np.linspace(0, 1, 24 * 24, dtype=np.float32).reshape(24, 24)
    overlay = overlay_heatmap(image, heatmap)
    assert overlay.mode == "RGB"
    assert overlay.size == image.size

