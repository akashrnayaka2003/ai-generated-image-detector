function I = fn_readImage(filePath, inputSize)
%FN_READIMAGE  Read one image, force RGB, resize, normalise to [0,1].
%
%   I = fn_readImage(filePath, inputSize)
%
%   filePath  - full path to an image file
%   inputSize - [H W C] target size (e.g. [224 224 3])
%
%   Returns a double RGB image of size inputSize(1:2) with pixel values in
%   the range [0,1]. Grayscale and RGBA inputs are converted to 3-channel
%   RGB so downstream code never has to special-case channel count.

    raw = imread(filePath);

    % --- drop alpha channel if present ----------------------------------
    if size(raw, 3) == 4
        raw = raw(:, :, 1:3);
    end

    % --- grayscale -> RGB ------------------------------------------------
    if size(raw, 3) == 1
        raw = repmat(raw, 1, 1, 3);
    end

    % --- resize to network input ----------------------------------------
    raw = imresize(raw, inputSize(1:2));

    % --- normalise to [0,1] double --------------------------------------
    I = im2double(raw);
end
