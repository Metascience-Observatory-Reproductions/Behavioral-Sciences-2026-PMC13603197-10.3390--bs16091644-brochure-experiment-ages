"""Regenerate every cell of the Study 2 file `study2_experiment.csv` from NumPy's legacy
generator seeded with 123, and compare it with the published file.

One program, seeded once, draws in this order:
  1. the 640 condition codes (shuffle of 160 x each of the 4 cells);
  2. age            = clip(round(35 + 11 z), 18, 70)                 (640 normals)
  3. gender         = choice of 4 labels with p = .50/.47/.02/.01      (640 uniforms)
  4. four latent disturbances per participant                         (640 x 4 normals)
  5. one noise vector per item, in column order TT1 .. MC_SL3          (21 x 640 normals)
     item = round(1 + 6 * Phi(linear predictor + 0.6258 * noise))
  6. the six scale scores = plain means of their items (no draws).

The item constants are one feasible set found by linear programming (fit_constants.py);
they are not unique. Writes compare.csv; exits 1 on any mismatch.
"""
import csv
import sys
from math import erf, sqrt

import numpy as np

N = 640
ITEMS = ["TT1", "TT2", "TT3", "TT4", "NA1", "NA2", "NA3", "NA4", "AU1", "AU2", "AU3", "AU4",
         "INT1", "INT2", "INT3", "MC_SR1", "MC_SR2", "MC_SR3", "MC_SL1", "MC_SL2", "MC_SL3"]
SCALES = {"temporal_transportation": ["TT1", "TT2", "TT3", "TT4"],
          "nostalgic_affect": ["NA1", "NA2", "NA3", "NA4"],
          "authenticity": ["AU1", "AU2", "AU3", "AU4"],
          "attendance_intention": ["INT1", "INT2", "INT3"],
          "manip_sensory_richness": ["MC_SR1", "MC_SR2", "MC_SR3"],
          "manip_sustainability_legitimacy": ["MC_SL1", "MC_SL2", "MC_SL3"]}
NOISE = 0.6258


def phi(x):
    return np.array([0.5 * (1.0 + erf(v / sqrt(2.0))) for v in x])


def generate():
    rs = np.random.RandomState(123)
    cells = np.repeat([0, 1, 2, 3], 160)
    rs.shuffle(cells)
    s = cells // 2                      # sensory_condition
    t = cells % 2                       # sustainability_condition
    age_raw = rs.normal(35, 11, N)
    u_gender = rs.random_sample(N)      # what np.random.choice(..., p=...) draws
    cdf = np.cumsum([0.50, 0.47, 0.02, 0.01])
    cdf /= cdf[-1]
    labels = np.array(["Female", "Male", "Non-binary/Other", "Prefer not"])
    gender = labels[cdf.searchsorted(u_gender, side="right")]
    E = rs.standard_normal((N, 4))
    e0, e1, e2, e3 = E[:, 0], E[:, 1], E[:, 2], E[:, 3]
    st = s * t
    lin = {
        "TT": 0.6001 + 0.3898 * s + 0.0765 * t + 0.1185 * st + 0.624 * e0,
        "NA": 0.7006 + 0.3498 * s + 0.0366 * t + 0.0041 * st + 0.6634 * e1,
        "AU": (0.602 + 0.166 * s + 0.307 * t + 0.101 * st
               + 0.156 * e0 + 0.133 * e1 + 0.702 * e2 + 0.132 * e1 * t),
        "INT": (0.6 + 0.185 * s + 0.119 * t + 0.053 * st
                + 0.202 * e0 + 0.106 * e1 + 0.211 * e2 + 0.74 * e3 + 0.039 * e1 * t),
        "MC_SR": 0.501 + 0.623 * s + 0.156 * e0,
        "MC_SL": 0.2 + 0.7013 * t + 0.1558 * e1,
    }
    raw, x = {}, {}
    for item in ITEMS:
        noise = rs.standard_normal(N)
        x[item] = lin[item.rstrip("1234")] + NOISE * noise
        raw[item] = 1 + 6 * phi(x[item])           # exact value before rounding
    out = {"sensory_condition": (s.astype(float), s.astype(float)),
           "sustainability_condition": (t.astype(float), t.astype(float)),
           "age": (age_raw, np.clip(np.round(age_raw), 18, 70)),
           "gender": (gender, gender)}
    for item in ITEMS:
        out[item] = (raw[item], np.round(raw[item]))
    for name, cols in SCALES.items():
        m = np.array([sum(out[c][1][i] for c in cols) / len(cols) for i in range(N)])
        out[name] = (m, m)
    return out, x


def main():
    with open("study2_experiment.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    columns = list(rows[0].keys())
    gen, x = generate()

    # distance of each item's linear predictor from the nearest rounding threshold
    thresholds = np.array([-1.3830986, -0.6744898, -0.2104284, 0.2104284, 0.6744898, 1.3830986])
    margin = min(float(np.min(np.abs(x[i][:, None] - thresholds[None, :]))) for i in ITEMS)

    header = ["row", "csv_line"]
    for c in columns:
        header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
    n_ok, n_all, per_col = 0, 0, {}
    out_rows = []
    for i, r in enumerate(rows):
        line = [i + 1, i + 2]
        for c in columns:
            raw, final = gen[c]
            pub = r[c]
            if c == "gender":
                ok = pub == final[i]
                line += [pub, raw[i], ""]
            else:
                p = float(pub)
                ok = p == float(final[i])
                d = p - float(raw[i])
                line += [pub, repr(float(raw[i])), "0" if d == 0 else f"{d:.2e}"]
            n_all += 1
            n_ok += ok
            per_col.setdefault(c, [0, 0])
            per_col[c][0] += ok
            per_col[c][1] += 1
        out_rows.append(line)
    with open("compare.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out_rows)

    groups = [("condition codes", ["sensory_condition", "sustainability_condition"]),
              ("age", ["age"]), ("gender", ["gender"]),
              ("Likert items (21 columns)", ITEMS),
              ("scale scores (6 columns, means of items)", list(SCALES))]
    print("NumPy RandomState(123): study2_experiment.csv, 640 rows x 31 columns")
    for label, cols in groups:
        ok = sum(per_col[c][0] for c in cols)
        tot = sum(per_col[c][1] for c in cols)
        print(f"  {label}: {ok} of {tot}")
    low = int(np.sum(np.round(gen["age"][0]) < 18))
    high = int(np.sum(np.round(gen["age"][0]) > 70))
    print(f"  age cells held at the bounds: {low} drawn below 18, {high} above 70")
    print(f"  smallest distance of an item predictor from a rounding threshold: {margin:.5f}")
    print(f"{n_ok} of {n_all} published cells reproduced.")
    sys.exit(0 if n_ok == n_all else 1)


if __name__ == "__main__":
    main()
