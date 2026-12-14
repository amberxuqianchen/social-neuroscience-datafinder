"""
Companion script for the NARPS part of the "Value-Based Modeling" tutorial.

  prepare   Rebuild ../data/narps_choices.csv.gz and ../data/narps_participants.csv
            from a local copy of OpenNeuro ds001734 (only the participants.tsv and
            the sub-*/func/*_task-MGT_run-*_events.tsv files are needed).

  fit       Fit the loss-aversion model to every participant in the bundled table
            and write ../results/narps_fits.csv. The notebook does the same fit
            step by step; this is the headless version.

Usage (from the repository root):

    python tutorials/harm-aversion-fmri/code/narps_behavioral_modeling.py prepare --bids ds001734
    python tutorials/harm-aversion-fmri/code/narps_behavioral_modeling.py fit

Model: P(accept) = logistic(mu * (0.5 * gain - 0.5 * lambda * loss)), fitted by
maximum likelihood with lambda in [0.1, 8] and mu in [0.001, 10].

Data: Botvinik-Nezer et al. (2019), Scientific Data 6:106,
doi:10.1038/s41597-019-0113-7; OpenNeuro ds001734, licence CC0.
"""

from __future__ import annotations

import argparse
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

TUTORIAL_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = TUTORIAL_DIR / "data"
RESULTS_DIR = TUTORIAL_DIR / "results"
LAMBDA_BOUNDS, MU_BOUNDS = (0.1, 8.0), (1e-3, 10.0)


def prepare(bids_dir: Path) -> None:
    participants = pd.read_csv(bids_dir / "participants.tsv", sep="\t")
    frames = []
    for f in sorted(glob.glob(str(bids_dir / "sub-*" / "func" / "*_task-MGT_run-*_events.tsv"))):
        path = Path(f)
        ev = pd.read_csv(path, sep="\t")
        ev.insert(0, "subject", path.parts[-3])
        ev.insert(1, "run", int(path.name.split("run-")[1][:2]))
        ev.insert(2, "trial", np.arange(1, len(ev) + 1))
        frames.append(ev)
    if not frames:
        raise FileNotFoundError(f"No task-MGT events under {bids_dir}")
    choices = pd.concat(frames, ignore_index=True).rename(
        columns={"RT": "rt", "participant_response": "response"})
    choices = choices.merge(participants[["participant_id", "group"]], left_on="subject",
                            right_on="participant_id").drop(columns="participant_id")
    cols = ["subject", "group", "run", "trial", "onset", "duration", "gain", "loss", "rt", "response"]
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    choices[cols].to_csv(DATA_DIR / "narps_choices.csv.gz", index=False)
    participants.rename(columns={"participant_id": "subject"}).to_csv(DATA_DIR / "narps_participants.csv", index=False)
    print(f"Wrote {len(choices):,} trials from {choices.subject.nunique()} participants to {DATA_DIR}")


def neg_log_lik(params, gain, loss, accepted):
    lam, mu = params
    p = np.clip(expit(mu * (0.5 * gain - 0.5 * lam * loss)), 1e-9, 1 - 1e-9)
    return -np.sum(accepted * np.log(p) + (1 - accepted) * np.log(1 - p))


def fit_loss_aversion(gain, loss, accepted, n_starts=10, seed=0):
    """Maximum-likelihood (lambda, mu, negative log-likelihood) from several starting points."""
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_starts):
        x0 = [rng.uniform(0.5, 3.0), rng.uniform(0.05, 1.0)]
        res = minimize(neg_log_lik, x0, args=(gain, loss, accepted), method="L-BFGS-B",
                       bounds=[LAMBDA_BOUNDS, MU_BOUNDS])
        if best is None or res.fun < best.fun:
            best = res
    return best.x[0], best.x[1], best.fun


def fit_all(choices: pd.DataFrame) -> pd.DataFrame:
    valid = choices[choices["response"] != "NoResp"].copy()
    valid["accepted"] = valid["response"].str.contains("accept").astype(int)
    rows = []
    for subject, d in valid.groupby("subject"):
        g, l, a = (d[c].to_numpy(float) for c in ["gain", "loss", "accepted"])
        lam, mu, nll = fit_loss_aversion(g, l, a)
        rows.append({"subject": subject, "group": d["group"].iloc[0], "n_trials": len(d), "accept_rate": a.mean(),
                     "lambda": lam, "mu": mu, "neg_log_lik": nll,
                     "at_bound": bool(np.isclose(lam, LAMBDA_BOUNDS).any() or np.isclose(mu, MU_BOUNDS[1]))})
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--bids", type=Path, default=Path("ds001734"))
    sub.add_parser("fit")
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.bids)
    else:
        fits = fit_all(pd.read_csv(DATA_DIR / "narps_choices.csv.gz"))
        RESULTS_DIR.mkdir(exist_ok=True)
        fits.to_csv(RESULTS_DIR / "narps_fits.csv", index=False)
        print(fits.groupby("group")[["lambda", "mu"]].median().round(2))
        print(f"Saved {len(fits)} fits to {RESULTS_DIR / 'narps_fits.csv'}")


if __name__ == "__main__":
    main()
