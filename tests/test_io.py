from pathlib import Path

import numpy as np

from cspc.io import load_stead

SAMPLE = Path(__file__).resolve().parents[1] / "data" / "sample" / "stead"


def test_load_stead_sample():
    meta, signals = load_stead(SAMPLE)
    assert len(meta) == 400
    assert len(signals) == 400
    x = signals[meta["trace_name"].iloc[0]]
    assert x.shape == (6000,)
    assert abs(x.mean()) < 1e-9
    assert np.isfinite(x).all()
