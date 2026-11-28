"""Classic STA/LTA energy-ratio detector, implemented from scratch."""
import numpy as np


def sta_lta(x, n_sta, n_lta):
    """Trailing-window STA/LTA ratio of the signal energy.

    ratio[i] = mean(x^2 over the last n_sta samples ending at i)
             / mean(x^2 over the last n_lta samples ending at i).
    The first n_lta - 1 samples have no full LTA window and are set to 0.
    """
    if not 0 < n_sta < n_lta:
        raise ValueError("need 0 < n_sta < n_lta")
    x = np.asarray(x, dtype=float)
    n = len(x)
    ratio = np.zeros(n)
    if n < n_lta:
        return ratio
    c = np.concatenate(([0.0], np.cumsum(x ** 2)))
    i = np.arange(n_lta - 1, n)
    sta = (c[i + 1] - c[i + 1 - n_sta]) / n_sta
    lta = (c[i + 1] - c[i + 1 - n_lta]) / n_lta
    ratio[i] = sta / np.maximum(lta, 1e-12)
    return ratio


def detect_onset(ratio, threshold):
    """Index of the first sample where ratio exceeds threshold, else None."""
    above = np.flatnonzero(np.asarray(ratio) > threshold)
    return int(above[0]) if above.size else None
