"""
Companion script for the NARPS part of the "Value-Based Modeling" tutorial.

  prepare   Validate participants.tsv and all 432 task-MGT events files from
            OpenNeuro ds001734, then rebuild the tables in ../results/prepared/.

  fit       Fit the loss-aversion model to every participant in the bundled table
            and write ../results/narps_cli_fits.csv. The notebook saves its
            diagnostic columns separately in ../results/narps_fits.csv.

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
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

TUTORIAL_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = TUTORIAL_DIR / "data"
RESULTS_DIR = TUTORIAL_DIR / "results"
LAMBDA_BOUNDS, MU_BOUNDS = (0.1, 8.0), (1e-3, 10.0)


def prepare(bids_dir: Path, out_dir: Path = RESULTS_DIR / "prepared") -> None:
    """Rebuild the teaching tables only after validating the full NARPS design."""
    out_dir = out_dir.resolve()
    if out_dir.is_relative_to(DATA_DIR.resolve()) or (
        out_dir.exists() and DATA_DIR.exists() and out_dir.samefile(DATA_DIR)
    ):
        raise ValueError("Choose an output directory outside the bundled data/ folder.")
    participants = pd.read_csv(bids_dir / "participants.tsv", sep="\t")
    participant_columns = ["participant_id", "group", "gender", "age"]
    if not set(participant_columns).issubset(participants.columns):
        raise ValueError(f"Expected participants.tsv columns: {', '.join(participant_columns)}.")
    participants = participants[participant_columns]
    if (len(participants) != 108 or participants["participant_id"].nunique() != 108
            or participants["group"].value_counts().to_dict() != {"equalIndifference": 54, "equalRange": 54}):
        raise ValueError("Expected 108 unique NARPS participants, 54 in each design group.")
    inputs = [
        (subject, run, bids_dir / subject / "func" / f"{subject}_task-MGT_run-{run:02d}_events.tsv")
        for subject in sorted(participants["participant_id"]) for run in range(1, 5)
    ]
    missing = [path for _, _, path in inputs if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} of 432 NARPS events files. First missing: {missing[0]}")

    frames = []
    event_columns = {"onset", "duration", "gain", "loss", "RT", "participant_response"}
    for subject, run, path in inputs:
        ev = pd.read_csv(path, sep="\t")
        if not event_columns.issubset(ev.columns):
            raise ValueError(f"Missing columns in {path.name}: {', '.join(sorted(event_columns - set(ev.columns)))}")
        if len(ev) != 64:
            raise ValueError(f"Expected 64 trials in {path.name}, found {len(ev)}.")
        ev.insert(0, "subject", subject)
        ev.insert(1, "run", run)
        ev.insert(2, "trial", np.arange(1, len(ev) + 1))
        frames.append(ev)
    choices = pd.concat(frames, ignore_index=True).rename(
        columns={"RT": "rt", "participant_response": "response"})
    choices = choices.merge(participants[["participant_id", "group"]], left_on="subject",
                            right_on="participant_id").drop(columns="participant_id")
    cols = ["subject", "group", "run", "trial", "onset", "duration", "gain", "loss", "rt", "response"]
    responses = {"strongly_accept", "weakly_accept", "strongly_reject", "weakly_reject", "NoResp"}
    if not choices["response"].isin(responses).all() or (choices["response"] == "NoResp").sum() != 194:
        raise ValueError("Expected the four NARPS response labels plus 194 NoResp trials.")
    for (subject, group), trials in choices.groupby(["subject", "group"]):
        gains = range(10, 41, 2) if group == "equalIndifference" else range(5, 21)
        expected = {(gain, loss) for gain in gains for loss in range(5, 21)}
        if set(zip(trials.gain, trials.loss)) != expected:
            raise ValueError(f"Expected 256 distinct {group} gain–loss pairs for {subject}.")

    out_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out_dir) as tmp:
        stage = Path(tmp)
        choices[cols].to_csv(stage / "narps_choices.csv.gz", index=False)
        participants.rename(columns={"participant_id": "subject"}).to_csv(stage / "narps_participants.csv", index=False)
        for path in stage.iterdir():
            path.replace(out_dir / path.name)
    print(f"Wrote {len(choices):,} trials from {choices.subject.nunique()} participants to {out_dir}")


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
                     "at_bound": bool(np.isclose(lam, LAMBDA_BOUNDS).any() or np.isclose(mu, MU_BOUNDS).any())})
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--bids", type=Path, default=Path("ds001734"))
    p.add_argument("--out-dir", type=Path, default=RESULTS_DIR / "prepared",
                   help="Destination for rebuilt tables (default: results/prepared/)")
    sub.add_parser("fit")
    args = parser.parse_args()
    if args.command == "prepare":
        try:
            prepare(args.bids, args.out_dir)
        except (FileNotFoundError, ValueError) as exc:
            parser.error(str(exc))
    else:
        fits = fit_all(pd.read_csv(DATA_DIR / "narps_choices.csv.gz"))
        RESULTS_DIR.mkdir(exist_ok=True)
        destination = RESULTS_DIR / "narps_cli_fits.csv"
        fits.to_csv(destination, index=False)
        print(fits.groupby("group")[["lambda", "mu"]].median().round(2))
        print(f"Saved {len(fits)} fits to {destination}")


if __name__ == "__main__":
    main()
