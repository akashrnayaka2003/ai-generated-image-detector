# -*- coding: utf-8 -*-
"""Black-and-white engineering block diagram (with title block)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Ellipse
import os

PROJ = r"C:\Users\akash\OneDrive\Desktop\Project_claude"
OUT  = os.path.join(PROJ, "results", "architecture_diagram_bw.png")
K = "#000000"; W = "#FFFFFF"

fig, ax = plt.subplots(figsize=(15.5, 10.2), dpi=200)
ax.set_xlim(0, 100); ax.set_ylim(-12, 56); ax.axis("off")


def rbox(x, y, w, h, title, sub=None, tsize=11, ssize=8.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=W, edgecolor=K, lw=1.3, zorder=2))
    cy = y + h / 2 + (h * 0.16 if sub else 0)
    ax.text(x + w / 2, cy, title, ha="center", va="center", fontsize=tsize,
            color=K, fontweight="bold", zorder=3)
    if sub:
        ax.text(x + w / 2, y + h / 2 - h * 0.24, sub, ha="center", va="center",
                fontsize=ssize, color=K, zorder=3)
    return (x, y, w, h)


def oval(x, y, w, h, title, sub=None, tsize=11):
    ax.add_patch(Ellipse((x + w / 2, y + h / 2), w, h, facecolor=W,
                         edgecolor=K, lw=1.3, zorder=2))
    cy = y + h / 2 + (h * 0.16 if sub else 0)
    ax.text(x + w / 2, cy, title, ha="center", va="center", fontsize=tsize,
            color=K, fontweight="bold", zorder=3)
    if sub:
        ax.text(x + w / 2, y + h / 2 - h * 0.26, sub, ha="center", va="center",
                fontsize=8.5, color=K, zorder=3)
    return (x, y, w, h)


def arrow(p1, p2, dashed=False, rad=0.0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=13,
                 lw=1.3, color=K, zorder=1,
                 linestyle="--" if dashed else "-",
                 connectionstyle=f"arc3,rad={rad}"))


rt = lambda b: (b[0] + b[2], b[1] + b[3] / 2)
lf = lambda b: (b[0], b[1] + b[3] / 2)
tp = lambda b: (b[0] + b[2] / 2, b[1] + b[3])
bt = lambda b: (b[0] + b[2] / 2, b[1])

ax.text(50, 53.5, "AI-GENERATED vs. REAL IMAGE DETECTION — BLOCK DIAGRAM",
        ha="center", va="center", fontsize=14, color=K, fontweight="bold")

# ---- input + preprocessing ----
b_in  = oval(1.0, 23, 14, 8, "INPUT IMAGE", "real / AI")
b_pre = rbox(18, 22, 16, 9, "PREPROCESSING", "RGB · 224×224 · normalize")

# ---- lane A: ResNet ----
b_res  = rbox(38, 38.5, 18, 8, "RESNET-50", "transfer learning")
b_deep = rbox(59, 38.5, 13.5, 8, "DEEP FEATURES", "2048-D")
b_soft = rbox(75.5, 38.5, 11.5, 8, "SOFTMAX")

# ---- lane B: handcrafted ----
b_hc  = rbox(38, 22, 18, 9, "HANDCRAFTED", "FFT · PRNU · LBP · GLCM · ELA", ssize=7.5)
b_hcv = rbox(59, 22, 13.5, 9, "FEATURE VECTOR", "159-D")
b_rf1 = rbox(75.5, 22, 11.5, 9, "RANDOM FOREST")

# ---- lane C: hybrid ----
b_hyb = rbox(38, 6, 34.5, 8.5, "HYBRID FUSION", "deep 2048 + handcrafted 159 = 2207-D")
b_rf2 = rbox(75.5, 6, 11.5, 8.5, "RANDOM FOREST")

# ---- evaluation + verdict ----
b_eval = rbox(89, 18.5, 9.6, 17, "")
ax.text(93.8, 33.6, "EVALUATION", ha="center", fontsize=10, color=K, fontweight="bold")
for yy, tt in [(30.3, "ACCURACY"), (28.4, "PRECISION"), (26.5, "RECALL"),
               (24.6, "F1 · AUC"), (22.0, "GRAD-CAM")]:
    ax.text(93.8, yy, tt, ha="center", fontsize=8, color=K)
b_ver = oval(88.4, 7.5, 11.2, 7, "VERDICT", "REAL / AI")

# ---- connections ----
arrow(rt(b_in), lf(b_pre))
arrow(rt(b_pre), lf(b_res), rad=0.18)
arrow(rt(b_pre), lf(b_hc))
arrow(rt(b_res), lf(b_deep)); arrow(rt(b_deep), lf(b_soft))
arrow(rt(b_hc), lf(b_hcv));   arrow(rt(b_hcv), lf(b_rf1))
arrow(rt(b_hyb), lf(b_rf2))
# fusion inputs into hybrid
arrow((b_deep[0] + b_deep[2] / 2, b_deep[1]), (53, 14.5), rad=-0.1)
arrow((b_hcv[0] + b_hcv[2] / 2, b_hcv[1]), (60, 14.5))
# classifiers -> evaluation
arrow(rt(b_soft), (89, 33), rad=-0.12)
arrow(rt(b_rf1), lf(b_eval))
arrow(rt(b_rf2), (89, 21), rad=0.12)
# evaluation -> verdict
arrow(bt(b_eval), tp(b_ver))

# =====================================================================
# TITLE BLOCK (engineering style, bottom)
# =====================================================================
tbx, tby, tbw, tbh = 10, -10, 80, 8
ax.add_patch(Rectangle((tbx, tby), tbw, tbh, facecolor=W, edgecolor=K, lw=1.5, zorder=2))
# dividers: first cell wide (title), then 5 equal cells
xdiv = [36, 46.8, 57.6, 68.4, 79.2]
for xd in xdiv:
    ax.plot([xd, xd], [tby, tby + tbh], color=K, lw=1.0, zorder=3)
# title cell
ax.text(23, -4.3, "BLOCK DIAGRAM", ha="center", fontsize=13, color=K,
        fontweight="bold", style="italic")
ax.text(23, -7.0, "AI-IMAGE DETECTION SYSTEM", ha="center", fontsize=9,
        color=K, style="italic")
# header cells
hdrs = ["DRAWN BY", "CHECKED", "DATE", "SCALE", "SHEET NO."]
centers = [41.4, 52.2, 63.0, 73.8, 84.6]
for cx, hh in zip(centers, hdrs):
    ax.text(cx, -3.6, hh, ha="center", fontsize=8, color=K)

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("Saved:", OUT)
