function out = fn_trainHybrid(Xtrain_deep, Xtrain_hc, Ytrain, ...
                              Xval_deep,   Xval_hc,   Yval, ...
                              Xtest_deep,  Xtest_hc,  Ytest, cfg)
%FN_TRAINHYBRID  Random Forest on fused deep + handcrafted features.
%
%   out = fn_trainHybrid(Xtrain_deep, Xtrain_hc, Ytrain, ...
%                        Xval_deep,   Xval_hc,   Yval, ...
%                        Xtest_deep,  Xtest_hc,  Ytest, cfg)
%
%   Concatenates ResNet-50 embeddings with the handcrafted feature vectors,
%   standardises the fused matrix, selects the forest SIZE on the VALIDATION
%   set, and evaluates the chosen model on the held-out TEST set.
%   Returns a struct with model, standardisation stats, and metrics.

    % --- fuse feature spaces --------------------------------------------
    Xtrain = [Xtrain_deep, Xtrain_hc];
    Xval   = [Xval_deep,   Xval_hc];
    Xtest  = [Xtest_deep,  Xtest_hc];
    fprintf('   fused feature dimension: %d (deep %d + handcrafted %d)\n', ...
        size(Xtrain, 2), size(Xtrain_deep, 2), size(Xtrain_hc, 2));

    % --- standardise using TRAIN stats only -----------------------------
    [XtrainZ, mu, sigma] = fn_standardize(Xtrain);
    XvalZ                = fn_standardize(Xval,  mu, sigma);
    XtestZ               = fn_standardize(Xtest, mu, sigma);

    classNames = cfg.classOrder;

    % --- select numTrees on the VALIDATION set, then fit final model -----
    fprintf('   Tuning Hybrid Random Forest on validation set:\n');
    tTrain = tic;
    [model, bestNT, valTrace] = fn_tuneTreeBagger( ...
        XtrainZ, Ytrain, XvalZ, Yval, cfg.numTreesGrid, cfg);
    trainTime = toc(tTrain);

    oobErr   = oobError(model);
    finalOOB = oobErr(end);
    bestValAcc = max(valTrace(:, 2));
    fprintf('   Hybrid RF OOB error = %.4f\n', finalOOB);

    % --- inference + timing ---------------------------------------------
    tInfer = tic;
    [predStr, scoreMat] = predict(model, XtestZ);
    inferTime = toc(tInfer);

    predLabels = categorical(predStr, cellstr(classNames));

    posIdx   = find(strcmp(model.ClassNames, char(cfg.positiveClass)), 1);
    posScore = scoreMat(:, posIdx);

    metrics = fn_computeMetrics(Ytest, predLabels, posScore, cfg.positiveClass);
    metrics.modelName       = 'Hybrid (ResNet+HC+RF)';
    metrics.trainTimeSec    = trainTime;
    metrics.inferPerImageMs = 1000 * inferTime / size(Xtest, 1);
    metrics.oobError        = finalOOB;
    metrics.numTrees        = bestNT;        % chosen on validation
    metrics.valAccuracy     = bestValAcc;    % validation accuracy at that size

    % --- plots -----------------------------------------------------------
    fn_plotConfusion(Ytest, predLabels, 'Hybrid', ...
        fullfile(cfg.resultsDir, 'confusion_hybrid.png'));
    fn_plotROC(Ytest, posScore, cfg.positiveClass, 'Hybrid', ...
        fullfile(cfg.resultsDir, 'roc_hybrid.png'));

    fprintf('   Hybrid  test Acc=%.4f  F1=%.4f  AUC=%.4f  | trees=%d val=%.4f (train %.1fs)\n', ...
        metrics.accuracy, metrics.f1, metrics.auc, bestNT, bestValAcc, trainTime);

    out = struct('model', model, 'mu', mu, 'sigma', sigma, ...
                 'classNames', classNames, 'metrics', metrics);
end
