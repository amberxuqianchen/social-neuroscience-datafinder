# Data for the Social Reward and Trust tutorial

These small tables are derived from OpenNeuro **ds005123**, version 1.1.3
([doi:10.18112/openneuro.ds005123.v1.1.3](https://doi.org/10.18112/openneuro.ds005123.v1.1.3)),
released under **CC0**. If you use them, cite the data paper:

> Smith, D. V., Sharp, C. J., Dachs, A., et al. (2024). Social reward and nonsocial reward
> processing across the adult lifespan: An interim multi-echo fMRI and diffusion dataset.
> *Data in Brief*, 56, 110810. https://doi.org/10.1016/j.dib.2024.110810

To rebuild the tables, use `participants.tsv` and all 111 trust-task events files
from ds005123 v1.1.3. The optional GLM download contains only one run. From the
repository root, run

```bash
python tutorials/social-reward-aging/code/social_reward_trust.py prepare --bids ds005123
```

The script checks the release counts and writes to `tutorials/social-reward-aging/results/prepared/`.
Use `--out-dir PATH` to choose another destination outside the protected `data/` directory.
The notebook keeps using the bundled tables. Rebuilding the BOLD information JSON also
requires the example run's echo-1 magnitude image and its JSON sidecar.

| File | Contents |
| --- | --- |
| `trust_choices.csv` | One row per choice event in every trust-task `events.tsv` (4,587 rows, 110 participants). Values are kept as recorded, including missing responses, so the notebook can teach the quality checks. |
| `participants.csv` | `participant_id`, `age`, `sex` from `participants.tsv`, plus the number of trust-task event files each person has (114 participants). |
| `sub-10369_task-trust_run-1_events.tsv` | One complete events file (choices, outcomes, missed trials), unchanged, for the design-matrix section. |
| `sub-10369_task-trust_run-1_bold_info.json` | TR, number of volumes, flip angle and echo time of that run, read from its BOLD file and sidecar. |

`trust_choices.csv` columns: `subject`, `events_file`, `row_in_file` (0-based row in the original file),
`onset` (s), `partner` (friend, stranger or computer), `option_low` and `option_high` (the two
investments offered, dollars; BIDS `cLow`, `cHigh`), `choice` (`high`, `low`, or the raw codes `--`
and `highlow`), `invested` (dollars; BIDS `trust_value`), `rt` (s; BIDS `response_time`).
