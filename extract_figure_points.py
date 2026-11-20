"""Read the 56 plotted points of Figure 10 (page 9 of the article PDF) and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3389--fdata.2025.1676054.pdf (open access, not redistributed with this repository).
Writes

  <name>.csv   one row per plotted point: round (x axis), PDF x and y coordinates (pt), and the
               value read off the y axis ("Coefficient of determination R2")
  axes.csv     the tick marks used for the calibration, and the dashed "overall accuracy" line

How it works: every point of the blue line is a filled circle (Bezier curves, 3.6 pt wide); its
centre is the centre of its bounding box. The two axes are calibrated from their tick marks (thin
filled rectangles on the axis lines). The tick labels of this figure are drawn as outlines, not as
text, so their values are typed in below from the figure: y 0.3 to 1.0 in steps of 0.1, x 0 to 60
in steps of 10 (8 and 7 tick marks are found). The legend marker (drawn after the legend box) is
not exported. Points are kept in the order the PDF draws them.

Run:  python extract_figure_points.py
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fdata.2025.1676054.pdf"
OUT = HERE / "Frontiers-in-Big-Data-2026-PMC12812677-10.3389--fdata.2025.1676054-rop-prediction-r2-rounds.csv"
AXES = HERE / "axes.csv"
PAGE = 9
BLUE = (0.0, 0.447, 0.741)       # the series colour (MATLAB's default first line colour)
RED = (0.851, 0.325, 0.098)      # the dashed "overall accuracy" line
Y_LABELS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
X_LABELS = [0, 10, 20, 30, 40, 50, 60]


def close(c, ref, tol=0.01):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, ref))


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    items = [d for d in page.get_drawings(extended=True) if d.get("rect") is not None]
    # tick marks: tiny filled rectangles, 1.8 pt long, on the axis lines
    yt, xt = [], []
    for d in items:
        r = d["rect"]
        if d["type"] == "f" and [it[0] for it in d["items"]] == ["re"]:
            if abs(r.width - 1.8) < 0.1 and r.height < 0.3 and r.x0 < 150:
                yt.append((r.y0 + r.y1) / 2)
            elif abs(r.height - 1.8) < 0.1 and r.width < 0.3 and r.y0 > 450:
                xt.append((r.x0 + r.x1) / 2)
    yt, xt = sorted(yt, reverse=True), sorted(xt)   # y: bottom (0.3) first
    assert len(yt) == len(Y_LABELS) and len(xt) == len(X_LABELS), (len(yt), len(xt))
    by, ay = np.polyfit(yt, Y_LABELS, 1)
    bx, ax = np.polyfit(xt, X_LABELS, 1)
    print(f"y axis: value = {ay:.5f} + {by:.7f} * y_pt, largest tick residual {np.abs(ay + by * np.array(yt) - Y_LABELS).max():.1e}")
    print(f"x axis: round = {ax:.5f} + {bx:.7f} * x_pt, largest tick residual {np.abs(ax + bx * np.array(xt) - X_LABELS).max():.1e}")
    # legend box: white rectangle drawn after the series; markers drawn after it are legend keys
    legend_at = next(i for i, d in enumerate(items) if d["type"] == "f" and close(d.get("fill"), (1, 1, 1))
                     and d["rect"].width > 80 and d["rect"].y0 > 430)
    rows = []
    for i, d in enumerate(items):
        r = d["rect"]
        if (i < legend_at and d["type"] == "f" and close(d.get("fill"), BLUE) and d["items"][0][0] == "c"
                and abs(r.width - 3.6) < 0.15 and abs(r.height - 3.6) < 0.15):
            x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            rows.append((x, y))
    # the dashed overall-accuracy line (filled dashes of the red colour, wider than 100 pt)
    ov = [d["rect"] for i, d in enumerate(items) if i < legend_at and d["type"] == "f" and close(d.get("fill"), RED)
          and d["rect"].width > 100]
    assert len(ov) == 1
    ov_y = (ov[0].y0 + ov[0].y1) / 2
    out = []
    dev = 0.0
    for k, (x, y) in enumerate(rows, 1):
        rnd = ax + bx * x
        dev = max(dev, abs(rnd - k))
        out.append({"Dynamic analysis round": k, "x_pt": f"{x:.4f}", "y_pt": f"{y:.5f}",
                    "Coefficient of determination R2": f"{ay + by * y:.7f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    ax_rows = [{"axis": "y", "tick_pt": f"{p:.4f}", "label": f"{v:g}"} for p, v in zip(yt, Y_LABELS)]
    ax_rows += [{"axis": "x", "tick_pt": f"{p:.4f}", "label": f"{v:g}"} for p, v in zip(xt, X_LABELS)]
    ax_rows.append({"axis": "overall_accuracy_line", "tick_pt": f"{ov_y:.4f}", "label": f"{ay + by * ov_y:.5f}"})
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["axis", "tick_pt", "label"])
        w.writeheader()
        w.writerows(ax_rows)
    print(f"wrote {OUT.name}: {len(out)} points (x position of the k-th point differs from round k by at most {dev:.1e}); "
          f"dashed overall-accuracy line at R2 = {ay + by * ov_y:.4f}; wrote {AXES.name}")


if __name__ == "__main__":
    main()
