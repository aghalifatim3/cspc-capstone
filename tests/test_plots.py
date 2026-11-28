from pathlib import Path

import numpy as np
import pandas as pd

from cspc.plots import plot_ims, plot_stead
from cspc.run_ims import main as run_ims

IMS = Path(__file__).resolve().parents[1] / "data" / "sample" / "ims" / "ims_features.csv"


def test_plot_stead_writes_png(tmp_path):
    pd.DataFrame({
        "group": ["all", "snr_low", "snr_mid", "snr_high"],
        "detection_rate": [0.8, 0.6, 0.8, 1.0],
        "hit_rate": [0.7, 0.5, 0.8, 0.9],
        "snr_min_db": [np.nan, 5.0, 19.0, 30.0],
        "snr_max_db": [np.nan, 18.0, 29.0, 70.0],
    }).to_csv(tmp_path / "m.csv", index=False)
    pd.DataFrame({"trace_name": ["a", "b", "c"], "snr_db": [10, 20, 30],
                  "error_s": [0.1, np.nan, -0.2]}).to_csv(tmp_path / "e.csv", index=False)
    plot_stead(tmp_path / "m.csv", tmp_path / "e.csv", tmp_path / "s.png")
    assert (tmp_path / "s.png").stat().st_size > 1000


def test_plot_ims_writes_png(tmp_path):
    run_ims(str(IMS), str(tmp_path / "ims.csv"))
    plot_ims(IMS, tmp_path / "ims.csv", tmp_path / "i.png")
    assert (tmp_path / "i.png").stat().st_size > 1000
