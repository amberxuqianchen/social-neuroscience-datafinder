# Value-Based Modeling: from Harm Aversion to Model-Based fMRI

How do you turn choices into a number like "harm aversion", check it, and link it to the brain? Tutorial 3 of 3.

| At a glance | |
| --- | --- |
| **Level** | Intermediate |
| **Time** | 2 to 3 hours |
| **Part A** | Harm aversion (Crockett et al., 2014), **simulated**: the original data are request-only |
| **Part B** | Loss aversion, **real** NARPS data: 27,648 gambles from 108 people (OpenNeuro ds001734, CC0); bundled, runs offline |
| **Runnable notebook** | [`harm_aversion_tutorial.ipynb`](harm_aversion_tutorial.ipynb) |
| **Optional extra** | NARPS fMRIPrep files for one run, for the GLM in Section 10 |

## What you will learn

1. Write a value-based choice model and simulate choices from it
2. Fit parameters by maximum likelihood; check that they can be recovered
3. Fit real choices person by person; check the fit against the data
4. Ask whether a parameter measures the person or the task design
5. Turn a fitted parameter into fMRI contrast weights

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r tutorials/harm-aversion-fmri/requirements.txt
jupyter lab tutorials/harm-aversion-fmri/harm_aversion_tutorial.ipynb
```

## Part A: Harm aversion (simulated)

### The task (Crockett et al., 2014)

- Each trial: choose between more money with more shocks, or less of both
- Shocks go to the decider (self) or to an anonymous other person
- The model compares the options by their differences in money (Δm) and shocks (Δs):

```text
ΔV = (1 − κ) · Δm − κ · Δs
P(choose the more harmful option) = 1 / (1 + exp(−γ · ΔV))
```

- **κ, harm aversion** (0 to 1): at indifference, Δm / Δs = κ / (1 − κ); κ = 0.5 means one unit of money per shock
- **γ:** how consistently choices follow value
- Crockett et al. found κ higher for others than for self ("hyperaltruism")

### What the notebook does

- Simulates deciders, fits κ and γ by maximum likelihood
- Likelihood surface: κ is pinned down much more tightly than γ
- Parameter recovery, 150 trials per condition: near perfect (r = 0.99)
- Parameter recovery, 30 trials: worse (r = 0.94), with some fits stuck at a bound
- Paired test finds κ(other) > κ(self): true by construction here; the point is the workflow, not the finding

![Recovery of harm aversion with 30 and 150 trials per condition](results/harm_aversion_recovery.png)

## Part B: Loss aversion in NARPS (real data)

### The task and model

- Accept or reject 50/50 gambles: win one amount or lose another
- Same model structure, with **λ, loss aversion**, in place of κ:

```text
V(accept) = 0.5 · gain − 0.5 · λ · loss
P(accept) = 1 / (1 + exp(−μ · V))
```

### Fit and check

- 194 trials without a response dropped; model fitted to each of 108 participants
- Median λ = 1.18; 74% of participants have λ > 1
- Model accuracy 90.9%, vs. 65.4% for always predicting each person's majority response
- Beats that baseline for 107 of 108 people; well calibrated
- Free λ beats λ = 1 by BIC for 76% of participants
- 3 fits at a parameter bound: 2 very consistent responders, and 1 person whose choices ignore the amounts (λ meaningless; excluded from comparisons)

![Model calibration and accuracy against the base rate](results/narps_model_check.png)

### Recovery on the real design

- Simulate each person from their own fitted parameters, on their own gambles, then refit
- λ recovered well: Spearman ρ = 0.95, median absolute error 0.02
- Worst case: the person whose choices ignore the amounts

### Person or design?

- Equal-indifference group: gains 10 to 40 dollars, losses 5 to 20
- Equal-range group: gains and losses both 5 to 20
- Median λ: 1.47 vs. 1.01 (Mann-Whitney p < 10⁻⁷)
- Is that only because λ came from different gambles (André & de Langhe, 2021)?
- Refit on gambles both groups saw (gains 10 to 20): 1.48 vs. 1.01, unchanged
- So the surrounding gambles seem to change responses to the same gamble, as context accounts predict (Walasek & Stewart, 2015)
- Caveats: different people in each group; no response-bias term in the model
- Lesson: a fitted parameter belongs to a person *in a task*

![Loss aversion by design group, on all gambles and on shared gambles](results/narps_lambda_by_design.png)

## From λ to the brain

- Standard NARPS model (after Tom et al., 2007): decision regressor plus parametric gain and loss regressors
- Value is an exact combination of gain and loss → it enters as **contrast weights**, not a new regressor: +0.5 on gain, −0.5·λ on loss
- Sub-001 (λ = 1.02): +0.50 on gain, −0.51 on loss
- Gain and loss were drawn independently → their regressors are nearly uncorrelated (r = 0.06)

![Design matrix and parametric regressors for sub-001, run 1](results/narps_design_matrix.png)

- Caution: 70 teams analyzing these same data reached different conclusions, largely from different analysis choices (Botvinik-Nezer et al., 2020)

## Optional: the model-based GLM

- Section 10 fits the decision, gain and loss model to one run and maps the λ-weighted value contrast
- Needs NARPS fMRIPrep files for that run under `ds001734/` at the repository root:

```bash
pip install openneuro-py
openneuro-py download --dataset ds001734 --target-dir ds001734 \
  --include sub-001/func/sub-001_task-MGT_run-01_events.tsv \
  --include derivatives/fmriprep/sub-001/func/sub-001_task-MGT_run-01_bold_space-MNI152NLin2009cAsym_preproc.nii.gz \
  --include derivatives/fmriprep/sub-001/func/sub-001_task-MGT_run-01_bold_space-MNI152NLin2009cAsym_brainmask.nii.gz \
  --include derivatives/fmriprep/sub-001/func/sub-001_task-MGT_run-01_bold_confounds.tsv
