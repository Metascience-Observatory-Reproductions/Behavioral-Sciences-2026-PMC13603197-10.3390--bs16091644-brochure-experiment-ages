"""Draw the file's Study 2 values on the published Figure 3 and measure the agreement.

Figure 3 is a raster image on page 16 of the article PDF (sources/10.3390--bs16091644.pdf).
This script takes that embedded image at its native resolution (2639 x 1286 px for a 512.8 pt
wide figure, about 5.1 px per pt), calibrates both panels from their own labelled ticks
(constants below), and
  - panel A: draws the authenticity cell means and t-based 95% CIs recomputed from
    study2_experiment.csv (open red circles with caps);
  - panel B: draws the four Welch simple contrasts and 95% CIs recomputed from the file.
It also reads the published markers and error-bar ends off the image, writes
figure_comparison.csv and overlays/figure_3_overlay.png.
"""
import csv
import os

import fitz
import matplotlib
import numpy as np
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

PDF = "sources/10.3390--bs16091644.pdf"
PAGE = 15  # 0-based: printed page 16

# ---- calibration, image pixel coordinates, measured on the labelled ticks -------------------
# Panel A y axis: tick "6.0" at row 189.5 and tick "5.0" at row 1036.5 (outermost labelled ticks)
A_Y6, A_Y5 = 189.5, 1036.5
# Panel A x categories: tick "Low sensory" at column 182.5, "High sensory" at column 1025.5
A_XLOW, A_XHIGH = 182.5, 1025.5
# Panel B x axis: tick "0.0" at column 1900.5 and tick "1.0" at column 2590.0
B_X0, B_X1 = 1900.5, 2590.0
# Panel B rows (centre of each error-bar line, top to bottom), measured on the image
B_ROWS = [237.5, 487.5, 738.0, 988.0]

ay = lambda v: A_Y5 - (v - 5.0) * (A_Y5 - A_Y6)
ay_inv = lambda r: 5.0 + (A_Y5 - r) / (A_Y5 - A_Y6)
bx = lambda v: B_X0 + v * (B_X1 - B_X0)
bx_inv = lambda c: (c - B_X0) / (B_X1 - B_X0)


def load_image():
    doc = fitz.open(PDF)
    page = doc[PAGE]
    xref = page.get_images(full=True)[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]


def file_values():
    rows = list(csv.DictReader(open("study2_experiment.csv", newline="")))
    s = np.array([float(r["sensory_condition"]) for r in rows])
    t = np.array([float(r["sustainability_condition"]) for r in rows])
    au = np.array([float(r["authenticity"]) for r in rows])
    return s, t, au


def t_ci(x):
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), x.mean() - h, x.mean() + h


def welch(x1, x2):
    v1, v2 = x1.var(ddof=1) / len(x1), x2.var(ddof=1) / len(x2)
    df = (v1 + v2) ** 2 / (v1 ** 2 / (len(x1) - 1) + v2 ** 2 / (len(x2) - 1))
    d = x1.mean() - x2.mean()
    h = stats.t.ppf(0.975, df) * np.sqrt(v1 + v2)
    return d, d - h, d + h


def reproduced_authenticity():
    """Rows whose authenticity score and four AU items replay.py reproduces (from compare.csv)."""
    rows = list(csv.DictReader(open("compare.csv", newline="")))
    cols = ["authenticity", "AU1", "AU2", "AU3", "AU4", "sensory_condition", "sustainability_condition"]
    ok = sum(all(float(r[c + "_published"]) == round(float(r[c + "_generated"]), 0 if c != "authenticity" else 15)
                 or (c == "authenticity" and r[c + "_diff"] == "0") for c in cols) for r in rows)
    return ok, len(rows)


def measure_A(img, colour, xc):
    r, g, b = [img[..., i].astype(int) for i in range(3)]
    if colour == "orange":
        m = (r > 230) & (g > 100) & (g < 160) & (b < 60)
    else:
        m = (b > 150) & (r < 60) & (g > 90) & (g < 140)
    win = m[:, int(xc) - 30:int(xc) + 31]
    ys = np.where(win.any(axis=1))[0]
    widths = win.sum(axis=1)
    body = np.where(widths >= 0.6 * widths.max())[0]
    runs = np.split(body, np.where(np.diff(body) > 1)[0] + 1)
    body = max(runs, key=len)                              # the marker, not an error-bar cap
    return ay_inv((body.min() + body.max()) / 2), ay_inv(ys.max()), ay_inv(ys.min())


def measure_B(img, row):
    dark = img.sum(axis=2) < 350
    band = dark[int(row) - 30:int(row) + 31, int(B_X0) - 200:]
    cols = np.where(band[30 - 2:30 + 3].any(axis=0))[0] + int(B_X0) - 200
    # keep the error-bar line: the longest run of contiguous dark columns
    runs = np.split(cols, np.where(np.diff(cols) > 15)[0] + 1)   # bridges the dashed zero line
    line = max(runs, key=len)
    heights = band.sum(axis=0)[line - (int(B_X0) - 200)]
    dot = line[heights >= 0.6 * heights.max()]
    dot = dot[(dot > line.min() + 15) & (dot < line.max() - 15)]
    return bx_inv(dot.mean()), bx_inv(line.min()), bx_inv(line.max())


