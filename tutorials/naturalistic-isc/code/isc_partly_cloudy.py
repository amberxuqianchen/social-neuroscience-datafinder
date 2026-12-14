"""
Rebuild the Partly Cloudy parcel time series used by the ISC tutorial.

The notebook (../isc_tutorial.ipynb) reads ../data/partly_cloudy_schaefer400.npz,
so it runs with no download. This script recreates that file, or a bigger one,
from the preprocessed movie-watching fMRI that nilearn fetches from OSF
(Richardson et al., 2018; OpenNeuro ds000228). Each run is reduced to 400
Schaefer parcels (7-network order), detrended, cleaned with the dataset's
reduced confounds and z-scored over time.

Usage (from the repository root; downloads one preprocessed run per participant from OSF):

    python tutorials/naturalistic-isc/code/isc_partly_cloudy.py --n-subjects 13
    python tutorials/naturalistic-isc/code/isc_partly_cloudy.py --n-subjects 33 --age-group adult \
        --out tutorials/naturalistic-isc/data/partly_cloudy_adults.npz

The bundled file holds the 13 participants that
fetch_development_fmri(n_subjects=13) returns: 10 children aged 3 to 4 and
3 adults. Data: Richardson, Lisandrelli, Riobueno-Naylor & Saxe (2018),
Nature Communications 9:1027, doi:10.1038/s41467-018-03399-2; dataset licence PDDL.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

TUTORIAL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_OUT = TUTORIAL_DIR / "data" / "partly_cloudy_schaefer400.npz"
TR_SECONDS = 2.0
N_PARCELS = 400


def schaefer_labels(n_parcels: int = N_PARCELS) -> list[str]:
    """Parcel names in label-value order (1..n), without the background entry."""
    from nilearn.datasets import fetch_atlas_schaefer_2018

    atlas = fetch_atlas_schaefer_2018(n_rois=n_parcels, yeo_networks=7, resolution_mm=2, verbose=0)
    labels = [lab.decode() if isinstance(lab, bytes) else str(lab) for lab in atlas.labels]
    labels = [lab for lab in labels if lab.lower() != "background"]
    if len(labels) != n_parcels:
        raise ValueError(f"Expected {n_parcels} parcel labels, got {len(labels)}")
    return labels


def save_bundle(path: Path, timeseries: np.ndarray, subjects, ages, groups, sexes, labels) -> None:
    """Write the compact file the notebook reads.

    timeseries: array (participants, timepoints, parcels).
    """
    timeseries = np.asarray(timeseries, dtype=np.float32)
    if timeseries.ndim != 3 or timeseries.shape[2] != len(labels):
        raise ValueError(f"timeseries must be (participants, time, {len(labels)} parcels); got {timeseries.shape}")
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        timeseries=timeseries,
        subjects=np.asarray(subjects, dtype=str),
        age=np.asarray(ages, dtype=float),
        group=np.asarray(groups, dtype=str),
        sex=np.asarray(sexes, dtype=str),
        labels=np.asarray(labels, dtype=str),
        tr=np.float32(TR_SECONDS),
    )


def _phenotypes(data, subjects) -> pd.DataFrame:
    """Phenotype rows matched to the fetched runs by participant id.

    nilearn returns a DataFrame (new versions) or a record array (old ones).
    """
    pheno = data.phenotypic
    pheno = pheno if isinstance(pheno, pd.DataFrame) else pd.DataFrame.from_records(pheno)
    for col in pheno.columns:
        pheno[col] = pheno[col].map(lambda v: v.decode() if isinstance(v, bytes) else v)
    return pheno.set_index("participant_id").loc[list(subjects)].reset_index()


def extract(n_subjects: int, age_group: str):
    from nilearn.datasets import fetch_atlas_schaefer_2018, fetch_development_fmri
    from nilearn.maskers import NiftiLabelsMasker

    data = fetch_development_fmri(n_subjects=n_subjects, age_group=age_group)
    atlas = fetch_atlas_schaefer_2018(n_rois=N_PARCELS, yeo_networks=7, resolution_mm=1)
    masker = NiftiLabelsMasker(labels_img=atlas.maps, detrend=True, standardize="zscore_sample")

    series, subjects = [], []
    for func, confounds in zip(data.func, data.confounds):
        ts = masker.fit_transform(func, confounds=confounds)
        if ts.shape[1] != N_PARCELS:
            raise ValueError(f"{Path(func).name}: got {ts.shape[1]} parcels; a parcel may lie outside the brain mask")
        series.append(ts)
        subjects.append(Path(func).name.split("_")[0])
    pheno = _phenotypes(data, subjects)
    return (np.stack(series), subjects, pheno["Age"].to_numpy(float),
            pheno["Child_Adult"].astype(str).to_numpy(), pheno["Gender"].astype(str).to_numpy())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n-subjects", type=int, default=13)
    parser.add_argument("--age-group", choices=["both", "child", "adult"], default="both")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    ts, subjects, ages, groups, sexes = extract(args.n_subjects, args.age_group)
    save_bundle(args.out, ts, subjects, ages, groups, sexes, schaefer_labels())
    print(f"Saved {ts.shape[0]} participants x {ts.shape[1]} timepoints x {ts.shape[2]} parcels to {args.out}")


if __name__ == "__main__":
    main()
