"""
Rebuild the Partly Cloudy parcel time series used by the ISC tutorial.

The notebook (../isc_tutorial.ipynb) reads ../data/partly_cloudy_schaefer400.npz.
This optional script writes a separate copy under ../results/prepared/
from the preprocessed movie-watching fMRI that nilearn fetches from OSF
(Richardson et al., 2018; OpenNeuro ds000228). Each run is reduced to 400
Schaefer parcels (7-network order), detrended, cleaned with the dataset's
reduced confounds and z-scored over time.

Usage (from the repository root; downloads one preprocessed run per participant from OSF):

    python tutorials/naturalistic-isc/code/isc_partly_cloudy.py --n-subjects 13
    python tutorials/naturalistic-isc/code/isc_partly_cloudy.py --n-subjects 33 --age-group adult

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
PREPARED_DIR = TUTORIAL_DIR / "results" / "prepared"
GROUP_LIMITS = {"both": 155, "child": 122, "adult": 33}
TR_SECONDS = 2.0
N_TR = 168
N_PARCELS = 400


def output_path(path: Path) -> Path:
    """Keep the distributed inputs intact, including when --out is a symlink."""
    path = path.expanduser().resolve()
    if path.suffix != ".npz" or path.is_dir():
        raise ValueError("--out must name an .npz file")
    bundle = TUTORIAL_DIR / "data"
    if path.is_relative_to(bundle.resolve()) or (
        bundle.exists() and any(parent.exists() and parent.samefile(bundle) for parent in path.parents)
    ):
        raise ValueError("The bundled data/ directory is read-only for this script. Use results/prepared/ instead.")
    return path


def schaefer_labels(n_parcels: int = N_PARCELS) -> list[str]:
    """Parcel names in label-value order (1..n), without the background entry."""
    from nilearn.datasets import fetch_atlas_schaefer_2018

    atlas = fetch_atlas_schaefer_2018(n_rois=n_parcels, yeo_networks=7, resolution_mm=1, verbose=0)
    labels = [lab.decode() if isinstance(lab, bytes) else str(lab) for lab in atlas.labels]
    labels = [lab for lab in labels if lab.lower() != "background"]
    if len(labels) != n_parcels:
        raise ValueError(f"Expected {n_parcels} parcel labels, got {len(labels)}")
    return labels


def save_bundle(path: Path, timeseries: np.ndarray, subjects, ages, groups, sexes, labels) -> None:
    """Write the compact file the notebook reads.

    timeseries: array (participants, timepoints, parcels).
    """
    path = output_path(path)
    timeseries = np.asarray(timeseries, dtype=np.float32)
    n = len(subjects)
    if n < 2 or timeseries.shape != (n, N_TR, N_PARCELS):
        raise ValueError(f"Expected at least two participants × {N_TR} TRs × {N_PARCELS} parcels, got {timeseries.shape}")
    if any(np.shape(values) != (n,) for values in (subjects, ages, groups, sexes)):
        raise ValueError("Each participant must have one ID, age, group and sex")
    if len(set(subjects)) != n or not np.isin(groups, ["child", "adult"]).all():
        raise ValueError("Participant IDs must be unique and groups must be child or adult")
    if np.shape(labels) != (N_PARCELS,) or len(set(labels)) != N_PARCELS:
        raise ValueError(f"Expected {N_PARCELS} distinct parcel labels")
    if not np.isfinite(timeseries).all() or not np.isfinite(np.asarray(ages, dtype=float)).all():
        raise ValueError("Time series and ages must be finite")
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
    if age_group not in GROUP_LIMITS or not 2 <= n_subjects <= GROUP_LIMITS[age_group]:
        raise ValueError("ISC requires at least two participants and a count within the selected group's size")

    from nilearn.datasets import fetch_atlas_schaefer_2018, fetch_development_fmri
    from nilearn.maskers import NiftiLabelsMasker

    data = fetch_development_fmri(n_subjects=n_subjects, age_group=age_group)
    if len(data.func) != n_subjects or len(data.confounds) != n_subjects:
        raise ValueError(f"Expected {n_subjects} paired fMRI and confound files")
    atlas = fetch_atlas_schaefer_2018(n_rois=N_PARCELS, yeo_networks=7, resolution_mm=1)
    masker = NiftiLabelsMasker(labels_img=atlas.maps, detrend=True, standardize="zscore_sample")

    series, subjects = [], []
    for func, confounds in zip(data.func, data.confounds):
        ts = masker.fit_transform(func, confounds=confounds)
        if ts.shape != (N_TR, N_PARCELS):
            raise ValueError(f"{Path(func).name}: expected {N_TR} TRs × {N_PARCELS} parcels, got {ts.shape}")
        series.append(ts)
        subjects.append(Path(func).name.split("_")[0])
    pheno = _phenotypes(data, subjects)
    if age_group != "both" and not pheno["Child_Adult"].eq(age_group).all():
        raise ValueError(f"The returned participants do not all belong to the {age_group} group")
    return (np.stack(series), subjects, pheno["Age"].to_numpy(float),
            pheno["Child_Adult"].astype(str).to_numpy(), pheno["Gender"].astype(str).to_numpy())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n-subjects", type=int, default=13)
    parser.add_argument("--age-group", choices=GROUP_LIMITS, default="both")
    parser.add_argument("--out", type=Path, help="Output .npz file outside data/ (default: results/prepared/)")
    args = parser.parse_args()

    if not 2 <= args.n_subjects <= GROUP_LIMITS[args.age_group]:
        parser.error(f"--n-subjects must be 2 to {GROUP_LIMITS[args.age_group]} for --age-group {args.age_group}")
    suffix = {"both": "schaefer400", "adult": "adults", "child": "children"}[args.age_group]
    try:
        path = output_path(args.out or PREPARED_DIR / f"partly_cloudy_{suffix}.npz")
    except ValueError as exc:
        parser.error(str(exc))

    ts, subjects, ages, groups, sexes = extract(args.n_subjects, args.age_group)
    save_bundle(path, ts, subjects, ages, groups, sexes, schaefer_labels())
    print(f"Saved {ts.shape[0]} participants x {ts.shape[1]} timepoints x {ts.shape[2]} parcels to {path}")


if __name__ == "__main__":
    main()
