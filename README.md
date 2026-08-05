# Detection of AI-Generated Images vs Real Images

Binary image classification (AI-generated vs real) built for **MATLAB R2025b**,
tuned for an **NVIDIA RTX 3050 6 GB** GPU.

Three approaches are trained, evaluated and compared:

| Model | Description |
|-------|-------------|
| **ResNet-50** | Deep transfer learning (fine-tuned head) |
| **Handcrafted + RF** | FFT + PRNU + LBP + GLCM + ELA features → TreeBagger Random Forest |
| **Hybrid** | ResNet-50 embeddings + handcrafted features → TreeBagger Random Forest |

A Flask web front-end (`webapp/`) and an IEEE-format write-up
(`IEEE_paper_accurate.tex` / `.docx`) accompany the MATLAB code.

## Requirements

- MATLAB R2025b
- Deep Learning Toolbox
- Image Processing Toolbox
- Statistics and Machine Learning Toolbox
- Deep Learning Toolbox Model for **ResNet-50** Network (support package)
- Parallel Computing Toolbox (for GPU; optional but recommended)

## Dataset layout

`fn_loadData` auto-detects two layouts from `cfg.datasetDir` (set at the top
of `main.m`):

**(A) Single folder** — one sub-folder per class; the code makes its own
stratified split:

```
<dataset>/
├── ai/    (or AI, fake, synthetic, gan, diffusion, ...)   -> class "AI"
└── real/  (or Real, authentic, genuine, ...)              -> class "Real"
```

**(B) Pre-split dataset** — `train`/`valid`/`test` sub-folders (validation
optional), each holding the class folders; the provided splits are used as-is:

```
<dataset>/
├── train/   {fake, real}
├── valid/   {fake, real}     (optional; if absent, carved from train)
└── test/    {fake, real}
```

Class folder names are matched **case-insensitively through an alias table**,
so `fake`/`real`, `ai`/`real`, `synthetic`/`authentic`, etc. all map to the
canonical `AI` / `Real` (here **"AI" = the generated / fake class**). Override
the table with `cfg.classAliases` if needed.

For very large datasets, cap the images kept per class with `cfg.maxPerClass`
(e.g. `cfg.maxPerClass = 5000`); the default `Inf` keeps everything.

### Train / Validation / Test split

In single-folder mode the data is split **80 % train / 10 % validation /
10 % test**, stratified per class and randomised with the fixed seed `rng(42)`.
Ratios are configurable (in pre-split mode the dataset's own folders are used
instead):

```matlab
cfg.trainRatio = 0.80;   % validation = cfg.valRatio, test = remainder
cfg.valRatio   = 0.10;
```

How each split is used:

- **Train** — fits all three models.
- **Validation** — selects ResNet-50's best checkpoint (`best-validation-loss`)
  and tunes the Random Forest size (`numTrees`) for the Handcrafted and Hybrid
  models (grid `cfg.numTreesGrid`, default `[50 100 200 300]`, chosen by
  validation accuracy).
- **Test** — held out; used only for the final reported metrics.

## How to run

Set `cfg.datasetDir` in `main.m`, then from the project folder in MATLAB:

```matlab
main
```

`main.m` runs every stage in order: load/split data → train ResNet-50 →
extract handcrafted features (train/val/test) → tune & train Handcrafted+RF →
extract deep features (train/val/test) → tune & train Hybrid → build comparison
table → Grad-CAM.

### Key hyperparameters (set in `main.m`)

| Setting | Value |
|---------|-------|
| Optimizer | Adam |
| Initial learning rate | `1e-4` |
| Max epochs | `5` (`cfg.maxEpochs`) |
| Mini-batch size | `16` (`cfg.miniBatch`, sized for 6 GB VRAM) |
| Input size | `224 × 224 × 3` |
| RF size grid (val-tuned) | `[50 100 200 300]` (`cfg.numTreesGrid`) |

## Program flow

`main.m` is the single entry point. It runs the stages strictly in this order
(each box is one stage; arrows show what must finish before the next begins):

```
main.m
  │
  ├─ 0. Config: rng(42); build cfg; create results/ and models/ folders
  │
  ├─ 1. fn_loadData(cfg)
  │        └─ imageDatastore → map class aliases (fake→AI) →
  │           use provided train/val/test OR stratified 80/10/10 split
  │        → returns imdsTrain, imdsVal, imdsTest
  │
  ├─ 2. fn_trainResNet(imdsTrain, imdsVal, imdsTest, cfg)        [Model A]
  │        ├─ imagePretrainedNetwork('resnet50')  → replaceLayer (2-class head)
  │        ├─ trainnet(...)            (validates on imdsVal each epoch)
  │        ├─ minibatchpredict(...)    (scores imdsTest)
  │        ├─ fn_computeMetrics → fn_plotConfusion → fn_plotROC
  │        → returns resnetOut (net, classNames, metrics)
  │        → saved to models/model_resnet50.mat
  │
  ├─ 3. fn_buildFeatureMatrix(imds, cfg)  ×3  (train, val, test)
  │        └─ per image: fn_extractFeatures → fn_readImage
  │                       (FFT + PRNU + LBP + GLCM + ELA, per-group z-score)
  │        → Xtrain_hc, Xval_hc, Xtest_hc
  │
  ├─ 4. fn_trainHandcraftedRF(train/val/test hc features, cfg)   [Model B]
  │        ├─ fn_standardize (train stats reused on val/test)
  │        ├─ fn_tuneTreeBagger  → picks numTrees on imdsVal, refits final RF
  │        ├─ predict on test → fn_computeMetrics → fn_plotConfusion/ROC
  │        → saved to models/model_handcrafted_rf.mat
  │
  ├─ 5. fn_extractDeepFeatures(resnetOut.net, imds, cfg)  ×3
  │        └─ minibatchpredict at "avg_pool" → 2048-d embedding per image
  │        → Xtrain_deep, Xval_deep, Xtest_deep   (needs Model A from step 2)
  │
  ├─ 6. fn_trainHybrid(deep + hc features for train/val/test, cfg)  [Model C]
  │        ├─ concatenate deep+hc → fn_standardize
  │        ├─ fn_tuneTreeBagger  → picks numTrees on imdsVal, refits final RF
  │        ├─ predict on test → fn_computeMetrics → fn_plotConfusion/ROC
  │        → saved to models/model_hybrid_rf.mat
  │
  ├─ 7. fn_evaluateAll(allResults, cfg)
  │        └─ collect the 3 metric structs → print table → write
  │           results/model_comparison.csv
  │
  └─ 8. fn_gradCAM(resnetOut.net, sampleImage, classNames, cfg)
           └─ Grad-CAM overlay → results/gradcam_resnet50.png
```

