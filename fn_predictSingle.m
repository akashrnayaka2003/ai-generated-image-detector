function result = fn_predictSingle(imagePath, modelType, cfg)
%FN_PREDICTSINGLE  Classify one image with a saved model.
%
%   result = fn_predictSingle(imagePath, modelType, cfg)
%
%   imagePath - full path to the image to classify
%   modelType - 'resnet' | 'handcrafted' | 'hybrid'
%   cfg       - configuration struct (as built in main.m). If omitted, a
%               minimal default config is constructed.
%
%   Returns a struct:
%       .label     - predicted class (categorical: AI / Real)
%       .score     - probability of the positive class (AI)
%       .modelType - echo of the requested model
%
%   Loads the matching .mat from cfg.modelsDir and reuses the stored
%   pre-processing statistics so inference matches training exactly.

    % --- default config if not supplied ---------------------------------
    if nargin < 3 || isempty(cfg)
        cfg = struct();
        cfg.modelsDir    = fullfile(pwd, 'models');
        cfg.inputSize    = [224 224 3];
        cfg.positiveClass= "AI";
        cfg.classOrder   = ["AI" "Real"];
        cfg.deepLayer    = "avg_pool";
        cfg.miniBatch    = 8;
    end

    modelType = lower(string(modelType));

    switch modelType
        % ---------------------------------------------------------------
        case "resnet"
            S = load(fullfile(cfg.modelsDir, 'model_resnet50.mat'));
            net        = S.net;
            classNames = S.classNames;

            img    = fn_readImage(imagePath, cfg.inputSize);
            X      = single(img * 255);
            sc     = predict(net, dlarray(X, 'SSCB'));
            sc     = extractdata(sc);

            posIdx = find(classNames == cfg.positiveClass, 1);
            score  = sc(posIdx);
            [~, k] = max(sc);
            label  = categorical(cellstr(classNames(k)), cellstr(cfg.classOrder));

        % ---------------------------------------------------------------
        case "handcrafted"
            S = load(fullfile(cfg.modelsDir, 'model_handcrafted_rf.mat'));
            model = S.model;

            feat   = fn_extractFeatures(imagePath, cfg);
            featZ  = fn_standardize(feat, S.mu, S.sigma);
            [predStr, scoreMat] = predict(model, featZ);

            posIdx = find(strcmp(model.ClassNames, char(cfg.positiveClass)), 1);
            score  = scoreMat(1, posIdx);
            label  = categorical(predStr, cellstr(cfg.classOrder));

        % ---------------------------------------------------------------
        case "hybrid"
            Srf = load(fullfile(cfg.modelsDir, 'model_hybrid_rf.mat'));
            Snn = load(fullfile(cfg.modelsDir, 'model_resnet50.mat'));
            model = Srf.model;
            net   = Snn.net;

            % deep embedding for this single image
            img    = fn_readImage(imagePath, cfg.inputSize);
            X      = single(img * 255);
            act    = predict(net, dlarray(X, 'SSCB'), 'Outputs', cfg.deepLayer);
            act    = extractdata(act);
            deepF  = reshape(act, 1, []);

            % handcrafted features, then fuse
            hcF    = fn_extractFeatures(imagePath, cfg);
            fused  = [deepF, hcF];
            fusedZ = fn_standardize(fused, Srf.mu, Srf.sigma);

            [predStr, scoreMat] = predict(model, fusedZ);
            posIdx = find(strcmp(model.ClassNames, char(cfg.positiveClass)), 1);
            score  = scoreMat(1, posIdx);
            label  = categorical(predStr, cellstr(cfg.classOrder));

        otherwise
            error('fn_predictSingle:BadType', ...
                'modelType must be ''resnet'', ''handcrafted'' or ''hybrid''.');
    end

    result = struct('label', label, 'score', score, 'modelType', modelType);
    fprintf('[%s] %s -> %s  (P(AI)=%.4f)\n', ...
        modelType, imagePath, string(result.label), result.score);
end
