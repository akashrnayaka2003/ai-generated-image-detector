# -*- coding: utf-8 -*-
"""
Build an IEEE-style two-column .docx from the faces-dataset results paper.
Uses python-docx. Figures are pulled from the results/ folder.
"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJ = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(PROJ, "results")
OUT = os.path.join(PROJ, "IEEE_paper_accurate.docx")

BODY_FONT = "Times New Roman"
BODY_PT = 9.5

doc = Document()

# ---- base style ----
normal = doc.styles["Normal"]
normal.font.name = BODY_FONT
normal.font.size = Pt(BODY_PT)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.line_spacing = 1.0


def set_columns(section, num, space=360):
    sectPr = section._sectPr
    cols = sectPr.find(qn('w:cols'))
    if cols is None:
        cols = OxmlElement('w:cols')
        sectPr.append(cols)
    cols.set(qn('w:num'), str(num))
    cols.set(qn('w:space'), str(space))


def para(text, size=BODY_PT, bold=False, italic=False, align=None,
         space_before=0, space_after=0, justify=True):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    elif justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def body(text):
    p = para(text)
    p.paragraph_format.first_line_indent = Inches(0.14)
    p.paragraph_format.space_after = Pt(2)
    return p


def heading(text):
    para(text.upper(), size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
         space_before=8, space_after=3, justify=False)


def subheading(text):
    para(text, size=BODY_PT, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT,
         space_before=4, space_after=2, justify=False)


def table_caption(label, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(label + "\n")
    r.font.name = BODY_FONT; r.font.size = Pt(8); r.bold = True
    r2 = p.add_run(title)
    r2.font.name = BODY_FONT; r2.font.size = Pt(8)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)


def make_table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].width = Inches(widths[i])
        pc = hdr[i].paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = pc.add_run(h)
        run.font.name = BODY_FONT; run.font.size = Pt(8); run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].width = Inches(widths[i])
            pc = cells[i].paragraphs[0]
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = pc.add_run(val)
            run.font.name = BODY_FONT; run.font.size = Pt(8)
            if val.startswith("*BOLD*"):
                run.text = val.replace("*BOLD*", "")
                run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figure(filename, caption, width=3.0):
    path = os.path.join(RESULTS, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.isfile(path):
        run = p.add_run()
        run.add_picture(path, width=Inches(width))
    else:
        r = p.add_run("[ insert figure: %s ]" % filename)
        r.italic = True; r.font.size = Pt(8)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rc = cap.add_run(caption)
    rc.font.name = BODY_FONT; rc.font.size = Pt(8)
    cap.paragraph_format.space_after = Pt(6)


# =====================================================================
# TITLE BLOCK (single column, spans full width)
# =====================================================================
para("Hybrid Feature Fusion for Detection of AI-Generated and Real Face "
     "Images: A Comparative Study Using ResNet-50, FFT, PRNU, LBP, GLCM, "
     "and ELA",
     size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, justify=False,
     space_after=8)
para("Akash K R and Jithendra S R",
     size=11, align=WD_ALIGN_PARAGRAPH.CENTER, justify=False, space_after=1)
para("Department of Studies in Electronics, Hassan University "
     "(Hemagangothri), Hassan, Karnataka, India",
     size=9.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, justify=False,
     space_after=1)
para("MSc Electronics (4th Semester)",
     size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, justify=False,
     space_after=1)
para("",
     size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, justify=False,
     space_after=6)

# continuous section break -> body becomes two-column
sec2 = doc.add_section(WD_SECTION.CONTINUOUS)

# =====================================================================
# ABSTRACT + KEYWORDS
# =====================================================================
abs = doc.add_paragraph()
abs_lbl = abs.add_run("Abstract—")
abs_lbl.bold = True; abs_lbl.italic = True
abs_lbl.font.name = BODY_FONT; abs_lbl.font.size = Pt(BODY_PT)
abs_txt = abs.add_run(
    "The rapid maturation of generative adversarial networks (GANs) and "
    "diffusion models has produced synthetic face imagery so realistic that "
    "humans and conventional forensic tools can no longer reliably tell it "
    "from authentic photographs, raising concerns for identity verification, "
    "journalism, and digital evidence. This paper presents a comparative "
    "framework in which three detection pipelines are designed, implemented, "
    "and evaluated on a large balanced corpus of 140,000 face images, equally "
    "divided between real photographs and GAN-generated (StyleGAN) faces, "
    "using the corpus's native train/validation/test partitions. The first "
    "pipeline fine-tunes an ImageNet-pretrained ResNet-50. The second extracts "
    "five handcrafted forensic descriptors—Fast Fourier Transform (FFT), Photo "
    "Response Non-Uniformity (PRNU), Local Binary Patterns (LBP), Gray-Level "
    "Co-occurrence Matrix (GLCM), and Error Level Analysis (ELA)—forming a "
    "159-dimensional vector classified by a Random Forest whose size is "
    "selected on the validation set. The third performs feature-level fusion "
    "of the deep and handcrafted representations. On the held-out test set the "
    "deep model attains the best performance (accuracy 99.63%, AUC 0.99995), "
    "with the hybrid model statistically tied (99.59%, AUC 0.99980), while the "
    "handcrafted model is far weaker (75.21%, AUC 0.832). The analysis shows "
    "that on a single-generator aligned-face corpus the deep representation is "
    "already near-saturated, so fusion yields no additional gain, and that "
    "handcrafted texture/noise cues separate aligned StyleGAN faces poorly. A "
    "cross-generator generalization failure is documented as the principal "
    "limitation.")
abs_txt.bold = True
abs_txt.font.name = BODY_FONT; abs_txt.font.size = Pt(BODY_PT)
abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

kw = doc.add_paragraph()
kw_lbl = kw.add_run("Index Terms—")
kw_lbl.bold = True; kw_lbl.italic = True
kw_lbl.font.name = BODY_FONT; kw_lbl.font.size = Pt(BODY_PT)
kw_txt = kw.add_run(
    "AI-generated image detection, fake face detection, deep learning, "
    "transfer learning, PRNU, error level analysis, handcrafted features, "
    "hybrid fusion, ResNet-50.")
kw_txt.italic = True
kw_txt.font.name = BODY_FONT; kw_txt.font.size = Pt(BODY_PT)
kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
kw.paragraph_format.space_after = Pt(4)

# =====================================================================
# I. INTRODUCTION
# =====================================================================
heading("I. Introduction")
body("The past decade has witnessed an extraordinary advance in generative "
     "modelling. Beginning with generative adversarial networks [1], "
     "operationalized for images by the deep convolutional GAN [2] and "
     "scaled through progressive growing [3] and conditional "
     "image-to-image translation [4], [5], and progressing to "
     "high-resolution face generators such as StyleGAN [6] and StyleGAN2 [7], "
     "and more recently diffusion models [8], [10], [9], "
     "synthetic faces have attained a degree of photorealism that routinely "
     "deceives the human visual system. Web services now let non-experts "
     "synthesize convincing portraits of people who never existed, furnishing a "
     "powerful instrument for identity fraud, social engineering, and "
     "disinformation [33].")
body("The reliable discrimination of AI-generated from authentic faces has "
     "therefore become a central problem in multimedia forensics. Modern "
     "generators are explicitly optimized to reproduce the statistics of "
     "natural images, eroding the cues on which classical forensic methods "
     "depend. The artifacts that betray synthesis are subtle, spatially "
     "diffuse, and generator-specific, so a detector tuned to one family of "
     "generators may fail on another. Finally, routine post-processing such as "
     "resizing and recompression attenuates the high-frequency traces that many "
     "detectors exploit [15].")
body("Prior work follows two broad directions. Data-driven approaches train "
     "deep convolutional neural networks (CNNs) directly on pixels and achieve "
     "strong in-distribution accuracy [17], [32]. Model-driven approaches "
     "engineer explicit forensic features—spectral irregularities from "
     "up-sampling [21], [22], sensor-noise fingerprints [26], [27], co-occurrence "
     "texture statistics [30], or recompression residuals via Error Level "
     "Analysis [37]. Deep networks learn rich hierarchical representations but "
     "may overfit to dataset-specific statistics, whereas handcrafted "
     "descriptors are interpretable and data-efficient but bounded by the "
     "expressiveness of the chosen features. This paper studies whether the two "
     "paradigms are complementary on a large-scale aligned-face corpus.")
body("The principal contributions are as follows. A unified framework trains "
     "and tests a deep detector, a handcrafted detector, and a hybrid detector "
     "on an identical balanced corpus of 140,000 real and StyleGAN-generated "
     "faces using its native train/validation/test split. The handcrafted "
     "pipeline integrates five complementary cues—FFT, PRNU, LBP, GLCM, and "
     "ELA—in a single 159-dimensional representation, and the Random Forest "
     "size is selected on a dedicated validation partition. The comparative "
     "behaviour is analyzed, including the observation that fusion does not "
     "improve upon a near-saturated deep model, and a cross-generator "
     "generalization failure is documented. An ablation quantifies each "
     "handcrafted descriptor's contribution.")
body("The remainder of this paper is organized as follows. Section II reviews "
     "related work. Section III details the dataset, preprocessing, and the "
     "three pipelines. Section IV reports results. Section V discusses the "
     "findings and the state of the art. Section VI concludes.")

# =====================================================================
# II. RELATED WORK
# =====================================================================
heading("II. Related Work")
subheading("A. CNN-Based Detection Methods")
body("Deep convolutional architectures dominate synthetic-image detection. "
     "Wang et al. [17] showed that a ResNet-50 classifier trained on a single "
     "GAN generalizes surprisingly well to unseen GANs. Rössler et al. [32] "
     "established FaceForensics++ and showed CNN detectors greatly outperform "
     "humans on manipulated faces. Scalable backbones ranging from VGG [11] "
     "to EfficientNet [13] "
     "have also been used. Gragnaniello et al. [18] reported sharp degradation "
     "under compression and resizing, and Ojha et al. [19] argued that features "
     "from large pretrained backbones generalize better across generative "
     "families. For diffusion imagery, Corvi et al. [24] and Wang et al. [23] "
     "reported that GAN-trained detectors do not transfer reliably to diffusion "
     "outputs—directly relevant to this study.")
body("Public benchmarks increasingly anchor progress: CIFAKE [34] pairs "
     "real CIFAR-10 images with Stable-Diffusion-generated counterparts and "
     "couples CNN classification with Grad-CAM explainability, while GenImage "
     "[35] provides a million-scale corpus spanning multiple GAN and "
     "diffusion generators for cross-generator evaluation. The present study "
     "uses the StyleGAN-based 140k Real-and-Fake-Faces corpus.")
subheading("B. Frequency-Domain Approaches")
body("The up-convolution operations of generative decoders leave periodic "
     "spectral artifacts. Frank et al. [21] exposed generator-specific "
     "fingerprints in the discrete cosine transform; Durall et al. [22] showed "
     "GANs fail to reproduce the spectral power distribution of natural images; "
     "and Zhang et al. [20] simulated such artifacts to improve robustness. "
     "These motivate the FFT descriptor used here.")
subheading("C. Noise- and Recompression-Based Methods")
body("Photo Response Non-Uniformity is a sensor-specific noise fingerprint. "
     "Lukáš et al. [26] established it as a camera identifier; synthetic "
     "images, lacking a "
     "physical sensor, present a different residual. Cozzolino and Verdoliva "
     "[27] learned a CNN noise residual (Noiseprint). Error Level Analysis [37] "
     "re-saves an image at a known JPEG quality and measures the per-region "
     "recompression error, exposing regions whose compression history differs; "
     "it is a widely used lightweight forgery cue. This study adopts "
     "residual-based PRNU and ELA descriptors.")
subheading("D. Texture-Based Methods (LBP and GLCM)")
body("The Local Binary Pattern operator of Ojala et al. [29] encodes "
     "rotation-invariant local texture, and the Gray-Level Co-occurrence Matrix "
     "of Haralick et al. [28] summarizes second-order spatial statistics. "
     "Nataraj et al. [30] showed such cues detect GAN images through local "
     "pixel correlations, and Liu et al. [31] enhanced global texture "
     "representations for robust fake-face detection.")
subheading("E. Hybrid and Fusion Approaches")
body("Combining learned and engineered features has attracted growing "
     "interest. Marra et al. [15] and Yu et al. [16] showed that GAN pipelines "
     "leave model-specific fingerprints usable for detection and attribution. "
     "Sha et al. [25] fused image and text embeddings, and transformer "
     "backbones [14] have been explored as fusion substrates. This study "
     "contributes a controlled analysis of fusing a low-dimensional handcrafted "
     "vector with a high-dimensional deep embedding on a large aligned-face "
     "corpus, showing when such fusion does and does not help.")

# =====================================================================
# III. PROPOSED METHODOLOGY
# =====================================================================
heading("III. Proposed Methodology")
body("An overview of the framework is shown in Fig. 1: a common preprocessing "
     "front-end feeds three independent pipelines evaluated under an identical "
     "protocol.")
figure("system_overview.png",
       "Fig. 1. System overview of the three-pipeline comparative framework.")

subheading("A. Dataset Description")
body("Experiments use a public corpus of 140,000 face images, balanced between "
     "70,000 authentic photographs (high-quality Flickr face images [6]) and "
     "70,000 GAN-generated faces produced by StyleGAN. The corpus ships with "
     "disjoint, class-balanced train/validation/test partitions of "
     "100,000 / 20,000 / 20,000 images, used as provided so the results are "
     "directly comparable with other work on this benchmark. Summary statistics "
     "appear in Table I. The implementation also supports a single folder with "
     "an internal stratified 80/10/10 split; here the dataset's native split is "
     "used.")
table_caption("TABLE I", "Dataset Statistics (Native Split)")
make_table(
    ["Partition", "Real", "AI (StyleGAN)", "Total"],
    [["Training", "50,000", "50,000", "100,000"],
     ["Validation", "10,000", "10,000", "20,000"],
     ["Test", "10,000", "10,000", "20,000"],
     ["Total", "*BOLD*70,000", "*BOLD*70,000", "*BOLD*140,000"]],
    [1.0, 0.7, 0.95, 0.85])

subheading("B. Preprocessing")
body("All images are converted to three-channel RGB and resized to 224×224 "
     "pixels to match the ResNet-50 input and to fix the extent over which "
     "handcrafted descriptors are computed. Pixel intensities are scaled to "
     "[0,1] for the handcrafted pipeline, while the deep pipeline applies the "
     "channel-wise mean subtraction inherited from ImageNet pretraining. No "
     "class-specific preprocessing is applied.")

subheading("C. Pipeline 1: ResNet-50 Transfer Learning")
body("ResNet-50 [12] is adopted with ImageNet weights. Its final 1000-way fully "
     "connected layer is replaced—through a layer-substitution procedure that "
     "avoids manipulating the network connection table—by a new two-unit layer "
     "followed by softmax, with an elevated learning-rate multiplier on the new "
     "head. Training uses the Adam optimizer with an initial learning rate of "
     "1×10⁻⁴, five epochs, and a mini-batch size of 16. Validation is performed "
     "once per epoch and the parameters with the lowest validation loss are "
     "retained. Experiments run in MATLAB R2025b with the Deep Learning Toolbox "
     "on an NVIDIA RTX 3050 6 GB GPU.")

subheading("D. Pipeline 2: Handcrafted Feature Extraction")
body("Each image is described by five forensic descriptors, each z-score "
     "normalized independently before concatenation. The FFT descriptor "
     "(36 dims) summarizes the radially averaged log-magnitude spectrum and "
     "global spectral statistics [21]. The PRNU descriptor (22 dims) is built "
     "from moments and a histogram of a denoising residual [26]. The LBP "
     "descriptor (59 dims) is a uniform local-binary-pattern histogram [29]. "
     "The GLCM descriptor (16 dims) captures contrast, correlation, energy, and "
     "homogeneity over four orientations [28]. The ELA descriptor (26 dims) "
     "re-saves the image as JPEG at quality 90 and summarizes the absolute "
     "recompression residual through global statistics, per-channel means, and "
     "a histogram [37]. The five groups form a 159-dimensional vector, "
     "standardized with training statistics and classified by a Random Forest "
     "(TreeBagger). The number of trees is selected on the validation set from "
     "{50, 100, 200, 300}; TreeBagger is used so an out-of-bag error estimate "
     "is available.")

subheading("E. Pipeline 3: Hybrid Fusion")
body("The 2048-dimensional activation of the ResNet-50 global average-pooling "
     "layer is concatenated with the 159-dimensional handcrafted vector to form "
     "a 2207-dimensional fused descriptor, standardized with training "
     "statistics and classified by a Random Forest whose size is likewise "
     "selected on validation. This isolates the effect of fusion while holding "
     "the downstream classifier fixed.")

# =====================================================================
# IV. EXPERIMENTAL RESULTS
# =====================================================================
heading("IV. Experimental Results")
body("All pipelines are evaluated on the 20,000-image test partition using "
     "accuracy, precision, recall, F1, and AUC-ROC, with the AI-generated class "
     "as positive.")

subheading("A. Comparative Performance")
body("Table II reports test-set performance. The fine-tuned ResNet-50 attains "
     "the highest scores (accuracy 99.63%, AUC 0.99995). The hybrid model is "
     "statistically indistinguishable (99.59%, AUC 0.99980): on this "
     "single-generator, tightly aligned corpus the deep representation is "
     "already near-saturated, so adding the handcrafted features neither helps "
     "nor hurts. The handcrafted-only model is far weaker (75.21%, AUC 0.832), "
     "confirming that texture-, noise-, and recompression-based cues separate "
     "aligned StyleGAN faces poorly.")
table_caption("TABLE II", "Performance Comparison on the Test Set (20,000 images)")
make_table(
    ["Pipeline", "Acc.", "Prec.", "Rec.", "F1", "AUC"],
    [["ResNet-50", "*BOLD*99.63", "*BOLD*99.80", "99.46", "*BOLD*99.63", "*BOLD*0.99995"],
     ["Handcrafted+RF", "75.21", "74.87", "75.89", "75.38", "0.8319"],
     ["Hybrid", "99.59", "99.62", "*BOLD*99.55", "99.58", "0.99980"]],
    [1.05, 0.42, 0.42, 0.42, 0.42, 0.52])

body("Computational cost is summarized in Table III. The handcrafted pipeline "
     "trains in minutes and classifies in a fraction of a millisecond; "
     "fine-tuning ResNet-50 on 100,000 images required about 2.7 hours. The "
     "hybrid forest is inexpensive to fit, but its per-image inference is "
     "dominated by the single ResNet-50 forward pass needed for the deep "
     "embedding.")
table_caption("TABLE III", "Training and Inference Cost")
make_table(
    ["Pipeline", "Training time", "Inference (ms/img)"],
    [["ResNet-50", "≈9762 s (≈2.7 h)", "6.06"],
     ["Handcrafted+RF", "≈843 s", "0.23"],
     ["Hybrid", "≈1030 s *", "0.89"]],
    [1.1, 1.2, 1.0])
para("* Random Forest only; the deep backbone is trained once in Pipeline 1.",
     size=7.5, italic=True, justify=False)

subheading("B. Ablation Study")
body("Table IV reports a Random Forest trained on each handcrafted group in "
     "isolation and on the full concatenation, on a balanced 6,000-image face "
     "subset. LBP is the most discriminative (69.17%, AUC 0.751), followed by "
     "FFT (61.50%) and ELA (61.33%), while GLCM (58.00%) and PRNU (55.00%) are "
     "close to chance. Critically, the full concatenation reaches only 69.17% — "
     "no better than LBP alone in accuracy and only marginally higher in AUC "
     "(0.760) — confirming that the handcrafted cues are individually weak and "
     "largely redundant on aligned StyleGAN faces. (The full-data handcrafted "
     "result, 75.21%, is reported in Table II.)")
table_caption("TABLE IV", "Ablation of Individual Handcrafted Descriptors (Faces)")
make_table(
    ["Feature Group", "Accuracy (%)", "AUC"],
    [["FFT only", "61.50", "0.657"],
     ["PRNU only", "55.00", "0.565"],
     ["LBP only", "*BOLD*69.17", "0.751"],
     ["GLCM only", "58.00", "0.609"],
     ["ELA only", "61.33", "0.652"],
     ["All (FFT+PRNU+LBP+GLCM+ELA)", "*BOLD*69.17", "*BOLD*0.760"]],
    [1.75, 0.75, 0.65])

subheading("C. Confusion and ROC Analysis")
body("The confusion matrix of the deep model (Fig. 2) is near-symmetric: of "
     "20,000 test images only a few tens are misclassified, and precision and "
     "recall are both above 99.4%. The ROC curves (the hybrid case in Fig. 3) "
     "lie essentially on the upper-left boundary for both the deep and hybrid "
     "models (AUC > 0.999), whereas the handcrafted curve is markedly lower "
     "(AUC 0.832). Grad-CAM [36] (Fig. 4) indicates the network responds to "
     "spatially distributed facial regions rather than a single localized "
     "artifact.")
figure("confusion_resnet50.png",
       "Fig. 2. Confusion matrix of the ResNet-50 detector on the test set.",
       width=2.6)
figure("roc_hybrid.png",
       "Fig. 3. ROC curve of the hybrid detector (AUC ≈ 0.9998).", width=2.6)
figure("gradcam_resnet50.png",
       "Fig. 4. Grad-CAM visualization of the regions driving the deep "
       "decision.", width=3.0)

# =====================================================================
# V. DISCUSSION
# =====================================================================
heading("V. Discussion")
subheading("A. Why Fusion Does Not Help Here")
body("On this corpus the deep model is already near-perfect (99.63%), so there "
     "is almost no error budget for the handcrafted cues to recover; the hybrid "
     "model is therefore statistically tied rather than better. This contrasts "
     "with a broader, multi-generator image corpus, on which the same fusion "
     "strategy produced a small but consistent gain over the deep model in our "
     "earlier experiments—indicating that the value of handcrafted fusion is "
     "greatest when the deep model is not already saturated and when the data "
     "spans multiple generators.")
subheading("B. Weakness of Handcrafted Cues on Aligned Faces")
body("The handcrafted pipeline reaches only 75.21%. StyleGAN faces are smooth, "
     "high-quality, and—like the real FFHQ faces—tightly cropped and aligned, "
     "so the distributions of spectral, sensor-noise, texture, and "
     "recompression statistics overlap heavily between classes. The ablation "
     "shows no single descriptor is individually strong, and ELA in particular "
     "contributes little because both classes share a similar JPEG history. The "
     "deep network, by contrast, learns the subtle generator-specific structure "
     "these fixed descriptors cannot capture.")
subheading("C. Cross-Generator Generalization (Principal Limitation)")
body("The most important limitation is that the detector learns a "
     "generator-specific fingerprint rather than a universal notion of "
     "“AI-generated.” Trained on StyleGAN faces, the model confidently "
     "misclassified a diffusion-generated face as real (positive-class "
     "probability ≈ 0): the diffusion image lacks the StyleGAN artifacts the "
     "network keys on. Non-face images are likewise out of distribution. This "
     "mirrors reports that GAN-trained detectors collapse on diffusion content "
     "[24], [23], [18] and implies that practical deployment requires training "
     "data spanning the generators and domains to be covered, together with "
     "post-processing-aware augmentation.")
subheading("D. Comparison with the State of the Art")
body("The near-ceiling accuracy of a fine-tuned ResNet-50 on a single-generator "
     "face benchmark is consistent with [17]. The fragility of handcrafted cues "
     "under aligned, recompressed faces echoes the critical analyses of [18], "
     "and the cross-generator gap aligns with universal-detector studies [19] "
     "and diffusion-specific work [23], [24].")

# =====================================================================
# VI. CONCLUSION
# =====================================================================
heading("VI. Conclusion")
body("This paper compared three pipelines—ResNet-50 transfer learning, a "
     "handcrafted detector fusing FFT, PRNU, LBP, GLCM, and ELA, and a hybrid "
     "detector—for distinguishing real from StyleGAN-generated faces on a "
     "balanced 140,000-image benchmark with native train/validation/test splits "
     "and validation-selected forest sizes. The deep model achieved the "
     "strongest result (99.63% accuracy, AUC 0.99995); the hybrid model was "
     "statistically tied; and the handcrafted model, while interpretable and "
     "extremely fast, reached only 75.21%, because texture-, noise-, and "
     "recompression-based cues separate aligned StyleGAN faces poorly. The "
     "chief limitation is cross-generator generalization: a StyleGAN-trained "
     "detector does not transfer to diffusion faces or to non-face images. "
     "Future work will train on multiple generators and domains, add "
     "post-processing-aware augmentation, explore transformer-based fusion [14] "
     "with attention-weighted feature combination, and optimize the most "
     "accurate pipeline for real-time deployment.")

# =====================================================================
# ACKNOWLEDGMENT
# =====================================================================
heading("Acknowledgment")
body("The authors gratefully acknowledge Prof. Mahadev Prasad M, Department "
     "of Studies in Electronics, Hassan University (Hemagangothri), Hassan, "
     "Karnataka, India, for his valuable "
     "guidance and supervision throughout this work.")

# =====================================================================
# REFERENCES
# =====================================================================
heading("References")
refs = [
 'I. J. Goodfellow et al., "Generative adversarial nets," in Proc. NeurIPS, vol. 27, 2014, pp. 2672–2680.',
 'A. Radford, L. Metz, and S. Chintala, "Unsupervised representation learning with deep convolutional generative adversarial networks," in Proc. ICLR, 2016.',
 'T. Karras, T. Aila, S. Laine, and J. Lehtinen, "Progressive growing of GANs for improved quality, stability, and variation," in Proc. ICLR, 2018.',
 'J.-Y. Zhu, T. Park, P. Isola, and A. A. Efros, "Unpaired image-to-image translation using cycle-consistent adversarial networks," in Proc. IEEE ICCV, 2017, pp. 2223–2232.',
 'Y. Choi et al., "StarGAN: Unified generative adversarial networks for multi-domain image-to-image translation," in Proc. IEEE/CVF CVPR, 2018, pp. 8789–8797.',
 'T. Karras, S. Laine, and T. Aila, "A style-based generator architecture for generative adversarial networks," in Proc. IEEE/CVF CVPR, 2019, pp. 4401–4410.',
 'T. Karras et al., "Analyzing and improving the image quality of StyleGAN," in Proc. IEEE/CVF CVPR, 2020, pp. 8110–8119.',
 'J. Ho, A. Jain, and P. Abbeel, "Denoising diffusion probabilistic models," in Proc. NeurIPS, vol. 33, 2020, pp. 6840–6851.',
 'P. Dhariwal and A. Nichol, "Diffusion models beat GANs on image synthesis," in Proc. NeurIPS, vol. 34, 2021, pp. 8780–8794.',
 'R. Rombach, A. Blattmann, D. Lorenz, P. Esser, and B. Ommer, "High-resolution image synthesis with latent diffusion models," in Proc. IEEE/CVF CVPR, 2022, pp. 10684–10695.',
 'K. Simonyan and A. Zisserman, "Very deep convolutional networks for large-scale image recognition," in Proc. ICLR, 2015.',
 'K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in Proc. IEEE CVPR, 2016, pp. 770–778.',
 'M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," in Proc. ICML, 2019, pp. 6105–6114.',
 'A. Dosovitskiy et al., "An image is worth 16×16 words: Transformers for image recognition at scale," in Proc. ICLR, 2021.',
 'F. Marra, D. Gragnaniello, D. Cozzolino, and L. Verdoliva, "Detection of GAN-generated fake images over social networks," in Proc. IEEE MIPR, 2018, pp. 384–389.',
 'N. Yu, L. S. Davis, and M. Fritz, "Attributing fake images to GANs: Learning and analyzing GAN fingerprints," in Proc. IEEE/CVF ICCV, 2019, pp. 7556–7566.',
 'S.-Y. Wang, O. Wang, R. Zhang, A. Owens, and A. A. Efros, "CNN-generated images are surprisingly easy to spot... for now," in Proc. IEEE/CVF CVPR, 2020, pp. 8695–8704.',
 'D. Gragnaniello, D. Cozzolino, F. Marra, G. Poggi, and L. Verdoliva, "Are GAN generated images easy to detect? A critical analysis of the state-of-the-art," in Proc. IEEE ICME, 2021, pp. 1–6.',
 'U. Ojha, Y. Li, and Y. J. Lee, "Towards universal fake image detectors that generalize across generative models," in Proc. IEEE/CVF CVPR, 2023, pp. 24480–24489.',
 'X. Zhang, S. Karaman, and S.-F. Chang, "Detecting and simulating artifacts in GAN fake images," in Proc. IEEE WIFS, 2019, pp. 1–6.',
 'J. Frank et al., "Leveraging frequency analysis for deep fake image recognition," in Proc. ICML, 2020, pp. 3247–3258.',
 'R. Durall, M. Keuper, and J. Keuper, "Watch your up-convolution: CNN based generative deep neural networks are failing to reproduce spectral distributions," in Proc. IEEE/CVF CVPR, 2020, pp. 7887–7896.',
 'Z. Wang et al., "DIRE for diffusion-generated image detection," in Proc. IEEE/CVF ICCV, 2023, pp. 22445–22455.',
 'R. Corvi et al., "On the detection of synthetic images generated by diffusion models," in Proc. IEEE ICASSP, 2023, pp. 1–5.',
 'Z. Sha, Z. Li, N. Yu, and Y. Zhang, "DE-FAKE: Detection and attribution of fake images generated by text-to-image generation models," in Proc. ACM CCS, 2023, pp. 3418–3432.',
 'J. Lukáš, J. Fridrich, and M. Goljan, "Digital camera identification from sensor pattern noise," IEEE Trans. Inf. Forensics Security, vol. 1, no. 2, pp. 205–214, 2006.',
 'D. Cozzolino and L. Verdoliva, "Noiseprint: A CNN-based camera model fingerprint," IEEE Trans. Inf. Forensics Security, vol. 15, pp. 144–159, 2020.',
 'R. M. Haralick, K. Shanmugam, and I. Dinstein, "Textural features for image classification," IEEE Trans. Syst., Man, Cybern., vol. SMC-3, no. 6, pp. 610–621, 1973.',
 'T. Ojala, M. Pietikäinen, and T. Mäenpää, "Multiresolution gray-scale and rotation invariant texture classification with local binary patterns," IEEE Trans. Pattern Anal. Mach. Intell., vol. 24, no. 7, pp. 971–987, 2002.',
 'L. Nataraj et al., "Detecting GAN generated fake images using co-occurrence matrices," Electron. Imaging, vol. 2019, no. 5, pp. 532-1–532-7, 2019.',
 'Z. Liu, X. Qi, and P. H. S. Torr, "Global texture enhancement for fake face detection in the wild," in Proc. IEEE/CVF CVPR, 2020, pp. 8060–8069.',
 'A. Rössler et al., "FaceForensics++: Learning to detect manipulated facial images," in Proc. IEEE/CVF ICCV, 2019, pp. 1–11.',
 'L. Verdoliva, "Media forensics and deepfakes: An overview," IEEE J. Sel. Topics Signal Process., vol. 14, no. 5, pp. 910–932, 2020.',
 'J. J. Bird and A. Lotfi, "CIFAKE: Image classification and explainable identification of AI-generated synthetic images," IEEE Access, vol. 12, pp. 15642–15650, 2024.',
 'M. Zhu et al., "GenImage: A million-scale benchmark for detecting AI-generated image," in Proc. NeurIPS, vol. 36, 2023.',
 'R. R. Selvaraju et al., "Grad-CAM: Visual explanations from deep networks via gradient-based localization," in Proc. IEEE ICCV, 2017, pp. 618–626.',
 'H. Farid, "Exposing digital forgeries from JPEG ghosts," IEEE Trans. Inf. Forensics Security, vol. 4, no. 1, pp. 154–160, 2009.',
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.18)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run("[%d] %s" % (i, r))
    run.font.name = BODY_FONT
    run.font.size = Pt(8)

# ---- page setup on all sections ----
for s in doc.sections:
    s.page_width = Inches(8.5)
    s.page_height = Inches(11)
    s.top_margin = Inches(0.9)
    s.bottom_margin = Inches(0.9)
    s.left_margin = Inches(0.9)
    s.right_margin = Inches(0.9)
set_columns(doc.sections[0], 1)        # title block: one column
set_columns(doc.sections[1], 2, 360)   # body: two columns

doc.save(OUT)
print("Saved:", OUT)
