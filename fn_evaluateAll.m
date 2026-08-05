function fn_evaluateAll(allResults, cfg)
%FN_EVALUATEALL  Aggregate every model's metrics, print + save a comparison.
%
%   fn_evaluateAll(allResults, cfg)
%
%   allResults - struct whose fields are per-model metric structs (each as
%                returned by fn_computeMetrics plus timing fields).
%
%   Prints a formatted table to the Command Window and writes
%   results/model_comparison.csv.

    modelKeys = fieldnames(allResults);
    nModels   = numel(modelKeys);

    % --- collect rows ----------------------------------------------------
    Model       = strings(nModels, 1);
    Accuracy    = zeros(nModels, 1);
    Precision   = zeros(nModels, 1);
    Recall      = zeros(nModels, 1);
    F1          = zeros(nModels, 1);
    AUC         = zeros(nModels, 1);
    TrainTimeS  = zeros(nModels, 1);
    InferMsImg  = zeros(nModels, 1);

    for i = 1:nModels
        m = allResults.(modelKeys{i});
        if isfield(m, 'modelName'); Model(i) = string(m.modelName);
        else;                       Model(i) = string(modelKeys{i}); end
        Accuracy(i)   = m.accuracy;
        Precision(i)  = m.precision;
        Recall(i)     = m.recall;
        F1(i)         = m.f1;
        AUC(i)        = m.auc;
        TrainTimeS(i) = m.trainTimeSec;
        InferMsImg(i) = m.inferPerImageMs;
    end

    T = table(Model, Accuracy, Precision, Recall, F1, AUC, ...
              TrainTimeS, InferMsImg);

    % --- pretty print ----------------------------------------------------
    fprintf('\n==================== MODEL COMPARISON ====================\n');
    fprintf('%-24s %8s %8s %8s %8s %8s %10s %10s\n', ...
        'Model','Acc','Prec','Recall','F1','AUC','Train(s)','Inf(ms)');
    fprintf('-----------------------------------------------------------------------------------------------\n');
    for i = 1:nModels
        fprintf('%-24s %8.4f %8.4f %8.4f %8.4f %8.4f %10.1f %10.3f\n', ...
            Model(i), Accuracy(i), Precision(i), Recall(i), F1(i), AUC(i), ...
            TrainTimeS(i), InferMsImg(i));
    end
    fprintf('===============================================================================================\n');

    % --- save CSV --------------------------------------------------------
    csvPath = fullfile(cfg.resultsDir, 'model_comparison.csv');
    writetable(T, csvPath);
    fprintf('Comparison table saved to %s\n', csvPath);
end
