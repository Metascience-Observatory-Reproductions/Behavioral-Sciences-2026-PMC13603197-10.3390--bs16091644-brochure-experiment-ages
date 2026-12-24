"""Consistency checks that need no random-number generator.

Recomputes the paper's Study 2 statistics from study2_experiment.csv and prints them next to
the printed values. Observation 8 also reads the authors' Zenodo deposit if it has been
downloaded to sources/ (see README), otherwise it is skipped; only its last two lines use the
NumPy generator (a search for the excluded records' ages).
"""
import csv
import os

import numpy as np
from scipy import stats

rows = list(csv.DictReader(open("study2_experiment.csv", newline="")))
n = len(rows)
num = lambda k: np.array([float(r[k]) for r in rows])
s, t, age = num("sensory_condition"), num("sustainability_condition"), num("age")
gender = np.array([r["gender"] for r in rows])
SC = ["temporal_transportation", "nostalgic_affect", "authenticity", "attendance_intention",
      "manip_sensory_richness", "manip_sustainability_legitimacy"]
V = {k: num(k) for k in SC}


def head(i, text):
    print(f"\n{i}. {text}")


# 1 ---------------------------------------------------------------------------------------
head(1, "Age (3.2.2: 'Participants were aged 18-70 years (M = 34.90, SD = 10.28).')")
print(f"   file: N = {n}, range {age.min():.0f}-{age.max():.0f}, "
      f"M = {age.mean():.2f}, SD = {age.std(ddof=1):.2f}")
print(f"   cells at 18: {(age == 18).sum()}, at 70: {(age == 70).sum()}")

# 2 ---------------------------------------------------------------------------------------
head(2, "Gender (3.2.2: '50.0% male, 47.0% female, 2.0% non-binary/other, and 0.9% preferred "
        "not to say')")
for g in ["Male", "Female", "Non-binary/Other", "Prefer not"]:
    k = (gender == g).sum()
    print(f"   {g:17s} {k:3d}  {100 * k / n:.1f}%")

# 3 ---------------------------------------------------------------------------------------
head(3, "Cell sizes (3.2.2: 'The final analytic sample contained 640 participants, 160 per cell.')")
for a in (0, 1):
    for b in (0, 1):
        print(f"   sensory={a} sustainability={b}: n = {((s == a) & (t == b)).sum()}")

# 4 ---------------------------------------------------------------------------------------
TABLE4 = {  # printed M (SD), rows LL, LH, HL, HH
    "temporal_transportation": [(5.07, 1.21), (5.22, 1.20), (5.60, 0.98), (5.92, 0.91)],
    "nostalgic_affect": [(5.22, 1.17), (5.45, 1.12), (5.88, 0.97), (5.83, 1.02)],
    "authenticity": [(5.12, 1.30), (5.35, 1.30), (5.30, 1.26), (5.96, 1.06)],
    "manip_sensory_richness": [(4.98, 0.83), (5.01, 0.73), (5.91, 0.57), (5.99, 0.57)],
    "manip_sustainability_legitimacy": [(4.44, 0.77), (5.69, 0.69), (4.49, 0.87), (5.76, 0.60)],
}
head(4, "Table 4 cell means (SD), recomputed from the file and printed")
agree, total = 0, 0
for k, printed in TABLE4.items():
    out = []
    for (a, b), (pm, psd) in zip([(0, 0), (0, 1), (1, 0), (1, 1)], printed):
        x = V[k][(s == a) & (t == b)]
        m, sd = round(x.mean(), 2), round(x.std(ddof=1), 2)
        agree += int(m == pm) + int(sd == psd)
        total += 2
        out.append(f"{m:.2f} ({sd:.2f}) vs {pm:.2f} ({psd:.2f})")
    print(f"   {k}: " + "; ".join(out))
print(f"   {agree} of {total} printed Table 4 numbers equal the file's values")


