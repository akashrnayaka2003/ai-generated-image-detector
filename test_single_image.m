%% test_single_image.m
% =========================================================================
% Single-image tester for AI-vs-Real detection (OPTIMISED).
%
% Shows the prediction from ALL THREE trained models (ResNet-50,
% Handcrafted+RF, Hybrid) for one image, using the saved models in models/.
%
% SPEED: unlike calling fn_predictSingle three times, this script loads each
% model file ONCE and computes the image's deep embedding and handcrafted
% features ONCE, reusing them across the three predictions. That removes the
% duplicate ResNet load, the duplicate ELA temp-file write, and the duplicate
% forward pass, so it runs much faster.
%
% HOW TO USE
%   1. Set IMG_PATH below to the image you want to test.
%   2. Press Run (or type  test_single_image  in the Command Window).
%   3. Leave IMG_PATH = '' to open a file-picker dialog instead.
%
% A figure is shown on screen and also saved to results/single_image_test.png
% =========================================================================
clear IMG_PATH;
clc; close all;

%% ----------------------------------------------------------- IMAGE PATH
% <<< EDIT THIS LINE >>>  (set to '' to choose a file with a dialog)
if ~exist('IMG_PATH', 'var') || isempty(IMG_PATH)
    IMG_PATH = 'D:\140k_real_fake_faces\real_vs_fake\real-vs-fake\test\real\01227.jpg';
end

% open a file picker when no path is given
if isempty(IMG_PATH)
    [fn, fp] = uigetfile({'*.jpg;*.jpeg;*.png;*.bmp;*.tif', 'Images'}, ...
                         'Select an image to test');
    if isequal(fn, 0)
        fprintf('No file selected. Aborting.\n'); return;
    end
    IMG_PATH = fullfile(fp, fn);
end

if ~isfile(IMG_PATH)
    error('test_single_image:NoFile', 'Image not found:\n  %s', IMG_PATH);
end

%% ----------------------------------------------------------- CONFIG
% (kept consistent with main.m so feature/deep extraction matches training)
cfg = struct();
cfg.modelsDir     = fullfile(pwd, 'models');
cfg.resultsDir    = fullfile(pwd, 'results');
cfg.inputSize     = [224 224 3];
cfg.positiveClass = "AI";
cfg.classOrder    = ["AI" "Real"];
cfg.deepLayer     = "avg_pool";
if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end

modelTitles = ["ResNet-50", "Handcrafted + RF", "Hybrid"];
nModels     = 3;

%% ----------------------------------------------------------- LOAD MODELS (cached)
% Cache the loaded models in a global so repeated runs in the SAME MATLAB
% session don't reload them (the load is the slow part). The cache key is the
% models folder plus the file timestamps, so it auto-refreshes after retraining.
global TSI_CACHE %#ok<GVMIS>
d1 = dir(fullfile(cfg.modelsDir, 'model_resnet50.mat'));
d2 = dir(fullfile(cfg.modelsDir, 'model_handcrafted_rf.mat'));
d3 = dir(fullfile(cfg.modelsDir, 'model_hybrid_rf.mat'));
cacheKey = sprintf('%s|%.6f|%.6f|%.6f', cfg.modelsDir, d1.datenum, d2.datenum, d3.datenum);

if isempty(TSI_CACHE) || ~isfield(TSI_CACHE, 'key') || ~strcmp(TSI_CACHE.key, cacheKey)
    tLoad = tic;
    Snn = load(fullfile(cfg.modelsDir, 'model_resnet50.mat'));        % ResNet-50
    Shc = load(fullfile(cfg.modelsDir, 'model_handcrafted_rf.mat'));  % handcrafted RF
    Shy = load(fullfile(cfg.modelsDir, 'model_hybrid_rf.mat'));       % hybrid RF
    TSI_CACHE = struct('key', cacheKey, 'Snn', Snn, 'Shc', Shc, 'Shy', Shy);
    fprintf('Models loaded in %.1f s (cached for next run)\n', toc(tLoad));
else
    Snn = TSI_CACHE.Snn;  Shc = TSI_CACHE.Shc;  Shy = TSI_CACHE.Shy;
    fprintf('Models reused from in-session cache (no reload).\n');
end
net        = Snn.net;
classNames = Snn.classNames;

%% ----------------------------------------------------------- SHARED FEATURES (once)
tFeat = tic;
img  = fn_readImage(IMG_PATH, cfg.inputSize);     % RGB double in [0,1]
X    = single(img * 255);                         % match the input scale
dlX  = dlarray(X, 'SSCB');

