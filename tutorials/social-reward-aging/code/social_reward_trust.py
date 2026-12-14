"""
Companion script for the "Social Reward and Trust Across Adulthood" tutorial.

The notebook (../social_reward_tutorial.ipynb) is the tutorial. This script does
the two jobs that do not belong in a teaching notebook:

  prepare   Rebuild the small tables in ../data/ from a local copy of OpenNeuro
            ds005123 (only the trust-task events.tsv files and participants.tsv
            are needed; no imaging).

  glm       Fit one first-level GLM on one raw trust-task BOLD run and save
            z-maps for "all choices > baseline" and "friend > stranger".
            The notebook's optional GLM section imports run_first_level().

Usage (from the repository root):

    python tutorials/social-reward-aging/code/social_reward_trust.py prepare --bids ds005123
    python tutorials/social-reward-aging/code/social_reward_trust.py glm --bids ds005123 --subject sub-10369

Data: Smith et al. (2024), Data in Brief 56:110810, doi:10.1016/j.dib.2024.110810;
OpenNeuro ds005123 (doi:10.18112/openneuro.ds005123.v1.1.3), released under CC0.
"""

from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

TUTORIAL_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = TUTORIAL_DIR / "data"
RESULTS_DIR = TUTORIAL_DIR / "results"
PARTNERS = ["computer", "stranger", "friend"]


# ---------------------------------------------------------------------------
# prepare: BIDS events -> tidy choice table
# ---------------------------------------------------------------------------

def read_trust_events(bids_dir: Path) -> pd.DataFrame:
    """Every row of every trust-task events.tsv, with subject and file columns."""
    files = sorted(glob.glob(str(bids_dir / "sub-*" / "func" / "*task-trust*_events.tsv")))
    if not files:
        raise FileNotFoundError(f"No trust-task events.tsv files under {bids_dir}")
    frames = []
    for f in files:
        path = Path(f)
        ev = pd.read_csv(path, sep="\t", na_values="n/a")
        ev["subject"] = path.parts[-3]
        ev["events_file"] = path.name
        ev["row_in_file"] = np.arange(len(ev))
        frames.append(ev)
    return pd.concat(frames, ignore_index=True)


def tidy_choices(events: pd.DataFrame) -> pd.DataFrame:
    """One row per choice event, raw values kept so learners can do the QC."""
    is_choice = events["trial_type"].fillna("").str.startswith("choice_")
    ch = events.loc[is_choice].copy()
    ch["partner"] = ch["trial_type"].str.replace("choice_", "", regex=False)
    out = pd.DataFrame(
        {
            "subject": ch["subject"],
            "events_file": ch["events_file"],
            "row_in_file": ch["row_in_file"],
            "onset": ch["onset"],
            "partner": ch["partner"],
            "option_low": ch["cLow"],
            "option_high": ch["cHigh"],
            "choice": ch["choice"],
            "invested": ch["trust_value"],
            "rt": ch["response_time"],
        }
    )
    return out.reset_index(drop=True)


def prepare(bids_dir: Path) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    events = read_trust_events(bids_dir)
    choices = tidy_choices(events)
    choices.to_csv(DATA_DIR / "trust_choices.csv", index=False)

    participants = pd.read_csv(bids_dir / "participants.tsv", sep="\t")
    files_per_subject = events.groupby("subject")["events_file"].nunique()
    participants = participants[["participant_id", "age", "sex"]].copy()
    participants["n_trust_event_files"] = (
        participants["participant_id"].map(files_per_subject).fillna(0).astype(int)
    )
    participants.to_csv(DATA_DIR / "participants.csv", index=False)

    # One complete events file (choices and outcomes) for the design-matrix demo.
    demo = "sub-10369"
    src = bids_dir / demo / "func" / f"{demo}_task-trust_run-1_events.tsv"
    if src.exists():
        pd.read_csv(src, sep="\t").to_csv(
            DATA_DIR / src.name, sep="\t", index=False, na_rep="n/a"
        )
        bold = src.with_name(f"{demo}_task-trust_run-1_echo-1_part-mag_bold.nii.gz")
        meta_path = bold.with_name(bold.name.replace(".nii.gz", ".json"))
        if bold.exists() and meta_path.exists():
            import nibabel as nib

            meta = json.loads(meta_path.read_text())
            info = {
                "subject": demo,
                "repetition_time_s": meta["RepetitionTime"],
                "n_volumes": int(nib.load(str(bold)).shape[-1]),
                "flip_angle_deg": meta.get("FlipAngle"),
                "echo_time_s": meta.get("EchoTime"),
            }
            (DATA_DIR / f"{demo}_task-trust_run-1_bold_info.json").write_text(
                json.dumps(info, indent=2) + "\n"
            )

    print(f"Wrote {len(choices):,} choice rows from {choices.subject.nunique()} subjects to {DATA_DIR}")