# 5 ---------------------------------------------------------------------------------------
def welch(x1, x2):
    v1, v2 = x1.var(ddof=1) / len(x1), x2.var(ddof=1) / len(x2)
    df = (v1 + v2) ** 2 / (v1 ** 2 / (len(x1) - 1) + v2 ** 2 / (len(x2) - 1))
    d = x1.mean() - x2.mean()
    h = stats.t.ppf(0.975, df) * np.sqrt(v1 + v2)
    return d, d - h, d + h


head(5, "Contrasts quoted in 4.3 and the Table 4 note (Welch 95% CI)")
CONTR = [
    ("temporal_transportation", "high - low sensory", s == 1, s == 0, (0.61, 0.44, 0.78)),
    ("nostalgic_affect", "high - low sensory", s == 1, s == 0, (0.52, 0.35, 0.69)),
    ("authenticity", "higher - lower framing", t == 1, t == 0, (0.45, 0.25, 0.64)),
    ("authenticity", "framing within high sensory", (t == 1) & (s == 1), (t == 0) & (s == 1),
     (0.66, 0.40, 0.92)),
    ("authenticity", "framing within low sensory", (t == 1) & (s == 0), (t == 0) & (s == 0),
     (0.23, -0.05, 0.52)),
    ("temporal_transportation", "higher - lower framing", t == 1, t == 0, (0.23, 0.06, 0.41)),
    ("nostalgic_affect", "higher - lower framing", t == 1, t == 0, (0.09, -0.08, 0.26)),
]
agree = 0
for k, lab, m1, m2, printed in CONTR:
    got = tuple(round(v, 2) for v in welch(V[k][m1], V[k][m2]))
    agree += int(got == printed)
    print(f"   {k}, {lab}: {got[0]:.2f} [{got[1]:.2f}, {got[2]:.2f}] vs printed "
          f"{printed[0]:.2f} [{printed[1]:.2f}, {printed[2]:.2f}]")
print(f"   {agree} of {len(CONTR)} quoted contrasts equal the file's values")


# 6 ---------------------------------------------------------------------------------------
def z(x):
    return (x - x.mean()) / x.std(ddof=1)


def ols_hc3(y, cols):
    X = np.column_stack([np.ones(n)] + cols)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    h = np.einsum("ij,jk,ik->i", X, XtXi, X)
    cov = XtXi @ (X.T * (e / (1 - h)) ** 2) @ X @ XtXi
    r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    return b[1:], np.sqrt(np.diag(cov))[1:], r2


female = (gender == "Female").astype(float)
other = np.isin(gender, ["Non-binary/Other", "Prefer not"]).astype(float)
ctrl = [z(age), female, other]
TT, NA, AU = z(V["temporal_transportation"]), z(V["nostalgic_affect"]), z(V["authenticity"])
MODELS = [  # name, outcome, regressors, labels, printed (coef, se) per label, printed R2
    ("A: TT", TT, [s, t, s * t], ["sensory", "framing", "sens x fram"],
     [(0.47, 0.11), (0.13, 0.12), (0.15, 0.15)], 0.09),
    ("B: NA", NA, [s, t, s * t], ["sensory", "framing", "sens x fram"],
     [(0.60, 0.11), (0.21, 0.12), (-0.26, 0.16)], 0.06),
    ("C: authenticity", AU, [s, t, s * t], ["sensory", "framing", "sens x fram"],
     [(0.15, 0.11), (0.19, 0.12), (0.33, 0.16)], 0.06),
    ("D (reduced)", AU, [s, t, TT], ["sensory", "framing", "TT"],
     [(0.21, 0.08), (0.31, 0.08), (0.19, 0.04)], 0.09),
    ("D (full)", AU, [s, t, TT, NA, NA * t], ["sensory", "framing", "TT", "NA", "NA x fram"],
     [(0.16, 0.08), (0.30, 0.08), (0.19, 0.04), (0.04, 0.05), (0.21, 0.08)], 0.12),
    ("D (+ interaction)", AU, [s, t, s * t, TT, NA, NA * t],
     ["sensory", "framing", "sens x fram", "TT", "NA", "NA x fram"],
     [(0.03, 0.11), (0.18, 0.11), (0.25, 0.15), (0.19, 0.04), (0.05, 0.05), (0.18, 0.08)], 0.12),
]
head(6, "Table 5 models (OLS, HC3 SEs, z-standardised outcome; controls z(age), female, other)")
agree, total = 0, 0
for name, y, regs, labs, printed, pr2 in MODELS:
    b, se, r2 = ols_hc3(y, regs + ctrl)
    parts = []
    for j, (lab, (pb, pse)) in enumerate(zip(labs, printed)):
        agree += int(round(b[j], 2) == pb) + int(round(se[j], 2) == pse)
        total += 2
        parts.append(f"{lab} {b[j]:.2f} ({se[j]:.2f}) vs {pb:.2f} ({pse:.2f})")
    agree += int(round(r2, 2) == pr2)
    total += 1
    print(f"   Model {name}: " + "; ".join(parts) + f"; R2 {r2:.2f} vs {pr2:.2f}")