Key ordering constraints:

- Step 5 (deep features) needs the **trained** network from step 2, so ResNet
  must run before the Hybrid model.
- Step 6 (Hybrid) reuses the handcrafted features from step 3 and the deep
  features from step 5, so both must exist first.
- Steps 3–4 (Handcrafted) are independent of the deep features and could run
  any time after step 1; they are placed before step 5 only for readability.

The inference utilities run **independently of `main.m`** and only read the
saved `models/*.mat`: `fn_predictSingle` / `test_single_image.m` (one image),
`fn_evaluateDataset` (a folder), and `run_ablation.m` (re-extracts handcrafted
features and trains one RF per feature group).

## Outputs

- `models/model_resnet50.mat`, `models/model_handcrafted_rf.mat`, `models/model_hybrid_rf.mat`
- `results/confusion_*.png`, `results/roc_*.png`
- `results/gradcam_resnet50.png`
- `results/model_comparison.csv` (Accuracy, Precision, Recall, F1, AUC, train time, inference ms/image — all on the **test** split)

The saved RF metrics also include `numTrees` (the size chosen on validation)
and `valAccuracy` for reference.

## Single-image inference

```matlab
r = fn_predictSingle('path\to\image.jpg', 'hybrid');   % 'resnet' | 'handcrafted' | 'hybrid'
disp(r.label)      % AI or Real
disp(r.score)      % P(AI)
```

Or use the script **`test_single_image.m`**: set `IMG_PATH` (or leave it empty
for a file picker) and Run — it shows the image with all three models'
predictions and saves `results/single_image_test.png`.

## Evaluating a separate dataset (no retraining)

```matlab
m = fn_evaluateDataset('D:\test_dataset', 'hybrid');   % folder with ai/ and real/
```

Reuses the saved models. With class sub-folders it writes metrics + confusion +
ROC and a per-image `results/predictions_<model>.csv`; with a flat folder it
outputs predictions only.

## Files

| File | Role |
|------|------|
| `main.m` | Entry point / orchestration |
| `fn_loadData.m` | imageDatastore load + stratified 80/10/10 split |
| `fn_readImage.m` | Read → RGB → resize 224×224 → [0,1] |
| `fn_extractFeatures.m` | FFT + PRNU + LBP + GLCM + ELA, per-group Z-score |
| `fn_buildFeatureMatrix.m` | Feature extraction over a datastore → [N×D] |
| `fn_trainResNet.m` | ResNet-50 transfer learning (val checkpoint) + test eval |
| `fn_extractDeepFeatures.m` | ResNet-50 `avg_pool` embeddings |
| `fn_standardize.m` | Column-wise Z-score (reusable stats) |
| `fn_tuneTreeBagger.m` | Selects RF `numTrees` on the validation set |
| `fn_trainHandcraftedRF.m` | Val-tuned TreeBagger on handcrafted features |
| `fn_trainHybrid.m` | Val-tuned TreeBagger on fused deep+handcrafted features |
| `fn_computeMetrics.m` | Accuracy/Precision/Recall/F1/AUC |
| `fn_plotConfusion.m` | Confusion-matrix PNG |
| `fn_plotROC.m` | ROC-curve PNG |
| `fn_evaluateAll.m` | Comparison table + CSV |
| `fn_gradCAM.m` | Grad-CAM overlay for ResNet-50 |
| `fn_predictSingle.m` | Single-image inference for any model |
| `fn_evaluateDataset.m` | Batch evaluation of a folder against saved models |
| `test_single_image.m` | Script: visualise one image's predictions |
| `run_ablation.m` | Per-feature-group ablation (FFT/PRNU/LBP/GLCM) |

## Related deliverables

- **`webapp/`** — Flask + HTML/CSS/JS site that calls a compiled `detect.exe`
  (MATLAB Runtime) for browser-based detection. See `webapp/README.md`.
- **`IEEE_paper_accurate.tex` / `.docx`** — IEEE-format paper reporting the
  measured results; `build_docx.py` regenerates the Word version.

## Notes on R2025b compatibility

- Uses `imagePretrainedNetwork` + `trainnet` (no deprecated `trainNetwork`).
- ResNet-50 head is re-targeted with `replaceLayer` — the `Connections`
  property of `dlnetwork` is never read or written.
- Function outputs are stored in intermediary variables (no chained indexing).
- Random Forest uses `TreeBagger` (not `fitcensemble`) so OOB error is available.
- Training output is suppressed (`Verbose=false`); a training-progress plot
  (accuracy + loss) is shown.
- All plots are saved as `.png` and figures are closed after saving.
