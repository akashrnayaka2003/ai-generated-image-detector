function metrics = fn_computeMetrics(trueLabels, predLabels, posScore, positiveClass)
%FN_COMPUTEMETRICS  Binary classification metrics.
%
%   metrics = fn_computeMetrics(trueLabels, predLabels, posScore, positiveClass)
%
%   trueLabels    - categorical ground truth
%   predLabels    - categorical predictions
%   posScore      - numeric score/probability for the positive class
%   positiveClass - the label treated as positive (e.g. "AI")
%
%   Returns a struct with fields:
%       accuracy, precision, recall, f1, auc,
%       TP, FP, TN, FN
%
%   AUC is computed with perfcurve; all rate metrics treat positiveClass as
%   the positive label.

    posStr = char(positiveClass);

    isTruePos = (trueLabels == posStr);
    isPredPos = (predLabels == posStr);

    TP = sum( isTruePos &  isPredPos);
    FP = sum(~isTruePos &  isPredPos);
    TN = sum(~isTruePos & ~isPredPos);
    FN = sum( isTruePos & ~isPredPos);

    accuracy  = (TP + TN) / max(1, (TP + TN + FP + FN));
    precision = TP / max(1, (TP + FP));
    recall    = TP / max(1, (TP + FN));
    if (precision + recall) < eps
        f1 = 0;
    else
        f1 = 2 * (precision * recall) / (precision + recall);
    end

    % --- AUC-ROC ---------------------------------------------------------
    auc = NaN;
    try
        [~, ~, ~, aucVal] = perfcurve(trueLabels, posScore, posStr);
        auc = aucVal;
    catch
        auc = NaN;                         % e.g. single-class edge case
    end

    metrics = struct( ...
        'accuracy',  accuracy, ...
        'precision', precision, ...
        'recall',    recall, ...
        'f1',        f1, ...
        'auc',       auc, ...
        'TP', TP, 'FP', FP, 'TN', TN, 'FN', FN);
end
