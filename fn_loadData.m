function [imdsTrain, imdsVal, imdsTest] = fn_loadData(cfg)
%FN_LOADDATA  Load the image dataset and return train/val/test datastores.
%
%   [imdsTrain, imdsVal, imdsTest] = fn_loadData(cfg)
%
%   Supports TWO dataset layouts automatically:
%
%   (A) Single folder of class sub-folders -> internal stratified split
%       <cfg.datasetDir>/<classA>/ , <cfg.datasetDir>/<classB>/
%       Split into train/val/test using cfg.trainRatio and cfg.valRatio
%       (e.g. 0.80 / 0.10 / 0.10), randomised with the fixed seed rng(42).
%
%   (B) Pre-split dataset -> the provided splits are used as-is
%       <cfg.datasetDir>/train/<class>/ , .../valid/<class>/ , .../test/<class>/
%       (val folder optional; if absent, a validation slice is carved from
%       train using cfg.valRatio).
%
%   Class FOLDER NAMES are matched case-insensitively to the canonical
%   classes via an alias table, so e.g. "fake"/"real" or "ai"/"real" both map
%   to [AI Real]. Override the defaults with cfg.classAliases (a struct whose
%   fields are the canonical names and whose values are cellstrs of aliases).
%
%   Optional cfg.maxPerClass caps the number of images kept per class per
%   split (useful for very large datasets); default keeps all images.
%
%   Returns three imageDatastore objects with categorical labels ordered as
%   cfg.classOrder ([AI Real]).

    if ~exist(cfg.datasetDir, 'dir')
        error('fn_loadData:NoDataset', 'Dataset folder not found: %s', cfg.datasetDir);
    end

    canon   = cellstr(cfg.classOrder);
    aliases = local_defaultAliases();
    if isfield(cfg, 'classAliases') && ~isempty(cfg.classAliases)
        aliases = cfg.classAliases;                 % caller override
    end

    % --- detect layout: pre-split (train/test dirs) vs single folder -----
    trainDir = local_findSub(cfg.datasetDir, {'train', 'training'});
    testDir  = local_findSub(cfg.datasetDir, {'test',  'testing'});
    valDir   = local_findSub(cfg.datasetDir, {'val', 'valid', 'validation'});
    isPreSplit = ~isempty(trainDir) && ~isempty(testDir);

    if isPreSplit
        % ---------- (B) use the dataset's own splits --------------------
        fprintf('Detected pre-split dataset (train/val/test folders).\n');
        imdsTrain = local_buildImds(trainDir, cfg, aliases, canon);
        imdsTest  = local_buildImds(testDir,  cfg, aliases, canon);

        if ~isempty(valDir)
            imdsVal = local_buildImds(valDir, cfg, aliases, canon);
        else
            % no validation folder -> carve cfg.valRatio out of train
            fprintf('No validation folder found; carving %.0f%% from train.\n', ...
                100 * cfg.valRatio);
            [imdsTrain, imdsVal] = splitEachLabel(imdsTrain, 1 - cfg.valRatio, ...
                'randomized');
        end
    else
        % ---------- (A) single folder -> internal 80/10/10 split --------
        fprintf('Single-folder dataset; performing internal split.\n');
        imds = local_buildImds(cfg.datasetDir, cfg, aliases, canon);
        [imdsTrain, imdsVal, imdsTest] = ...
            splitEachLabel(imds, cfg.trainRatio, cfg.valRatio, 'randomized');
    end

    % --- report ---------------------------------------------------------
    fprintf('Train: %d | Validation: %d | Test: %d images\n', ...
        numel(imdsTrain.Files), numel(imdsVal.Files), numel(imdsTest.Files));
    fprintf('Train class balance:\n');
    disp(countEachLabel(imdsTrain));
end

% =========================================================================
% Local helpers
% =========================================================================

function aliases = local_defaultAliases()
%LOCAL_DEFAULTALIASES  Folder-name aliases for the canonical classes.
    aliases = struct();
    aliases.AI   = {'ai', 'fake', 'generated', 'synthetic', 'gan', ...
                    'diffusion', 'aigenerated', 'ai-generated'};
    aliases.Real = {'real', 'authentic', 'genuine', 'natural', 'pristine'};
end

function p = local_findSub(parent, names)
%LOCAL_FINDSUB  Return the full path of the first immediate sub-folder whose
%   name (case-insensitive) is in NAMES, or '' if none exists.
    p = '';
    d = dir(parent);
    d = d([d.isdir] & ~ismember({d.name}, {'.', '..'}));
    for i = 1:numel(d)
        if any(strcmpi(d(i).name, names))
            p = fullfile(parent, d(i).name);
            return;
        end
    end
end

function imds = local_buildImds(folder, cfg, aliases, canon)
%LOCAL_BUILDIMDS  Datastore for one folder, with labels mapped to canon.
    imds = imageDatastore(folder, ...
        'IncludeSubfolders', true, 'LabelSource', 'foldernames');

    % build alias -> canonical lookup (all keys lower-cased)
    mapName = containers.Map('KeyType', 'char', 'ValueType', 'char');
    for c = 1:numel(canon)
        if isfield(aliases, canon{c}); al = aliases.(canon{c}); else; al = {}; end
        al = [al, canon(c)];                       %#ok<AGROW>  canonical maps to itself
        for a = 1:numel(al)
            mapName(lower(al{a})) = canon{c};
        end
    end

    % map every file's folder-name label; drop files that map to nothing
    labStr = cellstr(imds.Labels);
    keep   = false(numel(labStr), 1);
    mapped = cell(numel(labStr), 1);
    for i = 1:numel(labStr)
        key = lower(labStr{i});
        if isKey(mapName, key)
            keep(i)   = true;
            mapped{i} = mapName(key);
        end
    end
    if ~all(keep)
        imds   = subset(imds, find(keep));
        mapped = mapped(keep);
    end
    if isempty(mapped)
        error('fn_loadData:NoClasses', ...
            ['No class sub-folders in %s matched the alias table. ', ...
             'Expected names like AI/Real or fake/real.'], folder);
    end
    imds.Labels = categorical(mapped, canon);

    % optional per-class cap (for very large datasets)
    if isfield(cfg, 'maxPerClass') && ~isempty(cfg.maxPerClass) && ...
            isfinite(cfg.maxPerClass) && cfg.maxPerClass > 0
        counts = countEachLabel(imds);
        if any(counts.Count > cfg.maxPerClass)
            imds = splitEachLabel(imds, cfg.maxPerClass, 'randomized');
        end
    end
end
