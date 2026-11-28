import numpy as np

from cspc.reference import kurtosis_reference_onset


def _baseline():
    return np.random.default_rng(0).normal(1.0, 0.1, 2000)


def test_finds_sustained_rise():
    k = _baseline()
    k[1500:] += 5.0
    assert kurtosis_reference_onset(k) == 1500


def test_no_rise_returns_none():
    assert kurtosis_reference_onset(_baseline()) is None


def test_isolated_spike_is_ignored():
    k = _baseline()
    k[1500] += 50.0
    assert kurtosis_reference_onset(k) is None
