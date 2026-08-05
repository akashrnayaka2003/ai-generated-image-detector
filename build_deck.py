# -*- coding: utf-8 -*-
"""Build the AI-vs-Real detection presentation (.pptx) with python-pptx.

Mirrors the 'AI vs Real Detection' HTML deck: terracotta / green / cream
editorial theme, 24 slides, real result figures embedded. All numbers are
aligned to the documented 140k-faces results (results/model_comparison.csv)
and results/ablation_results.csv.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

PROJ = r"C:\Users\akash\OneDrive\Desktop\Project_claude"
RES  = os.path.join(PROJ, "results")
SMP  = os.path.join(RES, "samples")
OUT  = os.path.join(PROJ, "AI_vs_Real_Detection.pptx")

# ---- palette (from the HTML deck) ----
CREAM  = RGBColor(0xFA, 0xF8, 0xF4)   # main background
CREAM2 = RGBColor(0xF3, 0xED, 0xE3)   # alt background (image slides)
INK    = RGBColor(0x1F, 0x1B, 0x16)
TERRA  = RGBColor(0xC2, 0x41, 0x0C)   # terracotta accent
GREEN  = RGBColor(0x2F, 0x7D, 0x57)
MUTED  = RGBColor(0x6B, 0x62, 0x58)
MUTED2 = RGBColor(0x8A, 0x7D, 0x6C)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
CARDLN = RGBColor(0xEB, 0xE3, 0xD6)
DARK   = RGBColor(0x1F, 0x1B, 0x16)
DARKTX = RGBColor(0xCD, 0xC3, 0xB4)
PEACH  = RGBColor(0xF0, 0xA0, 0x7F)
BARBG  = RGBColor(0xEF, 0xE7, 0xDA)
LIGHTB = RGBColor(0xCA, 0xC0, 0xB2)

SERIF = "Georgia"        # ~ Spectral
SANS  = "Calibri"        # ~ IBM Plex Sans
MONO  = "Consolas"       # ~ IBM Plex Mono

# ---- page geometry --------------------------------------------------------
# The deck is authored in a 13.333"-wide (16:9) "design space". To emit a 4:3
# (10 x 7.5") slide we keep the 7.5" height and map every horizontal coordinate
# through SX, scaling fonts by the same factor so text wrapping is preserved
# exactly (no overflow, nothing off-canvas). Set DESIGN_W = PAGE_W for 16:9.
PAGE_W, PAGE_H = 10.0, 7.5      # 4:3
DESIGN_W = 13.333
SX = PAGE_W / DESIGN_W          # horizontal scale (= font scale)

def ix(v):   # x-position or width  -> scaled
    return Inches(v * SX)

def iy(v):   # y-position or height -> unchanged
    return Inches(v)

def fs(pt):  # font size -> scaled to match horizontal compression
    return Pt(pt * SX)

prs = Presentation()
prs.slide_width  = Inches(PAGE_W)
prs.slide_height = Inches(PAGE_H)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height
TOTAL = 24


# ============================ helpers ============================
def slide(bg=CREAM):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def _set(run, font=SANS, size=16, color=INK, bold=False, italic=False, spacing=None):
    run.font.name = font
    run.font.size = fs(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def textbox(s, l, t, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            space_after=6, line_spacing=1.0):
    tb = s.shapes.add_textbox(ix(l), iy(t), ix(w), iy(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    first = True
    for ln in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        p.line_spacing = line_spacing
        runs = ln if isinstance(ln, list) else [ln]
        for rd in runs:
            if isinstance(rd, str):
                rd = {"text": rd}
            r = p.add_run()
            r.text = rd.get("text", "")
            _set(r, rd.get("font", SANS), rd.get("size", 16),
                 rd.get("color", INK), rd.get("bold", False), rd.get("italic", False))
    return tb


def rect(s, l, t, w, h, fill=WHITE, line=None, rounded=True, line_w=0.75):
    shp = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        ix(l), iy(t), ix(w), iy(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    return shp


def center_text(shape, text, font=SANS, size=16, color=INK, bold=False, anchor=MSO_ANCHOR.MIDDLE):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    first = True
    for ln in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = ln
        _set(r, font, size, color, bold)


def eyebrow(s, text, color=TERRA):
    textbox(s, 0.85, 0.5, 11.6, 0.4,
            [[{"text": text.upper(), "font": MONO, "size": 13, "color": color, "bold": True}]])


def heading(s, text, size=33, top=0.92):
    textbox(s, 0.85, top, 11.7, 1.0,
            [[{"text": text, "font": SERIF, "size": size, "color": INK, "bold": True}]],
            line_spacing=1.0)


def sidebar(s):
    rect(s, 0.0, 0.0, 0.14, 7.5, fill=TERRA, rounded=False)


def footer(s, n):
    rect(s, 0.85, 7.04, 11.63, 0.014, fill=CARDLN, rounded=False)
    textbox(s, 0.85, 7.1, 6.0, 0.3,
            [[{"text": "AI · REAL IMAGE DETECTION", "font": MONO, "size": 10, "color": MUTED2}]])
    textbox(s, 7.48, 7.1, 5.0, 0.3,
            [[{"text": "%02d / %d" % (n, TOTAL), "font": MONO, "size": 10, "color": MUTED2}]],
            align=PP_ALIGN.RIGHT)


def card(s, l, t, w, h, head, body, head_color=INK, accent=None, head_size=18,
         body_size=13.5, fill=WHITE):
    rect(s, l, t, w, h, fill=fill, line=CARDLN)
    if accent:
        rect(s, l, t, 0.07, h, fill=accent, rounded=False)
    pad = 0.28
    textbox(s, l + pad, t + 0.24, w - 2 * pad, 0.6,
            [[{"text": head, "font": SERIF, "size": head_size, "color": head_color, "bold": True}]])
    if body:
        bl = body if isinstance(body, list) else [body]
        lines = [[{"text": x, "size": body_size, "color": MUTED}] for x in bl]
        textbox(s, l + pad, t + 0.9, w - 2 * pad, h - 1.1, lines,
                space_after=4, line_spacing=1.12)


def pic_fit(s, path, cx, cy, max_w, max_h):
    """Fit image inside the (scaled) box preserving aspect ratio."""
    from PIL import Image
    iw, ih = Image.open(path).size
    ar = iw / ih
    bw, bh = max_w * SX, max_h          # box in real inches (x scaled, y not)
    w = bw
    h = w / ar
    if h > bh:
        h = bh
        w = h * ar
    x = cx * SX + (bw - w) / 2
    y = cy + (bh - h) / 2
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))


def pic_cover(s, path, l, t, w, h, label=None, lab_fill=GREEN):
    """Crop-to-fill an image into a fixed box (object-fit: cover)."""
    from PIL import Image
    iw, ih = Image.open(path).size
    box_ar = (w * SX) / h          # real box aspect (x scaled, y not)
    img_ar = iw / ih
    if img_ar > box_ar:           # image wider -> crop sides
        crop_w = int(ih * box_ar)
        left = (iw - crop_w) // 2
        crop = (left, 0, left + crop_w, ih)
    else:                         # image taller -> crop top/bottom
        crop_h = int(iw / box_ar)
        top = (ih - crop_h) // 2
        crop = (0, top, iw, top + crop_h)
    from PIL import Image as _I
    tmp = os.path.join(SMP, "_tmp_%d.jpg" % abs(hash(path + str(l) + str(t))) )
    _I.open(path).crop(crop).save(tmp, quality=90)
    s.shapes.add_picture(tmp, ix(l), iy(t), ix(w), iy(h))
    if label:
        lb = rect(s, l + 0.12, t + 0.12, 0.05 + 0.13 * len(label), 0.34, fill=lab_fill)
        center_text(lb, label, MONO, 11, WHITE, bold=True)


def table_simple(s, l, t, w, headers, rows, col_w, row_h=0.42, head_h=0.45,
                 fsize=13, bold_first_col=False, hi_row=None, hi_fill=None):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    gt = s.shapes.add_table(n_rows, n_cols, ix(l), iy(t),
                            ix(w), iy(head_h + row_h * len(rows)))
    tbl = gt.table
    tbl.first_row = False
    tbl.horz_banding = False
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = ix(cw)
    tbl.rows[0].height = iy(head_h)
    for i in range(1, n_rows):
        tbl.rows[i].height = iy(row_h)
    for j, htxt in enumerate(headers):
        c = tbl.cell(0, j)
        c.fill.solid()
        c.fill.fore_color.rgb = DARK
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.margin_top = 0
        c.margin_bottom = 0
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        _set(r, MONO, fsize - 1, DARKTX, bold=True)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.fill.solid()
            if hi_row is not None and i - 1 == hi_row:
                c.fill.fore_color.rgb = hi_fill or RGBColor(0xF4, 0xF9, 0xF5)
            else:
                c.fill.fore_color.rgb = WHITE if i % 2 else CREAM2
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            col = INK
            font = SERIF if (j == 0) else SANS
            _set(r, font, fsize, col, bold=(bold_first_col and j == 0))
    return gt


def caption(s, l, t, w, text):
    textbox(s, l, t, w, 0.35,
            [[{"text": text, "size": 11.5, "color": MUTED, "italic": True}]],
            align=PP_ALIGN.CENTER)


def bar_row(s, l, t, w, label, pct, value_txt, color, label_w=2.4, h=0.42):
    textbox(s, l, t, label_w, h,
            [[{"text": label, "font": SERIF, "size": 17, "color": INK, "bold": True}]],
            anchor=MSO_ANCHOR.MIDDLE)
    track_l = l + label_w
    track_w = w - label_w - 1.0
    rect(s, track_l, t, track_w, h, fill=BARBG)
    fillw = max(0.06, track_w * pct / 100.0)
    rect(s, track_l, t, fillw, h, fill=color)
    textbox(s, l + w - 0.95, t, 0.95, h,
            [[{"text": value_txt, "font": SERIF, "size": 18, "color": INK, "bold": True}]],
            align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def chip(s, l, t, text, fill=CREAM2, fg=MUTED, line=CARDLN, w=None):
    w = w or (0.28 + 0.105 * len(text))
    c = rect(s, l, t, w, 0.42, fill=fill, line=line)
    center_text(c, text, MONO, 12, fg)
    return l + w + 0.16


# ============================ 1 — TITLE ============================
s = slide()
sidebar(s)
rect(s, 0.0, 0.0, 13.333, 0.0, fill=TERRA)
textbox(s, 0.9, 0.95, 11.0, 0.4,
        [[{"text": "MAJOR PROJECT  ·  COMPUTER VISION & MACHINE LEARNING",
           "font": MONO, "size": 14, "color": TERRA, "bold": True}]])
textbox(s, 0.9, 1.5, 8.6, 2.4,
        [[{"text": "Detecting AI-Generated", "font": SERIF, "size": 50, "color": INK, "bold": True}],
         [{"text": "Images vs Real Images", "font": SERIF, "size": 50, "color": INK, "bold": True}]],
        line_spacing=1.0, space_after=2)
textbox(s, 0.9, 3.55, 8.2, 1.0,
        [[{"text": "A three-pipeline study comparing deep transfer learning, "
                   "handcrafted forensic features, and a hybrid fusion model — "
                   "built and benchmarked in MATLAB.",
           "font": SANS, "size": 17, "color": MUTED}]], line_spacing=1.25)
# author block
textbox(s, 0.9, 5.1, 5.0, 1.2, [
    [{"text": "PRESENTED BY", "font": MONO, "size": 11, "color": MUTED2, "bold": True}],
    [{"text": "Akash K R  ·  Jithendra S R", "font": SERIF, "size": 20, "color": INK, "bold": True}],
], space_after=4)
textbox(s, 0.9, 6.0, 5.6, 1.2, [
    [{"text": "UNDER THE GUIDANCE OF", "font": MONO, "size": 11, "color": MUTED2, "bold": True}],
    [{"text": "Prof. Mahadev Prasad M", "font": SERIF, "size": 20, "color": INK, "bold": True}],
    [{"text": "Dept. of Studies in Electronics, Hemagangothri, Hassan",
      "font": MONO, "size": 11.5, "color": MUTED2}],
], space_after=4)
# sample image cards on right
pic_cover(s, os.path.join(SMP, "real_1.jpg"), 9.55, 1.55, 3.05, 2.05, "REAL", GREEN)
pic_cover(s, os.path.join(SMP, "fake_1.jpg"), 9.55, 3.75, 3.05, 2.05, "AI-GENERATED", TERRA)


# ============================ 2 — AGENDA ============================
s = slide()
eyebrow(s, "Agenda")
heading(s, "What we'll cover")
items = [("01", "The Problem", "Why generative AI makes image authenticity a real, growing concern."),
         ("02", "The Method", "Dataset, preprocessing, and three complementary detection pipelines."),
         ("03", "The Results", "Benchmark comparison, ablation, explainability, and a deployed demo.")]
x = 0.85
cw = 3.74
for num, h_, body in items:
    rect(s, x, 2.0, cw, 2.7, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.3, 2.25, cw - 0.6, 0.8,
            [[{"text": num, "font": SERIF, "size": 40, "color": TERRA, "bold": True}]])
    textbox(s, x + 0.3, 3.15, cw - 0.6, 0.5,
            [[{"text": h_, "font": SERIF, "size": 24, "color": INK, "bold": True}]])
    textbox(s, x + 0.3, 3.75, cw - 0.6, 0.9,
            [[{"text": body, "size": 14.5, "color": MUTED}]], line_spacing=1.15)
    x += cw + 0.2
xx = 0.85
for t_ in ["Problem & motivation", "Dataset & split", "3 detection pipelines",
           "Metrics & ablation", "Grad-CAM & demo"]:
    xx = chip(s, xx, 5.25, t_)
footer(s, 2)


# ============================ 3 — THE PROBLEM ============================
s = slide()
eyebrow(s, "The Problem")
heading(s, "Synthetic images now rival real ones", size=31)
textbox(s, 0.85, 1.75, 11.7, 0.9,
        [[{"text": "Diffusion models and GANs generate convincing photographs on demand. "
                   "The technology is cheap, fast, and open — and the human eye is no longer "
                   "a reliable filter.", "size": 17, "color": MUTED}]], line_spacing=1.25)
stats = [("Seconds", "to generate a photoreal image from a single text prompt.", INK),
         ("Open", "tools are free and need no technical skill to operate.", INK),
         ("~50%", "humans are near chance at spotting the best fakes — a coin flip.", TERRA)]
x = 0.85
cw = 3.74
for big, body, col in stats:
    rect(s, x, 2.95, cw, 2.2, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.3, 3.25, cw - 0.6, 1.0,
            [[{"text": big, "font": SERIF, "size": 46, "color": col, "bold": True}]])
    textbox(s, x + 0.3, 4.35, cw - 0.6, 0.8,
            [[{"text": body, "size": 14.5, "color": MUTED}]], line_spacing=1.15)
    x += cw + 0.2
textbox(s, 0.85, 5.5, 11.7, 0.5,
        [[{"text": "→  If people can't tell, we need an ", "font": MONO, "size": 15, "color": MUTED2},
          {"text": "automated, reliable detector.", "font": MONO, "size": 15, "color": TERRA, "bold": True}]])
footer(s, 3)


# ============================ 4 — WHY IT MATTERS ============================
s = slide()
eyebrow(s, "Why It Matters")
heading(s, "The cost of unverifiable images")
cells = [("Misinformation", "Fabricated photos of events, people and places spread faster than corrections can follow.", TERRA),
         ("Fraud & Identity", "Synthetic faces and documents power scams, fake profiles, and impersonation.", TERRA),
         ("Evidence Integrity", "Courts, journalism and insurance rely on images being trustworthy by default.", TERRA),
         ("Our response", "A practical classifier that flags AI-generated images and explains its decision.", GREEN)]
positions = [(0.85, 1.95), (6.95, 1.95), (0.85, 4.0), (6.95, 4.0)]
for (h_, body, acc), (x, y) in zip(cells, positions):
    fill = WHITE if acc == TERRA else RGBColor(0xFB, 0xF3, 0xEE)
    card(s, x, y, 5.6, 1.85, h_, [body], head_color=(GREEN if acc == GREEN else INK),
         accent=acc, head_size=22, body_size=14.5, fill=fill)
footer(s, 4)


# ============================ 5 — CAN YOU TELL? ============================
s = slide(CREAM2)
eyebrow(s, "A Quick Test")
heading(s, "Can you tell which one is real?", size=30)
pic_cover(s, os.path.join(SMP, "real_2.jpg"), 0.85, 1.75, 5.7, 4.4, "REAL PHOTOGRAPH", GREEN)
pic_cover(s, os.path.join(SMP, "fake_2.jpg"), 6.78, 1.75, 5.7, 4.4, "AI-GENERATED", TERRA)
textbox(s, 0.85, 6.35, 11.7, 0.7,
        [[{"text": "Both are photoreal. The signal that separates them lives ", "size": 16, "color": MUTED},
          {"text": "below the level of human perception", "size": 16, "color": TERRA, "bold": True},
          {"text": " — in pixels, noise, and frequency.", "size": 16, "color": MUTED}]],
        align=PP_ALIGN.CENTER)


# ============================ 6 — OBJECTIVES ============================
s = slide()
eyebrow(s, "Objectives")
heading(s, "What this project sets out to do")
objs = [("Build three detectors", "A deep CNN, a classical forensic-feature model, and a hybrid that fuses both."),
        ("Compare them fairly", "Same data, same split, same metrics — reported on a held-out test set."),
        ("Explain & deploy", "Add Grad-CAM explainability and ship a working browser-based demo.")]
y = 2.0
for i, (h_, body) in enumerate(objs, 1):
    rect(s, 0.85, y, 11.63, 1.45, fill=WHITE, line=CARDLN)
    num = rect(s, 1.15, y + 0.32, 0.8, 0.8, fill=CREAM2, line=CARDLN)
    center_text(num, str(i), SERIF, 30, TERRA, bold=True)
    textbox(s, 2.25, y + 0.28, 9.8, 0.5,
            [[{"text": h_, "font": SERIF, "size": 23, "color": INK, "bold": True}]])
    textbox(s, 2.25, y + 0.84, 9.8, 0.5,
            [[{"text": body, "size": 15.5, "color": MUTED}]])
    y += 1.65
footer(s, 6)


# ============================ 7 — APPROACH ============================
s = slide()
eyebrow(s, "Approach at a Glance")
heading(s, "Three complementary pipelines")
cards = [("PIPELINE 1", "ResNet-50", "Deep transfer learning. A pretrained CNN fine-tuned to learn the visual fingerprints of generation end to end.", "Highest raw accuracy", False),
         ("PIPELINE 2", "Handcrafted + RF", "Forensic features — FFT, PRNU, LBP, GLCM, ELA — fed to a Random Forest. Interpretable and fast.", "Lightweight & explainable", False),
         ("PIPELINE 3", "Hybrid Fusion", "Concatenates deep embeddings with handcrafted features — CNN accuracy at a fraction of the inference cost.", "Best speed / accuracy trade", True)]
x = 0.85
cw = 3.74
for tag, name, body, foot, dark in cards:
    fill = DARK if dark else WHITE
    rect(s, x, 1.95, cw, 3.5, fill=fill, line=(DARK if dark else CARDLN))
    textbox(s, x + 0.3, 2.2, cw - 0.6, 0.4,
            [[{"text": tag, "font": MONO, "size": 12.5, "color": (PEACH if dark else TERRA), "bold": True}]])
    textbox(s, x + 0.3, 2.65, cw - 0.6, 0.6,
            [[{"text": name, "font": SERIF, "size": 25, "color": (CREAM if dark else INK), "bold": True}]])
    textbox(s, x + 0.3, 3.4, cw - 0.6, 1.5,
            [[{"text": body, "size": 14, "color": (DARKTX if dark else MUTED)}]], line_spacing=1.2)
    rect(s, x + 0.3, 4.85, cw - 0.6, 0.012, fill=(RGBColor(0x3A, 0x34, 0x2B) if dark else CARDLN), rounded=False)
    textbox(s, x + 0.3, 4.95, cw - 0.6, 0.4,
            [[{"text": foot, "font": MONO, "size": 12, "color": (RGBColor(0x9A, 0x8F, 0x7E) if dark else MUTED2)}]])
    x += cw + 0.2
textbox(s, 0.85, 5.7, 11.7, 0.4,
        [[{"text": "All three share one preprocessing front-end and one evaluation protocol.",
           "font": MONO, "size": 13.5, "color": MUTED2}]], align=PP_ALIGN.CENTER)
footer(s, 7)


# ============================ 8 — DATASET ============================
s = slide()
eyebrow(s, "Dataset")
heading(s, "140k Real-and-Fake Faces")
textbox(s, 0.85, 1.8, 7.0, 0.7,
        [[{"text": "Balanced two-class corpus: FFHQ real photographs vs StyleGAN-generated "
                   "faces. Class-folder aliases (fake, synthetic, gan) all map to AI.",
           "size": 15.5, "color": MUTED}]], line_spacing=1.2)
table_simple(s, 0.85, 2.85, 7.1,
             ["Partition", "Real", "AI", "Total"],
             [["Training", "50,000", "50,000", "100,000"],
              ["Validation", "10,000", "10,000", "20,000"],
              ["Test", "10,000", "10,000", "20,000"],
              ["Total", "70,000", "70,000", "140,000"]],
             col_w=[2.3, 1.6, 1.6, 1.6], row_h=0.52, fsize=14, bold_first_col=True)
textbox(s, 0.85, 6.0, 7.1, 0.4,
        [[{"text": "All images resized to 224 × 224 RGB · balanced 50 / 50.",
           "font": MONO, "size": 12.5, "color": MUTED2}]])
# class mapping panel (dark)
rect(s, 8.35, 1.85, 4.13, 4.55, fill=DARK)
textbox(s, 8.65, 2.1, 3.6, 0.4,
        [[{"text": "CLASS MAPPING", "font": MONO, "size": 12.5, "color": RGBColor(0x9A, 0x8F, 0x7E), "bold": True}]])
textbox(s, 8.65, 2.7, 3.6, 0.4,
        [[{"text": "ai · fake · synthetic · gan", "font": MONO, "size": 13, "color": DARKTX}]])
textbox(s, 8.65, 3.1, 3.6, 0.4, [[{"text": "↓ maps to", "font": MONO, "size": 13, "color": PEACH}]])
m1 = rect(s, 8.65, 3.5, 1.3, 0.5, fill=TERRA)
center_text(m1, "AI", SERIF, 20, WHITE, bold=True)
rect(s, 8.65, 4.25, 3.55, 0.012, fill=RGBColor(0x3A, 0x34, 0x2B), rounded=False)
textbox(s, 8.65, 4.45, 3.6, 0.4,
        [[{"text": "real · authentic · genuine", "font": MONO, "size": 13, "color": DARKTX}]])
textbox(s, 8.65, 4.85, 3.6, 0.4, [[{"text": "↓ maps to", "font": MONO, "size": 13, "color": RGBColor(0x86, 0xC7, 0xA4)}]])
m2 = rect(s, 8.65, 5.25, 1.3, 0.5, fill=GREEN)
center_text(m2, "Real", SERIF, 20, WHITE, bold=True)
footer(s, 8)


# ============================ 9 — SAMPLES ============================
s = slide(CREAM2)
eyebrow(s, "Dataset Samples")
heading(s, "What the model sees", size=30)
# real row
sq = rect(s, 0.85, 1.78, 0.22, 0.22, fill=GREEN)
textbox(s, 1.18, 1.74, 5.0, 0.35, [[{"text": "REAL PHOTOGRAPHS (FFHQ)", "font": MONO, "size": 13, "color": GREEN, "bold": True}]])
xs = [0.85, 4.86, 8.87]
for i, x in enumerate(xs, 1):
    pic_cover(s, os.path.join(SMP, "real_%d.jpg" % i), x, 2.12, 3.61, 1.95)
sq = rect(s, 0.85, 4.32, 0.22, 0.22, fill=TERRA)
textbox(s, 1.18, 4.28, 5.0, 0.35, [[{"text": "AI-GENERATED (StyleGAN)", "font": MONO, "size": 13, "color": TERRA, "bold": True}]])
for i, x in enumerate(xs, 1):
    pic_cover(s, os.path.join(SMP, "fake_%d.jpg" % i), x, 4.66, 3.61, 1.95)


# ============================ 10 — PREPROCESSING ============================
s = slide()
eyebrow(s, "Preprocessing & Split")
heading(s, "One front-end, one fair split")
steps = [("STEP 1", "Read → RGB"), ("STEP 2", "Resize 224×224"), ("STEP 3", "Normalize [0,1]")]
x = 0.85
for i, (tag, body) in enumerate(steps):
    rect(s, x, 1.9, 3.2, 1.0, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.25, 2.05, 2.7, 0.3, [[{"text": tag, "font": MONO, "size": 12, "color": TERRA, "bold": True}]])
    textbox(s, x + 0.25, 2.4, 2.7, 0.4, [[{"text": body, "font": SERIF, "size": 20, "color": INK, "bold": True}]])
    x += 3.35
    if i < 2:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, ix(x - 0.32), iy(2.2), ix(0.28), iy(0.4))
        ar.fill.solid(); ar.fill.fore_color.rgb = TERRA; ar.line.fill.background(); ar.shadow.inherit = False
textbox(s, 0.85, 3.35, 11.0, 0.35,
        [[{"text": "TRAIN / VALIDATION / TEST  ·  70 / 15 / 15  (native balanced partition)", "font": MONO, "size": 13, "color": MUTED2, "bold": True}]])
# split bar  (70 / 15 / 15 of the 140k faces corpus)
rect(s, 0.85, 3.8, 8.14, 0.95, fill=TERRA)
textbox(s, 1.1, 3.98, 5.0, 0.6, [[{"text": "70% Train", "font": SERIF, "size": 24, "color": WHITE, "bold": True}]])
center_text(rect(s, 8.99, 3.8, 1.745, 0.95, fill=RGBColor(0xE0, 0x8A, 0x4F)), "15%\nVal", SERIF, 16, WHITE, bold=True)
center_text(rect(s, 10.735, 3.8, 1.745, 0.95, fill=GREEN), "15%\nTest", SERIF, 16, WHITE, bold=True)
cols = [("TRAIN", "Fits ResNet-50 and both Random Forests.", TERRA),
        ("VALIDATION", "Picks the best CNN checkpoint and tunes RF tree count.", RGBColor(0xE0, 0x8A, 0x4F)),
        ("TEST", "Held out — used only for the final reported metrics.", GREEN)]
x = 0.85
for tag, body, col in cols:
    textbox(s, x, 5.1, 3.7, 1.3, [
        [{"text": tag, "font": MONO, "size": 13, "color": col, "bold": True}],
        [{"text": body, "size": 14.5, "color": MUTED}]], space_after=4, line_spacing=1.15)
    x += 3.9
footer(s, 10)


# ============================ 11 — ARCHITECTURE ============================
s = slide(CREAM2)
eyebrow(s, "System Architecture")
heading(s, "From input image to verdict", size=30)
rect(s, 0.85, 1.7, 11.63, 4.95, fill=WHITE, line=CARDLN)
pic_fit(s, os.path.join(RES, "architecture_diagram.png"), 1.1, 1.95, 11.13, 4.45)


# ============================ 12 — PIPELINE 1 ============================
s = slide()
eyebrow(s, "Pipeline 1  ·  Deep Learning")
heading(s, "ResNet-50 transfer learning")
card(s, 0.85, 1.95, 6.7, 1.25, "Pretrained backbone",
     ["50-layer residual CNN, pretrained on ImageNet — rich visual features for free."],
     head_size=20, body_size=14.5)
card(s, 0.85, 3.35, 6.7, 1.25, "Re-targeted head",
     ["Final layer replaced with a 2-class (AI / Real) classifier, fine-tuned end to end."],
     head_size=20, body_size=14.5)
card(s, 0.85, 4.75, 6.7, 1.25, "Softmax verdict",
     ["Outputs P(AI); the validation set selects the best checkpoint by loss."],
     head_size=20, body_size=14.5)
# forward-pass panel
rect(s, 7.85, 1.95, 4.63, 4.05, fill=DARK)
textbox(s, 8.15, 2.2, 4.0, 0.4, [[{"text": "FORWARD PASS", "font": MONO, "size": 12.5, "color": RGBColor(0x9A, 0x8F, 0x7E), "bold": True}]])
steps = [("224×224×3 image", RGBColor(0x2A, 0x25, 0x1E)),
         ("ResNet-50 conv blocks", RGBColor(0x2A, 0x25, 0x1E)),
         ("avg_pool → 2048-d", RGBColor(0x2A, 0x25, 0x1E)),
         ("FC (2) → softmax", TERRA)]
y = 2.7
for txt, col in steps:
    b = rect(s, 8.15, y, 4.0, 0.52, fill=col)
    center_text(b, txt, MONO, 14, (WHITE if col == TERRA else DARKTX))
    y += 0.52
    if txt != steps[-1][0]:
        textbox(s, 8.15, y - 0.06, 4.0, 0.3, [[{"text": "↓", "font": MONO, "size": 13, "color": PEACH}]], align=PP_ALIGN.CENTER)
        y += 0.28
footer(s, 12)


# ============================ 13 — PIPELINE 2 ============================
s = slide()
eyebrow(s, "Pipeline 2  ·  Forensic Features")
heading(s, "Handcrafted features + Random Forest", size=30)
textbox(s, 0.85, 1.78, 11.7, 0.6,
        [[{"text": "Five signal-processing descriptors capture the statistical traces "
                   "generators leave behind → ", "size": 15.5, "color": MUTED},
          {"text": "159-d vector", "font": MONO, "size": 15.5, "color": INK, "bold": True},
          {"text": " → validation-tuned Random Forest.", "size": 15.5, "color": MUTED}]],
        line_spacing=1.15)
feats = [("FFT", "Frequency", "Spectral signatures of upsampling & periodic artifacts."),
         ("PRNU", "Sensor noise", "Camera fingerprint absent in synthetic images."),
         ("LBP", "Texture", "Local binary patterns of micro-texture."),
         ("GLCM", "Co-occurrence", "Gray-level contrast, energy, homogeneity."),
         ("ELA", "Compression", "Error-level analysis of JPEG recompression.")]
x = 0.85
cw = 2.26
for name, sub, body in feats:
    rect(s, x, 2.6, cw, 2.35, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.18, 2.8, cw - 0.36, 0.5, [[{"text": name, "font": SERIF, "size": 24, "color": TERRA, "bold": True}]])
    textbox(s, x + 0.18, 3.35, cw - 0.36, 0.3, [[{"text": sub, "font": MONO, "size": 11.5, "color": MUTED2}]])
    textbox(s, x + 0.18, 3.75, cw - 0.36, 1.1, [[{"text": body, "size": 13, "color": MUTED}]], line_spacing=1.15)
    x += cw + 0.13
# flow
xx = 1.7
xx = chip(s, xx, 5.35, "5 groups · per-group z-score", CREAM2, MUTED, CARDLN, w=3.2)
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, ix(xx - 0.05), iy(5.43), ix(0.3), iy(0.26))
ar.fill.solid(); ar.fill.fore_color.rgb = TERRA; ar.line.fill.background(); ar.shadow.inherit = False
xx = chip(s, xx + 0.4, 5.35, "159-d feature vector", CREAM2, MUTED, CARDLN, w=2.7)
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, ix(xx - 0.05), iy(5.43), ix(0.3), iy(0.26))
ar.fill.solid(); ar.fill.fore_color.rgb = TERRA; ar.line.fill.background(); ar.shadow.inherit = False
c = rect(s, xx + 0.4, 5.35, 3.1, 0.42, fill=DARK)
center_text(c, "TreeBagger Random Forest", MONO, 12.5, CREAM)
footer(s, 13)


# ============================ 14 — FEATURE DEEP-DIVE ============================
s = slide(CREAM2)
eyebrow(s, "Why Forensic Features Work")
heading(s, "The fingerprints generators leave")
cells = [("Frequency tells the truth", "Diffusion & GANs build images by upsampling, leaving periodic grid artifacts in the Fourier spectrum — invisible to the eye, obvious in the FFT."),
         ("No sensor, no noise", "Real cameras imprint a unique PRNU noise fingerprint. Synthetic images lack this physical trace entirely."),
         ("Texture & statistics", "LBP and GLCM capture micro-texture regularities that differ subtly between rendered and captured surfaces."),
         ("Compression history", "ELA exposes inconsistent JPEG error levels across a manipulated or synthesised image.")]
pos = [(0.85, 1.95), (6.95, 1.95), (0.85, 4.05), (6.95, 4.05)]
for (h_, body), (x, y) in zip(cells, pos):
    card(s, x, y, 5.6, 1.9, h_, [body], accent=TERRA, head_size=21, body_size=14.5)
textbox(s, 0.85, 6.25, 11.7, 0.4,
        [[{"text": "Quantified on the next slides — FFT alone is remarkably decisive.",
           "font": MONO, "size": 13, "color": MUTED2}]], align=PP_ALIGN.CENTER)


# ============================ 15 — PIPELINE 3 ============================
s = slide()
eyebrow(s, "Pipeline 3  ·  Fusion")
heading(s, "Hybrid: learned + engineered")
boxes = [("DEEP EMBEDDING", "2048-d", "ResNet-50 avg_pool", WHITE, INK, TERRA),
         ("HANDCRAFTED", "159-d", "FFT·PRNU·LBP·GLCM·ELA", WHITE, INK, TERRA),
         ("FUSED VECTOR", "2207-d", "→ Random Forest", DARK, CREAM, PEACH)]
xs = [0.95, 5.1, 9.25]
for (tag, big, sub, fill, fg, acc), x in zip(boxes, xs):
    rect(s, x, 2.15, 3.1, 1.9, fill=fill, line=(DARK if fill == DARK else CARDLN))
    textbox(s, x, 2.35, 3.1, 0.3, [[{"text": tag, "font": MONO, "size": 11.5, "color": (RGBColor(0x9A, 0x8F, 0x7E) if fill == DARK else MUTED2), "bold": True}]], align=PP_ALIGN.CENTER)
    textbox(s, x, 2.7, 3.1, 0.7, [[{"text": big, "font": SERIF, "size": 38, "color": acc, "bold": True}]], align=PP_ALIGN.CENTER)
    textbox(s, x, 3.5, 3.1, 0.4, [[{"text": sub, "size": 13, "color": (DARKTX if fill == DARK else MUTED)}]], align=PP_ALIGN.CENTER)
textbox(s, 4.1, 2.75, 0.9, 0.6, [[{"text": "+", "font": SERIF, "size": 34, "color": INK, "bold": True}]], align=PP_ALIGN.CENTER)
textbox(s, 8.25, 2.75, 0.9, 0.6, [[{"text": "→", "font": SERIF, "size": 30, "color": INK, "bold": True}]], align=PP_ALIGN.CENTER)
card(s, 0.95, 4.5, 5.55, 1.5, "Complementary evidence",
     ["Learned semantics + physical forensic cues, decided together."], head_size=20, body_size=15, fill=CREAM2)
card(s, 6.9, 4.5, 5.55, 1.5, "Cheap at inference",
     ["A forest over features is far lighter than a full CNN forward pass."], head_size=20, body_size=15, fill=CREAM2)
footer(s, 15)


# ============================ 16 — TRAINING SETUP ============================
s = slide()
eyebrow(s, "Training Setup")
heading(s, "Configuration & hyperparameters")
params = [("OPTIMIZER", "Adam"), ("LEARNING RATE", "1e-4"), ("MAX EPOCHS", "5"),
          ("MINI-BATCH", "16"), ("INPUT SIZE", "224³"), ("RF TREES (TUNED)", "50–300")]
x0, y0 = 0.85, 1.95
cw, chh = 3.74, 1.45
for i, (tag, val) in enumerate(params):
    x = x0 + (i % 3) * (cw + 0.2)
    y = y0 + (i // 3) * (chh + 0.2)
    rect(s, x, y, cw, chh, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.3, y + 0.25, cw - 0.6, 0.3, [[{"text": tag, "font": MONO, "size": 12, "color": MUTED2, "bold": True}]])
    textbox(s, x + 0.3, y + 0.6, cw - 0.6, 0.7, [[{"text": val, "font": SERIF, "size": 34, "color": INK, "bold": True}]])
xx = 0.85
xx = chip(s, xx, 5.5, "MATLAB R2025b", DARK, CREAM, DARK, w=2.3)
xx = chip(s, xx, 5.5, "NVIDIA RTX 3050 · 6 GB", CREAM2, MUTED, CARDLN, w=3.0)
xx = chip(s, xx, 5.5, "trainnet + imagePretrainedNetwork", CREAM2, MUTED, CARDLN, w=3.8)
footer(s, 16)


# ============================ 17 — METRICS ============================
s = slide()
eyebrow(s, "Evaluation Metrics")
heading(s, "How we measure each model")
mets = [("Accuracy", "Share of all images classified correctly."),
        ("Precision", "When the model says “AI”, how often it is right — controls false alarms."),
        ("Recall", "Of all real fakes, how many the model actually catches."),
        ("F1 score", "Harmonic mean of precision and recall — a single balanced number."),
        ("AUC-ROC", "Ranking quality across every decision threshold — 1.0 is perfect.")]
y = 1.95
for name, body in mets:
    rect(s, 0.85, y, 11.63, 0.86, fill=WHITE, line=CARDLN)
    textbox(s, 1.15, y + 0.22, 2.6, 0.5, [[{"text": name, "font": SERIF, "size": 21, "color": TERRA, "bold": True}]])
    textbox(s, 3.9, y + 0.26, 8.4, 0.5, [[{"text": body, "size": 15.5, "color": MUTED}]])
    y += 0.98
footer(s, 17)


# ============================ 18 — RESULTS COMPARISON ============================
s = slide()
eyebrow(s, "Results  ·  Test Set")
heading(s, "How the three models compare", size=30)
textbox(s, 0.85, 1.7, 6.0, 0.3, [[{"text": "TEST ACCURACY", "font": MONO, "size": 12.5, "color": MUTED2, "bold": True}]])
bar_row(s, 0.85, 2.1, 11.63, "ResNet-50", 99.63, "99.6%", TERRA)
bar_row(s, 0.85, 2.68, 11.63, "Hybrid  ★", 99.59, "99.6%", GREEN)
bar_row(s, 0.85, 3.26, 11.63, "Handcrafted + RF", 75.21, "75.2%", RGBColor(0xC9, 0xA0, 0x6B))
table_simple(s, 0.85, 4.05, 11.63,
             ["MODEL", "PRECISION", "RECALL", "F1", "AUC", "INFER ms/img"],
             [["ResNet-50", "0.998", "0.995", "0.996", "1.000", "6.06"],
              ["Hybrid", "0.996", "0.996", "0.996", "1.000", "0.89"],
              ["Handcrafted + RF", "0.749", "0.759", "0.754", "0.832", "0.23"]],
             col_w=[3.13, 1.7, 1.7, 1.7, 1.7, 1.73], row_h=0.5, fsize=14,
             bold_first_col=True, hi_row=1)
textbox(s, 0.85, 6.35, 11.7, 0.4,
        [[{"text": "Hybrid matches the CNN's accuracy at ~7× faster inference (0.89 vs 6.06 ms).",
           "size": 14, "color": MUTED, "italic": True}]])
footer(s, 18)


# ============================ 19 — ROC ============================
s = slide(CREAM2)
eyebrow(s, "Results  ·  ROC Curves")
heading(s, "Separability across all thresholds", size=29)
imgs = [("ResNet-50", "AUC 1.00", "roc_resnet50.png", INK),
        ("Hybrid", "AUC 1.00", "roc_hybrid.png", GREEN),
        ("Handcrafted", "AUC 0.83", "roc_handcrafted_rf.png", INK)]
x = 0.85
cw = 3.85
for name, auc, fn, col in imgs:
    rect(s, x, 1.75, cw, 4.35, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.22, 1.92, cw - 1.3, 0.4, [[{"text": name, "font": SERIF, "size": 19, "color": col, "bold": True}]])
    textbox(s, x + cw - 1.4, 1.96, 1.2, 0.35, [[{"text": auc, "font": MONO, "size": 13, "color": TERRA}]], align=PP_ALIGN.RIGHT)
    pic_fit(s, os.path.join(RES, fn), x + 0.2, 2.4, cw - 0.4, 3.55)
    x += cw + 0.2
textbox(s, 0.85, 6.35, 11.7, 0.4,
        [[{"text": "The closer a curve hugs the top-left corner, the better the model separates AI from Real.",
           "size": 14, "color": MUTED}]], align=PP_ALIGN.CENTER)


# ============================ 20 — CONFUSION ============================
s = slide(CREAM2)
eyebrow(s, "Results  ·  Confusion Matrices")
heading(s, "Where the errors land", size=29)
imgs = [("ResNet-50", "confusion_resnet50.png", INK),
        ("Hybrid", "confusion_hybrid.png", GREEN),
        ("Handcrafted", "confusion_handcrafted_rf.png", INK)]
x = 0.85
cw = 3.85
for name, fn, col in imgs:
    rect(s, x, 1.75, cw, 4.35, fill=WHITE, line=CARDLN)
    textbox(s, x + 0.22, 1.92, cw - 0.4, 0.4, [[{"text": name, "font": SERIF, "size": 19, "color": col, "bold": True}]])
    pic_fit(s, os.path.join(RES, fn), x + 0.2, 2.4, cw - 0.4, 3.55)
    x += cw + 0.2
textbox(s, 0.85, 6.35, 11.7, 0.4,
        [[{"text": "Strong diagonals = correct predictions. The deep models leave only a thin off-diagonal residue.",
           "size": 14, "color": MUTED}]], align=PP_ALIGN.CENTER)


# ============================ 21 — ABLATION ============================
s = slide()
eyebrow(s, "Ablation Study")
heading(s, "Which forensic cue matters most?", size=30)
textbox(s, 0.85, 1.78, 11.7, 0.6,
        [[{"text": "Each feature group trained alone on a held-out probe set. ", "size": 15.5, "color": MUTED},
          {"text": "Frequency (FFT) is the dominant tell", "size": 15.5, "color": INK, "bold": True},
          {"text": " — near-perfect by itself.", "size": 15.5, "color": MUTED}]], line_spacing=1.15)
rows = [("FFT", 100, "100%", TERRA), ("LBP", 87.5, "87.5%", RGBColor(0xCF, 0x7B, 0x4A)),
        ("PRNU", 75, "75%", RGBColor(0xCF, 0x7B, 0x4A)), ("GLCM", 62.5, "62.5%", RGBColor(0xD2, 0xA0, 0x6A)),
        ("ELA", 50, "50%", RGBColor(0xD2, 0xA0, 0x6A))]
y = 2.6
for label, pct, val, col in rows:
    bar_row(s, 0.85, y, 11.63, label, pct, val, col, label_w=1.5)
    y += 0.56
rect(s, 0.85, y + 0.05, 11.63, 0.012, fill=CARDLN, rounded=False)
bar_row(s, 0.85, y + 0.2, 11.63, "ALL 5", 100, "100%", GREEN, label_w=1.5)
textbox(s, 0.85, 6.45, 11.7, 0.35,
        [[{"text": "Accuracy per feature group, small held-out probe set — indicative of relative signal strength.",
           "font": MONO, "size": 11.5, "color": MUTED2}]])
footer(s, 21)


# ============================ 22 — GRAD-CAM ============================
s = slide()
eyebrow(s, "Explainability")
heading(s, "Grad-CAM: where the model looks", size=30)
rect(s, 0.85, 1.95, 6.4, 4.2, fill=WHITE, line=CARDLN)
pic_fit(s, os.path.join(RES, "gradcam_resnet50.png"), 1.05, 2.15, 6.0, 3.8)
card(s, 7.55, 1.95, 4.93, 1.25, "Heatmap = evidence",
     ["Warm regions are the pixels that pushed the decision toward “AI”."], head_size=19, body_size=14, fill=CREAM2)
card(s, 7.55, 3.35, 4.93, 1.25, "Focus on artifacts",
     ["On synthetic faces the model attends to central features, where traces cluster."], head_size=19, body_size=14, fill=CREAM2)
card(s, 7.55, 4.75, 4.93, 1.4, "Trust, not a black box",
     ["A visual rationale makes the verdict auditable by a human reviewer."], head_size=19, body_size=14, accent=TERRA, fill=RGBColor(0xFB, 0xF3, 0xEE))
footer(s, 22)


# ============================ 23 — SINGLE-IMAGE / WEB APP ============================
s = slide()
eyebrow(s, "Deployment  ·  Single-Image Inference")
heading(s, "All three models vote — in the browser", size=29)
rect(s, 0.85, 1.95, 6.4, 4.2, fill=WHITE, line=CARDLN)
pic_fit(s, os.path.join(RES, "single_image_test.png"), 1.05, 2.15, 6.0, 3.8)
votes = [("ResNet-50", "AI · P 1.00", TERRA), ("Handcrafted + RF", "Real · P 0.48", GREEN),
         ("Hybrid", "AI · P 1.00", TERRA)]
y = 1.95
for name, val, col in votes:
    rect(s, 7.55, y, 4.93, 0.78, fill=WHITE, line=CARDLN)
    textbox(s, 7.8, y + 0.22, 3.0, 0.4, [[{"text": name, "font": SERIF, "size": 18, "color": INK, "bold": True}]])
    textbox(s, 10.3, y + 0.24, 2.0, 0.4, [[{"text": val, "font": MONO, "size": 14, "color": col}]], align=PP_ALIGN.RIGHT)
    y += 0.9
v = rect(s, 7.55, y + 0.05, 4.93, 0.95, fill=DARK)
textbox(s, 7.8, y + 0.2, 2.6, 0.3, [[{"text": "MAJORITY VERDICT", "font": MONO, "size": 12, "color": RGBColor(0x9A, 0x8F, 0x7E), "bold": True}]])
textbox(s, 7.8, y + 0.5, 4.5, 0.4, [[{"text": "AI-GENERATED", "font": SERIF, "size": 22, "color": PEACH, "bold": True}]])
textbox(s, 0.85, 6.25, 11.7, 0.4,
        [[{"text": "Flask front-end → compiled detect.exe (MATLAB Runtime) bundling all three models → verdict, confidence, per-pipeline breakdown.",
           "size": 13, "color": MUTED, "italic": True}]])
footer(s, 23)


# ============================ 24 — CONCLUSION ============================
s = slide()
sidebar(s)
eyebrow(s, "Conclusion & Future Work")
heading(s, "What we learned, what's next")
textbox(s, 0.85, 1.85, 5.6, 0.3, [[{"text": "KEY TAKEAWAYS", "font": MONO, "size": 12.5, "color": GREEN, "bold": True}]])
takes = [("Hybrid wins on balance", "CNN-level 99.6% accuracy at ~7× faster inference.", GREEN),
         ("Frequency is the key cue", "FFT artifacts alone separate AI from real almost perfectly.", INK),
         ("Explainable & deployed", "Grad-CAM rationale plus a working web demo.", INK)]
y = 2.25
for h_, body, col in takes:
    rect(s, 0.85, y, 5.6, 1.1, fill=WHITE, line=CARDLN)
    textbox(s, 1.1, y + 0.18, 5.1, 0.4, [[{"text": h_, "font": SERIF, "size": 18, "color": col, "bold": True}]])
    textbox(s, 1.1, y + 0.62, 5.1, 0.4, [[{"text": body, "size": 13.5, "color": MUTED}]])
    y += 1.22
textbox(s, 6.75, 1.85, 5.6, 0.3, [[{"text": "LIMITATIONS & FUTURE WORK", "font": MONO, "size": 12.5, "color": TERRA, "bold": True}]])
fut = [("Generalise to new generators", "Test against unseen models & post-processing (resize, recompression)."),
       ("Scale & diversify data", "Larger, multi-source corpus for real-world robustness."),
       ("Adversarial resilience", "Harden against attacks designed to evade detection.")]
y = 2.25
for h_, body in fut:
    rect(s, 6.75, y, 5.7, 1.1, fill=RGBColor(0xFB, 0xF3, 0xEE), line=RGBColor(0xF0, 0xD9, 0xCC))
    textbox(s, 7.0, y + 0.18, 5.2, 0.4, [[{"text": h_, "font": SERIF, "size": 18, "color": INK, "bold": True}]])
    textbox(s, 7.0, y + 0.62, 5.2, 0.4, [[{"text": body, "size": 13.5, "color": MUTED}]])
    y += 1.22
rect(s, 0.85, 6.25, 11.63, 0.012, fill=CARDLN, rounded=False)
textbox(s, 0.85, 6.4, 6.0, 0.7, [
    [{"text": "Thank you", "font": SERIF, "size": 26, "color": INK, "bold": True}],
], space_after=2)
textbox(s, 7.0, 6.45, 5.5, 0.7, [
    [{"text": "Akash K R · Jithendra S R", "font": MONO, "size": 12, "color": MUTED}],
    [{"text": "Guide: Prof. Mahadev Prasad M · Hemagangothri, Hassan", "font": MONO, "size": 11, "color": MUTED2}],
], align=PP_ALIGN.RIGHT, space_after=2)


# clean temp crop files
for f in os.listdir(SMP):
    if f.startswith("_tmp_"):
        try:
            os.remove(os.path.join(SMP, f))
        except OSError:
            pass

prs.save(OUT)
print("Saved:", OUT, "| slides:", len(prs.slides._sldIdLst))
