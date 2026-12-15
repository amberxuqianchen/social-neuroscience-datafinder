# Data for the Value-Based Modeling tutorial

Derived from NARPS, OpenNeuro **ds001734**, released under **CC0**. If you use it, cite:

> Botvinik-Nezer, R., Iwanir, R., Holzmeister, F., et al. (2019). fMRI data of mixed gambles
> from the Neuroimaging Analysis Replication and Prediction Study. *Scientific Data*, 6, 106.
> https://doi.org/10.1038/s41597-019-0113-7

The notebook uses these tables directly. To rebuild them, obtain `participants.tsv` and all 432 task-MGT event files from [OpenNeuro ds001734](https://openneuro.org/datasets/ds001734). The optional single-run fMRI download covers only one of these events files.

Run this from the repository root.

```bash
python tutorials/harm-aversion-fmri/code/narps_behavioral_modeling.py prepare --bids ds001734
```

The script checks all 108 participants, four runs per participant, 64 trials per run, the exact gain–loss pairs in each design, and 194 missed responses before writing to `tutorials/harm-aversion-fmri/results/prepared/`. Use `--out-dir PATH` for a different destination outside the bundled `data/` directory.

| File | Contents |
| --- | --- |
| `narps_choices.csv.gz` | Every trial of the mixed-gambles task: 108 participants × 4 runs × 64 gambles = 27,648 rows, including the 194 trials without a response. |
| `narps_participants.csv` | `subject`, `group` (`equalIndifference` or `equalRange`), `gender`, `age`. |

`narps_choices.csv.gz` columns: `subject`, `group`, `run`, `trial` (1 to 64 within the run),
`onset` and `duration` (s), `gain` and `loss` (Israeli shekels, ILS), `rt` (s; BIDS `RT`) and `response`
(`strongly_accept`, `weakly_accept`, `weakly_reject`, `strongly_reject` or `NoResp`;
BIDS `participant_response`).

The 27,454 recorded responses retain the original labels, including those for sub-056. The [study authors](https://www.nature.com/articles/s41597-019-0113-7) raised the possibility of a response reversal for this participant. Section 6 checks the pattern before Section 8 sets that fit aside for the group comparisons.

Part A of the tutorial (harm aversion) uses simulated data only and has no data file.
