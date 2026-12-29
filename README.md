# Reproducing data in "Cue-Based Authenticity Appraisals in Limited-Verifiability Contexts: A Two-Study Test in Historic Automotive Events" with a random number generator

**Summary**

- Every cell of the Study 2 analysis file `study2_experiment.csv` (640 participants x 31 columns, 19,840 cells) is reproduced by one Python program that seeds NumPy's legacy generator with `np.random.seed(123)` and draws the columns in order: condition codes, age, gender, latent scores and 21 seven-point items; the six scale scores are the means of their items.
- The recipe: a shuffle of 160 copies of each of the four cells; age = round(35 + 11 z) kept within 18-70; gender = `np.random.choice` with probabilities .50/.47/.02/.01; each item = round(1 + 6 Phi(linear predictor + 0.6258 z)).
- The paper presents these rows as the 640 respondents of "a 2 × 2 between-subjects brochure-style text-framing experiment hosted in Qualtrics and recruited through Prolific’s opt-in UK adult panel" (3.2.1). No passage in the article, its supplement or the authors' Zenodo package says the data were simulated.
- The file gives exactly the paper's Study 2 statistics: age M = 34.90, SD = 10.28; the gender shares; all 40 numbers of Table 4; the 7 quoted contrasts with their 95% CIs; all 52 printed numbers of Table 5; and Figure 3 (24 of 24 plotted values within +/-0.01).

## Paper

