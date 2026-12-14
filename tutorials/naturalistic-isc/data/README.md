# Data for the Inter-Subject Correlation tutorial

Derived from the *Partly Cloudy* movie-watching fMRI dataset, OpenNeuro **ds000228**
(licence **PDDL**), as preprocessed with fMRIPrep and distributed through
`nilearn.datasets.fetch_development_fmri`. If you use it, cite:

> Richardson, H., Lisandrelli, G., Riobueno-Naylor, A., & Saxe, R. (2018). Development of the
> social brain from age three to twelve years. *Nature Communications*, 9, 1027.
> https://doi.org/10.1038/s41467-018-03399-2

| File | Contents |
| --- | --- |
| `partly_cloudy_schaefer400.npz` | Parcel time series for the 13 participants that `fetch_development_fmri(n_subjects=13)` returns: 10 children aged 3.5 to 4.9 years and 3 adults aged 27 to 33. |
| `partly_cloudy_events.tsv` | Theory-of-mind (`tom`) and physical-pain (`pain`) events, in TRs, copied from the ds000228 README. Richardson et al. defined them by reverse correlation in two adult samples; onsets are already shifted for the hemodynamic delay, and TR 1 is the scanner trigger. |

Arrays in the `.npz` file: `timeseries` (participants × 168 timepoints × 400 parcels, float32),
`subjects`, `age`, `group` (`child` or `adult`), `sex`, `labels` (Schaefer 2018, 400 parcels,
7-network order) and `tr` (2.0 s).

Processing: each run was reduced to the mean signal in each parcel of the Schaefer 400-parcel atlas
(1 mm), with linear detrending, the dataset's reduced confound set regressed out, and z-scoring
over time (`NiftiLabelsMasker(detrend=True, standardize="zscore_sample")`). One adult
(sub-pixar124) has no signal in one temporal-pole parcel. Rebuild or extend the file with
`code/isc_partly_cloudy.py`.
