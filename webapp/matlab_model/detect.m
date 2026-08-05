function detect(imagePath)
%DETECT  Command-line entry point for the compiled AI-vs-Real detector.
%
%   Usage (after compiling to detect.exe with MATLAB Compiler):
%       detect.exe <image_path>
%
%   Runs the image through all three trained models (ResNet-50,
%   Handcrafted+RF, Hybrid) and prints ONE line of JSON to stdout:
%
%   {"label":"AI-Generated","confidence":91.4,
%    "resnet":"AI-Generated","handcrafted":"AI-Generated","hybrid":"Real"}
%
%   The final label/confidence are taken from the Hybrid model (the best
%   performer). All informational prints from the underlying functions are
%   suppressed with evalc so stdout carries only the JSON line.
%
%   To build, run these in the MATLAB Command Window from the project root
%   (the mcc command must be on ONE line; do not split it with '^'):
%       cd 'C:\Users\akash\OneDrive\Desktop\Project_claude'
%       mcc -m webapp/matlab_model/detect.m -a fn_predictSingle.m -a fn_readImage.m -a fn_extractFeatures.m -a fn_standardize.m -a models -d webapp/matlab_model
%   The resulting detect.exe is written to webapp/matlab_model/.

    try
        % ---- locate the saved models (.mat) robustly -------------------
        cfg = local_config(local_findModelsDir());

        % ---- run the three pipelines (suppress their console output) ----
        [~, rRes] = evalc("fn_predictSingle(imagePath, 'resnet', cfg)");
        [~, rHc ] = evalc("fn_predictSingle(imagePath, 'handcrafted', cfg)");
        [~, rHy ] = evalc("fn_predictSingle(imagePath, 'hybrid', cfg)");

        % ---- map class names to the public label strings ----------------
        resnetLbl = local_pretty(rRes.label);
        handLbl   = local_pretty(rHc.label);
        hybridLbl = local_pretty(rHy.label);

        % ---- final verdict + confidence come from the Hybrid model ------
        pAI = rHy.score;                       % P(AI) in [0,1]
        if pAI >= 0.5
            finalLabel = 'AI-Generated';
            confidence = 100 * pAI;
        else
            finalLabel = 'Real';
            confidence = 100 * (1 - pAI);
        end

        % ---- assemble + print JSON (single line) ------------------------
        out = struct( ...
            'label',       finalLabel, ...
            'confidence',  round(confidence, 1), ...
            'resnet',      resnetLbl, ...
            'handcrafted', handLbl, ...
            'hybrid',      hybridLbl);
        fprintf('%s\n', jsonencode(out));

    catch err
        % On failure, still emit valid JSON so the backend can report it.
        errOut = struct('error', err.message);
        fprintf('%s\n', jsonencode(errOut));
    end
end

% =========================================================================
% Local helpers
% =========================================================================
function s = local_pretty(label)
%LOCAL_PRETTY  Convert internal class ("AI"/"Real") to public label string.
    lab = char(string(label));
    if strcmpi(lab, 'AI')
        s = 'AI-Generated';
    else
        s = 'Real';
    end
end

function cfg = local_config(modelsDir)
%LOCAL_CONFIG  Build the cfg struct expected by fn_predictSingle.
    cfg = struct();
    cfg.modelsDir     = modelsDir;
    cfg.inputSize     = [224 224 3];
    cfg.positiveClass = "AI";
    cfg.classOrder    = ["AI" "Real"];
    cfg.deepLayer     = "avg_pool";
    cfg.miniBatch     = 8;
end

function d = local_findModelsDir()
%LOCAL_FINDMODELSDIR  Return the first candidate folder that holds the models.
    marker = 'model_resnet50.mat';
    cand = {};

    envDir = getenv('DETECT_MODELS_DIR');     % explicit override wins
    if ~isempty(envDir); cand{end+1} = envDir; end %#ok<AGROW>

    if isdeployed
        cand{end+1} = fullfile(ctfroot, 'models');           %#ok<AGROW>
        cand{end+1} = fullfile(ctfroot, 'Project_claude', 'models'); %#ok<AGROW>
    end

    thisDir = fileparts(mfilename('fullpath'));
    cand{end+1} = fullfile(thisDir, 'models');               %#ok<AGROW>
    cand{end+1} = fullfile(thisDir, '..', '..', 'models');   %#ok<AGROW>
    cand{end+1} = fullfile(pwd, 'models');                   %#ok<AGROW>

    for k = 1:numel(cand)
        if isfile(fullfile(cand{k}, marker))
            d = cand{k};
            return;
        end
    end
    error('detect:NoModels', ...
        'Could not locate %s. Set DETECT_MODELS_DIR or bundle models with -a.', marker);
end