% ResNet output: class scores AND the deep embedding (one network, no reload)
scoresNN = extractdata(predict(net, dlX));        % 2x1 class scores
actDeep  = extractdata(predict(net, dlX, 'Outputs', cfg.deepLayer));
deepF    = reshape(actDeep, 1, []);               % 1 x 2048 embedding

% handcrafted features ONCE
hcF = fn_extractFeatures(IMG_PATH, cfg);          % 1 x 530
fprintf('Image features computed in %.1f s\n', toc(tFeat));

%% ----------------------------------------------------------- PREDICT (reuse the above)
predLabels = strings(nModels, 1);
predScores = zeros(nModels, 1);

% --- 1) ResNet-50 ---------------------------------------------------------
posNN         = find(classNames == cfg.positiveClass, 1);
predScores(1) = scoresNN(posNN);
[~, kNN]      = max(scoresNN);
predLabels(1) = string(classNames(kNN));

% --- 2) Handcrafted + RF --------------------------------------------------
hcZ            = fn_standardize(hcF, Shc.mu, Shc.sigma);
[predHc, scHc] = predict(Shc.model, hcZ);
posHc          = find(strcmp(Shc.model.ClassNames, char(cfg.positiveClass)), 1);
predScores(2)  = scHc(1, posHc);
predLabels(2)  = string(predHc{1});

% --- 3) Hybrid (deep + handcrafted) --------------------------------------
fusedZ         = fn_standardize([deepF, hcF], Shy.mu, Shy.sigma);
[predHy, scHy] = predict(Shy.model, fusedZ);
posHy          = find(strcmp(Shy.model.ClassNames, char(cfg.positiveClass)), 1);
predScores(3)  = scHy(1, posHy);
predLabels(3)  = string(predHy{1});

% --- print to Command Window ---------------------------------------------
fprintf('\nTesting image: %s\n', IMG_PATH);
fprintf('-----------------------------------------------------------\n');
for i = 1:nModels
    fprintf('[%-15s] -> %-4s   (P(AI) = %.4f)\n', ...
        modelTitles(i), predLabels(i), predScores(i));
end
fprintf('-----------------------------------------------------------\n');

%% ----------------------------------------------------------- DISPLAY
[~, fname, fext] = fileparts(IMG_PATH);

fig = figure('Color', 'w', 'Name', 'Single Image Test', ...
             'Position', [200 200 980 520]);

% --- left: the image ---
ax1 = subplot(1, 2, 1, 'Parent', fig);
imshow(img, 'Parent', ax1);
title(ax1, sprintf('Input image\n%s%s', fname, fext), ...
      'Interpreter', 'none', 'FontSize', 11);

% --- right: results panel ---
ax2 = subplot(1, 2, 2, 'Parent', fig);
axis(ax2, 'off');
title(ax2, 'Model Predictions', 'FontSize', 13, 'FontWeight', 'bold');

yPos = 0.82;
for i = 1:nModels
    % red for AI, green for Real
    if predLabels(i) == "AI"
        col = [0.80 0.10 0.10];
    else
        col = [0.10 0.55 0.15];
    end
    txt = sprintf('%-18s  ->  %-4s   (P(AI) = %.3f)', ...
        modelTitles(i), predLabels(i), predScores(i));
    text(ax2, 0.02, yPos, txt, 'Units', 'normalized', ...
        'FontSize', 12, 'FontName', 'Consolas', ...
        'Color', col, 'FontWeight', 'bold', 'Interpreter', 'none');
    yPos = yPos - 0.16;
end

% --- majority verdict ---
nAI = sum(predLabels == "AI");
if nAI >= 2
    verdict = 'AI-GENERATED';  vcol = [0.80 0.10 0.10];
else
    verdict = 'REAL';          vcol = [0.10 0.55 0.15];
end
text(ax2, 0.02, 0.18, sprintf('Majority verdict: %s  (%d/%d models say AI)', ...
    verdict, nAI, nModels), 'Units', 'normalized', ...
    'FontSize', 13, 'FontWeight', 'bold', 'Color', vcol, 'Interpreter', 'none');

%% ----------------------------------------------------------- SAVE
outPath = fullfile(cfg.resultsDir, 'single_image_test.png');
exportgraphics(fig, outPath, 'Resolution', 150);
fprintf('Result figure saved to %s\n', outPath);
fprintf('Majority verdict: %s\n', verdict);
