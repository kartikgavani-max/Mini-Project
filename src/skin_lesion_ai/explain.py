from __future__ import annotations

from pathlib import Path

from matplotlib import colormaps
import numpy as np
import torch
from PIL import Image


class GradCAM:
    def __init__(self, model: torch.nn.Module, target_layer: torch.nn.Module) -> None:
        self.model = model
        self.target_layer = target_layer
        self.activations: torch.Tensor | None = None
        self.gradients: torch.Tensor | None = None
        self.forward_handle = target_layer.register_forward_hook(self._save_activation)
        self.backward_handle = target_layer.register_full_backward_hook(self._save_gradient)

    def _save_activation(self, module, inputs, output) -> None:
        self.activations = output.detach()

    def _save_gradient(self, module, grad_input, grad_output) -> None:
        self.gradients = grad_output[0].detach()

    def close(self) -> None:
        self.forward_handle.remove()
        self.backward_handle.remove()

    def generate(
        self,
        image_tensor: torch.Tensor,
        metadata_tensor: torch.Tensor | None = None,
        class_index: int | None = None,
    ) -> tuple[np.ndarray, int]:
        self.model.zero_grad(set_to_none=True)
        if metadata_tensor is None:
            logits = self.model(image_tensor)
        else:
            logits = self.model(image_tensor, metadata_tensor)
        target = int(logits.argmax(dim=1).item()) if class_index is None else int(class_index)
        logits[:, target].sum().backward()
        if self.activations is None or self.gradients is None:
            raise RuntimeError("Grad-CAM hooks did not capture activations and gradients")
        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        heatmap = (weights * self.activations).sum(dim=1)
        heatmap = torch.relu(heatmap)
        heatmap = torch.nn.functional.interpolate(
            heatmap.unsqueeze(1),
            size=image_tensor.shape[-2:],
            mode="bilinear",
            align_corners=False,
        ).squeeze()
        heatmap -= heatmap.min()
        heatmap /= heatmap.max().clamp_min(1e-8)
        return heatmap.detach().cpu().numpy(), target


def overlay_heatmap(
    image: Image.Image,
    heatmap: np.ndarray,
    alpha: float = 0.42,
) -> Image.Image:
    base = image.convert("RGB")
    resized = Image.fromarray(np.uint8(heatmap * 255), mode="L").resize(base.size)
    colored = colormaps["jet"](np.asarray(resized, dtype=np.float32) / 255.0)[..., :3]
    colored_image = Image.fromarray(np.uint8(colored * 255), mode="RGB")
    return Image.blend(base, colored_image, alpha=alpha)


def save_overlay(image: Image.Image, heatmap: np.ndarray, output_path: str | Path) -> None:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    overlay_heatmap(image, heatmap).save(output)
