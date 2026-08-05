function [Xz, mu, sigma] = fn_standardize(X, mu, sigma)
%FN_STANDARDIZE  Column-wise Z-score standardisation with reusable stats.
%
%   [Xz, mu, sigma] = fn_standardize(X)             % learn stats from X
%   Xz              = fn_standardize(X, mu, sigma)   % apply stored stats
%
%   When mu/sigma are not supplied they are estimated from X (training set).
%   Pass the returned mu/sigma to standardise a test set with the SAME
%   statistics, avoiding train/test leakage.

    if nargin < 2 || isempty(mu)
        mu = mean(X, 1, 'omitnan');
    end
    if nargin < 3 || isempty(sigma)
        sigma = std(X, 0, 1, 'omitnan');
    end

    sigma(sigma < eps) = 1;                % guard constant columns
    Xz = (X - mu) ./ sigma;
    Xz(~isfinite(Xz)) = 0;
end
