function metrics = fn_evaluateDataset(datasetDir, modelType, cfg)
%FN_EVALUATEDATASET  Evaluate a saved model on a separate image dataset.
%
%   metrics = fn_evaluateDataset(datasetDir, modelType)
%   metrics = fn_evaluateDataset(datasetDir, modelType, cfg)
%
%   Runs INFERENCE ONLY (no training) using the trained model saved by
%   main.m. Nothing is re-fitted; the stored pre-processing statistics are
%   reused so results match the original training pipeline.
%
%   INPUTS
%     datasetDir - folder to evaluate. Two layouts are supported:
%                    * labelled:  <dir>/AI/*  and <dir>/Real/*  (or ai/real)
%                                 -> metrics + confusion + ROC are produced
%                    * unlabelled: a flat folder of images
%                                 -> predictions only (no metrics possible)
%     modelType  - 'resnet' | 'handcrafted' | 'hybrid'
%     cfg        - optional config struct (as in main.m). If omitted a
%                  sensible default is built.
%
%   OUTPUT
%     metrics    - struct from fn_computeMetrics (+ timing), or [] when the
%                  dataset is unlabelled.
%
%   A per-image predictions CSV is always written to the results folder.

    % --- default config -------------------------------------------------
    if nargin < 3 || isempty(cfg)
        cfg = struct();
        cfg.modelsDir    = fullfile(pwd, 'models');
        cfg.resultsDir   = fullfile(pwd, 'results');
        cfg.inputSize    = [224 224 3];
        cfg.trainRatio   = 0.80;
        cfg.positiveClass= "AI";
        cfg.classOrder   = ["AI" "Real"];
        cfg.deepLayer    = "avg_pool";
        cfg.miniBatch    = 16;
        cfg.numTrees     = 200;
    end
    if ~exist(cfg.resultsDir, 'dir'); mkdir(cfg.resultsDir); end

    modelType = lower(string(modelType));

    % --- build datastore -------------------------------------------------
    if ~exist(datasetDir, 'dir')
        error('fn_evaluateDataset:NoDir', 'Folder not found: %s', datasetDir);
    end
    imds = imageDatastore(datasetDir, ...
        'IncludeSubfolders', true, 'LabelSource', 'foldernames');

    % decide whether ground-truth labels are available (case-insensitive)
    canon     = cellstr(cfg.classOrder);
    rawCats   = categories(imds.Labels);
    isLabelled = all(ismember(lower(rawCats), lower(canon))) && numel(rawCats) >= 1;

    if isLabelled
        % normalise label names/order exactly like fn_loadData
        labels  = imds.Labels;
        newCats = rawCats;
        for c = 1:numel(rawCats)
            hit = find(strcmpi(rawCats{c}, canon), 1);
            if ~isempty(hit); newCats{c} = canon{hit}; end
        end
        labels      = renamecats(labels, rawCats, newCats);
        labels      = setcats(labels, canon);
        imds.Labels = labels;
        trueLabels  = imds.Labels;
    else
        trueLabels = [];
        fprintf('No class sub-folders detected -> predictions only (no metrics).\n');
    end

    fprintf('Evaluating %d images with model "%s" ...\n', numel(imds.Files), modelType);

    % --- run inference for the requested model --------------------------
    tInfer = tic;
    switch modelType
        case "resnet"
            S          = load(fullfile(cfg.modelsDir, 'model_resnet50.mat'));
            net        = S.net;
            classNames = S.classNames;
            aug = augmentedImageDatastore(cfg.inputSize, imds, ...
                'ColorPreprocessing', 'gray2rgb');
            scores = minibatchpredict(net, aug, ...
                'MiniBatchSize', cfg.miniBatch, 'ExecutionEnvironment', 'auto');
            posIdx     = find(classNames == cfg.positiveClass, 1);
            posScore   = scores(:, posIdx);
            predStr    = scores2label(scores, classNames);
            predLabels = categorical(cellstr(predStr), canon);

        case "handcrafted"
            S     = load(fullfile(cfg.modelsDir, 'model_handcrafted_rf.mat'));
            model = S.model;
            X     = fn_buildFeatureMatrix(imds, cfg);
            Xz    = fn_standardize(X, S.mu, S.sigma);
            [predStr, scoreMat] = predict(model, Xz);
            posIdx     = find(strcmp(model.ClassNames, char(cfg.positiveClass)), 1);
            posScore   = scoreMat(:, posIdx);
            predLabels = categorical(predStr, canon);

        case "hybrid"
            Srf   = load(fullfile(cfg.modelsDir, 'model_hybrid_rf.mat'));
            Snn   = load(fullfile(cfg.modelsDir, 'model_resnet50.mat'));
            model = Srf.model;
            net   = Snn.net;
            Xdeep = fn_extractDeepFeatures(net, imds, cfg);
            Xhc   = fn_buildFeatureMatrix(imds, cfg);
            fused = [Xdeep, Xhc];
            Xz    = fn_standardize(fused, Srf.mu, Srf.sigma);
            [predStr, scoreMat] = predict(model, Xz);
            posIdx     = find(strcmp(model.ClassNames, char(cfg.positiveClass)), 1);
            posScore   = scoreMat(:, posIdx);
            predLabels = categorical(predStr, canon);

        otherwise
            error('fn_evaluateDataset:BadType', ...
                'modelType must be ''resnet'', ''handcrafted'' or ''hybrid''.');
    end
    inferTime = toc(tInfer);

    % --- save per-image predictions CSV ---------------------------------
    fileNames = string(imds.Files);
    Tpred = table(fileNames, string(predLabels), posScore, ...
        'VariableNames', {'File', 'Predicted', 'Score_AI'});
    if isLabelled
        Tpred.TrueLabel = string(trueLabels);
    end
    csvName = sprintf('predictions_%s.csv', modelType);
    csvPath = fullfile(cfg.resultsDir, csvName);
    writetable(Tpred, csvPath);
    fprintf('Per-image predictions saved to %s\n', csvPath);

    % --- metrics (only if labelled) -------------------------------------
    metrics = [];
    if isLabelled
        metrics = fn_computeMetrics(trueLabels, predLabels, posScore, cfg.positiveClass);
        metrics.modelName       = char(modelType);
        metrics.inferPerImageMs = 1000 * inferTime / numel(imds.Files);

        fn_plotConfusion(trueLabels, predLabels, char(modelType), ...
            fullfile(cfg.resultsDir, sprintf('eval_confusion_%s.png', modelType)));
        fn_plotROC(trueLabels, posScore, cfg.positiveClass, char(modelType), ...
            fullfile(cfg.resultsDir, sprintf('eval_roc_%s.png', modelType)));

        fprintf('\n--- %s on separate dataset (%d images) ---\n', ...
            upper(modelType), numel(imds.Files));
        fprintf('  Accuracy  : %.4f\n', metrics.accuracy);
        fprintf('  Precision : %.4f\n', metrics.precision);
        fprintf('  Recall    : %.4f\n', metrics.recall);
        fprintf('  F1-score  : %.4f\n', metrics.f1);
        fprintf('  AUC-ROC   : %.4f\n', metrics.auc);
        fprintf('  Inference : %.3f ms/image\n', metrics.inferPerImageMs);
    end
end
