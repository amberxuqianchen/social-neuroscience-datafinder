# Data for the Value-Based Modeling tutorial

Derived from NARPS, OpenNeuro **ds001734**, released under **CC0**. If you use it, cite:

> Botvinik-Nezer, R., Iwanir, R., Holzmeister, F., et al. (2019). fMRI data of mixed gambles
> from the Neuroimaging Analysis Replication and Prediction Study. *Scientific Data*, 6, 106.
> https://doi.org/10.1038/s41597-019-0113-7

Rebuild the files from a local copy of the dataset with
`python tutorials/harm-aversion-fmri/code/narps_behavioral_modeling.py prepare --bids ds001734`.

| File | Contents |
| --- | --- |
| `narps_choices.csv.gz` | Every trial of the mixed-gambles task: 108 participants × 4 runs × 64 gambles = 27,648 rows, including the 194 trials without a response. |
| `narps_participants.csv` | `subject`, `group` (`equalIndifference` or `equalRange`), `gender`, `age`. |

`narps_choices.csv.gz` columns: `subject`, `group`, `run`, `trial` (1 to 64 within the run),
`onset` and `duration` (s), `gain` and `loss` (dollars), `rt` (s; BIDS `RT`) and `response`
(`strongly_accept`, `weakly_accept`, `weakly_reject`, `strongly_reject` or `NoResp`;
BIDS `participant_response`).

Part A of the tutorial (harm aversion) uses simulated data only and has no data file.
