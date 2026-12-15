from __future__ import annotations

import pandas as pd

from skin_lesion_ai.evaluation import apply_controlled_missingness


def test_controlled_missingness_is_reproducible() -> None:
    frame = pd.DataFrame(
        {
            "age": [20, 30, 40, 50, 60],
            "sex": ["female", "male", "female", "male", "female"],
            "localization": ["back"] * 5,
        }
    )
    first, first_counts = apply_controlled_missingness(
        frame, ["age", "sex", "localization"], 0.4, seed=123
    )
    second, second_counts = apply_controlled_missingness(
        frame, ["age", "sex", "localization"], 0.4, seed=123
    )
    pd.testing.assert_frame_equal(first, second)
    assert first_counts == second_counts

