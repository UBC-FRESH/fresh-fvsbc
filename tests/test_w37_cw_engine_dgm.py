"""W37 gives CW a height-diameter form in CWH, fitted against engine DGM."""

from __future__ import annotations

import gzip
from pathlib import Path

_PATCH = (
    Path(__file__).resolve().parents[1] / "notes/reference/calibration/w37-cw-engine-dgm.patch.gz"
)


def test_w37_patch_carries_the_cw_height_form() -> None:
    text = gzip.decompress(_PATCH.read_bytes()).decode("utf-8")
    assert "2.1859" in text
    assert "0.0866*DGM" in text
    assert "MAX(0.0, HTM-30.0)" in text
    assert "CWH" in text
