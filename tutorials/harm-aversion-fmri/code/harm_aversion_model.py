"""
Harm-aversion choice model (Crockett et al., 2014): simulate, fit, check recovery.

This is the command-line version of Part A of ../harm_aversion_tutorial.ipynb.
The data are simulated: the original harm-aversion datasets are available only
on request, so nothing here is a finding about people.

Model, for a choice between a more harmful option (more money, more shocks)
and a less harmful one:

    dV = (1 - kappa) * d_money - kappa * d_shocks
    P(choose more harmful) = 1 / (1 + exp(-gamma * dV))

Usage (from the repository root):

    python tutorials/harm-aversion-fmri/code/harm_aversion_model.py --people 40 --trials 150

Reference: Crockett, Kurth-Nelson, Siegel, Dayan & Dolan (2014), PNAS 111:17320,
doi:10.1073/pnas.1408988111.
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize
from scipy.special import expit

KAPPA_BOUNDS, GAMMA_BOUNDS = (0.001, 0.999), (0.01, 20.0)


def choice_prob(kappa, gamma, d_money, d_shocks):
    return expit(gamma * ((1 - kappa) * np.asarray(d_money) - kappa * np.asarray(d_shocks)))


def make_offers(n_trials: int, rng) -> pd.DataFrame:
    return pd.DataFrame({"d_money": rng.uniform(0.5, 10, n_trials).round(1),
                         "d_shocks": rng.integers(1, 11, n_trials).astype(float)})


def simulate(offers: pd.DataFrame, kappa: float, gamma: float, rng) -> np.ndarray:
    p = choice_prob(kappa, gamma, offers["d_money"], offers["d_shocks"])
    return (rng.random(len(p)) < p).astype(int)


def neg_log_lik(params, d_money, d_shocks, choice):
    p = np.clip(choice_prob(params[0], params[1], d_money, d_shocks), 1e-9, 1 - 1e-9)
    return -np.sum(choice * np.log(p) + (1 - choice) * np.log(1 - p))


def fit(offers: pd.DataFrame, choice: np.ndarray, n_starts: int = 10, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    args = (offers["d_money"].to_numpy(), offers["d_shocks"].to_numpy(), choice)
    best = None
    for _ in range(n_starts):
        x0 = [rng.uniform(0.1, 0.9), rng.uniform(0.2, 5.0)]
        res = minimize(neg_log_lik, x0, args=args, method="L-BFGS-B", bounds=[KAPPA_BOUNDS, GAMMA_BOUNDS])
        if best is None or res.fun < best.fun:
            best = res
    return {"kappa": best.x[0], "gamma": best.x[1], "nll": best.fun}


def recovery_study(n_people: int, n_trials: int, seed: int = 2024) -> pd.DataFrame:
    """Simulate deciders with kappa_other > kappa_self built in, then refit each condition."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_people):
        gamma = float(np.clip(rng.lognormal(np.log(1.5), 0.4), 0.3, 6))
        for cond, mean in [("self", 0.35), ("other", 0.50)]:
            kappa = float(np.clip(rng.normal(mean, 0.12), 0.05, 0.95))
            offers = make_offers(n_trials, rng)
            est = fit(offers, simulate(offers, kappa, gamma, rng), seed=i)
            rows.append({"person": i, "condition": cond, "true_kappa": kappa, "est_kappa": est["kappa"]})
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--people", type=int, default=40)
    parser.add_argument("--trials", type=int, default=150, help="trials per condition")
    args = parser.parse_args()

    rec = recovery_study(args.people, args.trials)
    r = np.corrcoef(rec.true_kappa, rec.est_kappa)[0, 1]
    wide = rec.pivot(index="person", columns="condition", values="est_kappa")
    t, p = stats.ttest_rel(wide["other"], wide["self"])
    print(f"Simulated {args.people} deciders x 2 conditions x {args.trials} trials (SIMULATED DATA)")
    print(f"Recovery of kappa: r = {r:.2f}")
    print(f"Estimated kappa self {wide['self'].mean():.2f}, other {wide['other'].mean():.2f}; "
          f"paired t({len(wide) - 1}) = {t:.2f}, p = {p:.1e} (built into the simulation)")


if __name__ == "__main__":
    main()
