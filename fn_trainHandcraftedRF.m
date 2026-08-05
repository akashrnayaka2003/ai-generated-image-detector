function out = fn_trainHandcraftedRF(Xtrain, Ytrain, Xval, Yval, Xtest, Ytest, cfg)
%FN_TRAINHANDCRAFTEDRF  Random Forest on handcrafted features (TreeBagger).
%
%   out = fn_trainHandcraftedRF(Xtrain, Ytrain, Xval, Yval, Xtest, Ytest, cfg)
%
%   The forest SIZE (number of trees) is selected on the VALIDATION set via
%   fn_tuneTreeBagger; the chosen model is then evaluated once on the
%   held-out TEST set. Returns a struct:
%       .model     - TreeBagger (selected size, OOB enabled)
%       .mu/.sigma - standardisation stats (for inference reuse)
%       .classNames
%       .metrics   - struct from fn_computeMetrics (+ timing/selection fields)
%
%   TreeBagger is used instead of fitcensemble specifically so OOB error is
%   available for diagnostics.

    % --- standardise columns using TRAIN stats only ---------------------
    [XtrainZ, mu, sigma] = fn_standardize(Xtrain);
    XvalZ                = fn_standardize(Xval,  mu, sigma);
    XtestZ               = fn_standardize(Xtest, mu, sigma);

    classNames = cfg.classOrder;

    % --- select numTrees on the VALIDATION set, then fit final model -----
    fprintf('   Tuning Random Forest on validation set:\n');
    tTrain = tic;
    [model, bestNT, valTrace] = fn_tuneTreeBagger( ...
        XtrainZ, Ytrain, XvalZ, Yval, cfg.numTreesGrid, cfg);
    trainTime = toc(tTrain);

    % --- out-of-bag error (TreeBagger-only diagnostic) ------------------
    oobErr = oobError(model);
    finalOOB = oobErr(end);
    bestValAcc = max(valTrace(:, 2));
    fprintf('   Random Forest OOB error = %.4f\n', finalOOB);

    % --- inference + timing ---------------------------------------------
    tInfer = tic;
    [predStr, scoreMat] = predict(model, XtestZ);
    inferTime = toc(tInfer);

    predLabels = categorical(predStr, cellstr(classNames));

    % positive-class score column (TreeBagger orders by model.ClassNames)
    posIdx   = find(strcmp(model.ClassNames, char(cfg.positiveClass)), 1);
    posScore = scoreMat(:, posIdx);

    metrics = fn_computeMetrics(Ytest, predLabels, posScore, cfg.positiveClass);
    metrics.modelName       = 'Handcrafted+RF';
    metrics.trainTimeSec    = trainTime;
    metrics.inferPerImageMs = 1000 * inferTime / size(Xtest, 1);
    metrics.oobError        = finalOOB;
    metrics.numTrees        = bestNT;        % chosen on validation
    metrics.valAccuracy     = bestValAcc;    % validation accuracy at that size

    % --- plots -----------------------------------------------------------
    fn_plotConfusion(Ytest, predLabels, 'Handcrafted+RF', ...
        fullfile(cfg.resultsDir, 'confusion_handcrafted_rf.png'));
    fn_plotROC(Ytest, posScore, cfg.positiveClass, 'Handcrafted+RF', ...
        fullfile(cfg.resultsDir, 'roc_handcrafted_rf.png'));

    fprintf('   Handcrafted+RF  test Acc=%.4f  F1=%.4f  AUC=%.4f  | trees=%d val=%.4f (train %.1fs)\n', ...
        metrics.accuracy, metrics.f1, metrics.auc, bestNT, bestValAcc, trainTime);

    out = struct('model', model, 'mu', mu, 'sigma', sigma, ...
                 'classNames', classNames, 'metrics', metrics);
end