Chryssoula Chatzigeorgiou, Evangelos Christou, Ioanna Simeli. "Cue-Based Authenticity Appraisals in Limited-Verifiability Contexts: A Two-Study Test in Historic Automotive Events". *Behavioral Sciences* 16(9), 1644 (2026). DOI: [10.3390/bs16091644](https://doi.org/10.3390/bs16091644). Europe PMC: [PMC13603197](https://europepmc.org/article/PMC/PMC13603197).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The Study 2 analysis file `study2_experiment.csv` (640 data rows, 31 columns, cells A2:AE641) is published twice: in the article's Supplementary Materials (the zip file `behavsci-16-01644-s001.zip`, linked from the article page at [https://doi.org/10.3390/bs16091644](https://doi.org/10.3390/bs16091644) and in Europe PMC; inside it, `Authorized_Measurement_Sensitivity_Analysis.zip` -> `baseline_inputs/data/study2_experiment.csv`), and in the authors' Zenodo package [10.5281/zenodo.22214518](https://doi.org/10.5281/zenodo.22214518) as `data/study2_experiment.csv` (the two copies are byte-identical). `study2_experiment.csv` in this repository is an unchanged copy of that file.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Behavioral-Sciences-2026-PMC13603197-10.3390--bs16091644-brochure-experiment-ages.git
   cd Behavioral-Sciences-2026-PMC13603197-10.3390--bs16091644-brochure-experiment-ages
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (what `np.random.seed` sets), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
NumPy RandomState(123): study2_experiment.csv, 640 rows x 31 columns
  condition codes: 1280 of 1280
  age: 640 of 640
  gender: 640 of 640
  Likert items (21 columns): 13440 of 13440
  scale scores (6 columns, means of items): 3840 of 3840
  age cells held at the bounds: 43 drawn below 18, 1 above 70
  smallest distance of an item predictor from a rounding threshold: 0.00002
19840 of 19840 published cells reproduced.
   ```
   Success is the last line `19840 of 19840 published cells reproduced.` and exit status 0. It writes `compare.csv` with the published value, the generated value before rounding and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   np.random.seed(123)
   cells = np.repeat([0, 1, 2, 3], 160)
   np.random.shuffle(cells)
   age = np.clip(np.round(np.random.normal(35, 11, 640)), 18, 70)
   gender = np.random.choice(["Female", "Male", "Non-binary/Other", "Prefer not"], 640, p=[0.50, 0.47, 0.02, 0.01])
   print("sensory:       ", cells[:5] // 2)
   print("sustainability:", cells[:5] % 2)
   print("age:           ", age[:5])
   print("gender:        ", gender[:5])
   ```
   Output:
   ```
   sensory:        [0 1 0 0 0]
   sustainability: [0 0 1 1 1]
   age:            [40. 37. 18. 29. 47.]
   gender:         ['Female' 'Female' 'Male' 'Male' 'Male']
   ```
   These equal rows 2-6 of `study2_experiment.csv`, columns A-D (`sensory_condition`, `sustainability_condition`, `age`, `gender`): `0,0,40.0,Female`; `1,0,37.0,Female`; `0,1,18.0,Male`; `0,1,29.0,Male`; `0,1,47.0,Male`.

## Dataset

Study 2 is described as follows: "Study 2 is a randomized 2 × 2 brochure experiment that varies a sensory-vividness description and a higher/lower sustainability-legitimacy framing bundle." (3. Materials and Methods). "After the in-survey age and country checks, the Qualtrics Randomizer assigned eligible respondents to the four conditions with equal (1:1:1:1) allocation." (3.2.1). "Fieldwork ran from 14 to 17 October 2025." (3.2.1). "The final analytic sample contained 640 participants, 160 per cell." and "Participants were aged 18–70 years (M = 34.90, SD = 10.28)." (3.2.2).

The Data Availability Statement says: "The deposit includes the analysis-ready CSV datasets used in the article, executable code, machine-readable outputs, retained seed assets required to rebuild tables and figures, and the de-identified source materials and documentation needed to audit or rerun the analyses." In the deposit, "seed assets" are static editorial files ("static seed assets used by the rebuild (Figure 1; the seeded shells of Tables S1, S2, S3 and S7)", deposit `README.md`), and its Study 2 lineage note (`Study2_Data_Lineage.md`) calls `study2_experiment.csv` the "Final analytic dataset (used in the manuscript)" and the raw export "the actual de-identified source file". The deposit's code (`code/analysis_study2.py` and four other scripts) reads this file and uses random numbers only for bootstraps (`np.random.default_rng`); it contains no `np.random.seed(123)` and no generating code.

The file feeds Table 4 ("Study 2 unadjusted cell means (SD) for focal outcomes and diagnostic composites across the four brochure conditions"), Table 5 and Figure 3.

## Finding

The complete program (it writes `study2_experiment_generated.csv`, equal in every cell to the published file):

```python
import csv
from math import erf, sqrt

import numpy as np

n = 640
np.random.seed(123)

# 1. assign the 2 x 2 brochure conditions: 160 participants per cell, in random order
cells = np.repeat([0, 1, 2, 3], 160)
np.random.shuffle(cells)
sensory = cells // 2            # sensory_condition (1 = high sensory)
sustain = cells % 2             # sustainability_condition (1 = higher framing)

# 2. age: normal(35, 11), rounded, kept within 18-70
age = np.clip(np.round(np.random.normal(35, 11, n)), 18, 70)

# 3. gender
gender = np.random.choice(["Female", "Male", "Non-binary/Other", "Prefer not"], n,
                          p=[0.50, 0.47, 0.02, 0.01])

# 4. one latent disturbance per participant for TT, NA, AU and INT
latent = np.random.standard_normal((n, 4))
e_tt = latent[:, 0]
e_na = latent[:, 1]
e_au = latent[:, 2]
e_int = latent[:, 3]

# 5. the linear predictor of each scale
s = sensory
t = sustain
predictor = {
    "TT": 0.6001 + 0.3898 * s + 0.0765 * t + 0.1185 * s * t + 0.624 * e_tt,
    "NA": 0.7006 + 0.3498 * s + 0.0366 * t + 0.0041 * s * t + 0.6634 * e_na,
    "AU": (0.602 + 0.166 * s + 0.307 * t + 0.101 * s * t
           + 0.156 * e_tt + 0.133 * e_na + 0.702 * e_au + 0.132 * e_na * t),
    "INT": (0.6 + 0.185 * s + 0.119 * t + 0.053 * s * t
            + 0.202 * e_tt + 0.106 * e_na + 0.211 * e_au + 0.74 * e_int + 0.039 * e_na * t),
    "MC_SR": 0.501 + 0.623 * s + 0.156 * e_tt,
    "MC_SL": 0.2 + 0.7013 * t + 0.1558 * e_na,
}

# 6. each 7-point item: its own noise, then round(1 + 6 * Phi(x))
items = ["TT1", "TT2", "TT3", "TT4", "NA1", "NA2", "NA3", "NA4", "AU1", "AU2", "AU3", "AU4",
         "INT1", "INT2", "INT3", "MC_SR1", "MC_SR2", "MC_SR3", "MC_SL1", "MC_SL2", "MC_SL3"]
values = {}
for item in items:
    scale = item.rstrip("1234")
    x = predictor[scale] + 0.6258 * np.random.standard_normal(n)
    phi = np.array([0.5 * (1 + erf(v / sqrt(2))) for v in x])
    values[item] = np.round(1 + 6 * phi)

# 7. scale scores: the mean of each scale's items
scales = {"temporal_transportation": ["TT1", "TT2", "TT3", "TT4"],
          "nostalgic_affect": ["NA1", "NA2", "NA3", "NA4"],
          "authenticity": ["AU1", "AU2", "AU3", "AU4"],
          "attendance_intention": ["INT1", "INT2", "INT3"],
          "manip_sensory_richness": ["MC_SR1", "MC_SR2", "MC_SR3"],
          "manip_sustainability_legitimacy": ["MC_SL1", "MC_SL2", "MC_SL3"]}
for name, cols in scales.items():
    values[name] = sum(values[c] for c in cols) / len(cols)

# 8. write the file, in the published column order
header = ["sensory_condition", "sustainability_condition", "age", "gender"] + items + list(scales)
with open("study2_experiment_generated.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    for i in range(n):
        row = [sensory[i], sustain[i], age[i], gender[i]]
        row += [int(values[c][i]) for c in items] + [values[c][i] for c in scales]
        w.writerow(row)
```

- **Draw order.** One seed, no reseeding: shuffle (conditions), 640 normals (age), 640 uniforms (gender), 640 x 4 normals (latent scores), then 21 blocks of 640 normals, one per item, in the file's column order (TT1 to TT4, NA1 to NA4, AU1 to AU4, INT1 to INT3, MC_SR1 to MC_SR3, MC_SL1 to MC_SL3).
- **Age.** 596 cells equal round(35 + 11 z) directly (these are the cells the screen matched; see "Generator details"); 44 generated values fell outside 18-70 (43 below, 1 above; `replay.py` output) and are printed as 18 or 70.
- **Items.** round(1 + 6 Phi(x)) maps x to 1-7 with cut points at the normal quantiles of 1/12, 3/12, ..., 11/12. TT and the sensory-richness check load on the same latent score, NA and the sustainability-legitimacy check on another, AU on the first three plus a NA x framing term, INT on all four.
- **Constants.** The noise coefficient and the scale constants are one feasible set found by linear programming (`fit_constants.py`); they are not unique. A noise coefficient between 0.62538 and 0.62601 is feasible for all six scales, and each constant has a narrow feasible range (for example TT intercept 0.5999 to 0.6007; AU's E2 loading 0.7002 to 0.7029). The authors' own constants may be rounder numbers in another parametrisation.
- **Derived columns.** The six scale scores (`temporal_transportation` ... `manip_sustainability_legitimacy`) are plain means of the rounded items, computed in floating point; all 3,840 equal the published values exactly.
- The paper does not say that any Study 2 value was simulated.

To run and check it, see "How to reproduce".

## Published vs generated values

First and last rows for 10 of the 31 columns (`compare.csv` has every cell; "gen." is the generated value rounded as printed):

<table>
<tr><th rowspan="2">row</th><th colspan="2">sensory_condition</th><th colspan="2">sustainability_condition</th><th colspan="2">age</th><th colspan="2">gender</th><th colspan="2">TT1</th><th colspan="2">NA1</th><th colspan="2">AU1</th><th colspan="2">INT1</th><th colspan="2">MC_SL1</th><th colspan="2">authenticity</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>40.0</td><td>40.0</td><td>Female</td><td>Female</td><td>2</td><td>2</td><td>4</td><td>4</td><td>3</td><td>3</td><td>6</td><td>6</td><td>6</td><td>6</td><td>4.25</td><td>4.25</td></tr>
<tr><td>2</td><td>1</td><td>1</td><td>0</td><td>0</td><td>37.0</td><td>37.0</td><td>Female</td><td>Female</td><td>7</td><td>7</td><td>7</td><td>7</td><td>5</td><td>5</td><td>5</td><td>5</td><td>7</td><td>7</td><td>5.0</td><td>5.0</td></tr>
<tr><td>3</td><td>0</td><td>0</td><td>1</td><td>1</td><td>18.0</td><td>18.0</td><td>Male</td><td>Male</td><td>3</td><td>3</td><td>5</td><td>5</td><td>3</td><td>3</td><td>6</td><td>6</td><td>3</td><td>3</td><td>2.75</td><td>2.75</td></tr>
<tr><td>4</td><td>0</td><td>0</td><td>1</td><td>1</td><td>29.0</td><td>29.0</td><td>Male</td><td>Male</td><td>4</td><td>4</td><td>2</td><td>2</td><td>6</td><td>6</td><td>4</td><td>4</td><td>4</td><td>4</td><td>4.0</td><td>4.0</td></tr>
<tr><td>5</td><td>0</td><td>0</td><td>1</td><td>1</td><td>47.0</td><td>47.0</td><td>Male</td><td>Male</td><td>6</td><td>6</td><td>6</td><td>6</td><td>6</td><td>6</td><td>3</td><td>3</td><td>7</td><td>7</td><td>5.5</td><td>5.5</td></tr>
<tr><td colspan="21">rows 6-637: see compare.csv</td></tr>
<tr><td>638</td><td>1</td><td>1</td><td>0</td><td>0</td><td>18.0</td><td>18.0</td><td>Male</td><td>Male</td><td>6</td><td>6</td><td>7</td><td>7</td><td>3</td><td>3</td><td>6</td><td>6</td><td>6</td><td>6</td><td>4.0</td><td>4.0</td></tr>
<tr><td>639</td><td>1</td><td>1</td><td>0</td><td>0</td><td>33.0</td><td>33.0</td><td>Male</td><td>Male</td><td>7</td><td>7</td><td>7</td><td>7</td><td>6</td><td>6</td><td>6</td><td>6</td><td>4</td><td>4</td><td>6.0</td><td>6.0</td></tr>
<tr><td>640</td><td>1</td><td>1</td><td>1</td><td>1</td><td>23.0</td><td>23.0</td><td>Female</td><td>Female</td><td>6</td><td>6</td><td>6</td><td>6</td><td>7</td><td>7</td><td>7</td><td>7</td><td>5</td><td>5</td><td>7.0</td><td>7.0</td></tr>
</table>

## Figure 3 compared with the analysis file

Figure 3 plots, in panel A, the authenticity cell means with 95% confidence intervals and, in panel B, four simple contrasts with 95% CIs. `make_overlays.py` recomputes them from `study2_experiment.csv` (t-based CI for the cell means; Welch CI for the contrasts, as in the authors' `analysis_study2.py`) and reads the published markers and error-bar ends off the figure image, calibrated on its labelled ticks (1 px = 0.0012 scale points in panel A and 0.0015 in panel B).

| panel | plotted values | file values | agree within +/-0.01 | largest difference |
|---|---|---|---|---|
| A. Cell means | 4 means, 8 CI ends | 12 | 12 of 12 | 0.0046 |
| B. Simple contrasts | 4 differences, 8 CI ends | 12 | 12 of 12 | 0.0025 |

- Panel A plots the file's values: the four cell means and their 95% CIs match the file.
- Panel B plots the file's values: all four Welch differences and CI ends match the file.

## Figure overlays

Lower panel: the published figure with the values recomputed from the file drawn on top in red (open circle: mean or difference; bar with caps: 95% CI; in panel B drawn just below each published bar).

![Fig. 3: published, and with the study2_experiment.csv values drawn on top](overlays/figure_3_overlay.png)

Fig. 3 of Chatzigeorgiou et al. 2026 (CC BY 4.0), with the study2_experiment.csv values drawn on top.

## Supporting observations

`python checks.py` prints:

1. **Age.** N = 640, range 18-70, M = 34.90, SD = 10.28, as printed in 3.2.2. 51 cells are 18 and 1 is 70.
2. **Gender.** Male 320 (50.0%), Female 301 (47.0%), Non-binary/Other 13 (2.0%), Prefer not 6 (0.9%), as printed in 3.2.2.
3. **Cells.** 160 per cell, as printed.
4. **Table 4.** 40 of 40 printed means and SDs equal the file's values.
5. **Contrasts.** 7 of 7 contrasts quoted in 4.3 and the Table 4 note (difference and both CI ends) equal the file's values.
6. **Table 5.** In Models A, B, C, D (reduced), D (full) and D (+ direct brochure interaction), 52 of 52 printed coefficients, HC3 SEs and R2 values equal the file's values. Model D (reduced) has the terms printed in its column (sensory, framing, temporal transportation; blank cells are omitted terms, per the table note) plus the controls.
7. **Alpha.** Cronbach's alpha of INT1-INT3 is 0.78, as printed in 3.2.3.
8. **Raw export (needs the Zenodo package in `sources/`).** The deposit's `Study2_Raw_Preclean_Experiment_Export.csv` has 708 rows (640 "Analytic", 20 "QCExcluded", 28 "Partial", 20 "NoConsent"). All 640 rows of `study2_experiment.csv` appear in it, but in another order: only 334 of 639 consecutive pairs of file rows keep their order in the export, about half, as for rows in random order. The generator order is the order of `study2_experiment.csv`, not of the export.

## Not explained

- The 68 records of the raw export that are not in the analytic file (excluded, partial and no-consent records) were not reproduced: the ages of the 20 "QCExcluded" and 18 "Partial" records are not a block of the same normal stream (`checks.py` observation 8: the best run of the first 200,000 seed-123 normals matches 5 of 20 and 6 of 18), and their items were not tested.
- The row order of the raw export and its case IDs were not reproduced.
- The exact constants the generating program used are not determined; only their feasible ranges are (see "Finding").

## Open checks

- Study 1 (`study1_survey.csv`, N = 520, in the same Supplementary Materials zip and Zenodo package) has not been reproduced. A CPU `rngdetect screen` (standard mode, version 0.6.1) of its `age` and `travel_km` columns and of items `SS1`, `TT1` and `AU1` found no match (`screen/`); its other 58 columns were not screened.
- Supplementary tables built from Study 2 (S5, S6, S9 to S14, S18, S20) were not recomputed.

## Technical notes

- `np.random.shuffle` of the 640 condition codes consumes 912 32-bit words (456 doubles; `fit_constants.py` part 0). The plain normal stream of seed 123 happens to reach the same state after 368 normals, so the screen reports the age column at "stream position 368" of `numpy_legacy:normal:even`; the age normals are positions 368-1007 of that stream.
- `np.random.choice(..., p=...)` draws one uniform double per value and picks the label by the cumulative probabilities. The published labels fix the cut points (`fit_constants.py` part 0) to between 0.4999 and 0.5066 (Female/Male), 0.9663 and 0.9704, and 0.9892 and 0.9923; .50/.47/.02/.01 lies inside.
- Phi is evaluated with `math.erf`; the smallest distance of any item's x from a cut point is 0.00002, so `scipy.stats.norm.cdf` gives the same items.
- The published scale scores are full-precision doubles (for example `6.333333333333333`). Reading the CSV with pandas' default fast float parser changes the last digit of some of them; `replay.py` and `checks.py` use Python's `float()`.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'age' | `np.random.seed(123)`, then `np.random.normal(35, 11, 1008)` | — | 368–1007 | 596 of 596 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `study2_experiment.csv` | the published Study 2 analysis file, unchanged |
| `replay.py` | regenerates every cell with NumPy and compares; writes `compare.csv` |
| `compare.csv` | published, generated (before rounding) and difference for all 19,840 cells |
| `fit_constants.py` | linear programs that bound the item constants (NumPy, SciPy) |
| `checks.py` | the paper's Study 2 statistics recomputed from the file |
| `make_overlays.py` | Figure 3 comparison: writes `figure_comparison.csv` and `overlays/figure_3_overlay.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | Figure 3 values read from the image vs recomputed from the file |
| `overlays/figure_3_overlay.png` | Figure 3 as published, and with the file's values drawn on top |
| `requirements.txt` | Python packages |
| `screen/` | Study 1 columns screened with `rngdetect` (inputs and output JSON; no match) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python fit_constants.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The APC was funded by the Special Account for Research Funds ELKE of the International Hellenic University."
