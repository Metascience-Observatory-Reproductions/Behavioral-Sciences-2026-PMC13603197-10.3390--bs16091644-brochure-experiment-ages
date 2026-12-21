"""How the item constants in replay.py were found, and how far they are pinned down.

Each 7-point item is round(1 + 6 * Phi(x)), so a printed value k means x lies between
Phi^-1((k - 1.5) / 6) and Phi^-1((k - 0.5) / 6). With the seed-123 stream fixed, x is linear in
the constants, so the published items turn into linear inequalities. For each scale this script
  1. finds the range of the common noise coefficient that every scale allows;
  2. with the noise coefficient fixed at 0.6258, prints the feasible range of every constant
     (all items of a scale share one set of constants).
Needs numpy and scipy. Takes about a minute.
"""
import csv

import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm

N = 640
rows = list(csv.DictReader(open("study2_experiment.csv", newline="")))
col = {k: np.array([float(r[k]) if k != "gender" else 0 for r in rows]) for k in rows[0]}

rs = np.random.RandomState(123)
cells = np.repeat([0, 1, 2, 3], 160)
rs.shuffle(cells)
after_shuffle = rs.get_state()
rs.normal(35, 11, N)
u_gender = rs.random_sample(N)
E = rs.standard_normal((N, 4))
ITEMS = ["TT1", "TT2", "TT3", "TT4", "NA1", "NA2", "NA3", "NA4", "AU1", "AU2", "AU3", "AU4",
         "INT1", "INT2", "INT3", "MC_SR1", "MC_SR2", "MC_SR3", "MC_SL1", "MC_SL2", "MC_SL3"]
NOISE = {k: rs.standard_normal(N) for k in ITEMS}
s, t = cells // 2, cells % 2
one = np.ones(N)
T = norm.ppf((np.arange(1, 7) - 0.5) / 6)
SCALES = {
    "TT": (ITEMS[0:4], ["1", "s", "t", "s*t", "E0"], np.c_[one, s, t, s * t, E[:, 0]]),
    "NA": (ITEMS[4:8], ["1", "s", "t", "s*t", "E1"], np.c_[one, s, t, s * t, E[:, 1]]),
    "AU": (ITEMS[8:12], ["1", "s", "t", "s*t", "E0", "E1", "E2", "E1*t"],
           np.c_[one, s, t, s * t, E[:, 0], E[:, 1], E[:, 2], E[:, 1] * t]),
    "INT": (ITEMS[12:15], ["1", "s", "t", "s*t", "E0", "E1", "E2", "E3", "E1*t"],
            np.c_[one, s, t, s * t, E[:, 0], E[:, 1], E[:, 2], E[:, 3], E[:, 1] * t]),
    "MC_SR": (ITEMS[15:18], ["1", "s", "E0"], np.c_[one, s, E[:, 0]]),
    "MC_SL": (ITEMS[18:21], ["1", "t", "E1"], np.c_[one, t, E[:, 1]]),
}


def constraints(items, X, with_noise_var):
    """Rows of A v <= b. v = constants (+ noise coefficient if with_noise_var)."""
    A, b = [], []
    for it in items:
        y = col[it].astype(int)
        Xi = np.c_[X, NOISE[it]] if with_noise_var else X
        for i in range(N):
            if y[i] > 1:
                A.append(-Xi[i]); b.append(-T[y[i] - 2])
            if y[i] < 7:
                A.append(Xi[i]); b.append(T[y[i] - 1])
    return np.array(A), np.array(b)


print("0. Stream bookkeeping")
counter = np.random.RandomState(123)
words = 0
while not (counter.get_state()[2] == after_shuffle[2]
           and np.array_equal(counter.get_state()[1], after_shuffle[1])):
    counter.randint(0, 2**32 - 1, dtype=np.uint32)   # one 32-bit word per call
    words += 1
print(f"   the shuffle of 640 codes consumed {words} 32-bit words")
plain = np.random.RandomState(123).standard_normal(2000)
rs2 = np.random.RandomState(123)
rs2.shuffle(np.repeat([0, 1, 2, 3], 160))
z0 = rs2.standard_normal(3)
print(f"   the first age normals are positions {[int(np.where(plain == v)[0][0]) for v in z0]} "
      f"of the plain seed-123 normal stream")
labels = np.array([r["gender"] for r in rows])
order = ["Female", "Male", "Non-binary/Other", "Prefer not"]
for a, b in zip(order, order[1:]):
    print(f"   gender cut point {a}/{b}: between {u_gender[labels == a].max():.4f} and "
          f"{u_gender[labels == b].min():.4f}")

print("1. Range of the noise coefficient each scale allows (shared constants within a scale):")
lo_all, hi_all = -np.inf, np.inf
for name, (items, names, X) in SCALES.items():
    A, b = constraints(items, X, True)
    k = A.shape[1]
    rng = []
    for sign in (1, -1):
        c = np.zeros(k); c[-1] = sign
        r = linprog(c, A_ub=A, b_ub=b, bounds=[(None, None)] * k, method="highs")
        rng.append(r.x[-1])
    lo_all, hi_all = max(lo_all, rng[0]), min(hi_all, rng[1])
    print(f"   {name:6s} {rng[0]:.5f} to {rng[1]:.5f}")
print(f"   all scales: {lo_all:.5f} to {hi_all:.5f}  (replay.py uses 0.6258)")

print("2. Feasible range of each constant with the noise coefficient fixed at 0.6258:")
for name, (items, names, X) in SCALES.items():
    A, b = constraints(items, X, False)
    # move the fixed noise term to the right-hand side
    bb = []
    for it in items:
        y = col[it].astype(int)
        for i in range(N):
            if y[i] > 1:
                bb.append(-T[y[i] - 2] + 0.6258 * NOISE[it][i])
            if y[i] < 7:
                bb.append(T[y[i] - 1] - 0.6258 * NOISE[it][i])
    bb = np.array(bb)
    parts = []
    for j, nm in enumerate(names):
        rng = []
        for sign in (1, -1):
            c = np.zeros(A.shape[1]); c[j] = sign
            r = linprog(c, A_ub=A, b_ub=bb, bounds=[(None, None)] * A.shape[1], method="highs")
            rng.append(r.x[j])
        parts.append(f"{nm} {rng[0]:.4f}..{rng[1]:.4f}")
    print(f"   {name}: " + ", ".join(parts))
