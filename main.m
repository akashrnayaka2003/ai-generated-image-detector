%% main.m
% =========================================================================
% Detection of AI-Generated Images vs Real Images
% Platform : MATLAB R2025b
% Hardware : NVIDIA RTX 3050 6GB
%
% Entry point. Calls every module in order:
%   1. Configuration
%   2. Data loading / splitting          (fn_loadData)
%   3. Model A : ResNet-50 transfer       (fn_trainResNet)
%   4. Handcrafted feature extraction     (fn_buildFeatureMatrix -> fn_extractFeatures)
%   5. Model B : Handcrafted + RandomForest (fn_trainHandcraftedRF)
%   6. Model C : Hybrid (deep + handcrafted + RF) (fn_trainHybrid)
%   7. Aggregate comparison               (fn_evaluateAll)
%   8. Grad-CAM visualisation for ResNet-50 (fn_gradCAM)
%
% No global variables. Each module is self-contained.
% =========================================================================

clc; clear; close all;

%% ---------------------------------------------------------------- CONFIG
rng(42);                                    % fixed seed for reproducibility

cfg = struct();
cfg.datasetDir  = 'D:\140k_real_fake_faces\real_vs_fake\real-vs-fake';   % the PARENT  % fake/real faces
cfg.resultsDir   = fullfile(pwd, 'results');        % plots + csv
cfg.modelsDir    = fullfile(pwd, 'models');         % saved .mat models
cfg.inputSize    = [224 224 3];                     % network / feature input
cfg.trainRatio   = 0.80;                            % 80% train (single-folder mode)
cfg.valRatio     = 0.10;                            % 10% validation (test = 10%)
cfg.maxPerClass = inf;                              % cap images/class (Inf = all; % use every image
                                                    % 5000 -> 10k total, tractable)
cfg.positiveClass= "AI";                            % positive label = AI-generated
cfg.miniBatch    = 16;                              % safe for 6GB VRAM
cfg.maxEpochs    = 5;                               % transfer-learning epochs
cfg.numTrees     = 200;                             % TreeBagger trees (fallback)
cfg.numTreesGrid = [50 100 200 300];                % RF sizes tried on val set
cfg.minLeafSize  = 5;                               % caps tree depth -> compact,
                                                    % fast-loading, less-overfit RF
cfg.deepLayer    = "avg_pool";                      % ResNet-50 feature layer
cfg.classOrder   = ["AI" "Real"];                   % canonical class order

% Create output folders (these are data folders, not code folders)
if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end
if ~exist(cfg.modelsDir,  'dir'); mkdir(cfg.modelsDir);  end

fprintf('=================================================================\n');
fprintf(' AI-Generated vs Real Image Detection  (MATLAB R2025b)\n');
fprintf('=================================================================\n');

%% ------------------------------------------------------- 1. LOAD DATA
[imdsTrain, imdsVal, imdsTest] = fn_loadData(cfg);

%% ------------------------------------------------------- 2. RESNET-50
% ResNet-50 uses the validation set for best-checkpoint selection; the test
% set is reserved for final evaluation. The handcrafted/hybrid Random Forests
% train on imdsTrain and are scored on imdsTest (they use OOB internally, so
% they do not consume the validation split).
fprintf('\n>>> [Model A] ResNet-50 transfer learning ...\n');
resnetOut = fn_trainResNet(imdsTrain, imdsVal, imdsTest, cfg);
save(fullfile(cfg.modelsDir, 'model_resnet50.mat'), '-struct', 'resnetOut', '-v7.3');

%% ------------------------------ 3. HANDCRAFTED FEATURE MATRICES
fprintf('\n>>> Extracting handcrafted features (train) ...\n');
[Xtrain_hc, Ytrain] = fn_buildFeatureMatrix(imdsTrain, cfg);
fprintf('>>> Extracting handcrafted features (validation) ...\n');
[Xval_hc,  Yval ]   = fn_buildFeatureMatrix(imdsVal,  cfg);
fprintf('>>> Extracting handcrafted features (test) ...\n');
[Xtest_hc,  Ytest ] = fn_buildFeatureMatrix(imdsTest,  cfg);

%% ------------------------------ 4. HANDCRAFTED + RANDOM FOREST
fprintf('\n>>> [Model B] Handcrafted + Random Forest ...\n');
rfOut = fn_trainHandcraftedRF(Xtrain_hc, Ytrain, Xval_hc, Yval, Xtest_hc, Ytest, cfg);
save(fullfile(cfg.modelsDir, 'model_handcrafted_rf.mat'), '-struct', 'rfOut', '-v7.3');

%% ------------------------------ 5. DEEP FEATURES FOR HYBRID
fprintf('\n>>> Extracting ResNet-50 deep features (train) ...\n');
Xtrain_deep = fn_extractDeepFeatures(resnetOut.net, imdsTrain, cfg);
fprintf('>>> Extracting ResNet-50 deep features (validation) ...\n');
Xval_deep   = fn_extractDeepFeatures(resnetOut.net, imdsVal,   cfg);
fprintf('>>> Extracting ResNet-50 deep features (test) ...\n');
Xtest_deep  = fn_extractDeepFeatures(resnetOut.net, imdsTest,  cfg);

%% ------------------------------ 6. HYBRID MODEL
fprintf('\n>>> [Model C] Hybrid (ResNet-50 features + Handcrafted + RF) ...\n');
hybridOut = fn_trainHybrid(Xtrain_deep, Xtrain_hc, Ytrain, ...
                           Xval_deep,   Xval_hc,   Yval, ...
                           Xtest_deep,  Xtest_hc,  Ytest, cfg);
save(fullfile(cfg.modelsDir, 'model_hybrid_rf.mat'), '-struct', 'hybridOut', '-v7.3');

%% ------------------------------ 7. AGGREGATE COMPARISON
fprintf('\n>>> Building comparison table ...\n');
allResults = struct();
allResults.ResNet50      = resnetOut.metrics;
allResults.Handcrafted_RF= rfOut.metrics;
allResults.Hybrid_RF     = hybridOut.metrics;
fn_evaluateAll(allResults, cfg);

%% ------------------------------ 8. GRAD-CAM (ResNet-50)
fprintf('\n>>> Generating Grad-CAM visualisation ...\n');
sampleFile = imdsTest.Files{1};
fn_gradCAM(resnetOut.net, sampleFile, resnetOut.classNames, cfg);

fprintf('\nAll done. Models in "%s", results in "%s".\n', cfg.modelsDir, cfg.resultsDir);