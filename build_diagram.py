# -*- coding: utf-8 -*-
"""Architecture block diagram for the AI-vs-Real image detection project."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

PROJ = r"C:\Users\akash\OneDrive\Desktop\Project_claude"
OUT  = os.path.join(PROJ, "results", "architecture_diagram.png")

NAVY  = "#142139"; TEAL = "#2A9D8F"; PANEL = "#EAF0F6"; INK = "#1B263B"
MUTED = "#5C6B7A"; GREEN = "#2E8B57"; RED = "#C0392B"; WHITE = "#FFFFFF"
LINE  = "#C7D2DD"

fig, ax = plt.subplots(figsize=(15.5, 8.2), dpi=200)
ax.set_xlim(0, 100); ax.set_ylim(0, 54); ax.axis("off")
ax.set_aspect("auto")


def box(x, y, w, h, title, sub=None, fc=PANEL, tc=NAVY, sc=MUTED,
        tsize=11.5, ssize=9.0, bold=True, edge=LINE, lw=1.2):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.8",
                       linewidth=lw, edgecolor=edge, facecolor=fc, zorder=2)
    ax.add_patch(p)
    cy = y + h / 2 + (h * 0.16 if sub else 0)
    ax.text(x + w / 2, cy, title, ha="center", va="center",
            fontsize=tsize, color=tc, fontweight="bold" if bold else "normal",
            zorder=3)
    if sub:
        ax.text(x + w / 2, y + h / 2 - h * 0.22, sub, ha="center", va="center",
                fontsize=ssize, color=sc, zorder=3)
    return (x, y, w, h)


def arrow(p1, p2, color=TEAL, lw=2.2, style="-|>", dashed=False, rad=0.0):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=16,
                        lw=lw, color=color, zorder=1,
                        linestyle="--" if dashed else "-",
                        connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(a)


def rt(b):  # right-middle point
    return (b[0] + b[2], b[1] + b[3] / 2)
def lf(b):
    return (b[0], b[1] + b[3] / 2)
def tp(b):
    return (b[0] + b[2] / 2, b[1] + b[3])
def bt(b):
    return (b[0] + b[2] / 2, b[1])


# ---- title ----
ax.text(50, 52.3, "AI-Generated vs. Real Image Detection — System Architecture",
        ha="center", va="center", fontsize=16, color=NAVY, fontweight="bold")

# ---- input + preprocessing (left, vertically centered ~ y=23) ----
b_in = box(1.5, 23, 13, 7, "Input Image",
           "real or AI-generated", fc=NAVY, tc=WHITE, sc="#CADCFC")
b_pre = box(17.5, 22, 16, 9, "Preprocessing",
            "RGB · resize 224×224 · normalize", fc=PANEL)

arrow(rt(b_in), lf(b_pre))

# ---- three lanes ----
# Lane A (top, ResNet) y ~ 38
b_res = box(38, 38.5, 18, 8, "ResNet-50  (Pipeline 1)",
            "ImageNet pretrained · fine-tuned", fc="#E7F4F1", tc=NAVY, edge=TEAL)
b_deep = box(59, 38.5, 13.5, 8, "Deep features", "2048-d", fc=PANEL)
b_soft = box(75.5, 38.5, 11.5, 8, "Softmax", "classifier", fc=PANEL)

# Lane B (middle, Handcrafted) y ~ 23
b_hc = box(38, 22, 18, 9, "Handcrafted Extraction  (Pipeline 2)",
           "FFT · PRNU · LBP · GLCM · ELA", fc="#E7F4F1", tc=NAVY, edge=TEAL)
b_hcv = box(59, 22, 13.5, 9, "Feature vector", "159-d · z-score", fc=PANEL)
b_rf1 = box(75.5, 22, 11.5, 9, "Random Forest", "validation-tuned", fc=PANEL)

# Lane C (bottom, Hybrid) y ~ 7
b_hyb = box(38, 6, 34.5, 8.5, "Hybrid Fusion  (Pipeline 3)",
            "concatenate deep (2048) + handcrafted (159) = 2207-d",
            fc="#E7F4F1", tc=NAVY, edge=TEAL)
b_rf2 = box(75.5, 6, 11.5, 8.5, "Random Forest", "validation-tuned", fc=PANEL)

# preprocessing -> lanes A and B
arrow(rt(b_pre), lf(b_res), rad=0.18)
arrow(rt(b_pre), lf(b_hc))
# lane internal flows
arrow(rt(b_res), lf(b_deep)); arrow(rt(b_deep), lf(b_soft))
arrow(rt(b_hc), lf(b_hcv));   arrow(rt(b_hcv), lf(b_rf1))
arrow(rt(b_hyb), lf(b_rf2))
# fusion inputs (dashed) from deep + handcrafted vectors down into hybrid
arrow((b_deep[0] + b_deep[2] / 2, b_deep[1]), (52, 14.5), color=MUTED, dashed=True, rad=-0.1)
arrow((b_hcv[0] + b_hcv[2] / 2, b_hcv[1]), (60, 14.5), color=MUTED, dashed=True, rad=0.0)

# ---- evaluation + verdict (right) ----
b_eval = box(89, 18.5, 9.5, 17, "", None, fc=NAVY, tc=WHITE)
ax.text(93.75, 33.6, "Evaluation", ha="center", fontsize=11.5, color=WHITE, fontweight="bold")
ax.text(93.75, 30.3, "Accuracy", ha="center", fontsize=8.5, color="#CADCFC")
ax.text(93.75, 28.4, "Precision · Recall", ha="center", fontsize=8.5, color="#CADCFC")
ax.text(93.75, 26.5, "F1 · AUC-ROC", ha="center", fontsize=8.5, color="#CADCFC")
ax.text(93.75, 23.6, "Grad-CAM", ha="center", fontsize=9.0, color=TEAL, fontweight="bold")
ax.text(93.75, 21.9, "explainability", ha="center", fontsize=7.5, color="#CADCFC")

# softmax / RF1 / RF2 -> evaluation
arrow(rt(b_soft), (89, 33), rad=-0.12)
arrow(rt(b_rf1), lf(b_eval))
arrow(rt(b_rf2), (89, 21), rad=0.12)

# verdict chips at bottom-right
b_v1 = box(89, 8.5, 4.4, 4.2, "REAL", None, fc=GREEN, tc=WHITE, tsize=10)
b_v2 = box(94.1, 8.5, 4.4, 4.2, "AI", None, fc=RED, tc=WHITE, tsize=10)
ax.text(93.75, 14.6, "Verdict", ha="center", fontsize=9.5, color=NAVY, fontweight="bold")
arrow(bt(b_eval), (93.75, 12.7), rad=0.0)

# footnote
ax.text(1.5, 1.6, "MATLAB R2025b  ·  NVIDIA RTX 3050 (6 GB)  ·  dataset split into "
        "train / validation / test  ·  validation-based Random-Forest tuning",
        ha="left", fontsize=8.5, color=MUTED, style="italic")

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("Saved:", OUT)
