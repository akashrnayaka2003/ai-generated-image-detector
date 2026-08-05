function featVec = fn_extractFeatures(filePath, cfg)
%FN_EXTRACTFEATURES  Handcrafted feature vector for one image.
%
%   featVec = fn_extractFeatures(filePath, cfg)
%
%   Extracts five complementary feature families and concatenates them into
%   a single row vector:
%
%       FFT  - frequency-domain spectrum descriptors
%       PRNU - Photo Response Non-Uniformity sensor-noise descriptors
%       LBP  - Local Binary Pattern texture histogram
%       GLCM - Gray-Level Co-occurrence Matrix statistics
%       ELA  - Error Level Analysis (JPEG recompression residual)
%
%   Each feature group is Z-score normalised independently (across its own
%   elements) BEFORE concatenation, so no group dominates the vector by raw
%   magnitude. ELA is appended LAST so the column ranges of the original four
%   groups are unchanged. The function is fully self-contained.
%
%   Output: 1 x D row vector (D is fixed for every image).

    % --- read & prepare -------------------------------------------------
    I    = fn_readImage(filePath, cfg.inputSize);   % RGB double in [0,1]
    gray = rgb2gray(I);                             % grayscale double [0,1]

    % --- extract each group ---------------------------------------------
    fFFT  = local_fftFeatures(gray);
    fPRNU = local_prnuFeatures(gray);
    fLBP  = local_lbpFeatures(gray);
    fGLCM = local_glcmFeatures(gray);
    fELA  = local_elaFeatures(I);                   % needs the RGB image

    % --- independent Z-score per group (intermediary vars, no chaining) -
    zFFT  = local_zscore(fFFT);
    zPRNU = local_zscore(fPRNU);
    zLBP  = local_zscore(fLBP);
    zGLCM = local_zscore(fGLCM);
    zELA  = local_zscore(fELA);

    % --- concatenate (ELA appended last) ---------------------------------
    featVec = [zFFT, zPRNU, zLBP, zGLCM, zELA];
end

% =========================================================================
% Local helpers
% =========================================================================

function z = local_zscore(v)
%LOCAL_ZSCORE  Z-score a row vector across its own elements (robust to std=0).
    mu  = mean(v, 'omitnan');
    sig = std(v, 0, 'omitnan');
    if sig < eps
        sig = 1;                       % avoid divide-by-zero for flat groups
    end
    z = (v - mu) ./ sig;
    z(~isfinite(z)) = 0;               % guard against NaN/Inf
end

function f = local_fftFeatures(gray)
%LOCAL_FFTFEATURES  Radially-averaged log-magnitude spectrum + global stats.
    F   = fftshift(fft2(gray));
    mag = log(1 + abs(F));             % log magnitude spectrum

    % radial average into fixed number of frequency bins
    [h, w]   = size(mag);
    [xx, yy] = meshgrid(1:w, 1:h);
    cx = (w + 1) / 2;  cy = (h + 1) / 2;
    r  = sqrt((xx - cx).^2 + (yy - cy).^2);
    rMax  = max(r(:));
    nBins = 32;
    edges = linspace(0, rMax, nBins + 1);

    radial = zeros(1, nBins);
    for k = 1:nBins
        mask = (r >= edges(k)) & (r < edges(k + 1));
        if any(mask(:))
            radial(k) = mean(mag(mask));
        end
    end

    % global spectrum statistics (high-frequency behaviour separates AI/real)
    stats = [mean(mag(:)), std(mag(:)), skewness(mag(:)), kurtosis(mag(:))];

    f = [radial, stats];               % 32 + 4 = 36 features
end

function f = local_prnuFeatures(gray)
%LOCAL_PRNUFEATURES  Sensor-noise residual descriptors.
%   The PRNU residual is estimated as (image - denoised image). Real camera
%   sensors leave a characteristic residual; generative models do not.
    denoised = imgaussfilt(gray, 1.0);        % low-pass approximation
    residual = gray - denoised;               % high-frequency noise residual

    rv = residual(:);
    statFeats = [mean(rv), std(rv), skewness(rv), kurtosis(rv), ...
                 sum(rv.^2), median(abs(rv))];

    % normalised residual histogram (shape of the noise distribution)
    nb   = 16;
    edges = linspace(-0.1, 0.1, nb + 1);
    hcnt = histcounts(rv, edges, 'Normalization', 'probability');

    f = [statFeats, hcnt];             % 6 + 16 = 22 features
end

function f = local_lbpFeatures(gray)
%LOCAL_LBPFEATURES  Uniform Local Binary Pattern histogram (texture).
    f = extractLBPFeatures(gray, 'Upright', true, 'Normalization', 'L2');
    f = double(f(:)');                 % 1 x 59 (default uniform LBP)
end

function f = local_glcmFeatures(gray)
%LOCAL_GLCMFEATURES  Gray-Level Co-occurrence statistics over 4 directions.
    offsets = [0 1; -1 1; -1 0; -1 -1];        % 0,45,90,135 degrees
    glcms = graycomatrix(gray, 'Offset', offsets, ...
        'NumLevels', 8, 'GrayLimits', [0 1], 'Symmetric', true);

    s = graycoprops(glcms, {'Contrast','Correlation','Energy','Homogeneity'});

    contrast    = s.Contrast(:)';
    correlation = s.Correlation(:)';
    energy      = s.Energy(:)';
    homogeneity = s.Homogeneity(:)';

    f = [contrast, correlation, energy, homogeneity];   % 4 x 4 = 16 features
    f(~isfinite(f)) = 0;               % correlation can be NaN on flat blocks
end

function f = local_elaFeatures(rgb)
%LOCAL_ELAFEATURES  Error Level Analysis (JPEG recompression residual).
%   The image is re-saved as JPEG at a fixed quality and the absolute
%   difference from the original is measured. Authentic photographs (already
%   JPEG-compressed by a camera) and AI-generated / edited images recompress
%   with different error patterns, so the statistics of this residual carry
%   a forensic cue. A temporary file is used and removed immediately.
    quality = 90;                      % recompression quality factor

    tmp = [tempname, '.jpg'];
    try
        imwrite(im2uint8(rgb), tmp, 'Quality', quality);
        recomp = im2double(imread(tmp));
    catch
        % if disk write fails for any reason, fall back to a zero residual
        recomp = rgb;
    end
    if exist(tmp, 'file'); delete(tmp); end

    ela     = abs(rgb - recomp);       % per-channel error map, values in [0,1]
    elaGray = mean(ela, 3);            % combine channels
    v       = elaGray(:);

    % global error statistics
    statFeats = [mean(v), std(v), max(v), median(v), ...
                 skewness(v), kurtosis(v), sum(v.^2)];

    % per-channel mean error (R,G,B respond differently to recompression)
    chMean = [mean(reshape(ela(:, :, 1), [], 1)), ...
              mean(reshape(ela(:, :, 2), [], 1)), ...
              mean(reshape(ela(:, :, 3), [], 1))];

    % shape of the error distribution (small errors dominate at Q=90)
    nb    = 16;
    edges = linspace(0, 0.10, nb + 1);
    hcnt  = histcounts(v, edges, 'Normalization', 'probability');

    f = [statFeats, chMean, hcnt];     % 7 + 3 + 16 = 26 features
    f(~isfinite(f)) = 0;               % guard (e.g. skew/kurt on a flat map)
end
