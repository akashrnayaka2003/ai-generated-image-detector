# -*- coding: utf-8 -*-
"""Build the project presentation (.pptx) with python-pptx.
Clean navy/teal academic theme, real result figures embedded."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

PROJ = r"C:\Users\akash\OneDrive\Desktop\Project_claude"
RES  = os.path.join(PROJ, "results")
OUT  = os.path.join(PROJ, "Project_Presentation.pptx")

# ---- palette ----
NAVY  = RGBColor(0x12, 0x1E, 0x3D)
NAVY2 = RGBColor(0x1B, 0x2B, 0x52)
TEAL  = RGBColor(0x2A, 0x9D, 0x8F)
INK   = RGBColor(0x1B, 0x26, 0x3B)
MUTED = RGBColor(0x5C, 0x6B, 0x7A)
PANEL = RGBColor(0xF1, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
RED   = RGBColor(0xC0, 0x39, 0x2B)
LINE  = RGBColor(0xD7, 0xDE, 0xE6)

HEAD = "Trebuchet MS"
BODY = "Calibri"

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


# ============================ helpers ============================
def slide(dark=False):
    s = prs.slides.add_slide(BLANK)
    if dark:
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = NAVY
    return s


def _set_font(run, font=BODY, size=16, color=INK, bold=False, italic=False):
    run.font.name = font; run.font.size = Pt(size)
    run.font.bold = bold; run.font.italic = italic
    run.font.color.rgb = color


def textbox(s, l, t, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            space_after=6, line_spacing=1.0):
    """lines: list of dicts or list of [list-of-run-dicts]. Each run dict:
    {text, font, size, color, bold, italic}. A string is a single default run."""
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    first = True
    for ln in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_after = Pt(space_after); p.space_before = Pt(0)
        p.line_spacing = line_spacing
        runs = ln if isinstance(ln, list) else [ln]
        for rd in runs:
            if isinstance(rd, str):
                rd = {"text": rd}
            r = p.add_run(); r.text = rd.get("text", "")
            _set_font(r, rd.get("font", BODY), rd.get("size", 16),
                      rd.get("color", INK), rd.get("bold", False),
                      rd.get("italic", False))
    return tb


def rect(s, l, t, w, h, fill=PANEL, line=None, rounded=True):
    shp = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(l), Inches(t), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    return shp


def badge(s, num):
    b = rect(s, 0.6, 0.45, 0.55, 0.55, fill=TEAL)
    tf = b.text_frame; tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(num); _set_font(r, HEAD, 20, WHITE, bold=True)


def title(s, text, num=None):
    if num is not None:
        badge(s, num)
    textbox(s, 1.35, 0.42, 11.3, 0.7,
            [[{"text": text, "font": HEAD, "size": 30, "color": NAVY, "bold": True}]],
            anchor=MSO_ANCHOR.MIDDLE)


def footer(s, n):
    textbox(s, 11.6, 7.05, 1.5, 0.3,
            [[{"text": "%d" % n, "font": BODY, "size": 10, "color": MUTED}]],
            align=PP_ALIGN.RIGHT)


def bullets(s, l, t, w, h, items, size=16, gap=8, color=INK, marker="–  "):
    lines = []
    for it in items:
        if isinstance(it, tuple):  # (lead_bold, rest)
            lines.append([{"text": marker, "color": TEAL, "bold": True, "size": size},
                          {"text": it[0], "bold": True, "color": color, "size": size},
                          {"text": it[1], "color": color, "size": size}])
        else:
            lines.append([{"text": marker, "color": TEAL, "bold": True, "size": size},
                          {"text": it, "color": color, "size": size}])
    textbox(s, l, t, w, h, lines, space_after=gap, line_spacing=1.05)


def card(s, l, t, w, h, head, body_lines, head_color=NAVY, accent=TEAL):
    rect(s, l, t, w, h, fill=PANEL)
    textbox(s, l + 0.25, t + 0.22, w - 0.5, 0.5,
            [[{"text": head, "font": HEAD, "size": 17, "color": head_color, "bold": True}]])
    bl = [[{"text": x, "size": 13.5, "color": INK}] for x in body_lines]
    textbox(s, l + 0.25, t + 0.78, w - 0.5, h - 1.0, bl, space_after=5, line_spacing=1.04)


def pic_fit(s, path, cx, cy, max_w, max_h):
    """Place image centered in box (cx,cy,max_w,max_h), preserving aspect."""
    from PIL import Image
    iw, ih = Image.open(path).size
    ar = iw / ih
    w = max_w; h = w / ar
    if h > max_h:
        h = max_h; w = h * ar
    x = cx + (max_w - w) / 2; y = cy + (max_h - h) / 2
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))


def table_simple(s, l, t, w, headers, rows, col_w, row_h=0.42, head_h=0.45,
                 fsize=13, bold_first_col=False):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    gt = s.shapes.add_table(n_rows, n_cols, Inches(l), Inches(t),
                            Inches(w), Inches(head_h + row_h * len(rows)))
    tbl = gt.table
    # disable banding style overhead: set column widths
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    tbl.rows[0].height = Inches(head_h)
    for i in range(1, n_rows):
        tbl.rows[i].height = Inches(row_h)
    for j, htxt in enumerate(headers):
        c = tbl.cell(0, j); c.fill.solid(); c.fill.fore_color.rgb = NAVY
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = htxt; _set_font(r, HEAD, fsize, WHITE, bold=True)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.fill.solid(); c.fill.fore_color.rgb = WHITE if i % 2 else PANEL
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run(); r.text = val
            _set_font(r, BODY, fsize, INK, bold=(bold_first_col and j == 0))
    return gt


def caption(s, l, t, w, text):
    textbox(s, l, t, w, 0.35,
            [[{"text": text, "size": 11.5, "color": MUTED, "italic": True}]],
            align=PP_ALIGN.CENTER)


# ============================ SLIDE 1 — TITLE ============================
s = slide(dark=True)
rect(s, 0.0, 0.0, 0.28, 7.5, fill=TEAL, rounded=False)  # thin side motif
textbox(s, 1.0, 1.5, 11.3, 0.5,
        [[{"text": "PROJECT PRESENTATION  •  M.Sc. ELECTRONICS (IV SEMESTER)",
           "font": BODY, "size": 14, "color": TEAL, "bold": True}]])
textbox(s, 1.0, 1.95, 11.8, 1.5,
        [[{"text": "Detecting AI-Generated vs. Real Images",
           "font": HEAD, "size": 42, "color": WHITE, "bold": True}]],
        line_spacing=1.0)
textbox(s, 1.0, 3.55, 11.5, 0.7,
        [[{"text": "A Hybrid Deep Learning and Handcrafted-Feature Framework",
           "font": HEAD, "size": 22, "color": RGBColor(0xCA,0xDC,0xFC)}]])
# verdict chips motif
chip = rect(s, 1.0, 4.5, 1.7, 0.55, fill=GREEN); chip.text_frame.word_wrap=False
p=chip.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER; chip.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
r=p.add_run(); r.text="REAL"; _set_font(r, HEAD, 16, WHITE, bold=True)
chip2 = rect(s, 2.9, 4.5, 2.3, 0.55, fill=RED); chip2.text_frame.word_wrap=False
p=chip2.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER; chip2.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
r=p.add_run(); r.text="AI-GENERATED"; _set_font(r, HEAD, 16, WHITE, bold=True)

textbox(s, 1.0, 5.6, 11.5, 1.5, [
    [{"text": "Presented by:  ", "size": 15, "color": RGBColor(0xCA,0xDC,0xFC)},
     {"text": "Akash K R  &  Jithendra S R", "size": 15, "color": WHITE, "bold": True}],
    [{"text": "Guide:  ", "size": 15, "color": RGBColor(0xCA,0xDC,0xFC)},
     {"text": "Prof. Mahadev Prasad M", "size": 15, "color": WHITE, "bold": True}],
    [{"text": "Dept. of Studies in Electronics, Hemagangothri, Hassan", "size": 14,
      "color": RGBColor(0xAF,0xC2,0xE0)}],
    [{"text": "MATLAB R2025b   •   NVIDIA RTX 3050 (6 GB)", "size": 13,
      "color": TEAL, "bold": True}],
], space_after=4)


# ============================ SLIDE 2 — INTRO ============================
s = slide(); title(s, "Introduction & Motivation", 1); footer(s, 2)
textbox(s, 0.6, 1.45, 12.1, 0.9, [[
    {"text": "GANs and diffusion models now generate ", "size": 17, "color": INK},
    {"text": "photorealistic human faces", "size": 17, "color": TEAL, "bold": True},
    {"text": " that the human eye and classic tools can no longer reliably "
             "distinguish from real photographs.", "size": 17, "color": INK}]],
    line_spacing=1.1)
cw, cy, ch = 3.85, 2.7, 3.6
card(s, 0.6, cy, cw, ch, "Photorealistic",
     ["Modern generators (StyleGAN,",
      "diffusion) produce faces with",
      "near-perfect detail and lighting."])
card(s, 4.74, cy, cw, ch, "Widely accessible",
     ["Free text-to-image tools let",
      "non-experts create convincing",
      "synthetic identities at scale."])
card(s, 8.88, cy, cw, ch, "Serious risks",
     ["Identity fraud, fake profiles,",
      "disinformation, and erosion of",
      "trust in photographic evidence."])
textbox(s, 0.6, 6.55, 12.1, 0.6, [[
    {"text": "Need: ", "size": 16, "color": RED, "bold": True},
    {"text": "an automated, reliable detector to tell AI-generated images from real ones.",
     "size": 16, "color": INK}]])


# ============================ SLIDE 3 — PROBLEM & OBJECTIVES ============
s = slide(); title(s, "Problem Statement & Objectives", 2); footer(s, 3)
rect(s, 0.6, 1.45, 12.1, 1.15, fill=NAVY2)
textbox(s, 0.85, 1.6, 11.6, 0.95, [[
    {"text": "Problem:  ", "size": 16, "color": TEAL, "bold": True},
    {"text": "Given a single still image, classify it as REAL or AI-GENERATED, and "
             "determine which representation — deep, handcrafted, or hybrid — yields "
             "the most accurate and robust detector under one common protocol.",
     "size": 15.5, "color": WHITE}]], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08)
textbox(s, 0.6, 2.95, 6.0, 0.4,
        [[{"text": "Objectives", "font": HEAD, "size": 18, "color": NAVY, "bold": True}]])
bullets(s, 0.6, 3.45, 12.1, 3.5, [
    ("Build & compare three pipelines: ", "ResNet-50 (deep), handcrafted, and hybrid."),
    ("Extract five forensic features: ", "FFT, PRNU, LBP, GLCM, and ELA."),
    ("Train and tune ", "on a large, balanced real-vs-fake face dataset."),
    ("Evaluate ", "with accuracy, precision, recall, F1, and AUC-ROC."),
    ("Explain ", "the deep model using Grad-CAM and analyse limitations."),
], size=16.5, gap=10)


# ============================ SLIDE 4 — EXISTING APPROACHES ============
s = slide(); title(s, "Existing Approaches & Research Gap", 3); footer(s, 4)
cy = 1.5
card(s, 0.6, cy, 5.95, 1.55, "CNN / Transfer-learning detectors",
     ["Learn features from pixels; high accuracy in-distribution but fragile",
      "under compression and across unseen generators."])
card(s, 6.78, cy, 5.95, 1.55, "Frequency-domain forensics (FFT / DCT)",
     ["Detect periodic up-sampling artifacts in the spectrum that natural",
      "images do not contain."])
card(s, 0.6, cy+1.75, 5.95, 1.55, "Noise & recompression (PRNU, ELA)",
     ["Real images carry sensor-noise fingerprints; synthetic images do not.",
      "ELA exposes inconsistent compression history."])
card(s, 6.78, cy+1.75, 5.95, 1.55, "Texture & statistics (LBP, GLCM)",
     ["Capture micro-texture and second-order statistics that differ",
      "subtly between real and generated images."])
rect(s, 0.6, cy+3.6, 12.13, 0.85, fill=NAVY2)
textbox(s, 0.85, cy+3.72, 11.6, 0.65, [[
    {"text": "Research gap:  ", "size": 15, "color": TEAL, "bold": True},
    {"text": "few controlled, like-for-like comparisons of deep, handcrafted, and "
             "hybrid detectors — and little analysis of why naive fusion can fail.",
     "size": 14.5, "color": WHITE}]], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)


# ============================ SLIDE 5 — ARCHITECTURE ============
s = slide(); title(s, "Proposed System Architecture", 4); footer(s, 5)
# flow arrows
a1 = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(2.65), Inches(3.45), Inches(1.45), Inches(0.6))
a1.fill.solid(); a1.fill.fore_color.rgb = TEAL; a1.line.fill.background(); a1.shadow.inherit=False
a2 = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(9.3), Inches(3.45), Inches(0.7), Inches(0.6))
a2.fill.solid(); a2.fill.fore_color.rgb = TEAL; a2.line.fill.background(); a2.shadow.inherit=False
# input
inp = rect(s, 0.6, 3.05, 1.95, 1.4, fill=NAVY)
inp.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
p=inp.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text="Input image\n+ preprocess\n(224×224)"; _set_font(r, BODY, 13, WHITE, bold=True)
# three pipelines
py = [1.55, 3.05, 4.55]
labels = [("Pipeline 1 — ResNet-50", "2048-d deep features", TEAL),
          ("Pipeline 2 — Handcrafted", "FFT+PRNU+LBP+GLCM+ELA (159-d)", TEAL),
          ("Pipeline 3 — Hybrid", "2048 + 159 = 2207-d fusion", TEAL)]
for (h_, sub, col), yy in zip(labels, py):
    bx = rect(s, 4.2, yy, 5.0, 1.25, fill=PANEL, line=LINE)
    textbox(s, 4.4, yy+0.18, 4.7, 0.5,
            [[{"text": h_, "font": HEAD, "size": 15, "color": NAVY, "bold": True}]])
    textbox(s, 4.4, yy+0.66, 4.7, 0.45,
            [[{"text": sub, "size": 12.5, "color": MUTED}]])
# output
out = rect(s, 10.1, 2.55, 2.6, 2.4, fill=NAVY)
out.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
p=out.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text="Classifier\n→ Verdict"; _set_font(r, HEAD, 15, WHITE, bold=True)
p2=out.text_frame.add_paragraph(); p2.alignment=PP_ALIGN.CENTER
r=p2.add_run(); r.text="REAL"; _set_font(r, BODY, 13, RGBColor(0x8FE,0x00,0x00) if False else GREEN, bold=True)
r2=p2.add_run(); r2.text="  /  "; _set_font(r2, BODY, 13, WHITE)
r3=p2.add_run(); r3.text="AI"; _set_font(r3, BODY, 13, RGBColor(0xFF,0x9A,0x9A), bold=True)
textbox(s, 0.6, 6.6, 12.1, 0.5, [[
    {"text": "Deep, handcrafted, and hybrid branches share one preprocessing "
             "front-end and one evaluation protocol.", "size": 13.5, "color": MUTED,
     "italic": True}]])


# ============================ SLIDE 6 — DATASET ============
s = slide(); title(s, "Dataset", 5); footer(s, 6)
textbox(s, 0.6, 1.5, 6.3, 2.0, [
    [{"text": "140k Real-and-Fake-Faces", "font": HEAD, "size": 20, "color": NAVY, "bold": True}],
    [{"text": "Real:  ", "size": 15, "color": GREEN, "bold": True},
     {"text": "Flickr-Faces-HQ (FFHQ) photographs", "size": 15, "color": INK}],
    [{"text": "Fake:  ", "size": 15, "color": RED, "bold": True},
     {"text": "StyleGAN-generated faces", "size": 15, "color": INK}],
    [{"text": "Balanced 50/50; native split used as-is", "size": 14, "color": MUTED}],
    [{"text": "All images resized to 224 × 224 RGB", "size": 14, "color": MUTED}],
], space_after=9, line_spacing=1.05)
table_simple(s, 7.2, 1.7, 5.5,
             ["Partition", "Real", "AI", "Total"],
             [["Training", "50,000", "50,000", "100,000"],
              ["Validation", "10,000", "10,000", "20,000"],
              ["Test", "10,000", "10,000", "20,000"],
              ["Total", "70,000", "70,000", "140,000"]],
             col_w=[1.7, 1.2, 1.2, 1.4], row_h=0.5, fsize=14, bold_first_col=True)
textbox(s, 7.2, 5.0, 5.5, 0.4,
        [[{"text": "≈ 70 / 15 / 15 train / validation / test", "size": 13,
           "color": MUTED, "italic": True}]], align=PP_ALIGN.CENTER)


# ============================ SLIDE 7 — PIPELINE 1 ============
s = slide(); title(s, "Pipeline 1 — ResNet-50 Transfer Learning", 6); footer(s, 7)
bullets(s, 0.6, 1.55, 7.4, 3.6, [
    ("50-layer residual CNN ", "pretrained on ImageNet."),
    ("Final 1000-way layer ", "replaced with a 2-class head (Real / AI)."),
    ("Backbone fine-tuned; ", "new head learns faster (higher LR factor)."),
    ("2048-d embedding ", "from the global average-pooling layer feeds the hybrid model."),
], size=16.5, gap=11)
card(s, 8.3, 1.6, 4.4, 4.2, "Training settings",
     ["Optimizer:  Adam",
      "Initial learning rate:  1×10⁻⁴",
      "Epochs:  5",
      "Mini-batch size:  16  (fits 6 GB)",
      "Input:  224 × 224 × 3",
      "Checkpoint:  best validation loss"])
rect(s, 0.6, 5.5, 7.4, 1.05, fill=NAVY2)
textbox(s, 0.85, 5.62, 6.9, 0.85, [[
    {"text": "Why transfer learning?  ", "size": 14, "color": TEAL, "bold": True},
    {"text": "reuses general visual features, needs less data, and converges "
             "quickly on a 6 GB GPU.", "size": 14, "color": WHITE}]],
    anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)


# ============================ SLIDE 8 — PIPELINE 2 ============
s = slide(); title(s, "Pipeline 2 — Handcrafted Features", 7); footer(s, 8)
feats = [("FFT", "Frequency-spectrum anomalies", "36"),
         ("PRNU", "Sensor-noise residual", "22"),
         ("LBP", "Local texture histogram", "59"),
         ("GLCM", "Co-occurrence statistics", "16"),
         ("ELA", "JPEG recompression error", "26")]
x = 0.6
fw = 2.34
for name, desc, dim in feats:
    rect(s, x, 1.6, fw, 2.5, fill=PANEL)
    textbox(s, x+0.12, 1.78, fw-0.24, 0.5,
            [[{"text": name, "font": HEAD, "size": 18, "color": TEAL, "bold": True}]],
            align=PP_ALIGN.CENTER)
    textbox(s, x+0.12, 2.4, fw-0.24, 1.0,
            [[{"text": desc, "size": 12, "color": INK}]], align=PP_ALIGN.CENTER,
            line_spacing=1.05)
    textbox(s, x+0.12, 3.5, fw-0.24, 0.45,
            [[{"text": dim+" dims", "size": 12, "color": MUTED, "bold": True}]],
            align=PP_ALIGN.CENTER)
    x += fw + 0.18
rect(s, 0.6, 4.55, 12.13, 0.95, fill=NAVY)
textbox(s, 0.85, 4.66, 11.6, 0.75, [[
    {"text": "Concatenate → ", "size": 16, "color": RGBColor(0xCA,0xDC,0xFC)},
    {"text": "159-dimensional vector", "size": 16, "color": WHITE, "bold": True},
    {"text": "  (each group z-score normalized)  →  ", "size": 16, "color": RGBColor(0xCA,0xDC,0xFC)},
    {"text": "Random Forest", "size": 16, "color": TEAL, "bold": True}]],
    anchor=MSO_ANCHOR.MIDDLE)
textbox(s, 0.6, 5.75, 12.1, 0.5, [[
    {"text": "Forest size (number of trees) selected on the validation set.",
     "size": 13.5, "color": MUTED, "italic": True}]])


# ============================ SLIDE 9 — PIPELINE 3 ============
s = slide(); title(s, "Pipeline 3 — Hybrid Fusion", 8); footer(s, 9)
# fusion visual
b1 = rect(s, 0.9, 2.4, 3.4, 1.2, fill=TEAL)
b1.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
p=b1.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text="Deep features\n2048-d"; _set_font(r, HEAD, 15, WHITE, bold=True)
b2 = rect(s, 0.9, 3.9, 3.4, 1.2, fill=NAVY)
b2.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
p=b2.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text="Handcrafted\n159-d"; _set_font(r, HEAD, 15, WHITE, bold=True)
plus = rect(s, 5.0, 3.15, 1.2, 1.2, fill=PANEL, line=LINE)
plus.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
p=plus.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text="2207-d"; _set_font(r, HEAD, 16, NAVY, bold=True)
fb = rect(s, 6.9, 3.05, 3.4, 1.4, fill=NAVY2)
fb.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
p=fb.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text="Random Forest\n→ Real / AI"; _set_font(r, HEAD, 15, WHITE, bold=True)
bullets(s, 0.6, 5.05, 12.1, 2.0, [
    ("Feature-level fusion: ", "deep + handcrafted vectors concatenated."),
    ("Block-wise z-score + column standardization ", "balance the two feature blocks."),
    ("Key challenge: ", "naive fusion can be dominated by the 2048-d deep block — "
     "PCA / careful design investigated as remedies."),
], size=15.5, gap=8)


# ============================ SLIDE 10 — EXPERIMENTAL SETUP ============
s = slide(); title(s, "Experimental Setup & Metrics", 9); footer(s, 10)
card(s, 0.6, 1.55, 6.0, 2.4, "Environment",
     ["MATLAB R2025b",
      "NVIDIA RTX 3050, 6 GB GPU",
      "Deep Learning, Image Processing,",
      "Statistics & ML toolboxes"])
card(s, 6.78, 1.55, 5.95, 2.4, "Protocol",
     ["Identical train / val / test split",
      "Random Forest size tuned on validation",
      "AI-generated class = positive class",
      "Grad-CAM for explainability"])
textbox(s, 0.6, 4.25, 12.1, 0.4,
        [[{"text": "Evaluation metrics", "font": HEAD, "size": 17, "color": NAVY, "bold": True}]])
mets = [("Accuracy", "overall correctness"), ("Precision", "of predicted AI"),
        ("Recall", "of actual AI"), ("F1", "balance of P & R"),
        ("AUC-ROC", "threshold-free")]
x = 0.6; mw = 2.34
for name, desc in mets:
    rect(s, x, 4.75, mw, 1.55, fill=PANEL)
    textbox(s, x+0.1, 4.95, mw-0.2, 0.5,
            [[{"text": name, "font": HEAD, "size": 16, "color": TEAL, "bold": True}]],
            align=PP_ALIGN.CENTER)
    textbox(s, x+0.1, 5.5, mw-0.2, 0.7,
            [[{"text": desc, "size": 12, "color": INK}]], align=PP_ALIGN.CENTER)
    x += mw + 0.18


# ============================ SLIDE 11 — RESULTS ============
s = slide(); title(s, "Results — Comparison", 10); footer(s, 11)
# big stat callouts
stats = [("ResNet-50", "99.63%", TEAL), ("Hybrid", "99.59%", NAVY),
         ("Handcrafted", "75.21%", MUTED)]
x = 0.6; cwid = 4.0
for name, val, col in stats:
    rect(s, x, 1.5, cwid, 1.7, fill=PANEL)
    textbox(s, x, 1.62, cwid, 0.85,
            [[{"text": val, "font": HEAD, "size": 40, "color": col, "bold": True}]],
            align=PP_ALIGN.CENTER)
    textbox(s, x, 2.62, cwid, 0.45,
            [[{"text": name+" — accuracy", "size": 13, "color": INK}]],
            align=PP_ALIGN.CENTER)
    x += cwid + 0.16
table_simple(s, 0.6, 3.55, 12.13,
             ["Pipeline", "Accuracy", "Precision", "Recall", "F1", "AUC"],
             [["ResNet-50", "99.63%", "99.80%", "99.46%", "99.63%", "0.99995"],
              ["Handcrafted + RF", "75.21%", "74.87%", "75.89%", "75.38%", "0.8319"],
              ["Hybrid (fusion)", "99.59%", "99.62%", "99.55%", "99.58%", "0.99980"]],
             col_w=[3.13, 1.8, 1.8, 1.8, 1.8, 1.8], row_h=0.55, fsize=14,
             bold_first_col=True)
textbox(s, 0.6, 6.35, 12.1, 0.5, [[
    {"text": "Deep and hybrid models are near-perfect; the handcrafted model is "
             "far weaker on aligned StyleGAN faces.", "size": 13.5, "color": MUTED,
     "italic": True}]])


# ============================ SLIDE 12 — CONFUSION & ROC ============
s = slide(); title(s, "Evaluation — Confusion Matrix & ROC", 11); footer(s, 12)
pic_fit(s, os.path.join(RES, "confusion_resnet50.png"), 0.7, 1.55, 5.7, 4.7)
pic_fit(s, os.path.join(RES, "roc_hybrid.png"), 6.9, 1.55, 5.7, 4.7)
caption(s, 0.7, 6.35, 5.7, "Fig. ResNet-50 confusion matrix (test set)")
caption(s, 6.9, 6.35, 5.7, "Fig. Hybrid ROC curve  (AUC ≈ 0.9998)")


# ============================ SLIDE 13 — GRAD-CAM & DEMO ============
s = slide(); title(s, "Explainability & Single-Image Demo", 12); footer(s, 13)
pic_fit(s, os.path.join(RES, "gradcam_resnet50.png"), 0.6, 1.55, 6.1, 4.6)
pic_fit(s, os.path.join(RES, "single_image_test.png"), 6.95, 1.55, 6.1, 4.6)
caption(s, 0.6, 6.3, 6.1, "Fig. Grad-CAM — regions driving the decision")
caption(s, 6.95, 6.3, 6.1, "Fig. Single-image inference — all three pipelines")


# ============================ SLIDE 14 — ABLATION ============
s = slide(); title(s, "Ablation — Handcrafted Descriptors", 13); footer(s, 14)
table_simple(s, 0.6, 1.6, 6.4,
             ["Feature group", "Accuracy", "AUC"],
             [["LBP", "69.17%", "0.751"],
              ["FFT", "61.50%", "0.657"],
              ["ELA", "61.33%", "0.652"],
              ["GLCM", "58.00%", "0.609"],
              ["PRNU", "55.00%", "0.565"],
              ["All combined", "69.17%", "0.760"]],
             col_w=[3.0, 1.7, 1.7], row_h=0.5, fsize=14, bold_first_col=True)
card(s, 7.3, 1.6, 5.4, 4.6, "What the ablation shows",
     ["LBP is the strongest single cue;",
      "PRNU is near chance (55%) because",
      "aligned faces lack distinctive sensor",
      "noise.",
      "",
      "Combining all five does NOT beat the",
      "best single descriptor — the cues are",
      "largely redundant on StyleGAN faces.",
      "",
      "(6,000-image subset; full handcrafted",
      "result is 75.21% — see Results.)"])


# ============================ SLIDE 15 — DISCUSSION ============
s = slide(); title(s, "Discussion & Key Findings", 14); footer(s, 15)
card(s, 0.6, 1.55, 6.0, 2.15, "Deep features dominate",
     ["On a near-saturated deep model, fusion",
      "adds no gain — the CNN already encodes",
      "the discriminative structure."])
card(s, 6.78, 1.55, 5.95, 2.15, "Handcrafted cues are weak here",
     ["Smooth, aligned StyleGAN faces overlap",
      "real faces in texture, noise, and",
      "recompression statistics."])
rect(s, 0.6, 3.95, 12.13, 2.5, fill=NAVY)
textbox(s, 0.85, 4.12, 11.6, 0.5,
        [[{"text": "⚠  Principal limitation — cross-generator failure",
           "font": HEAD, "size": 18, "color": RGBColor(0xFF,0xB3,0x4D), "bold": True}]])
textbox(s, 0.85, 4.7, 11.6, 1.6, [
    [{"text": "A StyleGAN-trained detector classifies a ", "size": 15.5, "color": WHITE},
     {"text": "diffusion-generated face as REAL", "size": 15.5, "color": RGBColor(0xFF,0x9A,0x9A), "bold": True},
     {"text": " (P(AI) ≈ 0).", "size": 15.5, "color": WHITE}],
    [{"text": "Detectors learn a generator-specific fingerprint, not a universal "
              "notion of “AI-generated.”", "size": 15.5, "color": RGBColor(0xCA,0xDC,0xFC)}],
    [{"text": "→ Real-world use needs training across many generators and domains.",
      "size": 15.5, "color": TEAL, "bold": True}],
], space_after=8, line_spacing=1.05)


# ============================ SLIDE 16 — CONCLUSION ============
s = slide(); title(s, "Conclusion & Future Work", 15); footer(s, 16)
textbox(s, 0.6, 1.5, 12.1, 0.4,
        [[{"text": "Conclusion", "font": HEAD, "size": 18, "color": NAVY, "bold": True}]])
bullets(s, 0.6, 1.95, 12.1, 1.9, [
    ("Built and compared ", "deep, handcrafted, and hybrid detectors on 140k faces."),
    ("Deep (99.63%) and hybrid (99.59%) ", "are near-perfect; handcrafted reaches 75.21%."),
    ("Documented ", "the fusion pitfall and the cross-generator limitation."),
], size=15.5, gap=7)
textbox(s, 0.6, 4.0, 12.1, 0.4,
        [[{"text": "Future Work", "font": HEAD, "size": 18, "color": NAVY, "bold": True}]])
bullets(s, 0.6, 4.45, 12.1, 2.4, [
    "Train on multiple generators (GAN + diffusion) for generalization.",
    "Post-processing-aware augmentation (recompression, resizing, blur).",
    "Transformer / attention-based fusion of heterogeneous features.",
    "Real-time and on-device deployment.",
], size=15.5, gap=7)


# ============================ SLIDE 17 — THANK YOU ============
s = slide(dark=True)
rect(s, 0.0, 0.0, 0.28, 7.5, fill=TEAL, rounded=False)
textbox(s, 1.0, 2.7, 11.5, 1.2,
        [[{"text": "Thank You", "font": HEAD, "size": 54, "color": WHITE, "bold": True}]])
textbox(s, 1.0, 4.0, 11.5, 0.6,
        [[{"text": "Questions & Discussion", "font": HEAD, "size": 22, "color": TEAL}]])
textbox(s, 1.0, 5.2, 11.5, 1.0, [
    [{"text": "Akash K R  &  Jithendra S R", "size": 16, "color": WHITE, "bold": True}],
    [{"text": "Guide: Prof. Mahadev Prasad M  •  Dept. of Studies in Electronics, Hassan",
      "size": 14, "color": RGBColor(0xAF,0xC2,0xE0)}],
], space_after=4)


prs.save(OUT)
print("Saved:", OUT, "| slides:", len(prs.slides._sldIdLst))