print(f"   {agree} of {total} printed numbers of the six Table 5 columns equal the file's values")


# 7 ---------------------------------------------------------------------------------------
head(7, "Cronbach's alpha of the attendance-intention items (3.2.3: 'alpha = 0.78')")
X = np.column_stack([num(k) for k in ["INT1", "INT2", "INT3"]])
a = 3 / 2 * (1 - X.var(axis=0, ddof=1).sum() / X.sum(axis=1).var(ddof=1))
print(f"   file: alpha = {a:.2f}")

# 8 ---------------------------------------------------------------------------------------
head(8, "Row order of the authors' 'raw pre-clean export' (Zenodo deposit, optional)")
raw = ("sources/zenodo_v3/Cue-Based-Authenticity-Reproducibility-Package_v3/source_materials/"
       "Study2_Materials/raw_deidentified/Study2_Raw_Preclean_Experiment_Export.csv")
if not os.path.exists(raw):
    print("   skipped: the Zenodo package is not in sources/ (see README, 'Open checks')")
else:
    rr = list(csv.DictReader(open(raw, newline="")))
    keys = ["age", "sensory_condition", "sustainability_condition", "TT1", "TT2", "TT3", "TT4",
            "NA1", "NA2", "NA3", "NA4", "AU1", "AU2", "AU3", "AU4", "INT1", "INT2", "INT3",
            "MC_SR1", "MC_SR2", "MC_SR3", "MC_SL1", "MC_SL2", "MC_SL3", "gender"]
    key = lambda r: tuple(r[k] if k == "gender" else
                          ("" if r[k] == "" else float(r[k])) for k in keys)
    pos = {key(r): i for i, r in enumerate(rr)}
    where = [pos.get(key(r)) for r in rows]
    found = [w for w in where if w is not None]
    disp = {}
    for r in rr:
        disp[r["record_disposition"]] = disp.get(r["record_disposition"], 0) + 1
    inc = sum(1 for a_, b_ in zip(found, found[1:]) if b_ > a_)
    print(f"   raw export rows: {len(rr)} ({', '.join(f'{k} {v}' for k, v in disp.items())})")
    print(f"   rows of study2_experiment.csv found in it (same age, conditions, gender, 21 items): "
          f"{len(found)} of {n}, at {len(set(found))} distinct positions")
    print(f"   consecutive file rows that keep their order in the export: {inc} of {len(found) - 1}"
          f" (about half, as for rows in random order)")
    print(f"   file rows 1-5 sit at export rows {[w + 1 for w in where[:5]]}")
    # do the excluded records' ages continue the same normal stream? (uses the generator)
    z = np.random.RandomState(123).standard_normal(200000)
    g = np.clip(np.round(35 + 11 * z), 18, 70)
    for dispo in ["QCExcluded", "Partial"]:
        a_ = np.array([float(r["age"]) for r in rr if r["record_disposition"] == dispo and r["age"]])
        win = np.lib.stride_tricks.sliding_window_view(g, len(a_))
        hits = (win == a_).sum(axis=1)
        print(f"   {dispo} ages ({len(a_)}): best run of the first 200,000 seed-123 normals "
              f"matches {hits.max()} of {len(a_)}")
