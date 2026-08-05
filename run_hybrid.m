%% run_hybrid.m
% =========================================================================
% FAST iteration on the HYBRID (fusion) model ONLY — reuses a SAVED ResNet
% so ResNet is NOT retrained. It extracts deep features (from the saved net)
% and handcrafted features on the same images, fuses them, trains/tunes the
% hybrid Random Forest, and reports test metrics.
%
% IMPORTANT (no data leakage): keep the dataset / cap / ratio settings below
% IDENTICAL to the run that produced the ResNet .mat being loaded. Because
% the split is seeded with rng(42), this reproduces the exact same
% train/val/test partition, so the hybrid's test set is the same held-out set
% the ResNet never trained on.
%
% Outputs go to results_hybrid/ and models/model_hybrid_only.mat, leaving the
% official results/ and model_hybrid_rf.mat untouched.
% =========================================================================

clc; clear; close all;
rng(42);                                    % reproduce the same split

%% --------------------------------------------------------------- CONFIG
cfg = struct();
% <<< must match the run_resnet settings that produced the saved net >>>
cfg.datasetDir   = 'D:\140k_real_fake_faces\real_vs_fake\real-vs-fake\train';  % faces
% cfg.datasetDir = 'D:\dataset';

cfg.classOrder    = ["AI" "Real"];
cfg.positiveClass = "AI";
cfg.inputSize     = [224 224 3];
cfg.trainRatio    = 0.80;
cfg.valRatio      = 0.10;
cfg.maxPerClass   = 2000;       % keep equal to the run_resnet run
cfg.miniBatch     = 16;
cfg.deepLayer     = "avg_pool"; % ResNet-50 embedding layer (2048-d)
cfg.numTrees      = 200;
cfg.numTreesGrid  = [50 100 200 300];
cfg.minLeafSize   = 5;
cfg.resultsDir    = fullfile(pwd, 'results_hybrid');    % separate folder
cfg.modelsDir     = fullfile(pwd, 'models');
% which saved ResNet to reuse (falls back to the official model if absent)
cfg.resnetFile    = 'model_resnet50_only.mat';
if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end

%% --------------------------------------------------- LOAD SAVED RESNET
netPath = fullfile(cfg.modelsDir, cfg.resnetFile);
if ~isfile(netPath)
    netPath = fullfile(cfg.modelsDir, 'model_resnet50.mat');   % fallback
end
if ~isfile(netPath)
    error('run_hybrid:NoNet', ['No saved ResNet found. Run run_resnet.m ', ...
          'first (or train via main.m) to create a model in models/.']);
end
S = load(netPath); net = S.net;
fprintf('=============================================================\n');
fprintf(' HYBRID-ONLY experiment  (reuses saved ResNet — no retraining)\n');
fprintf(' ResNet   : %s\n', netPath);
fprintf(' Dataset  : %s   Cap/class: %s\n', cfg.datasetDir, num2str(cfg.maxPerClass));
fprintf('=============================================================\n');

%% --------------------------------------------------------------- DATA
[imdsTrain, imdsVal, imdsTest] = fn_loadData(cfg);

%% --------------------------------------------------- FEATURES
fprintf('\nExtracting ResNet-50 deep features ...\n');
Xtrain_deep = fn_extractDeepFeatures(net, imdsTrain, cfg);
Xval_deep   = fn_extractDeepFeatures(net, imdsVal,   cfg);
Xtest_deep  = fn_extractDeepFeatures(net, imdsTest,  cfg);

fprintf('Extracting handcrafted features ...\n');
[Xtrain_hc, Ytrain] = fn_buildFeatureMatrix(imdsTrain, cfg);
[Xval_hc,   Yval ]  = fn_buildFeatureMatrix(imdsVal,   cfg);
[Xtest_hc,  Ytest]  = fn_buildFeatureMatrix(imdsTest,  cfg);

%% --------------------------------------------------- TRAIN + EVALUATE
out = fn_trainHybrid(Xtrain_deep, Xtrain_hc, Ytrain, ...
                     Xval_deep,   Xval_hc,   Yval, ...
                     Xtest_deep,  Xtest_hc,  Ytest, cfg);

save(fullfile(cfg.modelsDir, 'model_hybrid_only.mat'), '-struct', 'out', '-v7.3');

%% --------------------------------------------------- SUMMARY
m = out.metrics;
fprintf('\n======================= HYBRID RESULT ========================\n');
fprintf('  Deep dim %d + Handcrafted dim %d = Fused %d\n', ...
        size(Xtrain_deep, 2), size(Xtrain_hc, 2), ...
        size(Xtrain_deep, 2) + size(Xtrain_hc, 2));
fprintf('  Trees (val)   : %d   | validation acc %.4f\n', m.numTrees, m.valAccuracy);
fprintf('  TEST Accuracy : %.4f\n', m.accuracy);
fprintf('  TEST Precision: %.4f\n', m.precision);
fprintf('  TEST Recall   : %.4f\n', m.recall);
fprintf('  TEST F1       : %.4f\n', m.f1);
fprintf('  TEST AUC-ROC  : %.4f\n', m.auc);
fprintf('  Plots + model : %s , %s\n', cfg.resultsDir, ...
        fullfile(cfg.modelsDir, 'model_hybrid_only.mat'));
fprintf('=============================================================\n');
