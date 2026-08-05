%% run_resnet.m
% =========================================================================
% FAST iteration on the ResNet-50 model ONLY (no handcrafted, no hybrid).
%
% Use this to try ResNet training changes (epochs, learning rate, batch size,
% subset size) and read the test metrics, without extracting handcrafted
% features or building the hybrid model. Workflow:
%   1. (Optionally) edit fn_trainResNet.m or the settings below.
%   2. Run this script  (the live training-progress plot will appear).
%   3. Read the printed test Accuracy / AUC. Repeat.
%
% Outputs go to results_resnet/ and models/model_resnet50_only.mat, so the
% official results/ and model_resnet50.mat (used by the report and PPT) are
% NOT overwritten.
% =========================================================================

clc; clear; close all;
rng(42);                                    % reproducible split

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
cfg.maxPerClass   = 2000;       % cap per class for speed (set Inf for full run)
cfg.miniBatch     = 16;         % safe for 6 GB VRAM
cfg.maxEpochs     = 5;          % lower (2-3) for quicker experiments
cfg.deepLayer     = "avg_pool"; % (unused here; kept for cfg compatibility)
cfg.resultsDir    = fullfile(pwd, 'results_resnet');    % separate folder
cfg.modelsDir     = fullfile(pwd, 'models');
if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end

fprintf('=============================================================\n');
fprintf(' RESNET-50-ONLY experiment  (no handcrafted / no hybrid)\n');
fprintf(' Dataset  : %s\n', cfg.datasetDir);
fprintf(' Cap/class: %s   Epochs: %d   Batch: %d\n', ...
        num2str(cfg.maxPerClass), cfg.maxEpochs, cfg.miniBatch);
fprintf('=============================================================\n');

%% --------------------------------------------------------------- DATA
[imdsTrain, imdsVal, imdsTest] = fn_loadData(cfg);

%% --------------------------------------------------- TRAIN + EVALUATE
tAll = tic;
out = fn_trainResNet(imdsTrain, imdsVal, imdsTest, cfg);
fprintf('Total ResNet experiment time: %.1f s\n', toc(tAll));

% save under a separate name so the official model_resnet50.mat is untouched
save(fullfile(cfg.modelsDir, 'model_resnet50_only.mat'), '-struct', 'out', '-v7.3');

%% --------------------------------------------------- SUMMARY
m = out.metrics;
fprintf('\n====================== RESNET-50 RESULT ======================\n');
fprintf('  Train time    : %.1f s\n', m.trainTimeSec);
fprintf('  TEST Accuracy : %.4f\n', m.accuracy);
fprintf('  TEST Precision: %.4f\n', m.precision);
fprintf('  TEST Recall   : %.4f\n', m.recall);
fprintf('  TEST F1       : %.4f\n', m.f1);
fprintf('  TEST AUC-ROC  : %.4f\n', m.auc);
fprintf('  Inference     : %.3f ms/image\n', m.inferPerImageMs);
fprintf('  Plots + model : %s , %s\n', cfg.resultsDir, ...
        fullfile(cfg.modelsDir, 'model_resnet50_only.mat'));
fprintf('=============================================================\n');
