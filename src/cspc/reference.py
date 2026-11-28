"""Kurtosis-based reference onset for the IMS bearing data (no ground truth exists)."""
import numpy as np


def kurtosis_reference_onset(kurt, n_base=1000, n_sigma=8, n_consec=3):
    """Index of the first run of n_consec snapshots whose kurtosis exceeds
    median + n_sigma * MAD (robust sigma), with the baseline taken from the
    first n_base snapshots. Returns None if no such run exists."""
    k = np.asarray(kurt, dtype=float)
    base = k[:n_base]
    med = np.median(base)
    mad = 1.4826 * np.median(np.abs(base - med))
    above = (k > med + n_sigma * mad).astype(int)
    run = np.convolve(above, np.ones(n_consec, dtype=int), "valid") == n_consec
    idx = np.flatnonzero(run)
    return int(idx[0]) if idx.size else None
