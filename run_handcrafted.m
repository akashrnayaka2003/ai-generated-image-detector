%% run_handcrafted.m
% =========================================================================
% FAST iteration on the HANDCRAFTED model ONLY (no ResNet, no hybrid).
%
% Use this to measure how changes to fn_extractFeatures.m affect accuracy
% without paying for ResNet-50 training or deep-feature extraction. Workflow:
%   1. Edit fn_extractFeatures.m (add/improve a descriptor).
%   2. Run this script.
%   3. Read the printed test Accuracy / AUC. Repeat.
%
% Outputs go to results_handcrafted/ so the official results/ (used by the
% report and PPT) are NOT overwritten.
% =========================================================================

clc; clear; close all;
rng(42);                                    % reproducible split + RF

%% --------------------------------------------------------------- CONFIG
cfg = struct();
% <<< choose your dataset here >>>
cfg.datasetDir   = 'D:\140k_real_fake_faces\real_vs_fake\real-vs-fake\train';  % faces
% cfg.datasetDir = 'D:\dataset';            % or the general GAN+diffusion set

cfg.classOrder    = ["AI" "Real"];
cfg.positiveClass = "AI";
cfg.inputSize     = [224 224 3];
cfg.trainRatio    = 0.80;
cfg.valRatio      = 0.10;
cfg.maxPerClass   = 4000;       % cap per class for speed (set Inf for full run)
cfg.numTrees      = 200;
cfg.numTreesGrid  = [50 100 200 300];
cfg.minLeafSize   = 5;
cfg.resultsDir    = fullfile(pwd, 'results_handcrafted');   % separate folder
cfg.modelsDir     = fullfile(pwd, 'models');
if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end

fprintf('=============================================================\n');
fprintf(' HANDCRAFTED-ONLY experiment  (no ResNet / no hybrid)\n');
fprintf(' Dataset : %s\n', cfg.datasetDir);
fprintf(' Cap/class: %s\n', num2str(cfg.maxPerClass));
fprintf('=============================================================\n');

%% --------------------------------------------------------------- DATA
[imdsTrain, imdsVal, imdsTest] = fn_loadData(cfg);

%% --------------------------------------------------- FEATURE EXTRACTION
tFeat = tic;
fprintf('\nExtracting handcrafted features (train) ...\n');
[Xtrain, Ytrain] = fn_buildFeatureMatrix(imdsTrain, cfg);
fprintf('Extracting handcrafted features (validation) ...\n');
[Xval,   Yval ]  = fn_buildFeatureMatrix(imdsVal,   cfg);
fprintf('Extracting handcrafted features (test) ...\n');
[Xtest,  Ytest]  = fn_buildFeatureMatrix(imdsTest,  cfg);
fprintf('Feature dimension D = %d  | extraction time %.1f s\n', ...
        size(Xtrain, 2), toc(tFeat));

%% --------------------------------------------------- TRAIN + EVALUATE
out = fn_trainHandcraftedRF(Xtrain, Ytrain, Xval, Yval, Xtest, Ytest, cfg);

% save under a separate name so the main handcrafted model is untouched
save(fullfile(cfg.modelsDir, 'model_handcrafted_only.mat'), '-struct', 'out', '-v7.3');

%% --------------------------------------------------- SUMMARY
m = out.metrics;
fprintf('\n===================== HANDCRAFTED RESULT =====================\n');
fprintf('  Feature dim   : %d\n', size(Xtrain, 2));
fprintf('  Trees (val)   : %d   | validation acc %.4f\n', m.numTrees, m.valAccuracy);
fprintf('  TEST Accuracy : %.4f\n', m.accuracy);
fprintf('  TEST Precision: %.4f\n', m.precision);
fprintf('  TEST Recall   : %.4f\n', m.recall);
fprintf('  TEST F1       : %.4f\n', m.f1);
fprintf('  TEST AUC-ROC  : %.4f\n', m.auc);
fprintf('  Plots + model : %s , %s\n', cfg.resultsDir, ...
        fullfile(cfg.modelsDir, 'model_handcrafted_only.mat'));
fprintf('=============================================================\n');
