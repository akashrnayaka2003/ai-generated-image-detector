%% run_ablation.m
% =========================================================================
% Ablation study for the handcrafted pipeline.
%
% Re-extracts the handcrafted feature matrix over the FULL dataset using the
% same split as main.m (rng(42), 80/20), then trains a separate Random
% Forest on each feature group and on the full concatenation. Reports
% test-set Accuracy and AUC for each.
%
% The handcrafted vector produced by fn_extractFeatures (530-d) has a fixed
% layout:
%     FFT   = columns   1 :   9   (radial spectrum 8 + HF ratio 1)
%     Noise = columns  10 :  13   (mean/std/kurtosis/skewness)
%     LBP   = columns  14 : 503   (rotation-invariant, 10 bins x 49 cells)
%     GLCM  = columns 504 : 507   (contrast/correlation/energy/homogeneity)
%     Edges = columns 508 : 511   (edge density + Sobel mean/std/max)
%     RGB   = columns 512 : 526   (per-channel stats 12 + channel corr 3)
%     DCT   = columns 527 : 530   (8x8 block-std mean/std/max/min)
%
% Output: results/ablation_results.csv  (+ printed table)
% =========================================================================

clc; clear;
rng(42);                                    % identical seed to main.m

cfg = struct();
cfg.datasetDir    = 'D:\test_dataset_2';
cfg.resultsDir    = fullfile(pwd, 'results');
cfg.inputSize     = [224 224 3];
cfg.trainRatio    = 0.80;
cfg.valRatio      = 0.10;     % test = remaining 10% (matches main.m split)
cfg.positiveClass = "AI";
cfg.classOrder    = ["AI" "Real"];
cfg.numTrees      = 200;
if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end

%% --- data + handcrafted features (same pipeline as main.m) -------------
% (validation split is unused here; the ablation RFs use OOB internally)
[imdsTrain, ~, imdsTest] = fn_loadData(cfg);   % validation split not needed here

fprintf('\nExtracting handcrafted features (train) ...\n');
[Xtrain, Ytrain] = fn_buildFeatureMatrix(imdsTrain, cfg);
fprintf('Extracting handcrafted features (test) ...\n');
[Xtest,  Ytest ] = fn_buildFeatureMatrix(imdsTest,  cfg);

%% --- feature-group column ranges --------------------------------------
groups = struct( ...
    'name', {'FFT', 'Noise', 'LBP', 'GLCM', 'Edges', 'RGB', 'DCT', ...
             'All (530-d)'}, ...
    'cols', {1:9, 10:13, 14:503, 504:507, 508:511, 512:526, 527:530, 1:530});

%% --- train a Random Forest per group ----------------------------------
nG       = numel(groups);
Group    = strings(nG, 1);
Accuracy = zeros(nG, 1);
AUC      = zeros(nG, 1);

for g = 1:nG
    cols = groups(g).cols;

    [XtrZ, mu, sigma] = fn_standardize(Xtrain(:, cols));
    XteZ              = fn_standardize(Xtest(:, cols), mu, sigma);

    mdl = TreeBagger(cfg.numTrees, XtrZ, Ytrain, ...
        'Method', 'classification', 'OOBPrediction', 'off', ...
        'MinLeafSize', 5);   % cap depth -> compact, fast-loading forest

    [predStr, scoreMat] = predict(mdl, XteZ);
    predLabels = categorical(predStr, cellstr(cfg.classOrder));

    posIdx   = find(strcmp(mdl.ClassNames, char(cfg.positiveClass)), 1);
    posScore = scoreMat(:, posIdx);

    m = fn_computeMetrics(Ytest, predLabels, posScore, cfg.positiveClass);

    Group(g)    = string(groups(g).name);
    Accuracy(g) = m.accuracy;
    AUC(g)      = m.auc;

    fprintf('  %-26s Acc=%.4f  AUC=%.4f\n', groups(g).name, m.accuracy, m.auc);
end

%% --- save -------------------------------------------------------------
T = table(Group, Accuracy, AUC);
csvPath = fullfile(cfg.resultsDir, 'ablation_results.csv');
writetable(T, csvPath);

fprintf('\n================= ABLATION (handcrafted) =================\n');
disp(T);
fprintf('Saved to %s\n', csvPath);
