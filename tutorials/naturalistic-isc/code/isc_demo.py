"""
Inter-subject correlation (ISC) mechanics on simulated data.

Command-line version of Sections 1 and 2 of ../isc_tutorial.ipynb:

1. Simulate participants watching the same "movie": each region mixes a shared,
   stimulus-locked signal with private noise.
2. Compute leave-one-out ISC and average it in Fisher-z space.
3. Show that a one-sample t-test on ISC values is too liberal when nothing is
   shared, while a circular-shift null keeps close to the nominal 5%.

Usage (from the repository root):

    python tutorials/naturalistic-isc/code/isc_demo.py
"""

from __future__ import annotations

import numpy as np
from scipy import signal, stats

SHARED_FRACTION = {"sensory": 0.5, "social": 0.3, "control": 0.0}


def leave_one_out_isc(ts: np.ndarray) -> np.ndarray:
    """ts: (participants, timepoints[, regions]) -> ISC per participant[, region]."""
    squeeze = ts.ndim == 2
    x = ts[..., None] if squeeze else ts
    z = (x - x.mean(axis=1, keepdims=True)) / x.std(axis=1, keepdims=True)
    n = z.shape[0]
    total = z.sum(axis=0)
    out = np.empty((n, z.shape[2]))
    for i in range(n):
        others = (total - z[i]) / (n - 1)
        others = (others - others.mean(axis=0)) / others.std(axis=0)
        out[i] = np.mean(z[i] * others, axis=0)
    return out[:, 0] if squeeze else out


def fisher_mean(r, axis=0):
    return np.tanh(np.nanmean(np.arctanh(np.clip(r, -0.999999, 0.999999)), axis=axis))


def circular_shift(ts: np.ndarray, rng) -> np.ndarray:
    return np.stack([np.roll(x, rng.integers(1, ts.shape[1]), axis=0) for x in ts])


def simulate_movie(n_participants=20, n_timepoints=300, seed=0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    regions = []
    for c in SHARED_FRACTION.values():
        shared = rng.standard_normal(n_timepoints)
        regions.append(np.sqrt(c) * shared + np.sqrt(1 - c) * rng.standard_normal((n_participants, n_timepoints)))
    return np.stack(regions, axis=-1)


def false_positive_rates(n_datasets=200, n_shifts=200, phi=0.5, seed=1) -> dict:
    rng = np.random.default_rng(seed)
    hits = {"t-test": 0, "circular shift": 0}
    for _ in range(n_datasets):
        noise = signal.lfilter([1], [1, -phi], rng.standard_normal((10, 163)), axis=1)
        r = leave_one_out_isc(noise)
        observed = fisher_mean(r)
        hits["t-test"] += stats.ttest_1samp(np.arctanh(r), 0, alternative="greater").pvalue < 0.05
        null = np.array([fisher_mean(leave_one_out_isc(circular_shift(noise, rng))) for _ in range(n_shifts)])
        hits["circular shift"] += (np.sum(null >= observed) + 1) / (n_shifts + 1) < 0.05
    return {k: v / n_datasets for k, v in hits.items()}


def main() -> None:
    isc = leave_one_out_isc(simulate_movie())
    print("Simulated data: 20 participants, 300 timepoints")
    for name, value in zip(SHARED_FRACTION, fisher_mean(isc)):
        print(f"  {name:8s} shared fraction {SHARED_FRACTION[name]:.1f} -> mean ISC {value:.3f}")
    print("\nFalse-positive rate with no shared signal (should be about 5%):")
    for test, rate in false_positive_rates().items():
        print(f"  {test:15s} {rate:.0%}")


if __name__ == "__main__":
    main()
