"""Regenerate the 56 R^2 values plotted in Figure 10 of Deng et al. 2026 (Front. Big Data 8:1676054).

NumPy only. The recipe: the Mersenne Twister seeded with 5489 (MATLAB's default stream: rng('default')
and rand); skip the first 1309 draws; then R2 = 0.65 + 0.35 * u for the next 56 draws u.

The "published" values are the points read off the figure in the article PDF by
extract_figure_points.py (sources/ is not distributed; the points are in the CSV of this repository).
A vector-graphics coordinate is stored to about 0.002 pt, and one unit of the y axis is 220 pt,
so a plotted value is known to about 1e-5. A value counts as reproduced when it lies within
TOL = 5e-5 (0.01 pt) of the generated one.

Writes compare.csv; exits non-zero unless all 56 values are reproduced.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Frontiers-in-Big-Data-2026-PMC12812677-10.3389--fdata.2025.1676054-rop-prediction-r2-rounds.csv"
SEED, SKIP, N = 5489, 1309, 56
LO, HI = 0.65, 1.0
TOL = 5e-5

u = np.random.RandomState(SEED).random_sample(SKIP + N)[SKIP:]    # np.random.random_sample == MATLAB rand
r2 = LO + (HI - LO) * u                                               # 0.65 + 0.35 * u

rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
assert len(rows) == N
out, ok, worst = [], 0, 0.0
for k, r in enumerate(rows):
    pub, gen = float(r["Coefficient of determination R2"]), float(r2[k])
    d = pub - gen
    worst = max(worst, abs(d))
    ok += abs(d) <= TOL
    out.append({"Dynamic analysis round": r["Dynamic analysis round"], "stream_position": SKIP + k,
                "R2_published": r["Coefficient of determination R2"], "R2_generated": repr(gen),
                "R2_diff": "0" if d == 0 else f"{d:.2e}"})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f"Figure 10, y axis: seed {SEED}, draws {SKIP}-{SKIP + N - 1} (0-based), R2 = {LO} + {HI - LO:g} * u; "
      f"largest |published - generated| = {worst:.1e} (tolerance {TOL:g})")
print(f"{ok} of {N} plotted R2 values reproduced within {TOL:g}.")
sys.exit(0 if ok == N else 1)
