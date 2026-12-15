"""
Model-based first-level fMRI for one NARPS run (OpenNeuro ds001734).

The notebook's optional last section calls run_model_based_glm(). It needs the
fMRIPrep derivatives that NARPS distributes (preprocessed BOLD in MNI space, a
brain mask and a confounds file for one run), which are not bundled here.

Design, following the standard NARPS model (Tom et al., 2007):

  decision  every gamble, modulation 1
  gain      every gamble, modulated by its mean-centred gain
  loss      every gamble, modulated by its mean-centred loss

Subjective value 0.5*gain - 0.5*lambda*loss is an exact linear combination of
the gain and loss modulators, so it is not added as a fourth, collinear
regressor. The fitted lambda enters as contrast weights instead:
value = 0.5*gain - 0.5*lambda*loss.

Usage (from the repository root, with derivatives under ds001734/derivatives/fmriprep):

    python tutorials/harm-aversion-fmri/code/model_based_fmri_narps.py --bids ds001734 --subject sub-001 --run 1 --lam 1.02

Data: Botvinik-Nezer et al. (2019), Scientific Data 6:106, doi:10.1038/s41597-019-0113-7.
"""

from __future__ import annotations

import argparse
import glob
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
NARPS_TR = 1.0  # seconds (task-MGT_bold.json)
MNI = "space-MNI152NLin2009cAsym"


def modulated_events(ev_run: pd.DataFrame) -> pd.DataFrame:
    """Long-format events with nilearn's 'modulation' column (one block per regressor)."""
    onset = ev_run["onset"].to_numpy(float)
    duration = ev_run["duration"].to_numpy(float)
    gain = ev_run["gain"].to_numpy(float)
    loss = ev_run["loss"].to_numpy(float)
    blocks = [("decision", np.ones_like(onset)), ("gain", gain - gain.mean()), ("loss", loss - loss.mean())]
    return pd.concat(
        [pd.DataFrame({"onset": onset, "duration": duration, "trial_type": name, "modulation": mod})
         for name, mod in blocks],
        ignore_index=True,
    )


def motion_confounds(path: Path) -> pd.DataFrame:
    """Six motion parameters; NARPS's fMRIPrep version names them X..RotZ, newer ones trans_x..rot_z."""
    conf = pd.read_csv(path, sep="\t")
    for cols in (["trans_x", "trans_y", "trans_z", "rot_x", "rot_y", "rot_z"], ["X", "Y", "Z", "RotX", "RotY", "RotZ"]):
        if all(c in conf.columns for c in cols):
            return conf[cols].fillna(0.0)
    raise ValueError(f"No motion columns found in {path.name}")


def _first(patterns):
    for pattern in patterns:
        hits = sorted(glob.glob(str(pattern)))
        if hits:
            return Path(hits[0])
    return None


def find_inputs(bids_dir: Path, subject: str, run: int):
    prep = bids_dir / "derivatives" / "fmriprep" / subject / "func"
    base = f"{subject}_task-MGT_run-{run:02d}"
    files = {
        "bold": _first([prep / f"{base}_{MNI}_desc-preproc_bold.nii.gz", prep / f"{base}_bold_{MNI}_preproc.nii.gz"]),
        "mask": _first([prep / f"{base}_{MNI}_desc-brain_mask.nii.gz", prep / f"{base}_bold_{MNI}_brainmask.nii.gz"]),
        "confounds": _first([prep / f"{base}_desc-confounds_timeseries.tsv", prep / f"{base}_bold_confounds.tsv"]),
        "events": _first([bids_dir / subject / "func" / f"{base}_events.tsv"]),
    }
    missing = [k for k, v in files.items() if v is None]
    if missing:
        raise FileNotFoundError(f"Missing {', '.join(missing)} for {subject} run {run} under {bids_dir}")
    return files


def run_model_based_glm(bids_dir: Path, subject: str, run: int, lam: float,
                        smoothing_fwhm: float = 5.0, save: bool = True) -> dict:
    """Fit the decision/gain/loss model to one run and return z-maps for gain, loss and value."""
    from nilearn.glm.first_level import FirstLevelModel

    files = find_inputs(Path(bids_dir), subject, run)
    ev = pd.read_csv(files["events"], sep="\t")
    model = FirstLevelModel(t_r=NARPS_TR, hrf_model="spm", drift_model="cosine", high_pass=1 / 128,
                            smoothing_fwhm=smoothing_fwhm, mask_img=str(files["mask"]), minimize_memory=True)
    model.fit(str(files["bold"]), events=modulated_events(ev), confounds=motion_confounds(files["confounds"]))

    columns = model.design_matrices_[0].columns
    weights = {"gain": {"gain": 1.0}, "loss": {"loss": 1.0}, "value": {"gain": 0.5, "loss": -0.5 * lam}}
    zmaps = {}
    for name, w in weights.items():
        vector = np.array([w.get(c, 0.0) for c in columns])
        zmaps[name] = model.compute_contrast(vector, output_type="z_score")
        if save:
            RESULTS_DIR.mkdir(exist_ok=True)
            zmaps[name].to_filename(RESULTS_DIR / f"{subject}_run-{run:02d}_{name}_zmap.nii.gz")
    return {"model": model, "zmaps": zmaps, "mask": str(files["mask"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bids", type=Path, default=Path("ds001734"))
    parser.add_argument("--subject", default="sub-001")
    parser.add_argument("--run", type=int, default=1)
    parser.add_argument("--lam", type=float, required=True, help="the participant's fitted loss aversion")
    args = parser.parse_args()
    out = run_model_based_glm(args.bids, args.subject, args.run, args.lam)
    for name, z in out["zmaps"].items():
        print(f"{name}: peak |z| = {np.nanmax(np.abs(z.get_fdata())):.2f}")
    print(f"Saved z-maps to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