def main():
    img = load_image()
    s, t, au = file_values()
    n_rep, n_rows = reproduced_authenticity()
    cellsA = [("Lower", "blue", 0, A_XLOW, 0), ("Lower", "blue", 1, A_XHIGH, 0),
              ("Higher", "orange", 0, A_XLOW, 1), ("Higher", "orange", 1, A_XHIGH, 1)]
    contrasts = [
        ("Framing-bundle effect | Low sensory", (t == 1) & (s == 0), (t == 0) & (s == 0)),
        ("Framing-bundle effect | High sensory", (t == 1) & (s == 1), (t == 0) & (s == 1)),
        ("Sensory effect | Lower framing bundle", (s == 1) & (t == 0), (s == 0) & (t == 0)),
        ("Sensory effect | Higher framing bundle", (s == 1) & (t == 1), (s == 0) & (t == 1)),
    ]
    out = []
    recA = []
    for frame, colour, sv, xc, tv in cellsA:
        m, lo, hi = t_ci(au[(s == sv) & (t == tv)])
        pm, plo, phi = measure_A(img, colour, xc)
        recA.append((xc, m, lo, hi))
        lab = f"A: {'High' if sv else 'Low'} sensory, {frame} framing"
        out.append([lab, "mean", f"{m:.4f}", f"{pm:.4f}", f"{pm - m:+.4f}"])
        out.append([lab, "CI low", f"{lo:.4f}", f"{plo:.4f}", f"{plo - lo:+.4f}"])
        out.append([lab, "CI high", f"{hi:.4f}", f"{phi:.4f}", f"{phi - hi:+.4f}"])
    recB = []
    for (lab, m1, m2), row in zip(contrasts, B_ROWS):
        d, lo, hi = welch(au[m1], au[m2])
        pd_, plo, phi = measure_B(img, row)
        recB.append((row, d, lo, hi))
        out.append(["B: " + lab, "difference", f"{d:.4f}", f"{pd_:.4f}", f"{pd_ - d:+.4f}"])
        out.append(["B: " + lab, "CI low", f"{lo:.4f}", f"{plo:.4f}", f"{plo - lo:+.4f}"])
        out.append(["B: " + lab, "CI high", f"{hi:.4f}", f"{phi:.4f}", f"{phi - hi:+.4f}"])
    TOL = 0.01
    n_ok = sum(abs(float(r[4])) <= TOL for r in out)
    with open("figure_comparison.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["panel_element", "statistic", "from_file", "read_from_figure", "figure_minus_file"])
        w.writerows(out)
    print(f"Figure 3: {n_ok} of {len(out)} plotted values (12 in panel A, 12 in panel B) agree with "
          f"the file's values within +/-{TOL}")
    print(f"largest |figure - file|: {max(abs(float(r[4])) for r in out):.4f}")

    # ---- the image -----------------------------------------------------------------------
    h, w_ = img.shape[:2]
    fig, axes = plt.subplots(2, 1, figsize=(w_ / 300, 2 * h / 300 + 0.9), dpi=150)
    for ax in axes:
        ax.imshow(img)
        ax.set_axis_off()
    axes[0].set_title("Figure 3 as published", fontsize=9)
    ax = axes[1]
    for xc, m, lo, hi in recA:
        ax.plot([xc, xc], [ay(lo), ay(hi)], color="red", lw=1.2)
        for v in (lo, hi):
            ax.plot([xc - 22, xc + 22], [ay(v), ay(v)], color="red", lw=1.2)
        ax.plot(xc, ay(m), "o", mfc="none", mec="red", ms=9, mew=1.5)
    for row, d, lo, hi in recB:
        yy = row + 28
        ax.plot([bx(lo), bx(hi)], [yy, yy], color="red", lw=1.2)
        for v in (lo, hi):
            ax.plot([bx(v), bx(v)], [yy - 15, yy + 15], color="red", lw=1.2)
        ax.plot(bx(d), yy, "o", mfc="none", mec="red", ms=8, mew=1.5)
    ax.plot([], [], "o", mfc="none", mec="red", ms=8,
            label=f"recomputed from study2_experiment.csv ({n_rep} of {n_rows} rows reproduced by replay.py):\n"
                  "A: cell mean and t 95% CI; B: Welch difference and 95% CI (drawn just below)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.17), fontsize=7, frameon=False)
    ax.set_title(f"Fig. 3: {n_ok} of {len(out)} plotted means, differences and CI ends equal the "
                 f"file's values (\u00b1{TOL})", fontsize=9)
    os.makedirs("overlays", exist_ok=True)
    fig.savefig("overlays/figure_3_overlay.png", bbox_inches="tight")
    print("wrote overlays/figure_3_overlay.png and figure_comparison.csv")


if __name__ == "__main__":
    main()
