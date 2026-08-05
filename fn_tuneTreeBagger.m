function [model, bestNT, valTrace] = fn_tuneTreeBagger(Xtr, Ytr, Xval, Yval, grid, cfg)
%FN_TUNETREEBAGGER  Select a TreeBagger size using the VALIDATION set.
%
%   [model, bestNT, valTrace] = fn_tuneTreeBagger(Xtr, Ytr, Xval, Yval, grid, cfg)
%
%   For each candidate number of trees in GRID, a TreeBagger is trained on
%   (Xtr, Ytr) and evaluated on the validation set (Xval, Yval). The size
%   with the highest validation accuracy is selected (ties favour the smaller
%   forest). A FINAL model of the chosen size is then re-fitted with
%   out-of-bag prediction enabled so the OOB diagnostic remains available.
%
%   INPUTS  (features must already be standardised with TRAIN statistics)
%     Xtr,Ytr   - training features / labels
%     Xval,Yval - validation features / labels (categorical)
%     grid      - vector of candidate tree counts, e.g. [50 100 200 300]
%     cfg       - config (uses cfg.classOrder)
%
%   OUTPUTS
%     model    - final TreeBagger (chosen size, OOBPrediction on)
%     bestNT   - selected number of trees
%     valTrace - [numel(grid) x 2] table of [numTrees, validationAccuracy]

    classNames = cellstr(cfg.classOrder);
    nGrid      = numel(grid);
    valTrace   = zeros(nGrid, 2);
    bestAcc    = -inf;
    bestNT     = grid(1);

    % Minimum leaf size caps tree depth. Without it, weakly-separable features
    % (e.g. handcrafted cues on faces) grow huge, deep, overfitted trees that
    % bloat the saved model and make it extremely slow to load. A small cap
    % keeps the model compact, fast to load, and usually generalises better.
    if isfield(cfg, 'minLeafSize') && ~isempty(cfg.minLeafSize)
        minLeaf = cfg.minLeafSize;
    else
        minLeaf = 5;
    end

    for i = 1:nGrid
        nt = grid(i);

        % train a candidate (OOB off here -> faster during the search)
        cand = TreeBagger(nt, Xtr, Ytr, ...
            'Method', 'classification', 'OOBPrediction', 'off', ...
            'MinLeafSize', minLeaf);

        % score it on the VALIDATION set
        predStr = predict(cand, Xval);
        predLab = categorical(predStr, classNames);
        valAcc  = mean(predLab == Yval);

        valTrace(i, :) = [nt, valAcc];
        fprintf('      numTrees=%-4d  val acc=%.4f\n', nt, valAcc);

        if valAcc > bestAcc          % strict > -> ties keep the smaller forest
            bestAcc = valAcc;
            bestNT  = nt;
        end
    end

    fprintf('      -> selected numTrees=%d (val acc=%.4f)\n', bestNT, bestAcc);

    % refit the chosen size with OOB enabled for the final diagnostic
    model = TreeBagger(bestNT, Xtr, Ytr, ...
        'Method', 'classification', ...
        'OOBPrediction', 'on', ...
        'OOBPredictorImportance', 'off', ...
        'MinLeafSize', minLeaf);
end
