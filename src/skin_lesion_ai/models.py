from __future__ import annotations

from collections.abc import Sequence

import torch
from torch import nn
from torchvision.models import EfficientNet_B0_Weights, efficientnet_b0


class ImageEncoder(nn.Module):
    def __init__(self, pretrained: bool = True, dropout: float = 0.3) -> None:
        super().__init__()
        weights = EfficientNet_B0_Weights.DEFAULT if pretrained else None
        network = efficientnet_b0(weights=weights)
        self.features = network.features
        self.pool = network.avgpool
        self.dropout = nn.Dropout(dropout)
        self.output_dim = network.classifier[1].in_features

    def forward(self, image: torch.Tensor) -> torch.Tensor:
        features = self.features(image)
        features = self.pool(features)
        features = torch.flatten(features, 1)
        return self.dropout(features)


class ImageClassifier(nn.Module):
    def __init__(self, num_classes: int, pretrained: bool = True, dropout: float = 0.3) -> None:
        super().__init__()
        self.encoder = ImageEncoder(pretrained=pretrained, dropout=dropout)
        self.classifier = nn.Linear(self.encoder.output_dim, num_classes)

    def forward(self, image: torch.Tensor, metadata: torch.Tensor | None = None) -> torch.Tensor:
        return self.classifier(self.encoder(image))


class MetadataEncoder(nn.Module):
    def __init__(
        self,
        input_dim: int,
        hidden_dims: Sequence[int] = (64, 32),
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        current = input_dim
        for hidden in hidden_dims:
            layers.extend(
                [
                    nn.Linear(current, hidden),
                    nn.BatchNorm1d(hidden),
                    nn.ReLU(inplace=True),
                    nn.Dropout(dropout),
                ]
            )
            current = hidden
        self.network = nn.Sequential(*layers) if layers else nn.Identity()
        self.output_dim = current

    def forward(self, metadata: torch.Tensor) -> torch.Tensor:
        return self.network(metadata)


class MetadataClassifier(nn.Module):
    def __init__(
        self,
        input_dim: int,
        num_classes: int,
        hidden_dims: Sequence[int] = (64, 32),
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        self.encoder = MetadataEncoder(input_dim, hidden_dims, dropout)
        self.classifier = nn.Linear(self.encoder.output_dim, num_classes)

    def forward(self, image: torch.Tensor | None, metadata: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.encoder(metadata))


class MultimodalClassifier(nn.Module):
    def __init__(
        self,
        metadata_dim: int,
        num_classes: int,
        metadata_hidden: Sequence[int] = (64, 32),
        fusion_hidden: int = 128,
        pretrained: bool = True,
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        self.image_encoder = ImageEncoder(pretrained=pretrained, dropout=dropout)
        self.metadata_encoder = MetadataEncoder(metadata_dim, metadata_hidden, dropout)
        fusion_dim = self.image_encoder.output_dim + self.metadata_encoder.output_dim
        self.fusion = nn.Sequential(
            nn.Linear(fusion_dim, fusion_hidden),
            nn.BatchNorm1d(fusion_hidden),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(fusion_hidden, num_classes),
        )

    def forward(self, image: torch.Tensor, metadata: torch.Tensor) -> torch.Tensor:
        image_features = self.image_encoder(image)
        metadata_features = self.metadata_encoder(metadata)
        return self.fusion(torch.cat([image_features, metadata_features], dim=1))


def build_model(
    model_type: str,
    num_classes: int,
    metadata_dim: int | None,
    config: dict,
) -> nn.Module:
    model_config = config["model"]
    dropout = float(model_config["dropout"])
    pretrained = bool(model_config["pretrained"])
    if model_type == "image":
        return ImageClassifier(num_classes, pretrained=pretrained, dropout=dropout)
    if metadata_dim is None:
        raise ValueError(f"metadata_dim is required for model type {model_type}")
    if model_type == "metadata":
        return MetadataClassifier(
            metadata_dim,
            num_classes,
            hidden_dims=model_config["metadata_hidden"],
            dropout=dropout,
        )
    if model_type == "multimodal":
        return MultimodalClassifier(
            metadata_dim,
            num_classes,
            metadata_hidden=model_config["metadata_hidden"],
            fusion_hidden=int(model_config["fusion_hidden"]),
            pretrained=pretrained,
            dropout=dropout,
        )
    raise ValueError(f"Unknown model type: {model_type}")