```

- Command-line version: `python tutorials/harm-aversion-fmri/code/model_based_fmri_narps.py --subject sub-001 --run 1 --lam 1.02`
- One run of one person gives a noisy map
- Value signals in ventromedial prefrontal cortex and ventral striatum are a group-level finding

## Exercises

1. Add a lapse rate to the simulation but not the fit. How biased does κ get?
2. Add a response-bias term to the NARPS model. Does λ change? Does the group difference survive?
3. Use the four-point responses: does "strongly accept" come at higher model value than "weakly accept"?
4. Are people slower when a gamble's value is near zero?
5. Fit all four runs of the GLM and combine them with a fixed-effects model.

## Files

| File | Role |
| --- | --- |
| [`harm_aversion_tutorial.ipynb`](harm_aversion_tutorial.ipynb) | The tutorial, with outputs |
| [`data/`](data/README.md) | Bundled NARPS choices and participants, with provenance |
| [`code/harm_aversion_model.py`](code/harm_aversion_model.py) | Command-line version of Part A (simulated) |
| [`code/narps_behavioral_modeling.py`](code/narps_behavioral_modeling.py) | `prepare` rebuilds `data/` from a local ds001734; `fit` fits every participant |
| [`code/model_based_fmri_narps.py`](code/model_based_fmri_narps.py) | The optional model-based first-level GLM |
| [`requirements.txt`](requirements.txt) | Python dependencies |

## References

* Crockett, M. J., Kurth-Nelson, Z., Siegel, J. Z., Dayan, P., & Dolan, R. J. (2014). Harm to others outweighs harm to self in moral decision making. *PNAS*, 111(48), 17320–17325. [doi:10.1073/pnas.1408988111](https://doi.org/10.1073/pnas.1408988111). Correction: [doi:10.1073/pnas.1424572112](https://doi.org/10.1073/pnas.1424572112)
* Botvinik-Nezer, R., Iwanir, R., Holzmeister, F., et al. (2019). fMRI data of mixed gambles from the Neuroimaging Analysis Replication and Prediction Study. *Scientific Data*, 6, 106. [doi:10.1038/s41597-019-0113-7](https://doi.org/10.1038/s41597-019-0113-7)
* Botvinik-Nezer, R., Holzmeister, F., Camerer, C. F., et al. (2020). Variability in the analysis of a single neuroimaging dataset by many teams. *Nature*, 582, 84–88. [doi:10.1038/s41586-020-2314-9](https://doi.org/10.1038/s41586-020-2314-9)
* Tom, S. M., Fox, C. R., Trepel, C., & Poldrack, R. A. (2007). The neural basis of loss aversion in decision-making under risk. *Science*, 315(5811), 515–518. [doi:10.1126/science.1134239](https://doi.org/10.1126/science.1134239)
* Walasek, L., & Stewart, N. (2015). How to make loss aversion disappear and reverse: Tests of the decision by sampling origin of loss aversion. *Journal of Experimental Psychology: General*, 144(1), 7–11. [doi:10.1037/xge0000039](https://doi.org/10.1037/xge0000039)
* André, Q., & de Langhe, B. (2021). No evidence for loss aversion disappearance and reversal in Walasek and Stewart (2015). *Journal of Experimental Psychology: General*, 150(12), 2659–2665. [doi:10.1037/xge0001052](https://doi.org/10.1037/xge0001052)
* Wilson, R. C., & Collins, A. G. E. (2019). Ten simple rules for the computational modeling of behavioral data. *eLife*, 8, e49547. [doi:10.7554/eLife.49547](https://doi.org/10.7554/eLife.49547)

**Series:** [Social Reward and Trust](../social-reward-aging/) → [Inter-Subject Correlation](../naturalistic-isc/) → Value-Based Modeling

Part of the [Social Neuroscience DataFinder](../../). Related datasets: [Harm Aversion (Crockett)](../../data/datasets/crockett-harm-aversion.json), [NARPS mixed gambles](../../data/datasets/narps-mixed-gambles.json).
