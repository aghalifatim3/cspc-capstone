import numpy as np
import pytest

from cspc.stalta import detect_onset, sta_lta


def test_detects_burst_in_noise():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, 6000)
    x[3000:] += rng.normal(0, 8, 3000)
    onset = detect_onset(sta_lta(x, 50, 1000), 4.0)
    assert onset is not None
    assert 3000 <= onset < 3150


def test_pure_noise_no_trigger():
    x = np.random.default_rng(1).normal(0, 1, 6000)
    assert detect_onset(sta_lta(x, 50, 1000), 4.0) is None


def test_constant_signal_gives_ratio_one():
    r = sta_lta(np.ones(500), 10, 100)
    assert len(r) == 500
    assert np.allclose(r[99:], 1.0)
    assert np.all(r[:99] == 0.0)


def test_short_signal_returns_zeros():
    assert np.all(sta_lta(np.ones(50), 10, 100) == 0.0)


def test_invalid_windows_raise():
    with pytest.raises(ValueError):
        sta_lta(np.ones(500), 100, 10)
