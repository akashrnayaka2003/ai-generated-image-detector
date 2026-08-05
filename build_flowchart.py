# -*- coding: utf-8 -*-
"""Clean black-and-white flowchart for Algorithm 1 (overall framework)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, FancyArrowPatch
import os

PROJ = r"C:\Users\akash\OneDrive\Desktop\Project_claude"
OUT  = os.path.join(PROJ, "results", "algorithm1_flowchart.png")
K = "#000000"; W = "#FFFFFF"
FS = 9.2

fig, ax = plt.subplots(figsize=(9.2, 14.0), dpi=200)
ax.set_xlim(6, 94); ax.set_ylim(-24, 104); ax.axis("off")


def _text(cx, cy, s, size=FS, bold=False):
    ax.text(cx, cy, s, ha="center", va="center", fontsize=size, color=K,
            fontweight="bold" if bold else "normal", zorder=4)


def terminator(cx, cy, s, w=24, h=7):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={h/2}",
        facecolor=W, edgecolor=K, lw=1.4, zorder=2))
    _text(cx, cy, s, bold=True)
    return (cx, cy, w, h)


def process(cx, cy, s, w=50, h=8):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h,
        facecolor=W, edgecolor=K, lw=1.3, zorder=2))
    _text(cx, cy, s)
    return (cx, cy, w, h)


def predef(cx, cy, s, w=50, h=8):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h,
        facecolor=W, edgecolor=K, lw=1.3, zorder=2))
    inset = 2.4
    ax.plot([cx - w / 2 + inset] * 2, [cy - h / 2, cy + h / 2], color=K, lw=1.0, zorder=3)
    ax.plot([cx + w / 2 - inset] * 2, [cy - h / 2, cy + h / 2], color=K, lw=1.0, zorder=3)
    _text(cx, cy, s)
    return (cx, cy, w, h)


def io(cx, cy, s, w=52, h=8):
    sx = w * 0.13
    pts = [(cx - w / 2 + sx, cy + h / 2), (cx + w / 2 + sx, cy + h / 2),
           (cx + w / 2 - sx, cy - h / 2), (cx - w / 2 - sx, cy - h / 2)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=W, edgecolor=K, lw=1.3, zorder=2))
    _text(cx, cy, s)
    return (cx, cy, w, h)


def decision(cx, cy, s, hw=20, hh=8):
    pts = [(cx, cy + hh), (cx + hw, cy), (cx, cy - hh), (cx - hw, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=W, edgecolor=K, lw=1.3, zorder=2))
    _text(cx, cy, s)
    return (cx, cy, hw, hh)


def arrow(p1, p2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                 lw=1.3, color=K, zorder=1))


def vlink(a, b):  # bottom of a -> top of b (both process-like: cx,cy,w,h)
    arrow((a[0], a[1] - a[3] / 2), (b[0], b[1] + b[3] / 2))


ax.text(50, 101, "Algorithm 1 — Overall Comparative Framework",
        ha="center", fontsize=14, color=K, fontweight="bold")

cx = 50
n1  = terminator(cx, 94, "START")
n2  = io(cx, 84, "Load dataset; map labels  {AI, Real}")
n3  = process(cx, 74, "Stratified split  →  Train / Validation / Test")
n4  = process(cx, 63.5, "Fine-tune ResNet-50 (ImageNet);\nkeep best-validation network")
n5  = process(cx, 53, "Evaluate ResNet-50 on Test set")
n6  = predef(cx, 43, "Extract handcrafted features   (Algorithm 2)")
n7  = process(cx, 33, "Extract ResNet-50 deep embeddings  (avg-pool, 2048-D)")
n8  = process(cx, 23, "Standardize & fuse features  (Train statistics)")
n9  = process(cx, 13, "Train Random Forest with tree size k")
nd  = decision(cx, 0, "All tree sizes\nin grid tried?")
n11 = process(cx, -12.5, "Select best RF on validation;\nevaluate Handcrafted & Hybrid on Test")
n12 = io(cx, -22.5, "Output:  Grad-CAM  +  comparison table\n(Accuracy, Precision, Recall, F1, AUC)")

# straight vertical links
vlink(n1, n2); vlink(n2, n3); vlink(n3, n4); vlink(n4, n5); vlink(n5, n6)
vlink(n6, n7); vlink(n7, n8); vlink(n8, n9)
arrow((cx, n9[1] - n9[3] / 2), (cx, nd[1] + nd[3]))          # n9 -> decision top
arrow((cx, nd[1] - nd[3]), (cx, n11[1] + n11[3] / 2))         # decision -> n11 (Yes)
_text(cx + 4.5, (nd[1] - nd[3] + n11[1] + n11[3] / 2) / 2, "Yes", size=8.5, bold=True)
vlink(n11, n12)

# END terminator below n12
end = terminator(cx, -34, "END")
arrow((cx, n12[1] - n12[3] / 2), (cx, end[1] + end[3] / 2))

# feedback loop: decision "No" (left) -> back up to n9 (left side)
lx = 16
ax.plot([nd[0] - nd[2], lx], [nd[1], nd[1]], color=K, lw=1.3, zorder=1)   # left
ax.plot([lx, lx], [nd[1], n9[1]], color=K, lw=1.3, zorder=1)              # up
arrow((lx, n9[1]), (n9[0] - n9[2] / 2, n9[1]))                            # into n9 left
_text(lx + 6.5, nd[1] + 2.0, "No", size=8.5, bold=True)
_text(lx + 7.5, (nd[1] + n9[1]) / 2, "(increment k)", size=7.8)

plt.subplots_adjust(left=0.02, right=0.98, top=0.99, bottom=0.01)
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("Saved:", OUT)
