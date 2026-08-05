function out = fn_trainResNet(imdsTrain, imdsVal, imdsTest, cfg)
%FN_TRAINRESNET  Transfer-learn ResNet-50 for AI-vs-Real classification.
%
%   out = fn_trainResNet(imdsTrain, imdsVal, imdsTest, cfg)
%
%   Loads a pretrained ResNet-50 as a dlnetwork, re-targets it to 2 classes,
%   fine-tunes with trainnet using the VALIDATION set for best-checkpoint
%   selection, then evaluates on the held-out TEST set. Returns a struct
%   with fields:
%       .net        - trained dlnetwork
%       .classNames - class name order used by the network
%       .metrics    - struct from fn_computeMetrics (+ timing fields)
%
%   Notes on R2025b compatibility:
%     * Uses imagePretrainedNetwork (returns a ready dlnetwork).
%     * Re-targeting to 2 classes is done WITHOUT touching the Connections
%       property: the final learnable layer is swapped via replaceLayer.
%     * Training output is suppressed (Verbose=false); a progress plot is used.

    inputSize = cfg.inputSize;

    % --- pretrained backbone (dlnetwork) --------------------------------
    [net, pretrainedClasses] = imagePretrainedNetwork('resnet50');  %#ok<ASGLU>

    % --- re-target the classification head to 2 classes -----------------
    % Find the final fullyConnectedLayer and replace it via replaceLayer
    % (loop over layers; never read/write net.Connections directly).
    layers     = net.Layers;
    fcName     = '';
    for k = 1:numel(layers)
        if isa(layers(k), 'nnet.cnn.layer.FullyConnectedLayer')
            fcName = layers(k).Name;       % last FC wins -> classification head
        end
    end
    if isempty(fcName)
        error('fn_trainResNet:NoFC', 'No fully connected layer found in ResNet-50.');
    end

    newFc = fullyConnectedLayer(2, ...
        'Name', 'fc_aiReal', ...
        'WeightLearnRateFactor', 10, ...   % faster learning on the new head
        'BiasLearnRateFactor',   10);
    net = replaceLayer(net, fcName, newFc);

    % ensure a softmax produces probabilities; add one if the head lacks it
    hasSoftmax = any(arrayfun(@(L) isa(L, 'nnet.cnn.layer.SoftmaxLayer'), net.Layers));
    if ~hasSoftmax
        net = addLayers(net, softmaxLayer('Name', 'prob_aiReal'));
        net = connectLayers(net, 'fc_aiReal', 'prob_aiReal');
    end

    net        = initialize(net);
    classNames = cfg.classOrder;           % [AI Real]

    % --- augmented datastores (resize + RGB; input layer handles z-center)
    augTrain = augmentedImageDatastore(inputSize, imdsTrain, ...
        'ColorPreprocessing', 'gray2rgb');
    augVal   = augmentedImageDatastore(inputSize, imdsVal, ...
        'ColorPreprocessing', 'gray2rgb');
    augTest  = augmentedImageDatastore(inputSize, imdsTest, ...
        'ColorPreprocessing', 'gray2rgb');

    % --- training options (tuned for 6GB VRAM) --------------------------
    % Validate once per epoch (scales to large datasets) and keep the
    % network with the best validation loss.
    numTrain  = numel(imdsTrain.Files);
    iterPerEp = max(1, floor(numTrain / cfg.miniBatch));

    opts = trainingOptions('adam', ...
        'MiniBatchSize',       cfg.miniBatch, ...
        'MaxEpochs',           cfg.maxEpochs, ...
        'InitialLearnRate',    1e-4, ...
        'Shuffle',             'every-epoch', ...
        'ValidationData',      augVal, ...
        'ValidationFrequency', iterPerEp, ...
        'OutputNetwork',       'best-validation-loss', ...
        'Metrics',             'accuracy', ...     % adds the Accuracy panel to the plot
        'Plots',               'training-progress', ...
        'Verbose',             false, ...
        'ExecutionEnvironment','auto');

    % --- train -----------------------------------------------------------
    tTrain = tic;
    net    = trainnet(augTrain, net, 'crossentropy', opts);
    trainTime = toc(tTrain);

    % --- inference + timing ---------------------------------------------
    tInfer = tic;
    scoresAll = minibatchpredict(net, augTest, ...
        'MiniBatchSize', cfg.miniBatch, 'ExecutionEnvironment', 'auto');
    inferTime = toc(tInfer);

    % column index of the positive class within network output
    posIdx   = find(classNames == cfg.positiveClass, 1);
    posScore = scoresAll(:, posIdx);

    predLabels = scores2label(scoresAll, classNames);
    predLabels = categorical(cellstr(predLabels), cellstr(cfg.classOrder));
    trueLabels = imdsTest.Labels;

    metrics = fn_computeMetrics(trueLabels, predLabels, posScore, cfg.positiveClass);
    metrics.modelName       = 'ResNet-50';
    metrics.trainTimeSec    = trainTime;
    metrics.inferPerImageMs = 1000 * inferTime / numel(imdsTest.Files);

    % --- plots -----------------------------------------------------------
    fn_plotConfusion(trueLabels, predLabels, 'ResNet-50', ...
        fullfile(cfg.resultsDir, 'confusion_resnet50.png'));
    fn_plotROC(trueLabels, posScore, cfg.positiveClass, 'ResNet-50', ...
        fullfile(cfg.resultsDir, 'roc_resnet50.png'));

    fprintf('   ResNet-50  Acc=%.4f  F1=%.4f  AUC=%.4f  (train %.1fs)\n', ...
        metrics.accuracy, metrics.f1, metrics.auc, trainTime);

    % --- package ---------------------------------------------------------
    out = struct('net', net, 'classNames', classNames, 'metrics', metrics);
end