# ---------------------------------------------------------------------------
# glm: one first-level model on one raw BOLD run
# ---------------------------------------------------------------------------

def glm_events(events_file: Path) -> pd.DataFrame:
    """Model every event, not only the ones in the contrast.

    Choices are split by partner (the regressors of interest). Outcomes and
    missed trials get their own regressors so their responses do not leak
    into the implicit baseline.
    """
    ev = pd.read_csv(events_file, sep="\t", na_values="n/a").dropna(subset=["onset"])
    label = ev["trial_type"].astype(str)
    trial_type = np.where(
        label.str.startswith("choice_"), label,
        np.where(label.str.startswith("outcome_"), "outcome", "missed_trial"),
    )
    return pd.DataFrame(
        {"onset": ev["onset"].astype(float), "duration": ev["duration"].astype(float), "trial_type": trial_type}
    )


def run_first_level(bids_dir: Path, subject: str = "sub-10369", run: int = 1,
                    smoothing_fwhm: float = 6.0, n_noise: int = 5, save: bool = True):
    """Fit a first-level GLM on one raw (unpreprocessed) echo-1 trust run.

    Returns a dict with the fitted model, the mean EPI, the brain mask and z-maps.
    The data are raw: no motion correction, no distortion correction, native
    space. n_noise high-variance confounds stand in, crudely, for the nuisance
    regressors a preprocessing pipeline would provide.
    """
    from nilearn import image, masking
    from nilearn.glm.first_level import FirstLevelModel

    func = bids_dir / subject / "func"
    stem = f"{subject}_task-trust_run-{run}"
    bold = func / f"{stem}_echo-1_part-mag_bold.nii.gz"
    events_file = func / f"{stem}_events.tsv"
    if not bold.exists() or not events_file.exists():
        raise FileNotFoundError(f"Need {bold.name} and {events_file.name} in {func}")
    meta = json.loads(bold.with_name(bold.name.replace(".nii.gz", ".json")).read_text())

    mean_epi = image.mean_img(str(bold))
    mask = masking.compute_epi_mask(str(bold))
    noise = image.high_variance_confounds(str(bold), n_confounds=n_noise, mask_img=mask)
    confounds = pd.DataFrame(noise, columns=[f"hv_noise_{i + 1}" for i in range(n_noise)])

    model = FirstLevelModel(
        t_r=meta["RepetitionTime"], hrf_model="spm", drift_model="cosine", high_pass=1 / 128,
        smoothing_fwhm=smoothing_fwhm, mask_img=mask, minimize_memory=True,
    )
    model.fit(str(bold), events=glm_events(events_file), confounds=confounds)

    contrasts = {
        "all_choices": "choice_friend + choice_stranger + choice_computer",
        "friend_minus_stranger": "choice_friend - choice_stranger",
    }
    zmaps = {name: model.compute_contrast(expr, output_type="z_score") for name, expr in contrasts.items()}
    if save:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        for name, z in zmaps.items():
            z.to_filename(RESULTS_DIR / f"{subject}_{name}_zmap.nii.gz")
    return {"model": model, "mean_epi": mean_epi, "mask": mask, "zmaps": zmaps, "t_r": meta["RepetitionTime"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="rebuild ../data from a local ds005123")
    p.add_argument("--bids", type=Path, default=Path("ds005123"))
    g = sub.add_parser("glm", help="fit one first-level GLM on a raw BOLD run")
    g.add_argument("--bids", type=Path, default=Path("ds005123"))
    g.add_argument("--subject", default="sub-10369")
    g.add_argument("--run", type=int, default=1)
    args = parser.parse_args()

    if args.command == "prepare":
        prepare(args.bids)
    else:
        from nilearn.glm import threshold_stats_img

        out = run_first_level(args.bids, args.subject, args.run)
        for name, z in out["zmaps"].items():
            _, thr = threshold_stats_img(z, mask_img=out["mask"], alpha=0.05, height_control="fdr")
            peak = float(np.nanmax(np.abs(z.get_fdata())))
            print(f"{name}: peak |z| = {peak:.2f}; FDR q < .05 threshold z = {thr:.2f}")
        print(f"Saved z-maps to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
