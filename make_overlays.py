"""Overlay the generated values on Figure 10 of the article PDF (page 9).

Left: the figure as published. Right: the same crop with
  - a red ring around every plotted point that replay.py reproduces,
  - a black + at each generated value (the point's own x position, the generated value's y position),
  - a grey ring around every extracted point that is not reproduced (none here),
  - a label with the stream positions and constants.
Writes overlays/figure_10_overlay.png. Needs PyMuPDF, NumPy and matplotlib. Run replay.py first
(it writes compare.csv); the points and axis ticks come from extract_figure_points.py.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fdata.2025.1676054.pdf"
POINTS = HERE / "Frontiers-in-Big-Data-2026-PMC12812677-10.3389--fdata.2025.1676054-rop-prediction-r2-rounds.csv"
OUT = HERE / "overlays"
ZOOM = 6          # pixels per pt
PAGE = 9
CLIP = fitz.Rect(95, 295, 312, 480)     # the line chart with its axes labels and legend
TOL = 5e-5      # same tolerance as replay.py


def main():
    OUT.mkdir(exist_ok=True)
    pts = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    cmp_ = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    axes = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
    yt = [(float(a["tick_pt"]), float(a["label"])) for a in axes if a["axis"] == "y"]
    by, ay = np.polyfit([t[0] for t in yt], [t[1] for t in yt], 1)       # value = ay + by * y_pt
    x = np.array([float(p["x_pt"]) for p in pts])
    y = np.array([float(p["y_pt"]) for p in pts])
    gen = np.array([float(c["R2_generated"]) for c in cmp_])
    diff = np.array([float(c["R2_published"]) - float(c["R2_generated"]) for c in cmp_])
    ok = np.abs(diff) <= TOL
    gy = (gen - ay) / by                                                # PDF y of each generated value
    page = fitz.open(str(PDF))[PAGE - 1]
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=CLIP)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    px = lambda v: (v - CLIP.x0) * ZOOM
    py = lambda v: (v - CLIP.y0) * ZOOM
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.2))
    for a in axs:
        a.imshow(img)
        a.axis("off")
    axs[0].set_title("Figure 10 as published", fontsize=12)
    axs[1].set_title(f"Figure 10: {int(ok.sum())} of {len(ok)} points reproduced by seed 5489, rand (draws 1309-1364)",
                     fontsize=12)
    r = axs[1]
    r.scatter(px(x[ok]), py(y[ok]), s=330, facecolors="none", edgecolors="red", linewidths=1.6, zorder=3)
    r.scatter(px(x[~ok]), py(y[~ok]), s=330, facecolors="none", edgecolors="grey", linewidths=1.6, zorder=3)
    r.scatter(px(x), py(gy), s=70, marker="+", c="black", linewidths=1.3, zorder=4)
    r.text(px(160), py(400), "draws 1309-1364\nR2 = 0.65 + 0.35 u", fontsize=9, va="top", color="red",
           bbox=dict(boxstyle="round", fc="white", ec="red", alpha=0.9))
    r.legend(handles=[Line2D([], [], marker="o", ls="", mfc="none", mec="red", ms=11, label="published point reproduced"),
                      Line2D([], [], marker="+", ls="", c="black", ms=9, label="generated value"),
                      Line2D([], [], marker="o", ls="", mfc="none", mec="grey", ms=11, label="point not reproduced")],
             loc="center right", bbox_to_anchor=(0.99, 0.40), fontsize=9, title=f"largest |published - generated| = {np.abs(diff).max():.1e}",
             title_fontsize=9, framealpha=0.95)
    fig.tight_layout()
    fig.savefig(OUT / "figure_10_overlay.png", dpi=110)
    print(f"wrote overlays/figure_10_overlay.png: {int(ok.sum())} of {len(ok)} points reproduced")


if __name__ == "__main__":
    main()
