import numpy as np
import pandas as pd

from cspc.run_ims_sensitivity import WINDOWS, main


def test_output_shape_and_step_is_found(tmp_path):
    n = 1000
    rng = np.random.default_rng(0)
    d = {"time": pd.date_range("2003-10-22", periods=n, freq="10min")}
    for ch in (1, 3, 5, 7):
        x = rng.normal(0.15, 0.005, n)
        if ch == 5:
            x[800:] += 0.5
        d[f"rms_ch{ch}"] = x
    f = tmp_path / "f.csv"
    pd.DataFrame(d).to_csv(f, index=False)
    out = main(str(f), str(tmp_path / "o.csv"))
    assert len(out) == 4 * len(WINDOWS)
    m5 = out[(out["channel"] == 5) & (out["n_lta"] == 96)]["max_ratio"].iloc[0]
    m1 = out[(out["channel"] == 1) & (out["n_lta"] == 96)]["max_ratio"].iloc[0]
    assert m5 > 3 > m1
