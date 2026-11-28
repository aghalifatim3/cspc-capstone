import numpy as np
import pandas as pd

from cspc.run_ims import main


def _features(n=2000, step=1500):
    rng = np.random.default_rng(0)
    d = {"time": pd.date_range("2003-10-22 12:00", periods=n, freq="10min")}
    for ch in (1, 3, 5, 7):
        rms = rng.normal(0.15, 0.005, n)
        kurt = rng.normal(1.0, 0.1, n)
        if ch in (5, 7):
            rms[step:] += 0.45
            kurt[step:] += 5.0
        d[f"rms_ch{ch}"] = rms
        d[f"kurt_ch{ch}"] = kurt
    return pd.DataFrame(d)


def test_faulty_channel_detected_and_healthy_channel_silent(tmp_path):
    f = tmp_path / "features.csv"
    _features().to_csv(f, index=False)
    out = main(str(f), str(tmp_path / "out.csv"))
    r5 = out[(out["channel"] == 5) & (out["threshold"] == 3.0)].iloc[0]
    assert pd.notna(r5["sta_lta_onset"]) and pd.notna(r5["reference_onset"])
    assert abs(r5["lead_hours"]) <= 1.0
    r1 = out[(out["channel"] == 1) & (out["threshold"] == 3.0)].iloc[0]
    assert pd.isna(r1["sta_lta_onset"])
