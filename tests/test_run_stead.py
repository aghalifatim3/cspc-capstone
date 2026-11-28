import numpy as np
import pandas as pd

from cspc.run_stead import mean_snr, split


def test_mean_snr_parses_string():
    assert np.isclose(mean_snr("[10.0 20.0 30.0]"), 20.0)


def test_split_is_disjoint_and_stratified():
    meta = pd.DataFrame({
        "trace_name": [f"t{i}" for i in range(40)],
        "trace_category": ["earthquake_local"] * 30 + ["noise"] * 10,
    })
    tune, test = split(meta)
    assert set(tune.index).isdisjoint(test.index)
    assert len(tune) + len(test) == 40
    assert (tune["trace_category"] == "noise").sum() == 5
    assert (tune["trace_category"] == "earthquake_local").sum() == 15
