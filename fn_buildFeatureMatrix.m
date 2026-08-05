function [X, Y] = fn_buildFeatureMatrix(imds, cfg)
%FN_BUILDFEATUREMATRIX  Extract handcrafted features for every image.
%
%   [X, Y] = fn_buildFeatureMatrix(imds, cfg)
%
%   Loops over an imageDatastore, calls fn_extractFeatures per image, and
%   stacks the results into an [N x D] matrix. Labels are returned as a
%   categorical column vector aligned with the rows of X.
%
%   A lightweight text progress indicator is printed (no figures).

    files = imds.Files;
    N     = numel(files);

    % probe the first image to learn the feature dimension D
    firstVec = fn_extractFeatures(files{1}, cfg);
    D = numel(firstVec);

    X = zeros(N, D);
    X(1, :) = firstVec;

    tickEvery = max(1, floor(N / 20));     % ~20 progress prints
    for i = 2:N
        X(i, :) = fn_extractFeatures(files{i}, cfg);
        if mod(i, tickEvery) == 0
            fprintf('   ... %d / %d images (%.0f%%)\n', i, N, 100 * i / N);
        end
    end

    Y = imds.Labels;                       % categorical, aligned with X rows
    fprintf('   feature matrix: %d x %d\n', size(X, 1), size(X, 2));
end
