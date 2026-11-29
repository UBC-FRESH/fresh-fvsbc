"""The dominant-height estimator used to compare FVS ``TopHt`` fairly."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from fresh_fvsbc.backtest import dominant_height


def _trees(heights: list[float], weights: list[float]) -> pd.DataFrame:
    """Return a minimal tree frame."""
    return pd.DataFrame({"HEIGHT": heights, "phf": weights})


def test_dominant_height_averages_the_tallest_trees() -> None:
    """With a 100 TPH ceiling, 50 TPH trees all count."""
    frame = _trees([10.0, 20.0, 30.0], [50.0, 50.0, 50.0])
    assert dominant_height(frame, tph=100.0) == pytest.approx(25.0)


def test_dominant_height_keeps_only_the_top_band() -> None:
    """A 50 TPH ceiling selects only the tallest tree."""
    frame = _trees([10.0, 20.0, 30.0], [50.0, 50.0, 50.0])
    assert dominant_height(frame, tph=50.0) == pytest.approx(30.0)


def test_dominant_height_weights_by_expansion_factor() -> None:
    """A dense tree dominates the mean."""
    frame = _trees([10.0, 20.0], [10.0, 90.0])
    assert dominant_height(frame, tph=100.0) == pytest.approx(19.0)


def test_dominant_height_ignores_missing_heights() -> None:
    """A tree with no height is not a candidate."""
    frame = _trees([math.nan, 20.0], [100.0, 100.0])
    assert dominant_height(frame, tph=100.0) == pytest.approx(20.0)


def test_dominant_height_returns_nan_for_no_trees() -> None:
    """An empty plot has no dominant height."""
    assert math.isnan(dominant_height(_trees([], []), tph=200.0))


def test_dominant_height_rejects_a_non_positive_ceiling() -> None:
    """The ceiling is a count per hectare."""
    with pytest.raises(ValueError, match="tph must be positive"):
        dominant_height(_trees([10.0], [1.0]), tph=0.0)
