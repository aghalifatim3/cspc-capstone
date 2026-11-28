"""STEAD-derived STA/LTA on the IMS RMS series vs. the kurtosis reference onset."""
import sys
from pathlib import Path

import pandas as pd

from cspc.reference import kurtosis_reference_onset
from cspc.stalta import detect_onset, sta_lta

N_STA, N_LTA = 6, 96  # same 1:16 ratio as the STEAD optimum (25:400)
THR = (2.0, 3.0, 4.0, 5.0, 6.0, 8.5)  # 8.5 = threshold transferred from STEAD
CHANNELS = (1, 3, 5, 7)  # 5 and 7: failing bearings; 1 and 3: healthy controls


def main(features_csv, out_csv):
    d = pd.read_csv(features_csv, parse_dates=["time"])
    rows = []
    for ch in CHANNELS:
        ref_idx = kurtosis_reference_onset(d[f"kurt_ch{ch}"])
        ref_t = d["time"].iloc[ref_idx] if ref_idx is not None else pd.NaT
        ratio = sta_lta(d[f"rms_ch{ch}"].to_numpy(), N_STA, N_LTA)
        for thr in THR:
            i = detect_onset(ratio, thr)
            det_t = d["time"].iloc[i] if i is not None else pd.NaT
            lead = (ref_t - det_t).total_seconds() / 3600 if pd.notna(ref_t) and pd.notna(det_t) else float("nan")
            rows.append({"channel": ch, "threshold": thr, "sta_lta_onset": det_t,
                         "reference_onset": ref_t, "lead_hours": lead})
    out = pd.DataFrame(rows)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_csv, index=False)
    print(out.assign(lead_hours=out["lead_hours"].round(1)).to_string(index=False))
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
