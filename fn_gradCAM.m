function fn_gradCAM(net, imagePath, classNames, cfg)
%FN_GRADCAM  Grad-CAM heat-map overlay for the ResNet-50 model.
%
%   fn_gradCAM(net, imagePath, classNames, cfg)
%
%   Computes a Grad-CAM map for the network's predicted class on a single
%   image and saves a side-by-side (original | overlay) figure to
%   results/gradcam_resnet50.png.

    % --- prepare the image to network input -----------------------------
    img = fn_readImage(imagePath, cfg.inputSize);     % RGB double [0,1]
    X   = single(img * 255);                          % match input scale

    % --- predicted class -------------------------------------------------
    scores = predict(net, dlarray(X, 'SSCB'));
    scores = extractdata(scores);
    [~, idx] = max(scores);
    predClass = classNames(idx);

    % --- Grad-CAM map ----------------------------------------------------
    % The dlnetwork stores no class names, so gradCAM is given the numeric
    % output-channel index of the predicted class.
    camMap = gradCAM(net, X, idx);
    camMap = rescale(camMap);
    camMap = imresize(camMap, cfg.inputSize(1:2));

    % --- compose overlay -------------------------------------------------
    fig = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 900 460]);

    subplot(1, 2, 1);
    imshow(img);
    title('Input image', 'FontSize', 12);

    subplot(1, 2, 2);
    imshow(img); hold on;
    h = imagesc(camMap);
    set(h, 'AlphaData', 0.5);
    colormap(jet); colorbar;
    hold off;
    title(sprintf('Grad-CAM (pred: %s)', string(predClass)), 'FontSize', 12);

    outPath = fullfile(cfg.resultsDir, 'gradcam_resnet50.png');
    exportgraphics(fig, outPath, 'Resolution', 150);
    close(fig);
    fprintf('   saved %s\n', outPath);
end
