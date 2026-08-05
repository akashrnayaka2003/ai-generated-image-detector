function feats = fn_extractDeepFeatures(net, imds, cfg)
%FN_EXTRACTDEEPFEATURES  ResNet-50 activations as a feature matrix.
%
%   feats = fn_extractDeepFeatures(net, imds, cfg)
%
%   Runs every image through the trained ResNet-50 and reads the global
%   average-pooling layer (cfg.deepLayer, default "avg_pool"), yielding a
%   2048-d embedding per image. Returns an [N x D] matrix aligned with the
%   datastore order.

    augDS = augmentedImageDatastore(cfg.inputSize, imds, ...
        'ColorPreprocessing', 'gray2rgb');

    % minibatchpredict with Outputs reads an intermediate layer directly
    raw = minibatchpredict(net, augDS, ...
        'Outputs',             cfg.deepLayer, ...
        'MiniBatchSize',       cfg.miniBatch, ...
        'ExecutionEnvironment','auto');

    % avg_pool output is [1 1 C N] (SSCB). Collapse spatial dims, put
    % observations on rows. Store sizes in intermediary vars (no chaining).
    sz = size(raw);
    N  = sz(end);
    D  = numel(raw) / N;
    feats = reshape(raw, D, N).';          % N x D
    feats = double(feats);

    fprintf('   deep feature matrix: %d x %d\n', size(feats, 1), size(feats, 2));
end
