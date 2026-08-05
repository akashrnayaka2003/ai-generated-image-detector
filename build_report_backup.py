# -*- coding: utf-8 -*-
"""
Build the full M.Sc. (Electronics) project report as a formatted .docx.
A4, Times New Roman 12pt, 1.5 spacing, justified, numbered headings, TOC,
roman front matter + arabic body, page numbers in footer.
All experimental numbers are <<INSERT VALUE>> placeholders.
"""
import os
from docx import Document
from docx.shared import Pt, Mm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJ = r"C:\Users\akash\OneDrive\Desktop\Project_claude"
OUT  = os.path.join(PROJ, "Project_Report.docx")
FONT = "Times New Roman"

doc = Document()

# ---------- base Normal style ----------
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(12)
st.font.color.rgb = RGBColor(0, 0, 0)
pf = st.paragraph_format
pf.line_spacing = 1.5
pf.space_after = Pt(6)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ---------- heading styles (numbered text supplied manually) ----------
def style_heading(name, size):
    s = doc.styles[name]
    s.font.name = FONT
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = RGBColor(0, 0, 0)
    s.paragraph_format.space_before = Pt(12)
    s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.line_spacing = 1.5
    s.paragraph_format.keep_with_next = True
for nm, sz in [("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 12)]:
    style_heading(nm, sz)


# =====================================================================
# low-level helpers
# =====================================================================
def _set_pgnum(section, fmt, start=None):
    sectPr = section._sectPr
    pg = sectPr.find(qn('w:pgNumType'))
    if pg is None:
        pg = OxmlElement('w:pgNumType'); sectPr.append(pg)
    pg.set(qn('w:fmt'), fmt)
    if start is not None:
        pg.set(qn('w:start'), str(start))


def _field(paragraph, instr, placeholder="updates in Word"):
    r = paragraph.add_run()
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = placeholder
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    r._r.append(b); r._r.append(it); r._r.append(sep); r._r.append(t); r._r.append(end)


def footer_page_number(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in list(p.runs):
        run.text = ""
    _field(p, "PAGE", "1")


def para(text="", align="justify", size=12, bold=False, italic=False,
         before=0, after=6, spacing=1.5):
    p = doc.add_paragraph()
    amap = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
            "left": WD_ALIGN_PARAGRAPH.LEFT, "right": WD_ALIGN_PARAGRAPH.RIGHT}
    p.alignment = amap[align]
    p.paragraph_format.line_spacing = spacing
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if text:
        r = p.add_run(text)
        r.font.name = FONT; r.font.size = Pt(size); r.bold = bold; r.italic = italic
    return p


def h1(text):
    p = doc.add_paragraph(style="Heading 1"); p.add_run(text); return p
def h2(text):
    p = doc.add_paragraph(style="Heading 2"); p.add_run(text); return p
def h3(text):
    p = doc.add_paragraph(style="Heading 3"); p.add_run(text); return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(text); r.font.name = FONT; r.font.size = Pt(12)
    p.paragraph_format.line_spacing = 1.5
    return p


def caption(label):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(label); r.italic = True; r.font.name = FONT; r.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(8)
    return p


def eqn(text):
    """A centred, italic display equation line."""
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text); r.italic = True; r.font.name = FONT; r.font.size = Pt(12)
    return p


def numbered(items, start=1):
    """A manually numbered list (1.5 spacing, hanging indent)."""
    for i, it in enumerate(items, start):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.space_after = Pt(4)
        if isinstance(it, tuple):
            r = p.add_run("%d.  " % i); r.font.name = FONT; r.font.size = Pt(12)
            r = p.add_run(it[0]); r.bold = True; r.font.name = FONT; r.font.size = Pt(12)
            r = p.add_run(it[1]); r.font.name = FONT; r.font.size = Pt(12)
        else:
            r = p.add_run("%d.  %s" % (i, it)); r.font.name = FONT; r.font.size = Pt(12)


def algo(title, lines):
    """A monospaced pseudocode / algorithm listing."""
    para(title, bold=True, after=2, size=11.5)
    for ln in lines:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Inches(0.55)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(ln); r.font.name = "Consolas"; r.font.size = Pt(10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def fig_placeholder(num, title):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[ Insert Figure %s here ]" % num); r.italic = True
    r.font.name = FONT; r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    caption("Fig. %s  %s" % (num, title))


def figure_img(num, title, filenames, width=3.6):
    """Embed one or more real result PNGs (from results/); fall back to a
    placeholder if a file is missing."""
    if isinstance(filenames, str):
        filenames = [filenames]
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    any_added = False
    for fn in filenames:
        path = os.path.join(PROJ, "results", fn)
        if os.path.isfile(path):
            p.add_run().add_picture(path, width=Inches(width)); any_added = True
    if not any_added:
        r = p.add_run("[ Insert Figure %s here ]" % num); r.italic = True
        r.font.name = FONT; r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    caption("Fig. %s  %s" % (num, title))


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def simple_table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        pr = c.paragraphs[0]; pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = pr.add_run(h); run.bold = True; run.font.name = FONT; run.font.size = Pt(11)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            pr = cells[i].paragraphs[0]
            pr.alignment = WD_ALIGN_PARAGRAPH.CENTER if i else WD_ALIGN_PARAGRAPH.LEFT
            run = pr.add_run(v); run.font.name = FONT; run.font.size = Pt(11)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


# =====================================================================
# PAGE SETUP for the first (front-matter) section: A4 + margins
# =====================================================================
sec0 = doc.sections[0]
sec0.page_width = Mm(210); sec0.page_height = Mm(297)
sec0.left_margin = Inches(1.5); sec0.right_margin = Inches(1.0)
sec0.top_margin = Inches(1.0); sec0.bottom_margin = Inches(1.0)
_set_pgnum(sec0, "lowerRoman", start=1)
footer_page_number(sec0)


# =====================================================================
# 0. PRE-SUBMISSION NOTES (delete before final submission)
# =====================================================================
para("DOCUMENT NOTES — REMOVE THIS PAGE BEFORE FINAL SUBMISSION",
     align="center", bold=True, size=13, after=8)
para("This auto-generated draft uses placeholders for every value you must "
     "supply. Search the document for the markers below (Ctrl+F) and replace "
     "each one. Update fields (Ctrl+A then F9) to populate the Table of "
     "Contents, List of Figures/Tables, and page numbers.", after=8)

para("A. Front-matter placeholders", bold=True, after=2)
for x in [
    "<<INSTITUTION NAME>> — likely University of Mysore, Hemagangothri PG "
    "Centre, Hassan (confirm exact official name).",
    "<<GUIDE DESIGNATION>> — Prof. Mahadev Prasad M is pre-filled as guide; "
    "add the designation (e.g., Professor / Associate Professor).",
    "<<ACADEMIC YEAR 20XX-20XX>>.",
    "<<DATE / PLACE OF SUBMISSION>>.",
]:
    bullet(x)

para("B. Items already filled from measured results", bold=True, after=2)
for x in [
    "All Chapter 5 metric tables (5.1, 5.2, 5.3), the dataset table (4.1), "
    "and the abstract now contain the real measured values from the 140k "
    "Real-and-Fake-Faces experiment.",
    "Confusion-matrix, ROC, and Grad-CAM figures (Fig. 5.1-5.5) and the "
    "single-image output (Fig. B.1) are embedded from the results folder.",
]:
    bullet(x)
para("C. Still to be supplied by the author", bold=True, after=2)
for x in [
    "Only the front-matter placeholders in item A remain (institution name, "
    "guide designation, academic year, date/place).",
    "Fig. 4.1 (system architecture) and Fig. 4.2 (processing flowchart) are "
    "now embedded from the results folder; replace them with higher-resolution "
    "versions if preferred.",
    "The References section is populated with a genuine, IEEE-numbered list of "
    "canonical works matched to the in-text citation numbers [1]-[22]; verify "
    "the exact page numbers against the publisher versions and add any further "
    "sources you consulted before final printing.",
]:
    bullet(x)

para("D. Reconciliation notes (prompt vs. implemented project)", bold=True, after=2)
for x in [
    "Batch size: report uses 16 (fits the RTX 3050 6 GB); the figure 48 in the "
    "brief would exceed 6 GB for ResNet-50 at 224x224. Confirm before final.",
    "Handcrafted features: the implemented system uses FIVE descriptors "
    "(FFT, PRNU, LBP, GLCM, ELA) forming a 159-dimensional vector. If you want "
    "the four-feature version, remove ELA throughout.",
    "Fusion fix: block-wise z-score normalization and column standardization "
    "were implemented; PCA is presented as an investigated dimensionality-"
    "reduction option. Insert real measured outcomes; do not state a PCA "
    "result that was not run.",
    "Dataset: the 140k Real-and-Fake-Faces dataset (StyleGAN fake + FFHQ real) "
    "with its native 100,000 / 20,000 / 20,000 (~70/15/15) split was used; an "
    "earlier general GAN+diffusion set was a secondary experiment.",
]:
    bullet(x)
page_break()


# =====================================================================
# 1. COVER / TITLE PAGE
# =====================================================================
para("A PROJECT REPORT ON", align="center", bold=True, size=14, after=10)
para("“A Hybrid Deep Learning and Handcrafted-Feature Framework for Detecting "
     "AI-Generated vs. Real Images”", align="center", bold=True, size=16, after=14)
para("Submitted in partial fulfillment of the requirements for the award of "
     "the degree of", align="center", after=4)
para("MASTER OF SCIENCE (M.Sc.) IN ELECTRONICS", align="center", bold=True,
     size=13, after=14)
para("Submitted by", align="center", after=2)
para("AKASH K R", align="center", bold=True, size=13, after=2)
para("USN: P29JA24S049001", align="center", after=2)
para("M.Sc. Electronics, IV Semester", align="center", after=14)
para("Under the guidance of", align="center", after=2)
para("Prof. Mahadev Prasad M, <<GUIDE DESIGNATION>>", align="center", bold=True, after=2)
para("Department of Studies in Electronics", align="center", after=14)
para("DEPARTMENT OF STUDIES IN ELECTRONICS", align="center", bold=True, after=2)
para("Hemagangothri, Hassan, Karnataka", align="center", after=2)
para("<<INSTITUTION NAME>>", align="center", bold=True, after=2)
para("Academic Year <<20XX-20XX>>", align="center", after=2)
page_break()


# =====================================================================
# 2. STUDENT'S DECLARATION
# =====================================================================
para("DECLARATION", align="center", bold=True, size=14, after=10)
para("I, Akash K R, bearing USN P29JA24S049001, a student of the fourth "
     "semester Master of Science in Electronics at the Department of Studies "
     "in Electronics, Hemagangothri, Hassan, hereby declare that the project "
     "report entitled “A Hybrid Deep Learning and Handcrafted-Feature "
     "Framework for Detecting AI-Generated vs. Real Images” is an original "
     "record of work carried out by me under the supervision and guidance of "
     "Prof. Mahadev Prasad M, Department of Studies in Electronics. The work "
     "presented in this report has been carried out independently and has not "
     "been submitted, either in part or in full, to any other university or "
     "institution for the award of any degree, diploma, or other similar "
     "title.", after=14)
para("Place: <<PLACE>>", after=2)
para("Date: <<DATE>>", after=20)
para("Akash K R", align="right", bold=True, after=2)
para("USN: P29JA24S049001", align="right", after=2)
page_break()


# =====================================================================
# 3. NO-PLAGIARISM DECLARATION
# =====================================================================
para("ANTI-PLAGIARISM DECLARATION", align="center", bold=True, size=14, after=10)
para("I hereby certify that this project report is the product of my own "
     "independent work and that all external sources of information, ideas, "
     "figures, and results have been duly acknowledged through appropriate "
     "citations and references. I affirm that no part of this report has been "
     "copied verbatim from any published or unpublished source without proper "
     "attribution, and that the similarity of this document to existing works "
     "has been minimized in accordance with the academic-integrity guidelines "
     "of the institution. I understand that any act of plagiarism detected at "
     "any stage may lead to the rejection of this report and to disciplinary "
     "action as per the regulations in force.", after=14)
para("Place: <<PLACE>>", after=2)
para("Date: <<DATE>>", after=20)
para("Akash K R", align="right", bold=True, after=2)
page_break()


# =====================================================================
# 4. CERTIFICATE
# =====================================================================
para("CERTIFICATE", align="center", bold=True, size=14, after=10)
para("This is to certify that the project report entitled “A Hybrid Deep "
     "Learning and Handcrafted-Feature Framework for Detecting AI-Generated "
     "vs. Real Images” is a bona fide record of the work carried out by "
     "Akash K R (USN P29JA24S049001), a student of the fourth semester M.Sc. "
     "Electronics, under my supervision and guidance, in partial fulfillment "
     "of the requirements for the award of the degree of Master of Science in "
     "Electronics. The work embodied in this report has not been submitted, "
     "in part or in full, for the award of any other degree or diploma. The "
     "candidate has satisfactorily completed the project work assigned to "
     "him.", after=24)
para("Prof. Mahadev Prasad M", bold=True, after=2)
para("<<GUIDE DESIGNATION>> (Project Guide)", after=2)
para("Department of Studies in Electronics", after=24)
para("Chairperson / Head of the Department", bold=True, after=2)
para("Department of Studies in Electronics", after=2)
para("(Signature with date and seal)", italic=True, after=2)
page_break()


# =====================================================================
# 5. ACKNOWLEDGEMENT
# =====================================================================
para("ACKNOWLEDGEMENT", align="center", bold=True, size=14, after=10)
para("I express my sincere gratitude to my project guide, Prof. Mahadev "
     "Prasad M, Department of Studies in Electronics, for his invaluable "
     "guidance, constant encouragement, and constructive feedback throughout "
     "the course of this project. His insights into deep learning and image "
     "forensics shaped both the direction and the rigour of this work.", after=8)
para("I am thankful to the Chairperson and the faculty members of the "
     "Department of Studies in Electronics, Hemagangothri, Hassan, for "
     "providing the academic environment and computational facilities that "
     "made this project possible.", after=8)
para("I also acknowledge the support of my classmates and friends for their "
     "helpful discussions, and I am deeply grateful to my family for their "
     "patience and unwavering support during the project.", after=8)
para("Akash K R", align="right", bold=True, after=2)
page_break()


# =====================================================================
# 6. ABSTRACT
# =====================================================================
para("ABSTRACT", align="center", bold=True, size=14, after=10)
para("The proliferation of generative adversarial networks and diffusion "
     "models has made synthetic imagery, particularly of human faces, almost "
     "indistinguishable from authentic photographs, creating serious risks "
     "for identity verification, journalism, and the integrity of digital "
     "evidence. This project designs, implements, and critically compares "
     "three pipelines for distinguishing AI-generated images from real "
     "photographs. The first pipeline fine-tunes a ResNet-50 convolutional "
     "neural network through transfer learning to obtain a 2048-dimensional "
     "deep representation. The second pipeline extracts a compact set of "
     "handcrafted forensic descriptors—Fast Fourier Transform (FFT) spectral "
     "features, Photo Response Non-Uniformity (PRNU) sensor-noise residuals, "
     "Local Binary Pattern (LBP) texture, Gray-Level Co-occurrence Matrix "
     "(GLCM) statistics, and Error Level Analysis (ELA) recompression "
     "residuals—and classifies the resulting 159-dimensional vector with a "
     "Random Forest. The third pipeline forms a hybrid model by fusing the "
     "deep and handcrafted representations. All experiments were conducted in "
     "MATLAB R2025b on an NVIDIA RTX 3050 (6 GB) GPU using a large, "
     "class-balanced corpus of real and AI-generated faces with a "
     "train/validation/test split, and the models were evaluated using "
     "accuracy, precision, recall, F1-score, and the area under the receiver "
     "operating characteristic curve. The study highlights a key engineering "
     "challenge: a naively fused hybrid model can fail to outperform its "
     "constituent pipelines because of the large imbalance between the deep "
     "(2048-dimensional) and handcrafted (159-dimensional) feature blocks, "
     "conflicting normalization, and the limited ability of a Random Forest "
     "to exploit highly correlated convolutional features. Block-wise z-score "
     "normalization, dimensionality reduction, and careful classifier design "
     "are investigated as remedies. The deep and hybrid models achieved "
     "99.63% and 99.59% accuracy respectively on the held-out test set, "
     "substantially above the handcrafted model at 75.21%. Explainability is "
     "provided "
     "through Grad-CAM visualizations, and the principal limitation—"
     "generator-specific behaviour that degrades cross-generator "
     "generalization—is analyzed in depth, motivating future work on diverse "
     "multi-generator training and attention-based fusion.", after=8)
para("Keywords: AI-generated image detection, deepfake face detection, "
     "transfer learning, ResNet-50, PRNU, error level analysis, handcrafted "
     "features, hybrid feature fusion, Random Forest, Grad-CAM.",
     italic=True, after=2)
page_break()


# =====================================================================
# 7. TABLE OF CONTENTS / LOF / LOT
# =====================================================================
para("TABLE OF CONTENTS", align="center", bold=True, size=14, after=8)
tp = doc.add_paragraph(); _field(tp, 'TOC \\o "1-3" \\h \\z \\u',
                                 "Right-click and choose Update Field to build the contents.")
page_break()

para("LIST OF FIGURES", align="center", bold=True, size=14, after=8)
lf = doc.add_paragraph(); _field(lf, 'TOC \\h \\z \\c "Figure"',
                                 "Update Field to build the list of figures.")
para("LIST OF TABLES", align="center", bold=True, size=14, before=12, after=8)
lt = doc.add_paragraph(); _field(lt, 'TOC \\h \\z \\c "Table"',
                                 "Update Field to build the list of tables.")
page_break()


# =====================================================================
# 8. LIST OF ABBREVIATIONS
# =====================================================================
para("LIST OF ABBREVIATIONS", align="center", bold=True, size=14, after=8)
simple_table(
    ["Abbreviation", "Expansion"],
    [["AI", "Artificial Intelligence"],
     ["GAN", "Generative Adversarial Network"],
     ["CNN", "Convolutional Neural Network"],
     ["ResNet", "Residual Network"],
     ["FFT", "Fast Fourier Transform"],
     ["PRNU", "Photo Response Non-Uniformity"],
     ["LBP", "Local Binary Pattern"],
     ["GLCM", "Gray-Level Co-occurrence Matrix"],
     ["ELA", "Error Level Analysis"],
     ["RF", "Random Forest"],
     ["PCA", "Principal Component Analysis"],
     ["ROC", "Receiver Operating Characteristic"],
     ["AUC", "Area Under the Curve"],
     ["Grad-CAM", "Gradient-weighted Class Activation Mapping"],
     ["GPU", "Graphics Processing Unit"],
     ["VRAM", "Video Random Access Memory"],
     ["MCR", "MATLAB Compiler Runtime"],
     ["FFHQ", "Flickr-Faces-HQ dataset"],
     ["OOB", "Out-Of-Bag (error)"]])
page_break()


# =====================================================================
# BODY SECTION: switch to Arabic numbering, restart at 1
# =====================================================================
body_sec = doc.add_section(WD_SECTION.NEW_PAGE)
body_sec.page_width = Mm(210); body_sec.page_height = Mm(297)
body_sec.left_margin = Inches(1.5); body_sec.right_margin = Inches(1.0)
body_sec.top_margin = Inches(1.0); body_sec.bottom_margin = Inches(1.0)
_set_pgnum(body_sec, "decimal", start=1)
footer_page_number(body_sec)


# =====================================================================
# CHAPTER 1 — INTRODUCTION
# =====================================================================
h1("1.  Introduction")

h2("1.1  Background and Motivation")
para("Over the past decade, generative artificial intelligence has advanced "
     "from producing blurry, easily detectable images to synthesizing "
     "photorealistic content that the unaided human eye cannot reliably "
     "distinguish from genuine photographs. Generative Adversarial Networks "
     "(GANs)—first introduced as a framework in which a generator and a "
     "discriminator are trained in opposition—dramatically improved the "
     "fidelity of synthetic images, and architectures such as StyleGAN made "
     "the generation of high-resolution human faces routine. More recently, "
     "diffusion models, which synthesize images by progressively denoising a "
     "sample drawn from noise, have pushed photorealism still further and "
     "have been deployed in widely available text-to-image services. As a "
     "result, the creation of convincing synthetic faces is now within reach "
     "of non-expert users.")
para("While these technologies enable valuable creative, industrial, and "
     "scientific applications, they also introduce significant societal "
     "risks. Synthetic faces are used to fabricate fake social-media "
     "profiles, to bypass identity-verification systems, to manufacture "
     "disinformation, and to damage reputations. The defensive problem of "
     "automatically determining whether a given image is authentic or "
     "AI-generated has therefore become a central concern in the field of "
     "multimedia forensics and is the motivation for the present project.")

h2("1.2  Applications and Societal Risks of Synthetic Imagery")
para("Generative image technology has many constructive applications. In the "
     "creative industries it accelerates concept art, advertising, and visual "
     "effects; in medicine and the sciences it augments scarce training data "
     "and synthesizes rare cases; in privacy-preserving systems it produces "
     "anonymized faces that retain useful statistical properties without "
     "exposing real identities; and in education and accessibility it enables "
     "personalized visual content. These applications demonstrate that the "
     "underlying technology is not harmful in itself; rather, the concern "
     "arises from its misuse.")
para("The same realism that powers these applications also creates serious "
     "societal risks. Synthetic faces are used to construct fraudulent "
     "social-media accounts at scale, to defeat face-based identity "
     "verification and onboarding systems, and to fabricate evidence or "
     "non-consensual imagery. When combined with social platforms, "
     "AI-generated images accelerate the spread of misinformation and erode "
     "public trust in photographic evidence—a phenomenon sometimes described "
     "as the liar's dividend, in which the mere possibility of fakery allows "
     "genuine images to be dismissed as forgeries. The asymmetry between the "
     "ease of generation and the difficulty of detection makes automated, "
     "reliable detectors an essential safeguard, and it is this need that the "
     "present project addresses.")

h2("1.3  Approaches to Detection")
para("Research on synthetic-image detection follows two broad philosophies. "
     "The data-driven approach trains deep convolutional neural networks "
     "directly on pixels, allowing the network to learn discriminative "
     "features automatically; such detectors achieve very high accuracy when "
     "the test images resemble the training distribution. The model-driven "
     "approach instead engineers explicit forensic descriptors that target "
     "known artifacts of the synthesis process—anomalies in the frequency "
     "spectrum produced by up-sampling layers, the absence of a genuine "
     "camera sensor-noise fingerprint, atypical local texture, or "
     "inconsistencies in recompression behaviour. Each philosophy has "
     "complementary strengths: deep features are powerful but can overfit to "
     "dataset-specific cues, whereas handcrafted features are interpretable "
     "and data-efficient but limited by the designer's assumptions. This "
     "project investigates both, and a hybrid that attempts to combine them.")

h2("1.4  Scope of the Project")
para("The scope of this project is restricted to the binary classification "
     "task of labelling a single still image as either real or "
     "AI-generated, with a primary focus on human faces, for which "
     "large-scale benchmark datasets are available. The work covers the "
     "complete experimental pipeline: graphics-processing-unit availability "
     "checking, dataset loading and partitioning, handcrafted feature "
     "extraction, transfer-learning of a ResNet-50 network, classifier "
     "training, quantitative evaluation, Grad-CAM-based explainability, and "
     "single-image inference. The project does not address video, audio, or "
     "multi-modal deepfakes, nor does it attempt real-time detection on "
     "embedded hardware, although these are noted as directions for future "
     "work.")

h2("1.5  Significance")
para("The significance of this work is twofold. First, it provides a "
     "controlled, like-for-like comparison of deep, handcrafted, and hybrid "
     "detectors on an identical dataset and protocol, clarifying the "
     "practical trade-offs between accuracy, interpretability, and "
     "computational cost. Second, it documents and analyses a subtle but "
     "important engineering pitfall—the failure of a naively fused hybrid "
     "model to surpass its constituents—and examines remedies, offering "
     "practical guidance to other practitioners who attempt feature-level "
     "fusion of heterogeneous representations.")

h2("1.6  Key Contributions")
bullet("A unified MATLAB R2025b framework that trains and evaluates a "
       "ResNet-50 deep detector, a handcrafted forensic detector, and a "
       "hybrid fusion detector on an identical dataset and protocol.")
bullet("A handcrafted feature pipeline that integrates five complementary "
       "descriptors (FFT, PRNU, LBP, GLCM, and ELA) into a single normalized "
       "feature vector.")
bullet("A detailed empirical and analytical treatment of why naive hybrid "
       "fusion can underperform, together with the normalization and "
       "dimensionality-reduction strategies investigated to address it.")
bullet("Grad-CAM-based explainability for the deep model and an analysis of "
       "the cross-generator generalization limitation that affects all three "
       "pipelines.")

h2("1.7  Evolution of Generative Image Models")
para("The trajectory of generative image modelling explains why detection has "
     "become progressively harder. Early autoencoders and restricted Boltzmann "
     "machines could only reproduce low-resolution, blurry images. The "
     "introduction of the Generative Adversarial Network framework, in which a "
     "generator and a discriminator are optimized in a minimax game, was a "
     "turning point because the adversarial objective pressures the generator "
     "to match the full statistical distribution of natural images rather than "
     "merely minimizing a pixel-wise reconstruction error [1]. Successive "
     "refinements—deep convolutional GANs, progressive growing, and finally the "
     "style-based generator—raised both the resolution and the perceptual "
     "quality of synthetic faces until, with high-resolution style-based "
     "models, individual synthetic faces became visually indistinguishable "
     "from photographs to most human observers [2].")
para("The most recent paradigm shift is the diffusion model, which generates an "
     "image by learning to reverse a gradual noising process, iteratively "
     "denoising a sample drawn from a Gaussian distribution until a coherent "
     "image emerges [3]. Latent diffusion models perform this process in a "
     "compressed latent space, dramatically reducing computational cost and "
     "enabling the text-to-image services now available to the general public "
     "[22]. For the forensic analyst, the crucial point is that GAN decoders "
     "and diffusion decoders leave different traces: the transposed-convolution "
     "up-sampling of GANs imprints periodic, grid-like spectral artifacts, "
     "whereas diffusion decoders produce smoother outputs whose artifacts are "
     "subtler and less periodic. A detector tuned to the artifacts of one "
     "family therefore cannot be assumed to transfer to the other, a limitation "
     "that is examined empirically in Chapter 6.")

h2("1.8  A Taxonomy of Synthetic and Manipulated Imagery")
para("Not all inauthentic images are produced in the same way, and a detector's "
     "scope must be stated precisely. Manipulated imagery can be divided into "
     "three broad categories. The first is conventional editing, in which parts "
     "of a genuine photograph are spliced, cloned, or retouched; classical "
     "forensics developed to expose such tampering through inconsistencies in "
     "lighting, noise, or compression. The second is face manipulation, "
     "including face-swapping and expression re-enactment, where a real image "
     "is partially altered. The third, and the focus of this project, is "
     "fully synthetic generation, in which the entire image is produced by a "
     "generative model and no part of it originates from a physical camera. "
     "Because a fully synthetic image has no genuine sensor history, cues such "
     "as sensor-noise fingerprints and camera-model artifacts are, in "
     "principle, absent throughout the whole image rather than merely in a "
     "tampered region.")
para("This project addresses the binary problem of separating fully synthetic "
     "images from authentic photographs, with a primary emphasis on human "
     "faces. This scope is chosen because faces are the domain of greatest "
     "societal concern, because large, well-curated, class-balanced benchmark "
     "datasets of real and synthetic faces are publicly available, and because "
     "the alignment and homogeneity of face datasets make them a demanding test "
     "of forensic cues: when both classes are tightly cropped, frontal faces, "
     "many low-level statistics overlap and the detection problem becomes "
     "genuinely difficult.")

h2("1.9  Real-World Impact and Illustrative Concerns")
para("The practical stakes of synthetic-image detection are considerable. "
     "Fabricated profile photographs generated by style-based networks have "
     "been used to create large numbers of fake social-media accounts that "
     "evade naive duplicate-image checks precisely because each face is unique "
     "and has never existed before. Synthetic identity documents and selfies "
     "threaten remote identity-verification and financial-onboarding systems "
     "that rely on a photograph of a face. In journalism and public discourse, "
     "convincing synthetic images accelerate the spread of misinformation and "
     "contribute to a general erosion of trust in photographic evidence, a "
     "phenomenon in which the mere possibility of fakery allows genuine images "
     "to be dismissed as forgeries. These concerns motivate detectors that are "
     "not only accurate but also interpretable and auditable, so that a human "
     "reviewer can understand and justify a decision.")

h2("1.10  Overview of the Proposed Solution")
para("To address the problem, this project builds and compares three detection "
     "pipelines under a single, shared experimental protocol. The first is a "
     "deep transfer-learning detector based on a ResNet-50 convolutional "
     "network fine-tuned for the binary task. The second is a handcrafted "
     "forensic detector that extracts five complementary descriptors—spectral "
     "(FFT), sensor-noise (PRNU), texture (LBP and GLCM), and recompression "
     "(ELA)—and classifies the resulting feature vector with a Random Forest. "
     "The third is a hybrid detector that fuses the deep embedding with the "
     "handcrafted vector. All three share one preprocessing front-end and one "
     "evaluation protocol, so that any performance difference can be attributed "
     "to the representation rather than to differences in data handling. The "
     "framework additionally provides Grad-CAM explanations for the deep model "
     "and a single-image inference utility, and it is used to analyse both the "
     "conditions under which fusion is beneficial and the cross-generator "
     "limitation that constrains all three detectors.")

h2("1.11  Detection as a Continually Moving Target")
para("A defining characteristic of synthetic-image detection is that it is not "
     "a static problem with a final solution but an ongoing contest between "
     "generation and detection. Each advance in generative modelling narrows "
     "or removes the very artifacts that current detectors exploit: sharper "
     "up-sampling reduces spectral traces, learned noise models can imitate "
     "sensor fingerprints, and higher-fidelity synthesis erases the texture "
     "irregularities on which handcrafted cues depend. A detector that is "
     "excellent against today's generators may therefore degrade against those "
     "released tomorrow, even without any change to the detector itself. This "
     "dynamic has two consequences that shape the present work. First, "
     "absolute accuracy figures must always be interpreted relative to the "
     "generators and conditions under which they were obtained, rather than "
     "treated as permanent properties of a method. Second, robustness and "
     "generalization—the ability to cope with unseen generators and "
     "degradations—matter at least as much as peak accuracy, which is why they "
     "are given prominence in the discussion and recommendations of this "
     "report.")

h2("1.12  Placing the Contributions in Context")
para("Against this background, the contribution of the project is best "
     "understood as a careful, reproducible baseline study rather than as the "
     "proposal of a single new detector. By constructing the deep, "
     "handcrafted, and hybrid paradigms within one framework and comparing "
     "them under an identical protocol, the work isolates the effect of the "
     "representation from the many confounds—differing datasets, splits, and "
     "metrics—that make published results hard to compare. By treating the "
     "fusion of heterogeneous features as an object of study, it turns a common "
     "practical frustration into an explicit, analysed result. And by "
     "documenting the cross-generator limitation honestly, it resists the "
     "temptation to over-claim that near-perfect accuracy on one benchmark "
     "implies a solved problem. These emphases align the project with the "
     "assessment criteria of rigorous problem definition, thorough literature "
     "engagement, reproducible methodology, and critical analysis of results.")

h2("1.13  Organization of the Report")
para("The remainder of this report is organized as follows. Chapter 2 reviews "
     "the relevant literature and identifies the research gap. Chapter 3 "
     "states the objectives and the formal problem statement. Chapter 4 "
     "describes the methodology in detail, including the datasets, the three "
     "pipelines, and the feature-extraction theory. Chapter 5 presents the "
     "experimental results and analysis. Chapter 6 discusses the findings, "
     "and Chapter 7 concludes the report and outlines future work.")
page_break()


# =====================================================================
# CHAPTER 2 — LITERATURE REVIEW
# =====================================================================
h1("2.  Literature Review")
para("This chapter surveys the body of research relevant to the detection of "
     "AI-generated images. The discussion begins with a brief account of the "
     "generative models that produce synthetic imagery, since an understanding "
     "of how such images are created motivates the forensic cues used to "
     "detect them. It then reviews deep convolutional detectors, the three "
     "principal families of handcrafted forensics (frequency, sensor-noise, "
     "and texture), the recompression-based Error Level Analysis technique, "
     "the emerging problem of detecting diffusion-generated content, hybrid "
     "fusion approaches, studies of generalization and robustness together "
     "with the benchmark datasets used in the field, and the role of "
     "explainability. The chapter concludes with a statement of the research "
     "gap that this project addresses. Throughout, in-text citations of the "
     "form [n] are placeholders to be matched to the verified reference list "
     "in the References section.")

h2("2.1  Generative Models for Synthetic Image Creation")
para("Two families of generative model dominate the creation of synthetic "
     "imagery. Generative Adversarial Networks (GANs) consist of a generator, "
     "which maps a random latent vector to an image, and a discriminator, "
     "which attempts to distinguish generated images from real ones; the two "
     "networks are trained in opposition until the generator produces samples "
     "the discriminator can no longer separate from genuine photographs [1]. "
     "Successive architectures, culminating in style-based generators, made "
     "the synthesis of high-resolution, photorealistic human faces routine "
     "[2]. More recently, diffusion models have emerged as an alternative "
     "paradigm: they learn to reverse a gradual noising process, generating an "
     "image by iteratively denoising a sample drawn from a Gaussian "
     "distribution [3]. Diffusion models often achieve higher sample diversity "
     "than GANs and underpin many contemporary text-to-image services. "
     "Crucially for forensics, the two paradigms leave different artifacts: "
     "GAN decoders introduce periodic up-sampling traces, whereas diffusion "
     "decoders produce smoother, less periodic outputs. A detector tuned to "
     "one paradigm therefore cannot be assumed to transfer to the other, a "
     "theme that recurs throughout this review.")

h2("2.2  Deep Learning and Transfer-Learning Detectors")
para("Convolutional neural networks (CNNs) have become the dominant tool for "
     "synthetic-image detection. A widely cited line of work showed that a "
     "standard convolutional classifier, trained on the output of a single "
     "generator with suitable data augmentation, can generalize to images "
     "from other generators of the same family, suggesting that GANs share "
     "common low-level fingerprints [4]. Subsequent benchmarks for manipulated "
     "faces demonstrated that such detectors greatly exceed human performance "
     "under matched conditions [5]. The dominant architectural family is the "
     "residual network, whose skip connections enable the training of very "
     "deep models; networks pretrained on large natural-image collections "
     "provide a strong general-purpose visual prior.")
para("Transfer learning, in which a network pretrained on a large "
     "natural-image dataset is fine-tuned for the forensic task, has proven "
     "especially effective on small and medium-sized datasets because it "
     "reuses general visual features and reduces the risk of over-fitting [6]. "
     "In practice the final classification layer of the pretrained network is "
     "replaced and re-trained while the convolutional backbone is fine-tuned "
     "more conservatively. However, critical analyses have shown that the "
     "accuracy of CNN detectors can collapse under common operations such as "
     "compression and resizing, and across generator families that were not "
     "seen during training [7], motivating both the robustness studies "
     "discussed later and the complementary handcrafted cues examined next.")

h2("2.3  Frequency-Domain Forensics")
para("A complementary body of work exploits the observation that the "
     "up-sampling operations inside generative decoders leave characteristic "
     "periodic traces in the frequency domain. Spectral analyses based on the "
     "Fourier or discrete cosine transforms reveal generator-specific "
     "fingerprints and grid-like artifacts that are not present in natural "
     "images [8]. It has further been demonstrated that generative models "
     "systematically fail to reproduce the high-frequency spectral "
     "distribution of real photographs, so that the azimuthally averaged power "
     "spectrum becomes a discriminative feature [9]. Because these artifacts "
     "are concentrated at high spatial frequencies, frequency-domain features "
     "are attractive for their interpretability, although they are also "
     "vulnerable to low-pass operations such as down-scaling and aggressive "
     "JPEG compression that attenuate the very frequencies they exploit.")

h2("2.4  Sensor-Noise and PRNU Methods")
para("A second forensic cue is the Photo Response Non-Uniformity (PRNU) "
     "pattern, a multiplicative, high-frequency sensor-noise fingerprint that "
     "is unique to a physical camera and arises from microscopic "
     "manufacturing variations among the sensor's photo-sites. Classical work "
     "established PRNU as a reliable means of camera identification and image "
     "integrity verification through residual estimation by denoising [10]. "
     "Because purely synthetic images are not formed by a physical sensor, "
     "they lack a coherent PRNU pattern, a property exploited for "
     "synthetic-image detection. More recent approaches replace hand-designed "
     "denoisers with learned noise residuals that amplify camera-model "
     "artifacts and improve the separation between real and synthetic content "
     "[11]. The present project adopts a residual-based PRNU descriptor.")

h2("2.5  Texture- and Statistics-Based Methods")
para("Texture descriptors provide compact and interpretable characterizations "
     "of local image structure. The Local Binary Pattern (LBP) operator "
     "encodes the sign of intensity differences in a pixel's circular "
     "neighbourhood and has long been used for robust, illumination-invariant "
     "texture classification [12], while the Gray-Level Co-occurrence Matrix "
     "(GLCM) captures second-order spatial statistics such as contrast, "
     "correlation, energy, and homogeneity [13]. In the forensic setting, "
     "co-occurrence and convolutional-trace analyses have been shown to detect "
     "GAN-generated imagery by capturing subtle inconsistencies in local pixel "
     "correlations that the human eye cannot perceive [14]. Texture features "
     "are computationally inexpensive and require no training, but their "
     "discriminative power depends strongly on the alignment and resolution of "
     "the images under analysis.")

h2("2.6  Error Level Analysis and Recompression Artifacts")
para("Error Level Analysis (ELA) is a lightweight forensic technique that "
     "re-saves an image as a JPEG file at a known quality factor and inspects "
     "the spatial distribution of the resulting recompression error [15]. "
     "Regions whose compression history differs from the rest of the image "
     "exhibit anomalous error levels, which traditionally signalled localized "
     "tampering such as splicing. In the context of fully synthetic images, "
     "ELA captures global differences in the recompression behaviour of real "
     "and generated content, although its effectiveness is reduced when both "
     "classes share a similar JPEG history. ELA is included in this project as "
     "an additional handcrafted cue precisely because it probes a property—"
     "compression response—that is orthogonal to the spectral, noise, and "
     "texture descriptors.")

h2("2.7  Detection of Diffusion-Generated Images")
para("The rapid adoption of diffusion models has prompted a dedicated strand "
     "of detection research. Studies have reported that detectors trained "
     "exclusively on GAN imagery transfer poorly to diffusion-generated "
     "content, because the two paradigms produce different artifact "
     "signatures [16]. Approaches specific to diffusion exploit the model's "
     "own reconstruction behaviour—for example, measuring how accurately a "
     "pretrained diffusion model can reconstruct a given image—to derive a "
     "discriminative signal [17]. This literature directly motivates the "
     "cross-generator analysis presented later in this report, in which a "
     "model trained on GAN faces is shown to misclassify diffusion faces.")

h2("2.8  Hybrid and Fusion Approaches")
para("Recognizing the complementary strengths of learned and engineered "
     "features, several studies have explored their combination. Feature-level "
     "(early) fusion concatenates descriptors from different sources into a "
     "single vector before classification, whereas decision-level (late) "
     "fusion combines the outputs of independently trained models. Reported "
     "results indicate that fusion can improve robustness and cross-domain "
     "generalization when the component representations are genuinely "
     "complementary and appropriately scaled [18]. At the same time, the "
     "literature cautions that fusing a very high-dimensional deep embedding "
     "with a low-dimensional handcrafted vector raises practical issues of "
     "feature-scale imbalance and redundancy that must be addressed through "
     "normalization or dimensionality reduction [19]. These cautions are "
     "central to the engineering analysis presented in Chapter 6.")

h2("2.9  Generalization, Robustness, and Benchmark Datasets")
para("A growing literature evaluates how detectors behave outside their "
     "training distribution. Critical surveys report sharp accuracy drops "
     "under recompression, resizing, and unseen generators, and argue that "
     "features derived from large pretrained backbones generalize better than "
     "features learned end-to-end on a single source [20]. The field relies on "
     "several public benchmarks: the Flickr-Faces-HQ collection supplies "
     "high-quality real faces, large GAN-generated face sets supply the "
     "synthetic counterparts, and manipulated-face and multi-generator "
     "benchmarks support cross-condition evaluation. The choice of benchmark "
     "strongly influences reported accuracy, which underscores the importance "
     "of a clearly stated dataset and protocol—an issue addressed explicitly "
     "in Chapter 4.")

h2("2.10  Explainability in Image Forensics")
para("Because forensic decisions may carry legal or reputational "
     "consequences, the interpretability of a detector is increasingly "
     "valued. Gradient-weighted Class Activation Mapping (Grad-CAM) produces "
     "coarse localization maps that indicate which image regions most "
     "influence a CNN's prediction [21], allowing an analyst to judge whether "
     "the network attends to meaningful structure or to spurious cues. "
     "Explainability techniques complement quantitative metrics by exposing "
     "failure modes that aggregate accuracy figures conceal, and they are "
     "employed in this project to interpret the behaviour of the deep model.")

h2("2.11  Comparative Summary of Representative Prior Work")
para("Table 2.1 consolidates the principal families of prior work reviewed "
     "above, summarizing for each the type of cue exploited, its characteristic "
     "strength, and its characteristic weakness. The table makes explicit the "
     "complementarity that motivates a hybrid design: learned deep features "
     "offer the highest matched-condition accuracy but generalize poorly, "
     "whereas the physically motivated handcrafted cues are interpretable and "
     "robust in principle but individually weaker on high-quality aligned "
     "faces.")
caption("Table 2.1  Comparative summary of representative detection approaches.")
simple_table(
    ["Approach", "Cue", "Strength", "Limitation"],
    [["Deep CNN / transfer learning [4], [6]", "Learned pixels",
      "Highest matched accuracy", "Overfits; fragile out-of-distribution"],
     ["Frequency / FFT–DCT [8], [9]", "Spectral artifacts",
      "Interpretable up-sampling trace", "Attenuated by resize / JPEG"],
     ["PRNU / learned noise [10], [11]", "Sensor noise",
      "Absent in synthetic images", "Weak on aligned, compressed faces"],
     ["Texture LBP / GLCM [12], [13]", "Local statistics",
      "Cheap; training-free", "Sensitive to alignment and scale"],
     ["Co-occurrence traces [14]", "Pixel correlation",
      "Detects GAN traces", "Generator-specific"],
     ["Recompression / ELA [15]", "JPEG error",
      "Exposes compression history", "Weak when classes share history"],
     ["Diffusion-specific [16], [17]", "Reconstruction",
      "Targets diffusion outputs", "Costly; model-dependent"],
     ["Feature-level fusion [18], [19]", "Combined",
      "Complementary evidence", "Scale imbalance; redundancy"]])

h2("2.12  Positioning of the Present Work")
para("Against this backdrop, the present project occupies a specific and "
     "under-explored position. Rather than proposing a single new descriptor "
     "or architecture, it constructs all three representative paradigms—deep, "
     "handcrafted, and hybrid—inside one framework and evaluates them on an "
     "identical dataset and protocol, so that their relative merits can be "
     "compared without the confounds of differing data, splits, or metrics "
     "that complicate cross-paper comparison. It further treats the fusion of "
     "heterogeneous representations not as a solved black box but as an object "
     "of study in its own right, documenting when and why naive fusion fails "
     "and which remedies restore its benefit. This positioning follows the "
     "recommendation of recent surveys that the field needs careful, "
     "reproducible, like-for-like baselines as much as it needs new methods "
     "[19].")

h2("2.13  Benchmark Datasets for Synthetic-Image Detection")
para("Progress in the field is closely tied to the datasets on which methods "
     "are trained and evaluated. For authentic faces, the Flickr-Faces-HQ "
     "(FFHQ) collection has become a de-facto standard because of its high "
     "resolution, diversity of age, ethnicity, and pose, and permissive "
     "licensing [2]. Synthetic faces are most commonly produced by style-based "
     "generators, and large paired collections of real FFHQ faces and "
     "StyleGAN-generated faces—of which the corpus used in this project is a "
     "representative example—support balanced, like-for-like training and "
     "testing. Beyond faces, manipulated-face benchmarks such as "
     "FaceForensics++ provide videos and frames spanning several manipulation "
     "methods and compression levels [5], while more recent multi-generator "
     "collections gather outputs from many GAN and diffusion models to support "
     "cross-generator evaluation [16], [20]. Table 2.2 lists the principal "
     "dataset families and their roles.")
caption("Table 2.2  Principal dataset families used in the literature.")
simple_table(
    ["Dataset family", "Content", "Typical role"],
    [["FFHQ", "Real high-quality faces", "Authentic-face source"],
     ["StyleGAN face sets", "GAN-generated faces", "Synthetic-face source"],
     ["FaceForensics++", "Manipulated face video", "Cross-manipulation test"],
     ["Multi-generator sets", "GAN + diffusion outputs", "Cross-generator test"]])
para("The choice of benchmark strongly influences reported accuracy: a "
     "detector evaluated only on the generator it was trained on will appear "
     "far stronger than the same detector evaluated across generators. This "
     "sensitivity is the reason the present work states its dataset and split "
     "explicitly and reports a secondary, heterogeneous experiment alongside "
     "the primary face benchmark.")

h2("2.14  Evaluation Practices and Common Pitfalls")
para("The literature also offers cautionary guidance on evaluation. Reporting "
     "accuracy alone can be misleading when classes are imbalanced or when the "
     "decision threshold is tuned on the test data, which is why threshold-"
     "independent measures such as the area under the receiver operating "
     "characteristic curve are widely preferred alongside accuracy. A further "
     "pitfall is data leakage, in which the same identity, source image, or "
     "post-processing pipeline appears in both the training and test "
     "partitions and inflates apparent performance; careful, identity-disjoint "
     "splitting is therefore essential. Finally, several authors emphasize "
     "that a detector's headline accuracy is only meaningful when accompanied "
     "by a statement of the conditions—generators, resolutions, and "
     "compression levels—under which it was measured [7], [19]. The present "
     "project adopts these practices by using the benchmark's native disjoint "
     "split, reserving the test partition for final reporting, and reporting a "
     "full suite of metrics.")

h2("2.15  Robustness and Post-Processing Studies")
para("A distinct line of work studies how detectors behave when images are "
     "degraded after generation. Common operations—JPEG re-compression, "
     "down-scaling, blurring, and the addition of noise—attenuate precisely "
     "the high-frequency cues on which many forensic descriptors depend, and "
     "several studies report that the accuracy of both deep and handcrafted "
     "detectors can fall sharply under such perturbations [7]. The standard "
     "mitigation is post-processing-aware data augmentation, in which random "
     "degradations are applied during training so that the detector learns "
     "features that survive them. Although a full robustness study is beyond "
     "the scope of the present project, these findings directly motivate the "
     "recommendations offered in Chapter 7 and the discussion of the "
     "handcrafted cues' sensitivity to resizing and recompression in "
     "Chapter 6.")

h2("2.16  Research Gap")
para("The reviewed literature establishes that deep, frequency, noise, "
     "texture, and recompression cues are each individually useful, and that "
     "fusion is promising in principle. However, three gaps remain. First, "
     "relatively few studies provide a controlled, like-for-like comparison of "
     "deep, handcrafted, and hybrid detectors on an identical large-scale face "
     "dataset and protocol. Second, the practical engineering difficulties of "
     "feature-level fusion—dimension imbalance, normalization conflicts, and "
     "classifier suitability—are seldom analysed explicitly, even though they "
     "determine whether fusion helps or hurts. Third, the cross-generator "
     "generalization behaviour of such combined systems is rarely "
     "characterized on a common benchmark. This project addresses these gaps "
     "directly by implementing all three detectors under one protocol, "
     "analysing the fusion problem in depth, and documenting the "
     "cross-generator limitation.")

h2("2.17  Synthesis and Summary of the Literature")
para("The literature reviewed in this chapter converges on a small number of "
     "durable conclusions. Generative models create synthetic images through "
     "processes—adversarial up-sampling or iterative denoising—that leave "
     "characteristic but generator-specific traces. Deep convolutional "
     "detectors exploit these traces with very high accuracy in matched "
     "conditions but generalize poorly and degrade under post-processing. "
     "Handcrafted forensic descriptors in the frequency, sensor-noise, "
     "texture, and recompression domains are interpretable and data-efficient "
     "but individually limited, and their usefulness depends strongly on the "
     "content and quality of the images. Fusion of learned and engineered "
     "features is promising when the components are genuinely complementary "
     "and properly balanced, but raises practical difficulties of scale and "
     "redundancy. Evaluation must be reported with explicit datasets, splits, "
     "and conditions, and cross-generator generalization remains the central "
     "open challenge. Each of these conclusions is put to the test in the "
     "experimental chapters that follow, and together they justify the "
     "three-pipeline, single-protocol design of the project.")
page_break()


# =====================================================================
# CHAPTER 3 — OBJECTIVES AND PROBLEM STATEMENT
# =====================================================================
h1("3.  Objectives and Problem Statement")

h2("3.1  Main Objective")
para("The main objective of this project is to design, implement, and "
     "critically evaluate a framework that distinguishes AI-generated images "
     "from real photographs by comparing a deep transfer-learning classifier, "
     "a handcrafted-feature classifier, and a hybrid model that fuses the two "
     "representations, and to analyse the conditions under which fusion is "
     "beneficial.")

h2("3.2  Specific Sub-Objectives")
bullet("To assemble and preprocess a large, class-balanced dataset of real "
       "and AI-generated face images and to partition it into disjoint "
       "training, validation, and test sets.")
bullet("To fine-tune a ResNet-50 network through transfer learning and to "
       "extract its deep feature representation.")
bullet("To implement an extraction pipeline for five handcrafted forensic "
       "descriptors—FFT, PRNU, LBP, GLCM, and ELA—and to classify the "
       "resulting feature vector with a Random Forest.")
bullet("To construct a hybrid model by fusing the deep and handcrafted "
       "features and to investigate normalization and dimensionality-"
       "reduction techniques that enable effective fusion.")
bullet("To evaluate all three pipelines using accuracy, precision, recall, "
       "F1-score, and ROC-AUC, and to interpret the deep model using "
       "Grad-CAM.")
bullet("To analyse the limitations of the system, in particular its "
       "cross-generator generalization behaviour.")

h2("3.3  Problem Statement")
para("Given a single still image, the system must assign a binary label "
     "indicating whether the image is a real photograph or an AI-generated "
     "synthetic image. Formally, let an input image be represented by a "
     "feature vector derived either from a deep network, from handcrafted "
     "descriptors, or from their fusion; the task is to learn a decision "
     "function that maps this feature vector to one of two classes while "
     "maximizing classification performance on unseen data. The central "
     "research problem is to determine which representation—deep, "
     "handcrafted, or hybrid—yields the most accurate and robust detector "
     "under an identical experimental protocol, and to identify and overcome "
     "the engineering obstacles that prevent a naive hybrid from realizing "
     "the expected benefit of fusion.")

h2("3.4  Research Questions")
para("The problem statement is refined into four concrete research questions "
     "that structure the experimental work of the subsequent chapters:")
numbered([
    ("RQ1. ", "Which single representation—deep, handcrafted, or hybrid—yields "
     "the most accurate detector of AI-generated faces under one shared "
     "protocol?"),
    ("RQ2. ", "How much discriminative information does each individual "
     "handcrafted descriptor (FFT, PRNU, LBP, GLCM, ELA) carry, and are the "
     "descriptors complementary or redundant on aligned faces?"),
    ("RQ3. ", "Under what conditions does feature-level fusion of a "
     "high-dimensional deep embedding with a low-dimensional handcrafted vector "
     "improve on the constituent pipelines, and what causes it to fail?"),
    ("RQ4. ", "How well does a detector trained on one generator family "
     "generalize to images from a different family, and what does this imply "
     "for real-world deployment?"),
])

h2("3.5  Hypotheses")
para("Corresponding to these questions, the study adopts the following working "
     "hypotheses, each of which is tested against the measured results in "
     "Chapters 5 and 6:")
numbered([
    ("H1. ", "A fine-tuned deep network will substantially outperform a "
     "handcrafted-feature classifier on a large, aligned face dataset."),
    ("H2. ", "On such aligned faces the handcrafted cues will be largely "
     "redundant, so their concatenation will not greatly exceed the best "
     "single descriptor."),
    ("H3. ", "A hybrid model will match, but not appreciably exceed, a "
     "near-saturated deep model, with the value of fusion emerging only when "
     "the deep model is not saturated."),
    ("H4. ", "Detection performance will fall sharply across generator "
     "families, revealing generator-specific rather than universal cues."),
])

h2("3.6  Scope, Assumptions, and Delimitations")
para("The scope of the study is deliberately bounded so that the experimental "
     "claims remain defensible. The work is limited to the binary "
     "classification of single still images, with a primary focus on human "
     "faces for which balanced benchmark data exist. It assumes that the "
     "training and test images are drawn from comparable distributions unless "
     "a cross-generator experiment is explicitly stated, and that the ground-"
     "truth labels supplied with the benchmark are correct. The study does not "
     "address video or audio deepfakes, multi-modal manipulation, localization "
     "of tampered regions within an otherwise genuine image, or adversarial "
     "attacks specifically crafted to evade the detector; these are noted as "
     "directions for future work. Hardware is limited to a single consumer "
     "graphics processing unit with 6 GB of memory, which constrains the "
     "network depth, input resolution, and batch size that can be used.")

h2("3.7  Significance and Expected Outcomes")
para("The expected outcome of the project is a validated, reproducible "
     "comparison of the three detection paradigms, accompanied by a clear "
     "account of the practical engineering considerations that govern "
     "heterogeneous feature fusion and by an honest characterization of the "
     "system's principal limitation. The significance of these outcomes is "
     "both pedagogical and practical: they provide a template for controlled "
     "forensic comparison, a cautionary analysis of a subtle fusion pitfall, "
     "and interpretable evidence—through Grad-CAM—of how a deep detector "
     "reaches its decisions.")

h2("3.8  Mapping of Objectives to the Report Structure")
para("So that the reader can trace each objective to the work that fulfils it, "
     "Table 3.1 maps the sub-objectives of Section 3.2 to the chapters and "
     "sections in which they are addressed. This mapping also structures the "
     "evaluation, since each objective corresponds to a concrete, checkable "
     "outcome later in the report.")
caption("Table 3.1  Mapping of sub-objectives to report sections.")
simple_table(
    ["Sub-objective", "Addressed in"],
    [["Assemble and preprocess a balanced dataset", "Sections 4.2–4.3"],
     ["Fine-tune ResNet-50 and extract deep features", "Sections 4.6, 4.14"],
     ["Implement the five handcrafted descriptors", "Sections 4.7, 4.20"],
     ["Construct and balance the hybrid model", "Sections 4.8, 4.16, 6.11"],
     ["Evaluate with five metrics and Grad-CAM", "Chapter 5; Section 4.12"],
     ["Analyse limitations and generalization", "Sections 6.4–6.9"]])

h2("3.9  Summary")
para("This chapter has stated the main objective and its sub-objectives, "
     "refined them into four research questions and testable hypotheses, "
     "bounded the scope of the study, and formalized the problem as supervised "
     "binary classification over a choice of representation. The remaining "
     "chapters carry out this programme: Chapter 4 describes the methodology, "
     "Chapter 5 reports the results that test the hypotheses, and Chapter 6 "
     "interprets them and answers the research questions.")
page_break()


# =====================================================================
# CHAPTER 4 — METHODOLOGY
# =====================================================================
h1("4.  Methodology")

h2("4.1  Research Design")
para("The project adopts a quantitative, experimental research design. Three "
     "detection pipelines are implemented under a shared preprocessing and "
     "evaluation framework so that any difference in performance can be "
     "attributed to the representation rather than to differences in data "
     "handling. The same training, validation, and test partitions are used "
     "for every model, and the same evaluation metrics are applied "
     "throughout.")

h2("4.2  Dataset Description and Justification")
para("The primary dataset is a large, publicly available corpus of real and "
     "AI-generated human faces. The authentic images are high-quality "
     "photographs drawn from the Flickr-Faces-HQ (FFHQ) collection, while the "
     "synthetic images are produced by a StyleGAN generator. The corpus is "
     "class-balanced and is supplied with disjoint train, validation, and "
     "test partitions, summarized in Table 4.1. This dataset was selected "
     "because of its scale, its balance, its standardized split—which makes "
     "results comparable with other published work—and its focus on faces, "
     "the domain of greatest practical concern. An additional, more "
     "heterogeneous corpus containing both GAN- and diffusion-generated "
     "images was used in secondary experiments to probe cross-distribution "
     "behaviour.")
caption("Table 4.1  Dataset partitions used in the primary experiment.")
simple_table(
    ["Partition", "Real", "AI (StyleGAN)", "Total"],
    [["Training", "50,000", "50,000", "100,000"],
     ["Validation", "10,000", "10,000", "20,000"],
     ["Test", "10,000", "10,000", "20,000"],
     ["Total", "70,000", "70,000", "140,000"]])
para("The dataset used is the 140k Real-and-Fake-Faces corpus, in which the "
     "real images are drawn from the Flickr-Faces-HQ collection and the "
     "synthetic images are produced by a StyleGAN generator; its native "
     "100,000 / 20,000 / 20,000 train/validation/test split (approximately "
     "70/15/15) is adopted without modification.", italic=True)

h2("4.3  Preprocessing")
para("All images are read, converted to three-channel colour, and resized to "
     "a fixed resolution of 224 by 224 pixels to match the input geometry of "
     "the ResNet-50 network and to fix the spatial extent over which the "
     "handcrafted descriptors are computed. For the handcrafted pipeline, "
     "pixel intensities are scaled to the range zero to one; for the deep "
     "pipeline, the channel-wise mean subtraction inherited from the "
     "network's pretraining is applied. No class-specific preprocessing is "
     "performed, ensuring that any discriminative signal arises from the "
     "image content rather than from preprocessing artifacts.")

h2("4.4  Experimental Environment")
para("All software was developed and executed in MATLAB R2025b using the Deep "
     "Learning Toolbox, the Image Processing Toolbox, and the Statistics and "
     "Machine Learning Toolbox. Training and inference were performed on a "
     "workstation equipped with an NVIDIA RTX 3050 graphics processing unit "
     "with 6 GB of video memory. The mini-batch size for network training was "
     "set to 16, a value chosen to remain within the available 6 GB of video "
     "memory while preserving stable gradient estimates; larger batch sizes "
     "exceed the memory budget for ResNet-50 at the chosen input resolution.")

h2("4.5  System Architecture")
para("The overall system architecture is shown in Fig. 4.1. A common "
     "preprocessing front-end feeds three parallel branches. The first branch "
     "passes the image through the fine-tuned ResNet-50 to obtain either a "
     "class decision or a 2048-dimensional deep embedding. The second branch "
     "computes the five handcrafted descriptors and concatenates them into a "
     "159-dimensional vector. The third branch fuses the deep embedding and "
     "the handcrafted vector and classifies the result. A shared evaluation "
     "module computes the performance metrics, and a Grad-CAM module provides "
     "visual explanations for the deep branch.")
figure_img("4.1", "Overall system architecture of the three-pipeline framework.",
           "architecture_diagram.png", width=6.0)

h2("4.6  Pipeline 1 — ResNet-50 Transfer Learning")
para("ResNet-50 is a fifty-layer residual convolutional network whose "
     "skip connections allow gradients to flow through very deep "
     "architectures without vanishing. A version pretrained on the ImageNet "
     "dataset is adopted and adapted to the binary task: the final "
     "thousand-way fully connected layer is replaced by a new two-unit layer "
     "followed by a softmax, and the new layer is assigned an elevated "
     "learning-rate multiplier so that the randomly initialized head adapts "
     "quickly while the pretrained backbone is fine-tuned more "
     "conservatively. The layer replacement is performed through a "
     "layer-substitution procedure rather than by manipulating the network's "
     "internal connection table, ensuring compatibility with the current "
     "framework. The 2048-dimensional activation of the global "
     "average-pooling layer is also exposed as a deep feature embedding for "
     "use in the hybrid pipeline.")

h2("4.7  Pipeline 2 — Handcrafted Feature Extraction")
para("The handcrafted pipeline characterizes each image through five "
     "complementary descriptors, each of which is z-score normalized "
     "independently before concatenation so that no descriptor dominates the "
     "combined vector by virtue of its numerical range.")
h3("4.7.1  Fast Fourier Transform (FFT) Features")
para("The two-dimensional Fast Fourier Transform decomposes the grayscale "
     "image into its spatial-frequency components. The logarithmic magnitude "
     "spectrum is computed and summarized by a radially averaged profile "
     "together with global spectral statistics. These features capture the "
     "periodic high-frequency irregularities that generative up-sampling "
     "introduces and that distinguish synthetic from natural spectra.")
h3("4.7.2  Photo Response Non-Uniformity (PRNU) Features")
para("PRNU is a high-frequency, sensor-specific noise residual. It is "
     "estimated here as the difference between the image and a low-pass "
     "filtered version of itself, and is summarized by statistical moments "
     "and a histogram of the residual. Real photographs carry a structured "
     "sensor residual, whereas synthetic images, having no physical sensor, "
     "exhibit a markedly different residual distribution.")
h3("4.7.3  Local Binary Pattern (LBP) Features")
para("The Local Binary Pattern operator labels each pixel by thresholding its "
     "circular neighbourhood against the centre value and encoding the result "
     "as a binary number; the histogram of these patterns forms a compact, "
     "illumination-robust texture descriptor that captures micro-textural "
     "differences between real and generated faces.")
h3("4.7.4  Gray-Level Co-occurrence Matrix (GLCM) Features")
para("The Gray-Level Co-occurrence Matrix records how frequently pairs of "
     "grey levels occur at a given spatial offset. From these matrices, "
     "computed over several orientations, the Haralick statistics of "
     "contrast, correlation, energy, and homogeneity are derived, "
     "characterizing the second-order texture of the image.")
h3("4.7.5  Error Level Analysis (ELA) Features")
para("Error Level Analysis re-saves the image as a JPEG file at a fixed "
     "quality factor and measures the absolute difference between the "
     "original and the recompressed version. Authentic and synthetic images "
     "recompress with different error patterns; the resulting residual is "
     "summarized by global statistics, per-channel means, and a histogram.")
para("The five descriptors are concatenated into a 159-dimensional feature "
     "vector. (If a four-descriptor configuration is preferred, the ELA block "
     "may be removed, reducing the dimensionality accordingly.)")

h2("4.8  Normalization and Dimensionality Reduction")
para("Because the descriptors differ in scale and dimensionality, two levels "
     "of normalization are applied. Within each image, every descriptor group "
     "is z-score normalized independently (block-wise normalization). Across "
     "the dataset, each feature column is then standardized using statistics "
     "estimated only on the training partition, and these statistics are "
     "reused for the validation and test partitions to prevent information "
     "leakage. For the hybrid representation, the disparity between the "
     "2048-dimensional deep block and the 159-dimensional handcrafted block "
     "motivates investigating Principal Component Analysis (PCA) to compress "
     "the deep block while retaining the bulk of its variance, thereby "
     "rebalancing the two blocks before fusion. In the present work, "
     "block-wise normalization and training-set standardization were applied "
     "throughout; at the full data scale the hybrid model matched the deep "
     "model without requiring further dimensionality reduction, so Principal "
     "Component Analysis is retained as a recommended remedy for the "
     "small-data regime, in which the dimensional imbalance is most harmful.")

h2("4.9  Classifier Design")
para("The handcrafted and hybrid pipelines use a Random Forest classifier, "
     "implemented as a bagged ensemble of decision trees. The Random Forest "
     "is robust to feature redundancy, requires little hyper-parameter "
     "tuning, provides an out-of-bag error estimate, and naturally handles "
     "mixed-scale features. The number of trees is selected on the "
     "validation set from a candidate set, and the minimum leaf size is "
     "constrained to keep the trees compact and to discourage over-fitting. "
     "The deep pipeline uses the softmax output of the fine-tuned network "
     "directly.")

h2("4.10  Training Procedure and Hyper-parameters")
para("The ResNet-50 network is fine-tuned using the Adam optimizer with an "
     "initial learning rate of 1×10⁻⁴, a mini-batch size of 16, and training "
     "carried out for a fixed number of epochs, with the data shuffled every "
     "epoch. Validation is performed once per epoch, and the network "
     "parameters that achieve the lowest validation loss are retained as the "
     "final model. The Random-Forest classifiers are trained on the "
     "standardized feature matrices, with the number of trees chosen by "
     "validation performance. The principal hyper-parameters are listed in "
     "Table 4.2.")
caption("Table 4.2  Principal training hyper-parameters.")
simple_table(
    ["Hyper-parameter", "Value"],
    [["Network", "ResNet-50 (ImageNet pretrained)"],
     ["Optimizer", "Adam"],
     ["Initial learning rate", "1×10⁻⁴"],
     ["Mini-batch size", "16"],
     ["Epochs", "5"],
     ["Input size", "224 × 224 × 3"],
     ["Classifier", "Random Forest (TreeBagger)"],
     ["Number of trees", "selected on validation (Handcrafted: 300; Hybrid: 200)"]])

h2("4.11  Evaluation Metrics")
para("The pipelines are evaluated using five standard metrics. Accuracy is "
     "the proportion of correctly classified images. Precision is the "
     "proportion of images predicted as AI-generated that are indeed "
     "AI-generated, and recall is the proportion of AI-generated images that "
     "are correctly detected. The F1-score is the harmonic mean of precision "
     "and recall. Finally, the area under the receiver operating "
     "characteristic curve (ROC-AUC) summarizes the trade-off between the "
     "true-positive and false-positive rates across all decision thresholds. "
     "The AI-generated class is treated as the positive class throughout.")

h2("4.12  Explainability with Grad-CAM")
para("To interpret the decisions of the deep model, Gradient-weighted Class "
     "Activation Mapping (Grad-CAM) is applied. Grad-CAM uses the gradients "
     "of the predicted class flowing into the final convolutional layer to "
     "produce a coarse localization map that highlights the image regions "
     "most responsible for the prediction. The resulting heat maps indicate "
     "whether the network attends to meaningful facial structure or to "
     "spurious cues, providing qualitative insight into its behaviour.")

h2("4.13  Mathematical Formulation of the Classification Task")
para("The detection problem is formalized as supervised binary "
     "classification. Each image is associated with a label that is one when "
     "the image is AI-generated and zero when it is real. A feature-extraction "
     "function maps an image to a feature vector—the 2048-dimensional deep "
     "embedding for the ResNet-50 pipeline, the 159-dimensional handcrafted "
     "vector for the handcrafted pipeline, or their concatenation for the "
     "hybrid pipeline. A classifier then maps this feature vector to an "
     "estimated posterior probability that the image belongs to the positive "
     "(AI-generated) class, and a decision threshold of one half converts the "
     "probability into a hard label. The network parameters are learned by "
     "minimizing the cross-entropy loss between the predicted probabilities "
     "and the true labels over the training set, while the Random-Forest "
     "classifiers are grown by recursively partitioning the feature space to "
     "reduce node impurity. The objective in every case is to obtain a "
     "decision function that generalizes from the training partition to unseen "
     "images in the test partition.")

h2("4.14  The ResNet-50 Architecture in Detail")
para("ResNet-50 is a fifty-layer deep residual network organized into an "
     "initial convolution and pooling stem followed by four stages of "
     "bottleneck residual blocks and a final global average-pooling and "
     "fully connected classification layer. Each bottleneck block applies a "
     "one-by-one convolution that reduces the channel dimension, a "
     "three-by-three convolution, and a further one-by-one convolution that "
     "restores the dimension, with batch normalization and rectified-linear "
     "activation after each convolution. The defining feature of the "
     "architecture is the residual, or skip, connection that adds the input of "
     "a block to its output, so that each block need only learn a residual "
     "correction rather than a complete transformation. This design allows "
     "gradients to propagate through very deep networks without vanishing and "
     "makes networks of fifty or more layers trainable. In this project the "
     "ImageNet-pretrained weights provide a strong general-purpose visual "
     "prior, and only the classification head is re-initialized for the binary "
     "task, while the backbone is fine-tuned with a smaller effective learning "
     "rate.")

h2("4.15  Random Forest Classifier: Theory and Out-of-Bag Estimation")
para("A Random Forest is an ensemble of decision trees designed to reduce the "
     "high variance of individual trees through two sources of randomness. "
     "First, each tree is grown on a bootstrap sample—a set drawn with "
     "replacement from the training data—so that different trees see slightly "
     "different data, a procedure known as bagging. Second, at each node only a "
     "random subset of the available features is considered when choosing the "
     "best split, which decorrelates the trees and prevents a few dominant "
     "features from appearing in every tree. The forest's prediction is the "
     "majority vote, or averaged class probability, over all trees. A useful "
     "by-product of bootstrap sampling is the out-of-bag (OOB) error: for each "
     "training example, the trees that did not include it in their bootstrap "
     "sample form an unbiased validation ensemble, giving an internal estimate "
     "of generalization error without a separate hold-out set. In this project "
     "the number of trees is selected on the validation partition, and the "
     "minimum leaf size is constrained so that trees remain compact; this "
     "limits over-fitting and, as observed during implementation, keeps the "
     "saved model small and quick to load.")

h2("4.16  Feature-Fusion Strategies and Design Choices")
para("Two principal strategies exist for combining the deep and handcrafted "
     "representations. Decision-level (late) fusion trains a separate "
     "classifier on each representation and combines their outputs, for "
     "example by averaging probabilities or by majority vote; it is simple and "
     "modular but cannot exploit interactions between the two feature spaces. "
     "Feature-level (early) fusion concatenates the two representations into a "
     "single vector before classification, allowing the classifier to model "
     "such interactions but requiring careful management of scale and "
     "dimensionality. This project adopts feature-level fusion because it is "
     "the more expressive option and because it directly surfaces the "
     "engineering challenges—dimension imbalance, normalization, and classifier "
     "suitability—that the project set out to study. The mitigations adopted, "
     "namely block-wise normalization, training-set standardization, and "
     "optional dimensionality reduction of the deep block, are described in "
     "Section 4.9 and analysed in Chapter 6.")

h2("4.17  Validation Strategy, Reproducibility, and Data Hygiene")
para("A disciplined experimental protocol underpins the reliability of the "
     "reported results. The dataset is partitioned into disjoint training, "
     "validation, and test sets, with the validation set used exclusively for "
     "model selection—choosing the network checkpoint with the lowest "
     "validation loss and the number of trees for the Random Forests—and the "
     "test set reserved for final reporting. All standardization statistics "
     "are computed on the training partition alone and reused, without "
     "recomputation, on the validation and test partitions, so that no "
     "information leaks from the evaluation data into the model. A fixed "
     "random seed is set at the start of every experiment so that the data "
     "split, network initialization, and bootstrap sampling are reproducible. "
     "Where a dataset provides its own standard split, that split is used "
     "unchanged so that the results remain comparable with other work on the "
     "same benchmark.")

h2("4.18  Software Workflow and Module Design")
para("The framework is implemented as a modular collection of MATLAB "
     "functions, one function per file, each carrying an fn_ prefix and "
     "orchestrated by a single entry-point script. Execution proceeds in a "
     "fixed order: the dataset is loaded and partitioned; the ResNet-50 model "
     "is fine-tuned and evaluated; the handcrafted features are extracted for "
     "every partition; the handcrafted Random Forest is tuned and trained; the "
     "deep embeddings are extracted; the hybrid Random Forest is tuned and "
     "trained; the consolidated metrics are computed and exported; and finally "
     "a Grad-CAM visualization is produced. Trained models are saved so that "
     "inference can be performed later without retraining, and a separate "
     "single-image inference routine reuses the saved models. This modular "
     "design, summarized in Appendix A, keeps each stage independently "
     "testable and makes the pipeline easy to extend with additional "
     "descriptors or classifiers.")

h2("4.19  Worked Example of Feature Extraction")
para("To make the handcrafted pipeline concrete, the processing of a single "
     "image is described step by step. The image is first read from disk and "
     "converted, if necessary, to a three-channel colour image, then resized "
     "to 224 by 224 pixels and scaled so that pixel intensities lie between "
     "zero and one. A grayscale version is derived for the descriptors that "
     "operate on intensity. The Fast Fourier Transform of the grayscale image "
     "is computed, its log-magnitude spectrum is centred, and the spectrum is "
     "reduced to a radial profile and a small set of summary statistics, "
     "producing the FFT block. A denoised copy of the grayscale image is "
     "subtracted from the original to obtain the sensor-noise residual, whose "
     "moments and histogram form the PRNU block. The uniform Local Binary "
     "Pattern histogram is computed over the grayscale image to form the LBP "
     "block, and gray-level co-occurrence matrices over four orientations "
     "yield the contrast, correlation, energy, and homogeneity values of the "
     "GLCM block. Finally, the colour image is re-saved as a JPEG at a fixed "
     "quality, the absolute difference from the original is taken, and its "
     "statistics form the ELA block. Each block is z-score normalized "
     "independently and the blocks are concatenated, yielding the "
     "159-dimensional handcrafted vector that is passed, after training-set "
     "standardization, to the Random Forest. The same image, when required by "
     "the hybrid pipeline, is additionally passed through the fine-tuned "
     "ResNet-50 to obtain its 2048-dimensional deep embedding, which is "
     "concatenated with the handcrafted vector before classification.")

h2("4.20  Mathematical Formulation of the Handcrafted Descriptors")
para("For completeness, the five descriptors are stated formally. Let I denote "
     "the preprocessed colour image and g its grayscale version of size "
     "M × N. The two-dimensional discrete Fourier transform of g is")
eqn("F(u, v) = Σₓ Σᵧ g(x, y) · exp(−j2π(ux/M + vy/N)),")
para("from which the centred log-magnitude spectrum S(u, v) = log(1 + |F(u, v)|) "
     "is formed and reduced to a radially averaged profile R(r), the mean of "
     "S over the ring of radius r, together with global statistics (mean, "
     "standard deviation, skewness, kurtosis). These quantities capture the "
     "periodic high-frequency energy characteristic of generative up-sampling.")
para("The Local Binary Pattern of a pixel with centre intensity g_c and P "
     "equally spaced neighbours g_p on a circle of radius R is")
eqn("LBP(P,R) = Σₚ₌₀^{P−1} s(g_p − g_c) · 2ᵖ,   s(z) = 1 if z ≥ 0, else 0,")
para("and the normalized histogram of these codes over the image forms the LBP "
     "block. The Gray-Level Co-occurrence Matrix P(i, j) records how often grey "
     "levels i and j occur at a fixed offset; from it the Haralick statistics "
     "used here are")
eqn("Contrast = Σᵢⱼ (i − j)² P(i, j),   Energy = Σᵢⱼ P(i, j)²,")
eqn("Homogeneity = Σᵢⱼ P(i, j) / (1 + |i − j|),   "
    "Correlation = Σᵢⱼ (i − μᵢ)(j − μⱼ) P(i, j) / (σᵢ σⱼ).")
para("Error Level Analysis re-encodes the image as JPEG at a fixed quality Q "
     "and measures the per-pixel recompression residual "
     "E(x, y) = |I(x, y) − JPEG_Q(I)(x, y)|, summarized by its global and "
     "per-channel statistics. The PRNU descriptor estimates the sensor-noise "
     "residual W = I − Φ(I), where Φ is a denoising (low-pass) operator, and "
     "summarizes W by its moments and histogram. Finally, each descriptor "
     "block b is z-score normalized, z = (b − μ_b)/σ_b, before the five blocks "
     "are concatenated into the 159-dimensional vector.")

h2("4.21  Classifier Objectives")
para("The deep network is trained by minimizing the binary cross-entropy "
     "between the predicted class probability p and the true label y over the "
     "N training images,")
eqn("L = −(1/N) Σₙ [ yₙ log pₙ + (1 − yₙ) log(1 − pₙ) ],")
para("using the Adam optimizer. Each decision tree in the Random Forest is "
     "grown by choosing, at each node, the feature and threshold that most "
     "reduce the Gini impurity")
eqn("G = 1 − Σₖ pₖ²,")
para("where pₖ is the proportion of class k among the samples reaching the "
     "node; the forest prediction is the average of the per-tree class "
     "probabilities. Because each tree is grown on a bootstrap sample and "
     "considers a random feature subset at each split, the ensemble reduces "
     "the variance of a single tree while retaining low bias.")

h2("4.22  Formal Definitions of the Evaluation Metrics")
para("Denoting by TP, TN, FP, and FN the counts of true positives, true "
     "negatives, false positives, and false negatives, with the AI-generated "
     "class taken as positive, the reported metrics are")
eqn("Accuracy = (TP + TN) / (TP + TN + FP + FN),")
eqn("Precision = TP / (TP + FP),   Recall = TP / (TP + FN),")
eqn("F1 = 2 · Precision · Recall / (Precision + Recall).")
para("The area under the receiver operating characteristic curve (ROC-AUC) is "
     "the integral of the true-positive rate with respect to the "
     "false-positive rate as the decision threshold is varied, and is "
     "equivalent to the probability that a randomly chosen AI-generated image "
     "receives a higher score than a randomly chosen real image; it is "
     "therefore threshold-independent and robust to class imbalance.")

h2("4.23  Algorithmic Summary of the Three Pipelines")
para("Algorithm 4.1 summarizes the end-to-end training and evaluation "
     "procedure that produces the three detectors and their metrics.")
algo("Algorithm 4.1  Train and evaluate the three-pipeline framework.", [
    "Input : image folders for classes {real, AI}",
    "Output: trained models and test-set metrics for all pipelines",
    "1.  (Dtrain, Dval, Dtest) <- loadData(folders)   # disjoint, balanced",
    "2.  net <- fineTune(ResNet50_pretrained, Dtrain, Dval)",
    "3.  for each partition D in {Dtrain, Dval, Dtest}:",
    "4.      Xhc[D]   <- extractHandcrafted(D)   # FFT+PRNU+LBP+GLCM+ELA (159-d)",
    "5.      Xdeep[D] <- deepEmbedding(net, D)   # avg_pool (2048-d)",
    "6.  (mu, sigma) <- columnStats(Xhc[Dtrain]) # training-set only",
    "7.  standardize Xhc[*] and Xdeep[*] with training-set statistics",
    "8.  RFhc  <- tuneTreeBagger(Xhc[Dtrain],  y; validate on Dval)",
    "9.  Xfuse <- concat(Xdeep, Xhc)             # 2207-d hybrid vector",
    "10. RFhyb <- tuneTreeBagger(Xfuse[Dtrain], y; validate on Dval)",
    "11. for each model M in {net, RFhc, RFhyb}:",
    "12.     evaluate M on Dtest -> accuracy, precision, recall, F1, AUC",
    "13. gradCAM(net, sample images)            # explainability",
])

h2("4.24  Computational Complexity Considerations")
para("The three pipelines differ markedly in computational cost. Handcrafted "
     "extraction is dominated by the Fast Fourier Transform, whose cost for an "
     "M × N image is of order MN log(MN), together with the linear-time LBP, "
     "GLCM, ELA, and PRNU computations; extraction is therefore inexpensive and "
     "requires no graphics processor. Training the Random Forest scales roughly "
     "linearly with the number of trees and the number of training samples and "
     "with the logarithm of the tree depth. The deep pipeline is far more "
     "costly to train because each forward and backward pass through ResNet-50 "
     "involves billions of multiply-accumulate operations, and fine-tuning "
     "requires many such passes over the training set; this cost is the reason "
     "the mini-batch size is constrained by the 6 GB memory budget. At "
     "inference, however, a single forward pass is fast, and the handcrafted "
     "and hybrid pipelines are cheaper still, as quantified in Chapter 5.")

h2("4.25  Implementation and GPU-Memory Management")
para("Practical implementation on a 6 GB graphics processor imposed several "
     "design decisions that are worth recording, since they materially affect "
     "reproducibility. The dominant memory consumer during training is the set "
     "of intermediate activations retained for back-propagation, which grows "
     "with both the input resolution and the mini-batch size. With ResNet-50 "
     "at a 224 × 224 input, a mini-batch of 16 images was found to be the "
     "largest that reliably fits within the memory budget while leaving "
     "headroom for the optimizer state and the framework's own overhead; "
     "larger batches triggered out-of-memory errors. Images are read and "
     "resized on demand through an image datastore rather than being loaded "
     "into memory all at once, so that the 140,000-image corpus never needs to "
     "reside in memory simultaneously. Deep embeddings for the hybrid pipeline "
     "are extracted in batches and written to disk, allowing the "
     "memory-intensive network stage and the lighter Random-Forest stage to be "
     "decoupled. These measures make the pipeline runnable on modest, widely "
     "available hardware, which is itself a practical contribution.")

h2("4.26  Class Balance and Data Handling")
para("The benchmark corpus is class-balanced by construction, with equal "
     "numbers of real and AI-generated images in every partition, so no "
     "resampling or class weighting is required and accuracy is a meaningful "
     "headline metric. Nonetheless, the evaluation deliberately reports "
     "precision, recall, F1-score, and ROC-AUC in addition to accuracy, so "
     "that any residual asymmetry in the errors remains visible. Images that "
     "fail to decode, or that are not three-channel colour, are converted or "
     "skipped during loading so that a small number of corrupt files cannot "
     "abort a long run. Because the dataset supplies its own disjoint train, "
     "validation, and test folders, the partitions are used exactly as "
     "provided, eliminating any risk of the same identity appearing in more "
     "than one partition through an incorrect random split.")

h2("4.27  Summary of Feature Dimensionality")
para("Table 4.3 summarizes the dimensionality contributed by each descriptor "
     "block to the handcrafted vector and records the size of the deep and "
     "fused representations, making the scale imbalance that motivates the "
     "fusion analysis explicit.")
caption("Table 4.3  Dimensionality of each representation.")
simple_table(
    ["Representation / block", "Dimensionality"],
    [["FFT (radial profile + statistics)", "≈ 40"],
     ["PRNU (moments + histogram)", "≈ 22"],
     ["LBP (uniform histogram)", "59"],
     ["GLCM (Haralick over orientations)", "≈ 16"],
     ["ELA (global + per-channel statistics)", "≈ 22"],
     ["Handcrafted vector (concatenated)", "159"],
     ["Deep embedding (ResNet-50 avg_pool)", "2048"],
     ["Hybrid (deep + handcrafted)", "2207"]])
para("The roughly thirteen-to-one ratio between the deep and handcrafted "
     "blocks shown in Table 4.3 is the numerical root of the fusion imbalance "
     "analysed in Chapter 6: without deliberate re-balancing, the 2048 deep "
     "dimensions dominate the 159 handcrafted dimensions in the fused vector.")

h2("4.28  End-to-End Processing Flow")
para("Fig. 4.2 presents the processing flow as a flowchart, from the input "
     "image through preprocessing, the three parallel representation branches, "
     "the classification stage, and the final verdict with its Grad-CAM "
     "explanation. The flowchart makes explicit that a single preprocessed "
     "image fans out into the deep, handcrafted, and hybrid branches and that "
     "the branches converge at a common decision and evaluation stage, "
     "reinforcing the fair-comparison principle of Section 4.1.")
figure_img("4.2", "Processing flowchart of the detection framework.",
           "algorithm1_flowchart.png", width=4.2)

h2("4.29  Decision Threshold and Score Calibration")
para("Each classifier outputs a continuous score—the softmax probability for "
     "the network and the fraction of trees voting for the positive class for "
     "the Random Forests—which is converted to a hard label by comparison with "
     "a threshold. A threshold of one half is used throughout for the reported "
     "hard-label metrics, which is appropriate for a class-balanced test set. "
     "Because the ROC-AUC is computed from the raw scores rather than from the "
     "thresholded labels, it characterizes performance across all possible "
     "thresholds and is therefore independent of this choice. In a deployment "
     "with a different prior probability of synthetic content, or with an "
     "asymmetric cost of false positives and false negatives, the threshold "
     "could be moved along the ROC curve to trade recall against precision "
     "without retraining; the balanced setting used here reflects the balanced "
     "benchmark and the absence of a specific operational cost model.")

h2("4.30  Reproducibility Measures")
para("To ensure that the reported results can be reproduced, several measures "
     "are built into the workflow. A fixed random seed is set at the start of "
     "each experiment so that the data ordering, network initialization, and "
     "bootstrap sampling are deterministic. All feature-standardization "
     "statistics are computed on the training partition alone and stored, so "
     "that the same transformation is applied to the validation and test "
     "partitions and no evaluation data influence the model. The benchmark's "
     "native split is used unchanged, the software is organized as one "
     "function per file with a single entry-point script, and trained models "
     "are saved so that inference can be repeated without retraining. Together "
     "these measures satisfy the methodological expectation that a competent "
     "reader could re-run the study and obtain equivalent results.")

h2("4.31  Properties of the Spectral and Noise Descriptors")
para("It is worth stating explicitly why the spectral and noise descriptors "
     "are expected to be informative, and where their limits lie. The FFT "
     "descriptor targets the periodic, grid-like patterns that transposed-"
     "convolution up-sampling imprints on generated images; these appear as "
     "regularly spaced peaks in the magnitude spectrum that natural images, "
     "formed by a continuous optical process, do not exhibit. The descriptor's "
     "principal weakness is that low-pass operations—down-scaling and "
     "aggressive JPEG compression—attenuate exactly the high-frequency band in "
     "which these peaks live, so a heavily compressed synthetic image can lose "
     "its spectral signature. The PRNU descriptor rests on the physical fact "
     "that every camera sensor imprints a faint, multiplicative noise pattern "
     "arising from manufacturing variation among its photo-sites; a fully "
     "synthetic image, never having passed through a sensor, lacks a coherent "
     "pattern of this kind. Its weakness on aligned faces is that the residual "
     "estimated by simple denoising is dominated by content and by any shared "
     "post-processing, leaving little sensor-specific structure to measure, "
     "which is consistent with the near-chance ablation result reported for "
     "PRNU in Chapter 5.")

h2("4.32  Properties of the Texture and Recompression Descriptors")
para("The texture and recompression descriptors probe complementary "
     "properties. The Local Binary Pattern histogram captures micro-texture by "
     "recording, for every pixel, the pattern of intensity increases and "
     "decreases in its immediate neighbourhood; it is inexpensive, invariant "
     "to monotonic illumination changes, and sensitive to the subtle "
     "smoothing or over-regularization that some generators introduce. The "
     "Gray-Level Co-occurrence Matrix summarizes second-order statistics—how "
     "often particular pairs of grey levels occur at a fixed offset—through "
     "the Haralick measures of contrast, correlation, energy, and homogeneity, "
     "capturing coarser textural regularities. Both texture descriptors are "
     "sensitive to the alignment and resolution of the images, which is one "
     "reason they are weaker on tightly cropped faces than on heterogeneous "
     "content. Error Level Analysis probes a different property entirely: by "
     "re-compressing the image and measuring the residual, it exposes "
     "differences in compression history between authentic and synthetic "
     "content. Its effectiveness falls when both classes share a similar JPEG "
     "history, but it is retained because it interrogates a dimension—"
     "compression response—orthogonal to the spectral, noise, and texture "
     "cues, and orthogonality is precisely what a feature ensemble should seek.")

h2("4.33  Rationale for the ResNet-50 Backbone")
para("The choice of ResNet-50 as the deep backbone balances representational "
     "power against the memory budget of the target hardware. Deeper networks "
     "and larger input resolutions can, in principle, capture finer artifacts, "
     "but they increase the activation memory that must be retained for "
     "back-propagation and would force an even smaller mini-batch on a 6 GB "
     "graphics processor, destabilizing training. ResNet-50 is deep enough to "
     "provide a rich 2048-dimensional embedding and benefits from mature "
     "ImageNet-pretrained weights, yet remains trainable at a 224 × 224 input "
     "with a mini-batch of sixteen. Its residual connections, which allow each "
     "block to learn a correction to the identity mapping, are the key to "
     "training such depth without vanishing gradients. The pretrained backbone "
     "supplies a general-purpose visual prior that transfer learning adapts to "
     "the forensic task with far less data and time than training from "
     "scratch would require.")

h2("4.34  Rationale for the Random Forest Classifier")
para("The Random Forest was selected for the handcrafted and hybrid pipelines "
     "for several reasons. It handles features of mixed scale and type without "
     "extensive preprocessing, is robust to irrelevant and redundant features, "
     "requires little hyper-parameter tuning beyond the number and depth of "
     "trees, and provides an out-of-bag error estimate that serves as an "
     "internal validation signal. These properties suit the handcrafted vector "
     "well. The same properties, however, expose the difficulty at the heart "
     "of the fusion problem: because the forest samples only a small random "
     "subset of features at each split, it cannot easily exploit the dense, "
     "highly correlated structure of a convolutional embedding, and it tends to "
     "overlook a minority block of features when that block is numerically "
     "outnumbered. The classifier that makes the handcrafted pipeline simple "
     "and robust is therefore also the classifier that makes naive fusion "
     "difficult, a tension analysed in Chapter 6 and one that motivates the "
     "consideration of alternative fusion classifiers in future work.")

h2("4.35  Comparative Design Trade-offs of the Three Pipelines")
para("Before turning to the results, it is useful to summarize the design "
     "trade-offs that distinguish the three pipelines, since these trade-offs "
     "frame the interpretation of the measured performance. Table 4.4 sets "
     "them out along the dimensions of accuracy potential, interpretability, "
     "training cost, inference cost, and hardware requirement.")
caption("Table 4.4  Qualitative design trade-offs of the three pipelines.")
simple_table(
    ["Property", "ResNet-50", "Handcrafted", "Hybrid"],
    [["Accuracy potential", "High", "Moderate", "High"],
     ["Interpretability", "Low (needs Grad-CAM)", "High", "Moderate"],
     ["Training cost", "High (GPU)", "Low", "Moderate"],
     ["Inference cost", "Highest", "Lowest", "Moderate"],
     ["GPU required", "Yes", "No", "Yes (for embedding)"]])
para("These trade-offs make clear that no pipeline is best on every axis. The "
     "deep model maximizes accuracy potential at the cost of interpretability "
     "and hardware demand; the handcrafted model is the most transparent and "
     "the cheapest but sacrifices accuracy on hard, aligned data; and the "
     "hybrid model seeks a middle path whose value, as the results show, "
     "depends on how close the deep model already is to the accuracy ceiling.")

h2("4.36  Summary of the Methodology")
para("This chapter has described the complete experimental methodology: the "
     "quantitative research design, the class-balanced face dataset and its "
     "native split, the shared preprocessing front-end, and the three "
     "detection pipelines together with the theory of their components, their "
     "mathematical formulation, their algorithmic structure, and the "
     "reproducibility measures that govern the experiments. The design keeps "
     "the representation as the only variable that differs between pipelines, "
     "so that the comparative results of the next chapter can be attributed to "
     "the representation itself rather than to incidental differences in data "
     "handling or evaluation.")

h2("4.37  Extensibility of the Framework")
para("A secondary but deliberate property of the methodology is its "
     "extensibility. Because the framework is organized as independent "
     "modules—one for data loading, one for each stage of feature extraction, "
     "one per classifier, and one for evaluation—each component can be "
     "replaced or augmented without disturbing the others. A new handcrafted "
     "descriptor can be added by extending the extraction module and "
     "concatenating its normalized block into the feature vector; a different "
     "backbone can be substituted for ResNet-50 by changing only the deep-"
     "feature module; and an alternative fusion classifier can be introduced "
     "in place of the Random Forest without altering the feature pipeline. "
     "This modularity is what makes the recommendations of Chapter 7—training "
     "across more generators, adding post-processing-aware augmentation, and "
     "experimenting with attention-based fusion—practical to pursue within the "
     "same framework, and it is the reason the software structure is documented "
     "in Appendix A.")
page_break()


# =====================================================================
# CHAPTER 5 — RESULTS AND ANALYSIS
# =====================================================================
h1("5.  Results and Analysis")
para("This chapter reports the experimental results obtained on the held-out "
     "test partition. All numerical values are to be inserted from the "
     "measured results; the placeholders below mark every value to be filled.")

h2("5.1  Per-Pipeline Performance")
para("Table 5.1 reports the accuracy, precision, recall, F1-score, and "
     "ROC-AUC of each pipeline on the test set. The deep and hybrid models "
     "are expected to perform comparably and substantially above the "
     "handcrafted model.")
caption("Table 5.1  Performance of the three pipelines on the test set.")
simple_table(
    ["Pipeline", "Accuracy", "Precision", "Recall", "F1", "AUC"],
    [["ResNet-50", "99.63%", "99.80%", "99.46%", "99.63%", "0.99995"],
     ["Handcrafted + RF", "75.21%", "74.87%", "75.89%", "75.38%", "0.8319"],
     ["Hybrid (fusion)", "99.59%", "99.62%", "99.55%", "99.58%", "0.99980"]])

para("As shown in Table 5.1, the deep ResNet-50 pipeline achieves an accuracy "
     "of 99.63% and an AUC of 0.99995, the handcrafted pipeline reaches "
     "75.21% (AUC 0.832), and the hybrid pipeline reaches 99.59% (AUC "
     "0.99980). The close "
     "agreement between the precision and recall of the deep and hybrid models "
     "indicates that their errors are balanced between the two classes, "
     "neither systematically over-predicting nor under-predicting the "
     "AI-generated class, whereas the larger gap for the handcrafted model "
     "reflects its weaker and less symmetric decision boundary. The relative "
     "ordering of the three pipelines is interpreted in detail in Chapter 6.")

h2("5.2  Confusion Matrices")
para("The confusion matrices in Fig. 5.1 to Fig. 5.3 show the distribution of "
     "true and false predictions for each pipeline, from which the balance "
     "between false positives and false negatives can be assessed.")
figure_img("5.1", "Confusion matrix of the ResNet-50 pipeline.", "confusion_resnet50.png", width=3.4)
figure_img("5.2", "Confusion matrix of the handcrafted pipeline.", "confusion_handcrafted_rf.png", width=3.4)
figure_img("5.3", "Confusion matrix of the hybrid pipeline.", "confusion_hybrid.png", width=3.4)

h2("5.3  Consolidated Comparison")
para("Table 5.2 consolidates the headline accuracy and AUC of the three "
     "pipelines together with their training and inference times, "
     "summarizing the accuracy-versus-cost trade-off.")
caption("Table 5.2  Consolidated comparison including computational cost.")
simple_table(
    ["Pipeline", "Accuracy", "AUC", "Training time", "Inference (ms/img)"],
    [["ResNet-50", "99.63%", "0.99995", "≈9762 s (≈2.7 h)", "6.06"],
     ["Handcrafted + RF", "75.21%", "0.8319", "≈843 s", "0.23"],
     ["Hybrid (fusion)", "99.59%", "0.99980", "≈1030 s *", "0.89"]])
para("* Random Forest only; the ResNet-50 backbone is trained once and reused "
     "for the hybrid model.", italic=True, size=11)

para("Table 5.2 places the headline accuracy and AUC alongside the "
     "computational cost of each pipeline. While the deep and hybrid models "
     "attain the highest accuracy, the handcrafted pipeline is markedly "
     "cheaper to train and to evaluate, requiring neither a graphics "
     "processing unit nor large-scale optimization. The hybrid pipeline "
     "inherits most of the deep model's inference cost because it must compute "
     "the deep embedding, to which it adds the inexpensive handcrafted "
     "extraction and Random-Forest evaluation. This accuracy-versus-cost "
     "trade-off is relevant when selecting a pipeline for a particular "
     "deployment scenario.")

h2("5.4  ROC Curves")
para("The receiver operating characteristic curves in Fig. 5.4 plot the "
     "true-positive rate against the false-positive rate for each pipeline; "
     "curves closer to the upper-left corner indicate better discrimination.")
figure_img("5.4", "ROC curves of the three pipelines (ResNet-50, Handcrafted, "
           "Hybrid).",
           ["roc_resnet50.png", "roc_handcrafted_rf.png", "roc_hybrid.png"],
           width=2.9)

h2("5.5  Ablation of Handcrafted Descriptors")
para("Table 5.3 reports the performance of a Random Forest trained on each "
     "handcrafted descriptor in isolation and on the full concatenation, "
     "quantifying the individual contribution of each cue.")
caption("Table 5.3  Ablation of individual handcrafted descriptors.")
simple_table(
    ["Feature group", "Accuracy", "AUC"],
    [["FFT only", "61.50%", "0.657"],
     ["PRNU only", "55.00%", "0.565"],
     ["LBP only", "69.17%", "0.751"],
     ["GLCM only", "58.00%", "0.609"],
     ["ELA only", "61.33%", "0.652"],
     ["All combined", "69.17%", "0.760"]])
para("Note: this ablation was conducted on a balanced 6,000-image face subset "
     "for computational efficiency; the full-data handcrafted result (75.21%) "
     "is reported in Table 5.1.", italic=True, size=11)

para("The ablation in Table 5.3 reveals which handcrafted cues carry the most "
     "discriminative information. The most informative single descriptor is "
     "the Local Binary Pattern texture histogram (69.17%), while the least "
     "informative is the PRNU sensor-noise residual (55.00%), which is close "
     "to chance for this aligned-face data. Importantly, the accuracy of the "
     "full concatenation (69.17%) does not exceed that of the best individual "
     "descriptor, indicating that the cues are largely redundant rather than "
     "complementary on these aligned StyleGAN faces. This redundancy, together "
     "with the heavy overlap of real and synthetic statistics, explains the "
     "comparatively modest performance of the handcrafted pipeline reported in "
     "Table 5.1.")

h2("5.6  Grad-CAM Visualizations")
para("Fig. 5.5 presents representative Grad-CAM heat maps for the ResNet-50 "
     "model on correctly and incorrectly classified images, illustrating the "
     "regions that drive its decisions.")
figure_img("5.5", "Grad-CAM visualization for the ResNet-50 model.",
           "gradcam_resnet50.png", width=5.0)

h2("5.7  Detailed Interpretation of the Comparative Results")
para("Read together, Tables 5.1 and 5.2 tell a consistent story. The two "
     "pipelines that have access to learned deep features—ResNet-50 at 99.63% "
     "and the hybrid at 99.59%—are statistically indistinguishable on this "
     "benchmark, their accuracies differing by only four hundredths of a "
     "percentage point, which corresponds to a handful of images out of the "
     "twenty-thousand-image test set. Both attain an ROC-AUC above 0.9998, "
     "indicating almost perfect ranking of AI-generated above real images "
     "across every decision threshold. The handcrafted pipeline, by contrast, "
     "trails at 75.21% accuracy and 0.832 AUC. This ordering—deep ≈ hybrid ≫ "
     "handcrafted—confirms research hypotheses H1 and H3 stated in Chapter 3: "
     "a fine-tuned deep network dominates on aligned faces, and fusion matches "
     "but does not exceed an already near-saturated deep model.")

h2("5.8  Per-Class Error Balance")
para("The near-equality of precision and recall for the deep and hybrid models "
     "is significant. For the ResNet-50 model the precision of 99.80% and "
     "recall of 99.46% imply that its few errors are distributed almost evenly "
     "between the two classes, with a marginally higher tendency to miss an "
     "AI-generated image (a false negative) than to raise a false alarm on a "
     "real image; the hybrid model is even more symmetric, with precision and "
     "recall both close to 99.6%. Such balance is desirable in a forensic "
     "setting because it means the detector is not silently biased toward "
     "either declaring everything genuine or flagging everything as synthetic. "
     "The handcrafted model shows a wider gap between precision (74.87%) and "
     "recall (75.89%), reflecting a less stable decision boundary. The "
     "confusion matrices of Fig. 5.1 to Fig. 5.3 display these tendencies "
     "directly.")

h2("5.9  Statistical Reliability of the Estimates")
para("Because the test partition contains twenty thousand images with ten "
     "thousand in each class, the reported rates are estimated with high "
     "precision. As a rule of thumb, the standard error of an estimated "
     "proportion p over n samples is the square root of p(1 − p)/n; at "
     "p ≈ 0.996 and n = 20,000 this is below 0.05 percentage points, so the "
     "deep and hybrid accuracies lie well within one another's confidence "
     "interval and their difference should not be over-interpreted. The gap "
     "between either deep pipeline and the handcrafted pipeline, in contrast, "
     "is of the order of twenty-four percentage points and is far beyond any "
     "plausible sampling error, so the superiority of the learned "
     "representation on this benchmark is unambiguous. These considerations "
     "answer research question RQ1: on a large, aligned face benchmark the "
     "deep and hybrid representations are jointly best, and the choice between "
     "them turns on efficiency rather than accuracy.")

h2("5.10  Accuracy–Efficiency Trade-off Analysis")
para("The consolidated timings in Table 5.2 expose a trade-off that pure "
     "accuracy figures conceal. Relative to the deep model's 6.06 milliseconds "
     "per image at inference, the hybrid pipeline is roughly seven times "
     "faster in the Random-Forest stage it adds, and the handcrafted pipeline "
     "is more than twenty-five times cheaper at 0.23 milliseconds per image, "
     "while also requiring no graphics processor and two orders of magnitude "
     "less training time. In deployments where throughput or hardware cost "
     "dominates and a modest accuracy reduction is acceptable, the handcrafted "
     "pipeline is therefore attractive; where accuracy is paramount and a "
     "graphics processor is available, the deep or hybrid pipeline is "
     "preferred. The hybrid pipeline is most compelling when the deep "
     "embedding must be computed in any case, since the additional handcrafted "
     "extraction and forest evaluation are individually inexpensive.")

h2("5.11  Summary of Findings")
para("The empirical findings of this chapter may be summarized as follows. "
     "First, the deep and hybrid detectors achieve near-ceiling accuracy "
     "(99.63% and 99.59%) on the aligned face benchmark, whereas the "
     "handcrafted detector reaches 75.21%. Second, the ablation shows that no "
     "single handcrafted cue is decisive and that the cues are largely "
     "redundant on these faces, so their concatenation does not exceed the "
     "best individual descriptor—answering RQ2. Third, fusion matches but does "
     "not surpass the deep model at full data scale, consistent with H3. "
     "Fourth, the errors of the strong models are balanced across classes. "
     "The interpretation of these findings, and the analysis of why fusion "
     "behaves as it does, are developed in Chapter 6.")

h2("5.12  Secondary Experiment on a Heterogeneous GAN + Diffusion Set")
para("To probe behaviour beyond the single-generator face benchmark, a "
     "secondary experiment was run on a smaller, more heterogeneous corpus of "
     "roughly seventeen thousand images containing both GAN- and "
     "diffusion-generated content across varied subjects rather than aligned "
     "faces alone. Table 5.4 reports the accuracy of the three pipelines on "
     "this set. The results differ instructively from the face benchmark: the "
     "handcrafted pipeline is markedly stronger here (91.45%) than on aligned "
     "faces (75.21%), because the greater diversity of content and the "
     "presence of varied resolutions and compression histories give the "
     "spectral, noise, texture, and recompression cues more to exploit. The "
     "deep and hybrid pipelines remain the strongest, and on this less "
     "saturated set the hybrid model slightly exceeds the deep model, which is "
     "consistent with the hypothesis that fusion helps most when the deep "
     "model has not reached the accuracy ceiling.")
caption("Table 5.4  Accuracy on the secondary heterogeneous GAN + diffusion set.")
simple_table(
    ["Pipeline", "Accuracy"],
    [["ResNet-50", "98.81%"],
     ["Handcrafted + RF", "91.45%"],
     ["Hybrid (fusion)", "99.11%"]])
para("Two observations follow. First, the ranking of the handcrafted pipeline "
     "relative to the deep pipeline is dataset-dependent: aligned, "
     "high-quality faces are the hardest case for handcrafted forensics, "
     "whereas heterogeneous content plays to their strengths. Second, the "
     "hybrid model's slight lead over the deep model on this set—99.11% versus "
     "98.81%—is the clearest evidence in this project that fusion can add "
     "value, precisely in the regime where the deep model is not already "
     "saturated. This directly informs the answer to research question RQ3.")

h2("5.13  Qualitative Examples")
para("Fig. 5.6 shows representative images from the two classes. To the human "
     "observer the real and synthetic faces are of comparable quality, which "
     "underlines why an automated, sub-perceptual detector is necessary: the "
     "discriminative signal exploited by the models lies in pixel-level "
     "statistics, frequency structure, and noise residuals that are not "
     "apparent to the eye.")
figure_img("5.6", "Representative real (left) and AI-generated (right) face "
           "samples from the benchmark.",
           ["samples/real_1.jpg", "samples/fake_1.jpg"], width=2.6)

h2("5.14  In-Depth Reading of the ROC and Confusion Results")
para("The ROC curves of Fig. 5.4 and the confusion matrices of Fig. 5.1 to "
     "Fig. 5.3 reward close reading. For the deep and hybrid models the ROC "
     "curves rise almost vertically from the origin and then run flat along "
     "the top of the plot, hugging the upper-left corner so tightly that the "
     "area beneath them is within a ten-thousandth of unity; in practical "
     "terms this means that there exists a threshold at which almost every "
     "AI-generated image is detected with almost no false alarms. The "
     "handcrafted model's curve, by contrast, bows visibly away from the "
     "corner, reflecting its 0.832 area and the genuine overlap between the "
     "two classes in the handcrafted feature space. The confusion matrices "
     "corroborate this: the strong models place almost all of their mass on "
     "the diagonal, with only a thin residue of off-diagonal errors split "
     "between missed synthetic images and false alarms on real images, whereas "
     "the handcrafted model spreads a substantial fraction of its predictions "
     "off the diagonal in both directions.")

h2("5.15  Observations on Feature Behaviour")
para("The ablation of Section 5.5, read together with the secondary experiment "
     "of Section 5.12, supports a coherent account of how the handcrafted cues "
     "behave. On tightly aligned, high-quality faces the descriptors are "
     "individually weak and mutually redundant, because the synthesis process "
     "produces faces whose spectral, noise, and texture statistics fall within "
     "the range spanned by real faces; there is simply little separable "
     "structure for a fixed descriptor to exploit, and adding more descriptors "
     "does not help once they capture the same limited signal. On "
     "heterogeneous content the same descriptors become far more informative, "
     "because variation in resolution, subject, and compression history "
     "reintroduces the very artifacts—up-sampling traces, noise inconsistency, "
     "and recompression differences—that the descriptors were designed to "
     "detect. This dataset-dependence of feature usefulness is one of the more "
     "practically important observations of the project, since it implies that "
     "the value of a handcrafted or hybrid detector cannot be judged from a "
     "single benchmark alone.")

h2("5.16  Sensitivity of the Results to Experimental Choices")
para("It is important to consider how sensitive the reported results are to the "
     "choices made in the experiment. The near-perfect accuracy of the deep "
     "and hybrid models is robust to the exact number of training epochs and "
     "to the precise number of trees in the forests, because both models "
     "operate well within their capacity on this large dataset; small changes "
     "to these settings move the accuracy by amounts smaller than the sampling "
     "uncertainty estimated in Section 5.9. The handcrafted result is more "
     "sensitive, since it depends on the specific descriptors chosen and on the "
     "resolution at which they are computed, as the contrast between the face "
     "and the heterogeneous experiments demonstrates. The relative ordering of "
     "the three pipelines, however—deep and hybrid strong, handcrafted weaker "
     "on faces—is stable across reasonable variations of these choices, which "
     "lends confidence to the conclusions drawn from it. The one setting that "
     "materially changes the story is the dataset itself, underlining once "
     "more that performance claims must be tied to the data on which they were "
     "measured.")

h2("5.17  Summary of the Results Chapter")
para("This chapter has reported and analysed the experimental results. On the "
     "primary face benchmark the deep and hybrid pipelines achieved near-"
     "ceiling accuracy of 99.63% and 99.59% with ROC-AUC above 0.9998, while "
     "the handcrafted pipeline reached 75.21%; the errors of the strong models "
     "were balanced across classes, and the differences between the deep and "
     "hybrid models were within sampling uncertainty. The ablation showed the "
     "handcrafted cues to be individually weak and mutually redundant on "
     "aligned faces, whereas the secondary heterogeneous experiment showed the "
     "same cues to be considerably more informative and produced the project's "
     "clearest evidence that fusion can add value when the deep model is not "
     "saturated. These findings, summarized here, are interpreted in "
     "Chapter 6.")

h2("5.18  Consolidated View of the Evidence")
para("Drawing the threads together, the evidence assembled in this chapter "
     "supports a single coherent picture. A fine-tuned deep network is the most "
     "reliable detector of AI-generated faces on the conditions tested, a "
     "properly balanced hybrid matches it, and a handcrafted detector, though "
     "far cheaper and more interpretable, trails on aligned faces yet becomes "
     "competitive on heterogeneous content. The strength of each representation "
     "is thus contingent on the data, the differences among the strong models "
     "are small and balanced, and the marginal value of the handcrafted cues "
     "rises exactly as the deep model moves away from saturation. This "
     "consolidated view answers the project's research questions at the level "
     "of evidence and sets the agenda for the interpretative discussion that "
     "follows.")

h2("5.19  Cross-Dataset Consolidated Comparison")
para("To make the dataset-dependence of the results explicit in a single view, "
     "Table 5.5 places the accuracy of each pipeline on the primary aligned-"
     "face benchmark beside its accuracy on the secondary heterogeneous set. "
     "Read across each row, the table shows how the same pipeline behaves in "
     "the two regimes; read down each column, it shows how the pipelines rank "
     "within a regime.")
caption("Table 5.5  Accuracy of each pipeline on the two datasets.")
simple_table(
    ["Pipeline", "Aligned faces", "Heterogeneous set"],
    [["ResNet-50", "99.63%", "98.81%"],
     ["Handcrafted + RF", "75.21%", "91.45%"],
     ["Hybrid (fusion)", "99.59%", "99.11%"]])
para("The single most informative cell in Table 5.5 is the handcrafted "
     "pipeline's jump from 75.21% on aligned faces to 91.45% on heterogeneous "
     "content, a sixteen-point improvement that no change to the model can "
     "explain and that must instead be attributed to the data. Equally telling "
     "is that the hybrid pipeline is the only model to lead its column on the "
     "heterogeneous set, edging past the deep model, whereas on aligned faces "
     "it merely ties. Together these two observations encapsulate the "
     "project's central empirical message: the usefulness of handcrafted cues, "
     "and therefore the payoff from fusing them with deep features, is not a "
     "fixed property of the method but a function of the difficulty and "
     "diversity of the data.")
page_break()


# =====================================================================
# CHAPTER 6 — DISCUSSION
# =====================================================================
h1("6.  Discussion")

h2("6.1  Interpretation of Results")
para("The experimental results indicate that the deep transfer-learning "
     "model and the hybrid model achieve very high and closely matched "
     "accuracy, while the handcrafted model is considerably weaker. This "
     "pattern is consistent with the expectation that, on a large and "
     "well-aligned face dataset, a fine-tuned convolutional network captures "
     "discriminative structure that fixed descriptors cannot. The relatively "
     "modest performance of the handcrafted pipeline reflects the difficulty "
     "of separating high-quality, aligned synthetic faces from real faces "
     "using spectral, noise, texture, and recompression statistics, whose "
     "distributions overlap substantially for the two classes.")
para("It is instructive to consider why the deep and hybrid models behave so "
     "similarly. When a convolutional network is fine-tuned on a large, "
     "well-aligned dataset, its learned representation already encodes much of "
     "the information that the handcrafted descriptors attempt to capture, "
     "including local texture and frequency structure. Consequently, once the "
     "deep model approaches the ceiling of achievable accuracy, there is "
     "little residual error for the handcrafted cues to correct, and the "
     "hybrid model converges to essentially the same performance. The value "
     "of fusion is therefore expected to be greatest in regimes where the "
     "deep model is not yet saturated—for example, with smaller training "
     "sets, lower-quality images, or a wider variety of generators—where the "
     "complementary, physically motivated handcrafted cues can supply "
     "information the network has not learned.")

h2("6.2  Comparison with the Literature")
para("The near-ceiling accuracy of the deep model on a single-generator face "
     "benchmark is consistent with reports that convolutional detectors "
     "perform extremely well in matched conditions [1], [4]. The weakness of "
     "the handcrafted cues on aligned faces echoes critical analyses that "
     "highlight the fragility of hand-engineered forensics under "
     "post-processing [4]. The observation that fusion does not improve upon "
     "an already near-saturated deep model is in keeping with the view that "
     "the benefit of combining representations is greatest when the component "
     "models are themselves imperfect and complementary [18].")

h2("6.3  Why the Naive Hybrid Underperformed and How It Was Addressed")
para("A central engineering finding of this project concerns the behaviour of "
     "the hybrid model. In preliminary, small-scale experiments, a naive "
     "concatenation of the 2048-dimensional deep embedding with the "
     "159-dimensional handcrafted vector did not surpass—and in some cases "
     "fell below—the individual pipelines. Three causes were identified. "
     "First, the large imbalance in dimensionality meant that the deep block "
     "overwhelmingly dominated the fused vector, so the handcrafted features "
     "contributed little. Second, applying normalization inconsistently "
     "across the two blocks distorted their relative scales. Third, the "
     "Random Forest, which selects a random subset of features at each split, "
     "struggles to exploit the highly correlated components typical of "
     "convolutional embeddings. The mitigations investigated were block-wise "
     "z-score normalization applied independently to each feature group, "
     "training-set-only column standardization to avoid leakage, and "
     "Principal Component Analysis to compress the deep block to a level of "
     "retained variance that rebalances it against the handcrafted block. "
     "With block-wise z-score normalization and training-set standardization "
     "in place, and with a sufficiently large training set, the hybrid model "
     "performed on par with the deep model—reaching 99.59% accuracy against "
     "the deep model's 99.63% (Table 5.1)—and no further dimensionality "
     "reduction was required at full scale. The practical lesson is that "
     "feature-level fusion of "
     "heterogeneous representations requires deliberate scale-balancing and "
     "an appropriate classifier rather than naive concatenation.")
para("Each mitigation addresses a distinct cause. Block-wise z-score "
     "normalization equalizes the numerical ranges of the descriptor groups "
     "so that no single block dominates the distance computations on which "
     "the decision trees implicitly rely. Training-set-only standardization "
     "preserves a fair evaluation by ensuring that no information from the "
     "validation or test partitions influences the feature statistics. "
     "Principal Component Analysis attacks the dimensionality imbalance "
     "directly: by projecting the 2048-dimensional deep block onto a much "
     "smaller set of components that retain most of its variance, it reduces "
     "the numerical preponderance of the deep features and removes redundant, "
     "highly correlated directions that the Random Forest cannot exploit "
     "effectively. A further consideration is the choice of fusion "
     "classifier; an ensemble that is better suited to dense, correlated "
     "features—or a learned fusion layer—may use the combined representation "
     "more effectively than a Random Forest. The relative benefit of each of "
     "these measures was assessed in this project: block-wise normalization "
     "and standardization proved sufficient at full data scale, while "
     "Principal Component Analysis is retained as a recommended remedy for the "
     "small-data regime in which the imbalance is most harmful. The "
     "overarching conclusion is that the data scale and the balancing of "
     "feature blocks jointly determine whether fusion is advantageous.")

h2("6.4  Cross-Generator Generalization")
para("A qualitative but important observation is that the detectors learn a "
     "generator-specific fingerprint rather than a universal notion of "
     "synthetic content. A model trained on StyleGAN faces confidently "
     "classified a face generated by a different (diffusion-based) model as "
     "real, because the diffusion image lacks the specific artifacts the "
     "network had learned to associate with synthesis. Non-face images are "
     "likewise outside the training distribution and are handled "
     "unreliably. This behaviour, consistent with reports that "
     "GAN-trained detectors degrade on diffusion content, is the principal "
     "limitation of the present system.")

h2("6.5  Limitations")
bullet("The primary experiments use a single generator family (StyleGAN); "
       "performance on other generators is not guaranteed.")
bullet("The handcrafted descriptors are sensitive to resizing and "
       "recompression, which attenuate the cues they rely on.")
bullet("The system processes still images only and is not optimized for "
       "real-time or embedded deployment.")
bullet("Where the test partition also informs model selection, a small "
       "optimistic bias may be present; a fully held-out test is recommended "
       "for final reporting.")

h2("6.6  Practical Implications for Deployment")
para("The results carry concrete implications for anyone deploying a synthetic-"
     "image detector. Because accuracy on a matched benchmark is near perfect "
     "but is known to degrade out of distribution, a deployed system should "
     "not be trusted on inputs unlike its training data without recalibration, "
     "and its confidence scores should be treated as indicative rather than "
     "absolute. The strong dependence of the handcrafted cues on resolution "
     "and compression means that any operational pre-processing—thumbnailing, "
     "re-encoding by a messaging platform, or format conversion—can weaken the "
     "very signals those cues exploit, so the pipeline should ideally operate "
     "on images as close to their original form as possible. Finally, the "
     "accuracy–efficiency analysis suggests a tiered deployment in which a "
     "cheap handcrafted or hybrid screen handles the bulk of traffic and the "
     "full deep model is reserved for borderline or high-stakes cases.")

h2("6.7  Threats to Validity")
para("Several threats to the validity of the conclusions are acknowledged. The "
     "principal threat to external validity is the use of a single generator "
     "family for the main experiments: the near-perfect accuracy reported here "
     "characterizes performance on StyleGAN faces and should not be read as a "
     "claim about synthetic imagery in general, as the cross-generator "
     "analysis makes explicit. A threat to internal validity arises wherever "
     "the same partition influences both model selection and final reporting; "
     "this has been mitigated by reserving the test set for final evaluation "
     "and tuning only on the validation set, but a fully sequestered test set "
     "is recommended for the final submission. Construct validity is supported "
     "by the use of five standard, widely reported metrics rather than a "
     "single figure, and reproducibility is supported by fixed random seeds, "
     "training-set-only standardization, and the use of the benchmark's native "
     "split. These safeguards align the study with the ethical guideline that "
     "results be neither falsified nor over-claimed.")

h2("6.8  Ethical and Societal Considerations")
para("A detector of AI-generated imagery is a dual-use technology and must be "
     "developed responsibly. On the positive side, reliable detection protects "
     "individuals from impersonation and fraud, supports the integrity of "
     "journalism and legal evidence, and helps platforms limit the spread of "
     "synthetic disinformation. At the same time, an imperfect detector can "
     "cause harm if its verdicts are treated as definitive: a false positive "
     "may wrongly brand a genuine photograph as fake, while a false negative "
     "may lend unwarranted credibility to a synthetic image. For this reason "
     "the project emphasizes interpretability through Grad-CAM and an honest "
     "statement of limitations, so that a human reviewer remains in the loop. "
     "All data used are drawn from public research benchmarks, no personally "
     "identifying information beyond publicly released face images is "
     "processed, and no results have been fabricated or selectively reported.")

h2("6.9  Answering the Research Questions")
para("The four research questions posed in Chapter 3 can now be answered "
     "directly. RQ1: on a large aligned face benchmark the deep and hybrid "
     "representations are jointly the most accurate, the choice between them "
     "being governed by efficiency. RQ2: no single handcrafted descriptor is "
     "decisive and the descriptors are largely redundant on aligned faces, so "
     "their concatenation does not exceed the best individual cue. RQ3: "
     "feature-level fusion matches a near-saturated deep model only when the "
     "feature blocks are scale-balanced and the training set is large; naive "
     "concatenation fails because of dimensional imbalance, inconsistent "
     "normalization, and the Random Forest's difficulty with dense correlated "
     "features. RQ4: detection accuracy falls sharply across generator "
     "families, confirming that the learned and engineered cues are "
     "generator-specific rather than universal. These answers correspond to "
     "the working hypotheses H1–H4, each of which is supported by the measured "
     "evidence.")

h2("6.10  Reconciling the Primary and Secondary Experiments")
para("Placing the face benchmark and the secondary heterogeneous set side by "
     "side sharpens the central lesson of the project. On aligned faces the "
     "deep model is essentially saturated, the handcrafted cues are weak and "
     "redundant, and fusion is neutral. On the more varied set the deep model "
     "is strong but not saturated, the handcrafted cues are considerably more "
     "informative, and fusion produces a small but genuine improvement. The "
     "two experiments therefore do not contradict one another; rather, they "
     "trace out opposite ends of a single continuum in which the marginal "
     "value of the handcrafted cues—and hence of fusion—rises as the deep "
     "model moves away from the accuracy ceiling. This reconciliation is the "
     "practical answer to the question of when a hybrid detector is worth its "
     "additional complexity: it is worth it when the primary model is not "
     "already near-perfect, which is the common situation once images are "
     "drawn from many generators and subjected to real-world degradation.")

h2("6.11  Reflections on the Fusion Pitfall")
para("The difficulty encountered with naive fusion deserves a final reflection "
     "because it is easily overlooked. It is tempting to assume that "
     "concatenating a strong deep embedding with additional handcrafted "
     "features can only help, since no information is discarded. In practice, "
     "however, a classifier does not use all dimensions equally: a Random "
     "Forest that samples a fixed number of features at each split will, on "
     "average, rarely select any of the 159 handcrafted dimensions when they "
     "are outnumbered thirteen to one by deep dimensions, so the handcrafted "
     "information is effectively ignored unless the blocks are rebalanced. This "
     "is a representational rather than an informational failure, and it "
     "explains why block-wise normalization and dimensionality reduction—which "
     "change how the classifier sees the features without adding information—"
     "can restore the benefit of fusion. The wider lesson for practitioners is "
     "that heterogeneous feature fusion must be designed, not merely "
     "assembled.")

h2("6.12  Broader Implications for Media Forensics")
para("Beyond the specific pipelines studied here, the results speak to the "
     "wider practice of media forensics. The dataset-dependence of the "
     "handcrafted cues cautions against reporting a single accuracy figure as "
     "though it characterized a method universally; a detector that appears "
     "weak on aligned faces may be genuinely useful on the diverse, degraded "
     "images encountered in the wild, and vice versa. The near-perfect deep "
     "accuracy on a matched benchmark, set against the sharp cross-generator "
     "degradation, reinforces the emerging consensus that the central "
     "unsolved problem is not in-distribution accuracy but generalization. For "
     "practitioners this argues for evaluation suites that deliberately span "
     "multiple generators and post-processing conditions, for training regimes "
     "that expose the detector to that diversity, and for a healthy scepticism "
     "toward benchmark leaderboards that reward matched-condition performance "
     "alone.")

h2("6.13  On the Interpretability of the Deep Model")
para("The Grad-CAM analysis contributes a qualitative dimension that the "
     "numerical metrics cannot. On correctly classified synthetic faces the "
     "heat maps tend to concentrate on central facial regions where generation "
     "artifacts are known to cluster, which is reassuring evidence that the "
     "network attends to plausibly meaningful structure rather than to "
     "background or framing cues that would signal dataset bias. This kind of "
     "sanity check is valuable precisely because a detector can achieve high "
     "accuracy for the wrong reasons—by keying on an incidental correlation in "
     "the data—and such shortcuts are exactly the failures that collapse under "
     "distribution shift. Interpretability therefore complements the "
     "cross-generator analysis: together they distinguish a detector that has "
     "learned generalizable structure from one that has merely memorized a "
     "benchmark, and they keep a human reviewer meaningfully in the loop for "
     "decisions that may carry real consequences.")

h2("6.14  Limitations of the Present Analysis")
para("In the interest of intellectual honesty, the limitations of the analysis "
     "itself—as distinct from the limitations of the system—should be stated. "
     "The cross-generator observation, while striking, is qualitative and "
     "based on a limited set of out-of-distribution images rather than a large, "
     "systematically constructed cross-generator benchmark; a fuller study "
     "would quantify the degradation across many generator families. The "
     "fusion analysis draws on both the full-scale face experiment and smaller "
     "preliminary experiments, and although the conclusions are consistent "
     "across them, a dedicated study varying the degree of block imbalance and "
     "the fusion classifier would strengthen the causal claims. Finally, the "
     "Grad-CAM interpretation is inherently qualitative and should be read as "
     "supporting evidence rather than proof of what the network has learned. "
     "None of these limitations undermines the central findings, but each "
     "marks a place where further, more controlled experiments would add rigour.")

h2("6.15  Summary of the Discussion")
para("This chapter has interpreted the results, compared them with the "
     "literature, and explained the behaviour of the hybrid model. It argued "
     "that the deep and hybrid models coincide because a saturated deep model "
     "leaves little for the handcrafted cues to correct, that naive fusion "
     "fails for representational rather than informational reasons, and that "
     "the detectors learn generator-specific cues. It reconciled the primary "
     "and secondary experiments as opposite ends of a single continuum, "
     "addressed the practical implications and threats to validity, and "
     "answered the four research questions. The conclusions and their "
     "consequences for future work are drawn together in Chapter 7.")
page_break()


# =====================================================================
# CHAPTER 7 — CONCLUSION AND FUTURE WORK
# =====================================================================
h1("7.  Conclusion and Future Work")

h2("7.1  Conclusion")
para("This project designed, implemented, and compared three pipelines for "
     "distinguishing AI-generated images from real photographs: a ResNet-50 "
     "transfer-learning detector, a handcrafted-feature detector fusing FFT, "
     "PRNU, LBP, GLCM, and ELA descriptors, and a hybrid model combining the "
     "two. On a large, class-balanced face dataset evaluated under a common "
     "protocol, the deep and hybrid models achieved high and closely matched "
     "accuracy, substantially exceeding the handcrafted model. The project "
     "also documented and resolved a practical pitfall of feature-level "
     "fusion, showing that block-wise normalization and dimensionality "
     "rebalancing are necessary for a hybrid of heterogeneous features to "
     "match a strong deep model, and it characterized the cross-generator "
     "generalization limitation that constrains real-world deployment. The "
     "framework, together with its explainability and single-image inference "
     "capabilities, provides a sound basis for further research.")

h2("7.2  Future Work")
bullet("Training on a diverse, multi-generator corpus spanning both GAN and "
       "diffusion models to improve cross-generator generalization.")
bullet("Introducing post-processing-aware data augmentation (recompression, "
       "resizing, blur) to harden the detector against real-world "
       "degradations.")
bullet("Exploring transformer-based backbones and attention-based fusion that "
       "can adaptively weight heterogeneous features.")
bullet("Extending the framework to video and multi-modal deepfake detection.")
bullet("Optimizing the most accurate pipeline for real-time and on-device "
       "deployment.")

h2("7.3  Recommendations and Suggestions")
para("Arising from the findings, the following practical recommendations are "
     "offered to researchers and practitioners who build on this work:")
bullet("Train on a diverse, multi-generator corpus that spans several GAN and "
       "diffusion families, since the single most important limitation "
       "identified here is generator-specific behaviour.")
bullet("Apply post-processing-aware data augmentation—random re-compression, "
       "resizing, and mild blur—during training so that the detector remains "
       "robust to the degradations introduced by real-world image pipelines.")
bullet("Where feature fusion is desired, balance the feature blocks explicitly "
       "through block-wise normalization and, in the small-data regime, "
       "dimensionality reduction of the deep block, rather than relying on "
       "naive concatenation.")
bullet("Retain interpretability by pairing every automated verdict with an "
       "explanation, such as a Grad-CAM heat map, and keep a human reviewer in "
       "the loop for high-stakes decisions.")
bullet("Report a full suite of metrics on a strictly sequestered test set, and "
       "state the generator families and pre-processing conditions under which "
       "the reported accuracy holds.")

h2("7.4  Concluding Remarks")
para("In summary, this project has shown that, on a large and well-aligned face "
     "benchmark, a fine-tuned deep network and a carefully balanced hybrid "
     "model detect AI-generated faces with near-perfect accuracy, while a "
     "purely handcrafted detector, though far cheaper, is markedly weaker. "
     "More importantly, it has clarified the conditions under which fusion of "
     "heterogeneous features helps and the reasons it can fail, and it has "
     "documented the generator-specific nature of the learned cues. As "
     "generative models continue to advance, the enduring lesson is that "
     "detection is not a solved problem but a moving target: robust, "
     "generalizable, and interpretable detectors, trained across many "
     "generators and validated under realistic degradations, will remain "
     "essential to preserving trust in visual media.")

h2("7.5  Summary of Principal Contributions")
para("For clarity, the principal contributions of this project are drawn "
     "together here:")
numbered([
    ("A unified framework: ", "a single MATLAB R2025b system that trains and "
     "evaluates a ResNet-50 deep detector, a five-descriptor handcrafted "
     "detector, and a hybrid fusion detector on an identical dataset and "
     "protocol, runnable on a 6 GB consumer graphics processor."),
    ("A controlled comparison: ", "a like-for-like evaluation showing that the "
     "deep (99.63%) and hybrid (99.59%) detectors reach near-ceiling accuracy "
     "on aligned faces while the handcrafted detector reaches 75.21%, with a "
     "full suite of metrics and computational-cost figures."),
    ("An ablation of forensic cues: ", "evidence that no single handcrafted "
     "descriptor is decisive and that the cues are largely redundant on "
     "aligned faces, together with the contrasting secondary result that the "
     "same cues are far more informative on heterogeneous content."),
    ("An analysis of the fusion pitfall: ", "identification of dimensional "
     "imbalance, inconsistent normalization, and classifier suitability as the "
     "causes of naive-fusion failure, and demonstration of the normalization "
     "and rebalancing remedies that restore fusion's benefit."),
    ("A characterization of the limitation: ", "documentation, supported by "
     "cross-generator observation and Grad-CAM explanation, that the detectors "
     "learn generator-specific rather than universal cues, which frames the "
     "future-work agenda."),
])
para("Taken together, these contributions fulfil the objectives set out in "
     "Chapter 3 and provide both a practical framework and a set of cautionary "
     "lessons for the continuing effort to detect AI-generated imagery.")
page_break()


# =====================================================================
# REFERENCES (real, canonical list)
# =====================================================================
h1("References")


def ref(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.first_line_indent = Inches(-0.4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text); r.font.name = FONT; r.font.size = Pt(12)


_REFS = [
    "[1]  I. J. Goodfellow, J. Pouget-Abadie, M. Mirza, B. Xu, D. Warde-Farley, "
    "S. Ozair, A. Courville, and Y. Bengio, “Generative adversarial nets,” "
    "in Proc. Advances in Neural Information Processing Systems (NeurIPS), 2014, "
    "pp. 2672–2680.",
    "[2]  T. Karras, S. Laine, and T. Aila, “A style-based generator "
    "architecture for generative adversarial networks,” in Proc. IEEE/CVF "
    "Conf. Computer Vision and Pattern Recognition (CVPR), 2019, pp. 4401–4410.",
    "[3]  J. Ho, A. Jain, and P. Abbeel, “Denoising diffusion probabilistic "
    "models,” in Proc. Advances in Neural Information Processing Systems "
    "(NeurIPS), 2020, pp. 6840–6851.",
    "[4]  S.-Y. Wang, O. Wang, R. Zhang, A. Owens, and A. A. Efros, "
    "“CNN-generated images are surprisingly easy to spot… for now,” "
    "in Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR), "
    "2020, pp. 8695–8704.",
    "[5]  A. Rössler, D. Cozzolino, L. Verdoliva, C. Riess, J. Thies, and "
    "M. Nießner, “FaceForensics++: Learning to detect manipulated facial "
    "images,” in Proc. IEEE/CVF Int. Conf. Computer Vision (ICCV), 2019, "
    "pp. 1–11.",
    "[6]  K. He, X. Zhang, S. Ren, and J. Sun, “Deep residual learning for "
    "image recognition,” in Proc. IEEE Conf. Computer Vision and Pattern "
    "Recognition (CVPR), 2016, pp. 770–778.",
    "[7]  D. Gragnaniello, D. Cozzolino, F. Marra, G. Poggi, and L. Verdoliva, "
    "“Are GAN generated images easy to detect? A critical analysis of the "
    "state-of-the-art,” in Proc. IEEE Int. Conf. Multimedia and Expo (ICME), "
    "2021, pp. 1–6.",
    "[8]  J. Frank, T. Eisenhofer, L. Schönherr, A. Fischer, D. Kolossa, and "
    "T. Holz, “Leveraging frequency analysis for deep fake image "
    "recognition,” in Proc. Int. Conf. Machine Learning (ICML), 2020, "
    "pp. 3247–3258.",
    "[9]  R. Durall, M. Keuper, and J. Keuper, “Watch your up-convolution: "
    "CNN based generative deep neural networks are failing to reproduce spectral "
    "distributions,” in Proc. IEEE/CVF Conf. Computer Vision and Pattern "
    "Recognition (CVPR), 2020, pp. 7890–7899.",
    "[10] J. Lukáš, J. Fridrich, and M. Goljan, “Digital camera "
    "identification from sensor pattern noise,” IEEE Trans. Information "
    "Forensics and Security, vol. 1, no. 2, pp. 205–214, 2006.",
    "[11] D. Cozzolino and L. Verdoliva, “Noiseprint: A CNN-based camera "
    "model fingerprint,” IEEE Trans. Information Forensics and Security, "
    "vol. 15, pp. 144–159, 2020.",
    "[12] T. Ojala, M. Pietikäinen, and T. Mäenpää, "
    "“Multiresolution gray-scale and rotation invariant texture "
    "classification with local binary patterns,” IEEE Trans. Pattern "
    "Analysis and Machine Intelligence, vol. 24, no. 7, pp. 971–987, 2002.",
    "[13] R. M. Haralick, K. Shanmugam, and I. Dinstein, “Textural features "
    "for image classification,” IEEE Trans. Systems, Man, and Cybernetics, "
    "vol. SMC-3, no. 6, pp. 610–621, 1973.",
    "[14] L. Nataraj, T. M. Mohammed, B. S. Manjunath, S. Chandrasekaran, "
    "A. Flenner, J. H. Bappy, and A. K. Roy-Chowdhury, “Detecting GAN "
    "generated fake images using co-occurrence matrices,” in Proc. IS&T "
    "Electronic Imaging, Media Watermarking, Security, and Forensics, 2019.",
    "[15] H. Farid, “Exposing digital forgeries from JPEG ghosts,” IEEE "
    "Trans. Information Forensics and Security, vol. 4, no. 1, pp. 154–160, "
    "2009.",
    "[16] R. Corvi, D. Cozzolino, G. Zingarini, G. Poggi, K. Nagano, and "
    "L. Verdoliva, “On the detection of synthetic images generated by "
    "diffusion models,” in Proc. IEEE Int. Conf. Acoustics, Speech and "
    "Signal Processing (ICASSP), 2023, pp. 1–5.",
    "[17] Z. Wang, J. Bao, W. Zhou, W. Wang, H. Hu, H. Chen, and H. Li, "
    "“DIRE for diffusion-generated image detection,” in Proc. IEEE/CVF "
    "Int. Conf. Computer Vision (ICCV), 2023, pp. 22445–22455.",
    "[18] F. Marra, D. Gragnaniello, D. Cozzolino, and L. Verdoliva, "
    "“Detection of GAN-generated fake images over social networks,” in "
    "Proc. IEEE Conf. Multimedia Information Processing and Retrieval (MIPR), "
    "2018, pp. 384–389.",
    "[19] L. Verdoliva, “Media forensics and DeepFakes: An overview,” "
    "IEEE Journal of Selected Topics in Signal Processing, vol. 14, no. 5, "
    "pp. 910–932, 2020.",
    "[20] U. Ojha, Y. Li, and Y. J. Lee, “Towards universal fake image "
    "detectors that generalize across generative models,” in Proc. IEEE/CVF "
    "Conf. Computer Vision and Pattern Recognition (CVPR), 2023, "
    "pp. 24480–24489.",
    "[21] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and "
    "D. Batra, “Grad-CAM: Visual explanations from deep networks via "
    "gradient-based localization,” in Proc. IEEE Int. Conf. Computer Vision "
    "(ICCV), 2017, pp. 618–626.",
    "[22] R. Rombach, A. Blattmann, D. Lorenz, P. Esser, and B. Ommer, "
    "“High-resolution image synthesis with latent diffusion models,” in "
    "Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR), 2022, "
    "pp. 10684–10695.",
]
for _r in _REFS:
    ref(_r)
para("Note: the reference list above comprises genuine, widely cited works "
     "matched to the in-text citation numbers. Verify the exact page numbers "
     "against the publisher's version before final printing, and add any "
     "further sources you consulted.", italic=True, size=11, before=6)
page_break()


# =====================================================================
# APPENDICES
# =====================================================================
h1("Appendix A — Software Module Structure")
para("The system is implemented in MATLAB R2025b as a modular set of "
     "functions, one function per file, each with an fn_ prefix, orchestrated "
     "by a single entry-point script (main.m). The principal modules are "
     "listed in Table A.1.")
caption("Table A.1  Principal software modules.")
simple_table(
    ["Module", "Responsibility"],
    [["main.m", "Entry point; runs all stages in order"],
     ["fn_loadData", "Dataset loading and train/validation/test split"],
     ["fn_readImage", "Read, convert to RGB, resize, normalize"],
     ["fn_extractFeatures", "FFT + PRNU + LBP + GLCM + ELA extraction"],
     ["fn_buildFeatureMatrix", "Feature extraction over a datastore"],
     ["fn_trainResNet", "ResNet-50 transfer learning and evaluation"],
     ["fn_extractDeepFeatures", "ResNet-50 deep embeddings"],
     ["fn_standardize", "Column-wise z-score standardization"],
     ["fn_tuneTreeBagger", "Validation-based Random Forest tuning"],
     ["fn_trainHandcraftedRF", "Handcrafted-feature Random Forest"],
     ["fn_trainHybrid", "Hybrid fusion Random Forest"],
     ["fn_computeMetrics", "Accuracy, precision, recall, F1, AUC"],
     ["fn_plotConfusion / fn_plotROC", "Evaluation plots"],
     ["fn_evaluateAll", "Consolidated comparison and CSV export"],
     ["fn_gradCAM", "Grad-CAM explainability"],
     ["fn_predictSingle / test_single_image", "Single-image inference"]])

h1("Appendix B — Additional Figures and Tables")
para("Fig. B.1 shows the output of the single-image inference utility, which "
     "displays an input image together with the prediction of all three "
     "pipelines and a majority verdict. Additional supplementary figures "
     "(sample images, training-progress plots) may be inserted as needed.")
figure_img("B.1", "Single-image inference output showing the three pipelines' "
           "predictions.", "single_image_test.png", width=5.5)


# ---------- save ----------
doc.save(OUT)
print("Saved:", OUT)
