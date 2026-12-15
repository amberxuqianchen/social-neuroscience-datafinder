import { SITE } from "./constants";

export interface TutorialStep {
  n: number;
  title: string;
  body: string;
}

export interface TutorialFile {
  label: string;
  path: string;
  kind: "Notebook" | "Python" | "Requirements" | "Result" | "Data";
}

export interface Tutorial {
  slug: string;
  title: string;
  blurb: string;
  level: string;
  time: string;
  tags: string[];
  image: string;
  imageAlt: string;
  caption: string;
  learn: string[];
  steps: TutorialStep[];
  datasets: { id: string; name: string }[];
  /** Path under tutorials/ in the repo. */
  dir: string;
  notebook: string;
  files: TutorialFile[];
}

export const TUTORIALS: Tutorial[] = [
  {
    slug: "social-reward-aging",
    title: "Social Reward and Trust Across Adulthood",
    blurb:
      "Real trust-game choices from 110 adults aged 21 to 80. Check the events table, measure how much more people invest in a friend than in a stranger or a computer, test whether that changes with age, and turn the same trials into an fMRI design matrix.",
    level: "Beginner",
    time: "60–90 minutes",
    tags: ["Bundled data", "Trust game", "Aging", "Behavior → brain"],
    image: "/tutorials/social-reward-trust-aging.png",
    imageAlt:
      "Left: each participant's probability of choosing the higher investment with a computer, stranger and friend, with group means and 95% confidence intervals. Right: each participant's friend-minus-stranger effect against age, with a flat regression line.",
    caption:
      "OpenNeuro ds005123, n = 110. Participants chose the higher investment far more often with friends than with strangers or computers (left), and the friend effect showed little association with age in this sample (right, r = −0.03).",
    learn: [
      "How to inspect a BIDS events table and write down an exclusion rule before modeling",
      "Why the probability of choosing the higher investment is a better outcome than dollars invested",
      "How to test a within-person effect at the level of participants, not trials",
      "How to treat age as continuous and say what a null result can rule out",
      "How to check the result with a trial-level GEE model",
      "How partner-labeled events become a first-level design matrix and a friend > stranger contrast",
    ],
    steps: [
      {
        n: 1,
        title: "Look before you model",
        body: "Count participants, files, rows and response codes. Find the empty file, the missing responses and the two files that hold two runs.",
      },
      {
        n: 2,
        title: "Partner and age effects",
        body: "Compare friend, stranger and computer within people, relate the friend effect to age, and confirm with a trial-level model.",
      },
      {
        n: 3,
        title: "Bridge to fMRI",
        body: "Build one participant's design matrix and the friend > stranger contrast. Optionally fit the GLM on one raw run.",
      },
    ],
    datasets: [
      { id: "social-reward-decision-making", name: "Social Reward Across the Lifespan" },
      { id: "hcp-aging-aabc", name: "HCP-Aging / AABC" },
      { id: "cam-can", name: "Cam-CAN" },
    ],
    dir: "social-reward-aging",
    notebook: "social_reward_tutorial.ipynb",
    files: [
      { label: "Notebook", path: "social_reward_tutorial.ipynb", kind: "Notebook" },
      { label: "Bundled data and provenance", path: "data/README.md", kind: "Data" },
      { label: "Data preparation and GLM script", path: "code/social_reward_trust.py", kind: "Python" },
      { label: "Setup requirements", path: "requirements.txt", kind: "Requirements" },
    ],
  },
  {
    slug: "naturalistic-isc",
    title: "Inter-Subject Correlation on a Naturalistic Movie",
    blurb:
      "Build inter-subject correlation (ISC) from scratch and test it in 3- and 4-year-olds watching Pixar’s Partly Cloudy. Map where the children’s responses synchronize, then compare mean network activity during theory-of-mind and pain scenes.",
    level: "Beginner → Intermediate",
    time: "About 90 minutes",
    tags: ["Bundled time series", "Naturalistic fMRI", "ISC", "Permutation tests"],
    image: "/tutorials/partly-cloudy-isc-map.png",
    imageAlt:
      "Axial brain slices showing parcel-wise inter-subject correlation in 10 children watching Partly Cloudy, with significant parcels concentrated in visual, parietal and lateral temporal cortex.",
    caption:
      "Partly Cloudy (OpenNeuro ds000228), 10 children aged 3 to 4. 159 of 400 cortical parcels show significant ISC after family-wise correction, strongest in visual and attention networks.",
    learn: [
      "What ISC measures: a shared, time-locked response to the same stimulus",
      "How to compute leave-one-out ISC and average correlations in Fisher-z space",
      "Why a t-test on ISC values is too liberal, and how a circular-shift null fixes it",
      "How a max-statistic permutation test corrects for testing 400 parcels",
      "How parcel-wise ISC is painted back onto a brain atlas",
      "How to compare mean brain responses across scene types within each child",
    ],
    steps: [
      {
        n: 1,
        title: "ISC from first principles",
        body: "Simulate a movie with known shared signal, compute leave-one-out ISC, and measure the false-positive rate of two tests.",
      },
      {
        n: 2,
        title: "Map real ISC",
        body: "Compute ISC in 400 parcels for 10 preschoolers, correct for multiple comparisons, and map the result.",
      },
      {
        n: 3,
        title: "Compare scene types",
        body: "Use scenes identified in independent adult samples to test how each child’s mean network responses differ.",
      },
    ],
    datasets: [
      { id: "richardson-partly-cloudy", name: "Partly Cloudy" },
      { id: "sherlock-fmri", name: "Sherlock" },
      { id: "grand-budapest-hotel-fmri", name: "Grand Budapest Hotel" },
    ],
    dir: "naturalistic-isc",
    notebook: "isc_tutorial.ipynb",
    files: [
      { label: "Notebook", path: "isc_tutorial.ipynb", kind: "Notebook" },
      { label: "Bundled data and provenance", path: "data/README.md", kind: "Data" },
      { label: "Re-extract Partly Cloudy with nilearn", path: "code/isc_partly_cloudy.py", kind: "Python" },
      { label: "ISC simulation demo", path: "code/isc_demo.py", kind: "Python" },
      { label: "Setup requirements", path: "requirements.txt", kind: "Requirements" },
    ],
  },
  {
    slug: "harm-aversion-fmri",
    title: "Value-Based Modeling: from Harm Aversion to Model-Based fMRI",
    blurb:
      "Fit a model of harm aversion to simulated choices, then estimate loss aversion from 27,454 responses across 27,648 NARPS trials. Check the fits, compare the two task designs and use each participant’s estimate of λ to weight an fMRI contrast.",
    level: "Intermediate",
    time: "2–3 hours",
    tags: ["Simulation + real data", "Computational modeling", "Parameter recovery", "Model-based fMRI"],
    image: "/tutorials/narps-behavioral-modeling.png",
    imageAlt:
      "Loss aversion estimates for NARPS participants in the equal-indifference and equal-range groups, fitted on all gambles and on the gambles both groups saw; the equal-indifference group is higher in both.",
    caption:
      "NARPS (OpenNeuro ds001734), 107 of 108 participants. Median λ in the equal-indifference and equal-range groups was 1.47 vs. 1.01 across all offers and 1.48 vs. 1.02 on the 96 gain–loss pairs both groups saw.",
    learn: [
      "How a value-based choice model turns subjective value into a choice probability",
      "How to fit parameters by maximum likelihood and read a likelihood surface",
      "How to check parameter recovery, on a toy design and on the real one",
      "How to check a fitted model against real choices: calibration and base-rate accuracy",
      "Why a parameter can reflect the task design as well as the person",
      "How a fitted λ becomes the weights of a model-based fMRI contrast",
    ],
    steps: [
      {
        n: 1,
        title: "Harm aversion (simulated)",
        body: "Simulate Crockett-style choices, fit κ, read the likelihood surface, and check recovery with 30 and 150 trials.",
      },
      {
        n: 2,
        title: "Loss aversion (real)",
        body: "Fit λ to every NARPS participant, check calibration and recovery, and compare the two design groups on shared gambles.",
      },
      {
        n: 3,
        title: "Bridge to fMRI",
        body: "Build the decision, gain and loss design matrix and weight it by the fitted λ; optionally fit the GLM.",
      },
    ],
    datasets: [
      { id: "crockett-harm-aversion", name: "Harm Aversion (Crockett)" },
      { id: "narps-mixed-gambles", name: "NARPS — Mixed Gambles" },
    ],
    dir: "harm-aversion-fmri",
    notebook: "harm_aversion_tutorial.ipynb",
    files: [
      { label: "Notebook", path: "harm_aversion_tutorial.ipynb", kind: "Notebook" },
      { label: "Bundled data and provenance", path: "data/README.md", kind: "Data" },
      { label: "Harm-aversion simulation", path: "code/harm_aversion_model.py", kind: "Python" },
      { label: "NARPS data preparation and fitting", path: "code/narps_behavioral_modeling.py", kind: "Python" },
      { label: "Model-based fMRI", path: "code/model_based_fmri_narps.py", kind: "Python" },
      { label: "Setup requirements", path: "requirements.txt", kind: "Requirements" },
    ],
  },
];

export function getTutorial(slug: string) {
  return TUTORIALS.find((tutorial) => tutorial.slug === slug);
}

export function colabUrl(tutorial: Tutorial) {
  const repo = new URL(SITE.repo).pathname;
  return `https://colab.research.google.com/github${repo}/blob/main/tutorials/${tutorial.dir}/${tutorial.notebook}`;
}
