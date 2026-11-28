import numpy as np

from cspc.metrics import false_alarm_rate, pick_errors, summarize


def test_pick_errors_signed_seconds_and_nan_for_miss():
    e = pick_errors([510, None, 390], [500, 500, 400], fs=100.0)
    assert np.isclose(e[0], 0.1)
    assert np.isnan(e[1])
    assert np.isclose(e[2], -0.1)


def test_summarize():
    s = summarize([0.1, -0.2, 3.0, np.nan], tol_s=1.0)
    assert s["n"] == 4
    assert s["detection_rate"] == 0.75
    assert s["hit_rate"] == 0.5
    assert np.isclose(s["median_abs_err_s"], 0.2)


def test_false_alarm_rate():
    assert false_alarm_rate([None, 5, None, None]) == 0.25
