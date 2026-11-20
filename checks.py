"""Consistency checks for Figure 10 of Deng et al. 2026 that need no more than the points CSV and NumPy.

Run:  python checks.py
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "Frontiers-in-Big-Data-2026-PMC12812677-10.3389--fdata.2025.1676054-rop-prediction-r2-rounds.csv", encoding="utf-8")))
axes = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
rnd = np.array([int(r["Dynamic analysis round"]) for r in rows])
x = np.array([float(r["x_pt"]) for r in rows])
y = np.array([float(r["y_pt"]) for r in rows])
pub = np.array([float(r["Coefficient of determination R2"]) for r in rows])
SEED, SKIP, N, TOL = 5489, 1309, len(pub), 5e-5
stream = np.random.RandomState(SEED).random_sample(30000)
u = stream[SKIP:SKIP + N]
gen = 0.65 + 0.35 * u

print("1. Calibration of the figure")
yt = [(float(a["tick_pt"]), float(a["label"])) for a in axes if a["axis"] == "y"]
by, ay = np.polyfit([t[0] for t in yt], [t[1] for t in yt], 1)
print(f"   y axis: {len(yt)} ticks (0.3 to 1.0), largest tick residual {max(abs(ay + by * p - v) for p, v in yt):.1e} in R2; "
      f"1 unit of R2 = {-1 / by:.1f} pt, so 0.002 pt (the coordinate resolution) = {0.002 * -by:.1e}")
xt = [(float(a["tick_pt"]), float(a["label"])) for a in axes if a["axis"] == "x"]
bx, ax_ = np.polyfit([t[0] for t in xt], [t[1] for t in xt], 1)
print(f"   x axis: {len(xt)} ticks (0 to 60); the {N} points sit at rounds 1 to {N}, largest deviation from a whole round "
      f"{np.abs(ax_ + bx * x - rnd).max():.1e}; point spacing {np.diff(x).mean():.4f} pt")

print("2. Affine fit of the published values on the stream (R2 = a + b * u, draws 1309-1364)")
b, a = np.polyfit(u, pub, 1)
print(f"   a = {a:.5f}, b = {b:.5f}  (round constants: 0.65 and 0.35, i.e. uniform on [0.65, 1.0]); "
      f"largest residual {np.abs(a + b * u - pub).max():.1e}")
print(f"   same fit in PDF coordinates: y_pt = {np.polyfit(u, y, 1)[1]:.3f} + {np.polyfit(u, y, 1)[0]:.3f} * u")

print("3. Agreement at tighter tolerances (number of the 56 values within tol of 0.65 + 0.35 u)")
for tol in (1e-4, 5e-5, 2e-5, 1.5e-5, 1e-5):
    print(f"   tol {tol:g}: {int((np.abs(pub - gen) <= tol).sum())} of {N}")

print("4. Is the match specific to stream position 1309 of seed 5489?")
best = {}
for off in range(0, 30000 - N):
    n = int((np.abs(pub - (0.65 + 0.35 * stream[off:off + N])) <= TOL).sum())
    best[off] = n
others = sorted(((n, o) for o, n in best.items() if o != SKIP), reverse=True)[:3]
print(f"   seed {SEED}, offsets 0-{30000 - N - 1}: {SKIP} gives {best[SKIP]} of {N}; the best other offsets give "
      + ", ".join(f"{n} (offset {o})" for n, o in others))
zp = (pub - pub.mean()) / pub.std()
for seed in (0, 1, 2, 7, 42, 123, 1234, 2024, 2025, 12345):
    s = np.random.RandomState(seed).random_sample(20000)
    c = np.correlate(s, zp, "valid")
    m = np.convolve(s, np.ones(N) / N, "valid")
    v = np.convolve(s * s, np.ones(N) / N, "valid") - m * m
    r = np.abs(c / N / np.sqrt(v)).max()
    print(f"   seed {seed:>5}, offsets 0-19943: largest |correlation| of any 56-draw window with the plotted values {r:.3f}")

print("5. Summaries the paper reports, recomputed from the 56 plotted values")
over = [float(a["label"]) for a in axes if a["axis"] == "overall_accuracy_line"][0]
print(f"   dashed 'overall accuracy' line at R2 = {over:.4f}; text: \"The prediction accuracy of the fixed parameters, based on the overall correlation analysis, was 0.71.\"")
print(f"   rounds above the line: {int((pub > over).sum())} of {N} = {100 * (pub > over).mean():.1f}%  (text and pie chart: 93%, 7% lower)")
print(f"   rounds with R2 > 0.8: {int((pub > 0.8).sum())} of {N} = {100 * (pub > 0.8).mean():.1f}%  (text: \"65% (36 times)\"; Table 4, MLP: 65%)")
print(f"   mean R2 {pub.mean():.3f} (Table 4, MLP, Average R2: 0.84); maximum R2 {pub.max():.3f} (Table 4, MLP, Maximum R2: 0.97)")
print(f"   minimum R2 {pub.min():.3f}; the draws' own mean/max/min: {gen.mean():.3f} / {gen.max():.3f} / {gen.min():.3f}")
print(f"   Figure 5 text: 'Twelve to fourteen rounds ... for each of the 4 wells' = 48 to 56 rounds; Figure 10 has {N}")

print("6. Stream position")
print(f"   the 56 values are draws {SKIP}-{SKIP + N - 1} (0-based) of the seed-{SEED} stream: {SKIP} earlier draws are not accounted for")
