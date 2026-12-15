# Inter-Subject Correlation on a Naturalistic Movie

Where do viewers’ brain responses synchronize during a movie? Do two networks respond differently to scenes about mental states and physical pain? Tutorial 2 of 3.

| At a glance | |
| --- | --- |
| **Level** | Beginner to intermediate |
| **Time** | About 90 minutes |
| **Data** | *Partly Cloudy* (OpenNeuro ds000228, PDDL); parcel time series for 13 participants bundled, runs offline |
| **Runnable notebook** | [`isc_tutorial.ipynb`](isc_tutorial.ipynb) |
| **Optional downloads** | A 70 KB atlas for the brain map (Section 5) and adult scans for Exercises 3 and 4 |

## What you will learn

1. Compute leave-one-out ISC; average correlations in Fisher-z space
2. See why a t-test on ISC values is too liberal; use a circular-shift null instead
3. Correct for 400 parcels with a max-statistic permutation test
4. Map parcel-wise ISC onto the brain
5. Distinguish synchrony across viewers from differences in mean response between scenes

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r tutorials/naturalistic-isc/requirements.txt
jupyter lab tutorials/naturalistic-isc/isc_tutorial.ipynb
```

## 1. ISC from first principles

- **Inter-subject correlation (ISC):** a shared, stimulus-locked response, measured without a task model
- **Leave-one-out ISC:** each person vs. the average of everyone else → one value per person per region
- Simulated test: shared signal 0.5, 0.3 and 0 in three regions
- ISC ranks them correctly: 0.70, 0.52 and about 0

## 2. Why a t-test on ISC values is wrong

- ISC values are not independent: each uses an average that contains everyone else
- fMRI noise is autocorrelated, which inflates chance correlations
- Test on 200 simulated datasets with **no** shared signal (5% should be called significant)
- One-sample t-test: 15% called significant
- **Circular-shift null** (each time series shifted by a random lag, breaking alignment to the movie): 4%

## 3. Real data: children watching *Partly Cloudy*

- 13 participants from `nilearn.datasets.fetch_development_fmri(n_subjects=13)`: **10 children aged 3 to 4, 3 adults**
- Main analysis: the 10 children only (3 adults are too few; mixing ages blurs development)
- Signal reduced to 400 cortical parcels (Schaefer et al., 2018)
- The first five TRs (black screen) are dropped. `DROP_TRS` controls the time series, plots and event windows together.
- One adult has a parcel with no signal → the code returns NaN, not a misleading number

## 4. Parcel-wise ISC with a corrected test

- Max-statistic permutation test: 1,000 circular shifts, keeping the largest ISC across all 400 parcels each time
- Controls family-wise error at 5%; corrected threshold ISC > 0.154
- **159 of 400 parcels** significant
- Highest in visual (51 of 61 parcels) and dorsal-attention (31 of 46) networks, as expected for a wordless visual film
- Also default-mode parcels (23 of 91), which include regions for thinking about others' minds
- No limbic parcel passes

![ISC by network in 10 children](results/partly_cloudy_isc_by_network.png)

## 5. The brain map

- Each significant parcel painted with its ISC value

![Parcel-wise ISC in 10 children, FWE-corrected](results/partly_cloudy_isc_map.png)

## 6. Do mean responses differ between theory-of-mind and pain scenes?

ISC measures whether responses rise and fall together across viewers. Here we compare each child’s **mean BOLD response** during two kinds of scene. A network can be highly synchronized and still show the same mean response to both kinds of scene.

- Richardson et al. (2018) marked movie moments that drive two adult networks
- **Theory-of-mind (ToM) scenes:** characters' mental states matter
- **Pain scenes:** characters feel physical pain
- Events defined in separate adult samples → an independent test for these children
- Networks approximated with atlas parcels (coarse stand-ins)

**Why use a paired t-test here?** Each child contributes one difference between their own average responses during the two kinds of scene. Longer scenes contribute more timepoints. Each difference uses only that child’s data, so we treat children as independent for this film. The interaction tests whether the size or direction of that difference varies between the two networks.

- ToM network: higher in ToM scenes than pain scenes (t(9) = 3.00, p = 0.015)
- Pain network: leans the other way (t(9) = −1.99, p = 0.078)
- Network-by-event interaction: clear (t(9) = 4.82, p = 0.001)
- Fits Richardson et al.'s report that the networks are distinct by age 3; a demonstration with 10 children, not a replication

![Network signals with theory-of-mind and pain scenes marked](results/partly_cloudy_tom_vs_pain.png)

## Going further: compare children with adults

For Exercises 3 and 4, run this command from the repository root in a terminal. It downloads one preprocessed run per adult from OSF and writes `results/prepared/partly_cloudy_adults.npz` inside the tutorial folder. The script keeps the bundled inputs in `data/` intact.

```bash
python tutorials/naturalistic-isc/code/isc_partly_cloudy.py --n-subjects 33 --age-group adult
```

Keep the child data loaded and run the optional comparison cell at the end of the notebook. Averaging 32 other adults can cancel more noise than averaging nine other children. To compare groups fairly, `matched_isc` draws 10 adults at a time without replacement, using a fixed seed. It repeats the comparison 100 times on the same set of usable parcels. The draws share participants, so their spread describes sensitivity to which adults were chosen. Motion and recording quality can also vary with age.

## Exercises

1. Make the simulated noise more autocorrelated. Does the t-test get worse? Does the circular-shift test stay near 5%?
2. Set `DROP_TRS = 0` in Section 3 and rerun through Section 6. Which parcels and event contrasts change? Restore 5 and rerun before comparing ages.
3. Run the optional adult comparison. Which networks have higher average ISC in equally sized adult groups? How stable are the differences across draws?
4. Inspect `child_to_adult`. Which parcels show the closest alignment between each child and the mean across all 33 adults?
5. Limit the ToM stand-in to lateral temporal parcels (`Default_Temp`). Does the ToM preference grow?

## Files

| File | Role |
| --- | --- |
| [`isc_tutorial.ipynb`](isc_tutorial.ipynb) | The tutorial, with outputs |
| [`data/`](data/README.md) | Bundled parcel time series and movie events, with provenance |
| [`code/isc_partly_cloudy.py`](code/isc_partly_cloudy.py) | Rebuilds or extends the bundled data with nilearn |
| [`code/isc_demo.py`](code/isc_demo.py) | Command-line version of the simulation sections |
| [`requirements.txt`](requirements.txt) | Python dependencies |

## References

* Hasson, U., Nir, Y., Levy, I., Fuhrmann, G., & Malach, R. (2004). Intersubject synchronization of cortical activity during natural vision. *Science*, 303(5664), 1634–1640. [doi:10.1126/science.1089506](https://doi.org/10.1126/science.1089506)
* Nastase, S. A., Gazzola, V., Hasson, U., & Keysers, C. (2019). Measuring shared responses across subjects using intersubject correlation. *Social Cognitive and Affective Neuroscience*, 14(6), 667–685. [doi:10.1093/scan/nsz037](https://doi.org/10.1093/scan/nsz037)
* Chen, G., Shin, Y.-W., Taylor, P. A., et al. (2016). Untangling the relatedness among correlations, part I: Nonparametric approaches to inter-subject correlation analysis at the group level. *NeuroImage*, 142, 248–259. [doi:10.1016/j.neuroimage.2016.05.023](https://doi.org/10.1016/j.neuroimage.2016.05.023). Erratum: [doi:10.1016/j.neuroimage.2016.10.021](https://doi.org/10.1016/j.neuroimage.2016.10.021)
* Richardson, H., Lisandrelli, G., Riobueno-Naylor, A., & Saxe, R. (2018). Development of the social brain from age three to twelve years. *Nature Communications*, 9, 1027. [doi:10.1038/s41467-018-03399-2](https://doi.org/10.1038/s41467-018-03399-2)
* Schaefer, A., Kong, R., Gordon, E. M., et al. (2018). Local-global parcellation of the human cerebral cortex from intrinsic functional connectivity MRI. *Cerebral Cortex*, 28(9), 3095–3114. [doi:10.1093/cercor/bhx179](https://doi.org/10.1093/cercor/bhx179)

**Series:** [Social Reward and Trust](../social-reward-aging/) → Inter-Subject Correlation → [Value-Based Modeling](../harm-aversion-fmri/)

Part of the [Social Neuroscience DataFinder](../../). Related datasets: [Partly Cloudy](../../data/datasets/richardson-partly-cloudy.json), [Sherlock](../../data/datasets/sherlock-fmri.json), [Grand Budapest Hotel](../../data/datasets/grand-budapest-hotel-fmri.json).
