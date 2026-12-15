from __future__ import annotations

import torch

from skin_lesion_ai.models import ImageClassifier, MetadataClassifier, MultimodalClassifier


def test_model_forward_shapes() -> None:
    images = torch.randn(2, 3, 64, 64)
    metadata = torch.randn(2, 11)

    image_model = ImageClassifier(num_classes=7, pretrained=False, dropout=0.1)
    assert image_model(images).shape == (2, 7)

    metadata_model = MetadataClassifier(
        input_dim=11, num_classes=7, hidden_dims=(16, 8), dropout=0.1
    )
    assert metadata_model(None, metadata).shape == (2, 7)

    multimodal_model = MultimodalClassifier(
        metadata_dim=11,
        num_classes=7,
        metadata_hidden=(16, 8),
        fusion_hidden=16,
        pretrained=False,
        dropout=0.1,
    )
    assert multimodal_model(images, metadata).shape == (2, 7)

