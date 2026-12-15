# Social Reward and Trust Across Adulthood

Do people trust a friend more than a stranger or a computer, and does that change from age 21 to 80? Tutorial 1 of 3.

| At a glance | |
| --- | --- |
| **Level** | Beginner (basic Python) |
| **Time** | 60 to 90 minutes |
| **Data** | OpenNeuro ds005123, CC0; derived table bundled, runs offline |
| **Runnable notebook** | [`social_reward_tutorial.ipynb`](social_reward_tutorial.ipynb) |
| **Optional extra** | One 138 MB imaging file, for the GLM in Section 8 |

## What you will learn

1. Check a BIDS `events.tsv` table for usable rows before modeling
2. Choose an outcome that matches the task design
3. Test a within-person effect per participant, not per trial
4. Treat age as continuous; say what a null result rules out
5. Confirm with a trial-level model for repeated measures (GEE)
6. Build an fMRI design matrix and a *friend > stranger* contrast from the same events

## Quick start

[Open in Colab](https://colab.research.google.com/github/amberxuqianchen/social-neuroscience-datafinder/blob/main/tutorials/social-reward-aging/social_reward_tutorial.ipynb) and choose **Runtime → Run all**. The notebook installs the analysis packages in Colab and includes the data. Section 8 displays a reference map unless you supply the optional scan.

To run locally from the repository root, use

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r tutorials/social-reward-aging/requirements.txt
jupyter lab tutorials/social-reward-aging/social_reward_tutorial.ipynb
```

Choose **Run All Cells** in JupyterLab. The notebook can also run on its own in a Python environment with these packages.

## The task

- Economic trust game, played in the scanner as the investor (Smith et al., 2024)
- Each trial: pick one of two investments from an 8-dollar endowment (e.g., 2 or 8 dollars)
- The investment is tripled and given to the partner
- The partner then splits it evenly or keeps it all

| Partner | Who it was |
| --- | --- |
| friend | the participant's study partner, a real friend |
| stranger | an age- and gender-matched confederate |
| computer | a computer, the non-social control |

## 1. Look before you model

- 114 participants in the release
- 3 have no trust-task file; 1 has an empty file → 110 people, 4,587 choice rows
- 42 rows: no response or an unreadable code
- 2 files each hold two runs (about 84 choices; onsets restart)
- Keep a choice only with a response, an onset and an amount matching the chosen option → 4,545 choices
- Average within each person before comparing people, so two-run files get no extra weight

## 2. An outcome that matches the design

- Options change from trial to trial → outcome is **P(choose the higher investment)**, not dollars
- Offers are balanced across partners
- Stakes still change choices strongly → the trial-level model includes the offer

![P(choose the higher investment) by offer and partner](results/trust_offer_effects.png)

## 3. Results

- Higher investment chosen on 80% of friend trials, 52% stranger, 46% computer
- Friend vs. stranger: +28 percentage points (95% CI 22 to 33; Cohen's dz = 0.93)
- Stranger vs. computer: +6 points (dz = 0.26)
- Closeness, not just a human partner, drives most of the effect
- No age trend in the friend effect: r = −0.03 (p = 0.77); −0.005 per decade (95% CI −0.038 to +0.028)
- 80% power to detect |r| ≥ 0.26 → a moderate age effect is unlikely; a small one is not ruled out
- Trial-level GEE, controlling for the offer, agrees: friend vs. stranger odds ratio 3.9 (95% CI 2.9 to 5.3); age-by-partner terms near 1

![Investment by partner, and the friend effect across age](results/trust_partner_and_age.png)

- This null is behavioral only
- An earlier study found older adults' *brain responses to reciprocated trust* from friends were blunted (Fareri et al., 2022), a different measure

## 4. From behavior to brain

- The same events become fMRI regressors
- Example: one run from sub-10369 (TR 1.615 s, 280 volumes)
- Separate regressors for friend, stranger and computer choices
- Outcome screens and missed trials get their own regressors, so they don't leak into the baseline
- *Friend > stranger* contrast: +1 on friend, −1 on stranger

![Design matrix and HRF-convolved choice regressors for sub-10369](results/sub-10369_design_matrix.png)

## 5. Optional: one first-level GLM

- Data: one raw run (first echo of a multi-echo scan; no motion or distortion correction; native space)
- *All choices > baseline*: strong responses survive FDR correction (peak |z| = 9.6) → timing and model are right
- *Friend > stranger*: no voxel survives correction (peak |z| = 4.6) → expected with 14 trials per partner in one person
- Published analyses pool many participants in a second-level model

![All choices > baseline and friend > stranger for sub-10369](results/sub-10369_glm_maps.png)

To fit the model yourself, download the run into `ds005123/` at the repository root or in the notebook's working directory. The command also includes the sidecar and events for the command-line script.

```bash
pip install openneuro-py
openneuro-py download --dataset ds005123 --target-dir ds005123 \
  --include sub-10369/func/sub-10369_task-trust_run-1_echo-1_part-mag_bold.nii.gz \
  --include sub-10369/func/sub-10369_task-trust_run-1_echo-1_part-mag_bold.json \
  --include sub-10369/func/sub-10369_task-trust_run-1_events.tsv
```

- Flip angle: first 47 participants scanned at 20°, the rest at 50° (better signal)
- Sub-10369 is in the 20° group; a group analysis should model this

## Exercises

1. Use dollars invested as the outcome. Why could it mislead if offers were not balanced?
2. Are people faster to invest in friends? Use the `rt` column.
3. Add a partner-by-offer interaction to the GEE. Is the friend effect the same at small and large stakes?
4. Split the sample at 60 and compare groups. What did the split cost?
5. Set GLM smoothing to 0 and 10 mm and compare the maps.

## Files

| File | Role |
| --- | --- |
| [`social_reward_tutorial.ipynb`](social_reward_tutorial.ipynb) | The tutorial, with outputs |
| [`data/`](data/README.md) | Bundled tables derived from ds005123, with provenance |
| [`code/social_reward_trust.py`](code/social_reward_trust.py) | `prepare` rebuilds tables in `results/prepared/` using all trust-task events from ds005123 v1.1.3. `glm` fits the first-level model. |
| [`code/bundle_notebook.py`](code/bundle_notebook.py) | Maintainers can run this script after changing the tables, reference map or requirements to refresh the notebook's setup cell. |
| [`requirements.txt`](requirements.txt) | Python dependencies |

## How to cite

- Data: Smith et al. (2024) and the dataset DOI, [10.18112/openneuro.ds005123.v1.1.3](https://doi.org/10.18112/openneuro.ds005123.v1.1.3)
- Tutorial: the Social Neuroscience DataFinder

## References

* Smith, D. V., Sharp, C. J., Dachs, A., et al. (2024). Social reward and nonsocial reward processing across the adult lifespan: An interim multi-echo fMRI and diffusion dataset. *Data in Brief*, 56, 110810. [doi:10.1016/j.dib.2024.110810](https://doi.org/10.1016/j.dib.2024.110810)
* Fareri, D. S., Hackett, K., Tepfer, L. J., et al. (2022). Age-related differences in ventral striatal and default mode network function during reciprocated trust. *NeuroImage*, 256, 119267. [doi:10.1016/j.neuroimage.2022.119267](https://doi.org/10.1016/j.neuroimage.2022.119267)
* Liang, K.-Y., & Zeger, S. L. (1986). Longitudinal data analysis using generalized linear models. *Biometrika*, 73(1), 13–22. [doi:10.1093/biomet/73.1.13](https://doi.org/10.1093/biomet/73.1.13)
* Abraham, A., Pedregosa, F., Eickenberg, M., et al. (2014). Machine learning for neuroimaging with scikit-learn. *Frontiers in Neuroinformatics*, 8, 14. [doi:10.3389/fninf.2014.00014](https://doi.org/10.3389/fninf.2014.00014)

**Series:** Social Reward and Trust → [Inter-Subject Correlation](../naturalistic-isc/) → [Value-Based Modeling](../harm-aversion-fmri/)

Part of the [Social Neuroscience DataFinder](../../). Related datasets: [Social Reward Across the Lifespan](../../data/datasets/social-reward-decision-making.json), [HCP-Aging](../../data/datasets/hcp-aging-aabc.json), [Cam-CAN](../../data/datasets/cam-can.json).
