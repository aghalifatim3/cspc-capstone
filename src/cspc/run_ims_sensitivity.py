"""Window-length sensitivity of the STA/LTA ratio on the IMS RMS series."""
import sys
from pathlib import Path

import pandas as pd

from cspc.run_ims import CHANNELS
from cspc.stalta import sta_lta

WINDOWS = ((3, 48), (6, 96), (12, 192), (24, 384))


def main(features_csv, out_csv):
    d = pd.read_csv(features_csv, parse_dates=["time"])
    rows = []
    for n_sta, n_lta in WINDOWS:
        for ch in CHANNELS:
            r = sta_lta(d[f"rms_ch{ch}"].to_numpy(), n_sta, n_lta)
            rows.append({"n_sta": n_sta, "n_lta": n_lta, "channel": ch,
                         "max_ratio": float(r.max()), "time_of_max": d["time"].iloc[r.argmax()]})
    out = pd.DataFrame(rows)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_csv, index=False)
    print(out.assign(max_ratio=out["max_ratio"].round(2)).to_string(index=False))
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
