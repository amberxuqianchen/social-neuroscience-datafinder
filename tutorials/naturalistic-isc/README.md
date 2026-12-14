# Inter-Subject Correlation on a Naturalistic Movie

When people watch the same movie, which brain regions rise and fall together, and what are they tracking? Tutorial 2 of 3.

| At a glance | |
| --- | --- |
| **Level** | Beginner to intermediate |
| **Time** | About 90 minutes |
| **Data** | *Partly Cloudy* (OpenNeuro ds000228, PDDL); parcel time series for 13 participants bundled, runs offline |
| **Runnable notebook** | [`isc_tutorial.ipynb`](isc_tutorial.ipynb) |
| **Downloads** | A 70 KB atlas for the brain map (Section 5), fetched by nilearn |

## What you will learn

1. Compute leave-one-out ISC; average correlations in Fisher-z space
2. See why a t-test on ISC values is too liberal; use a circular-shift null instead
3. Correct for 400 parcels with a max-statistic permutation test
4. Map parcel-wise ISC onto the brain
5. Link the shared signal to movie content: theory-of-mind vs. pain scenes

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
- First five TRs (black screen) dropped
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

## 6. What is being shared?

- ISC shows *where* responses are shared, not *what* drives them
- Richardson et al. (2018) marked movie moments that drive two adult networks
- **Theory-of-mind (ToM) scenes:** characters' mental states matter
- **Pain scenes:** characters feel physical pain
- Events defined in separate adult samples → an independent test for these children
- Networks approximated with atlas parcels (coarse stand-ins)
- ToM network: higher in ToM scenes than pain scenes (t(9) = 3.00, p = 0.015)
- Pain network: leans the other way (t(9) = −1.99, p = 0.078)
- Network-by-event interaction: clear (t(9) = 4.82, p = 0.001)
- Fits Richardson et al.'s report that the networks are distinct by age 3; a demonstration with 10 children, not a replication

![Network signals with theory-of-mind and pain scenes marked](results/partly_cloudy_tom_vs_pain.png)

## Going further: fetch more participants

- `code/isc_partly_cloudy.py` re-extracts parcel time series with nilearn, for any number of participants or one age group
- Downloads one preprocessed run per participant from OSF (needs internet)

```bash
python tutorials/naturalistic-isc/code/isc_partly_cloudy.py --n-subjects 33 --age-group adult \
  --out tutorials/naturalistic-isc/data/partly_cloudy_adults.npz
```

- Load the new file in place of the bundled one to compare adults with children (Exercise 3)

## Exercises

1. Make the simulated noise more autocorrelated. Does the t-test get worse? Does the circular-shift test stay near 5%?
2. Keep the first five TRs. Why does so little change?
3. Fetch the 33 adults and repeat Section 4. Which networks synchronize more in adults?
4. Correlate each child with the adult mean. Which regions respond in an adult-like way?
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
