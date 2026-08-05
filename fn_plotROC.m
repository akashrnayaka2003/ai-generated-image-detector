function aucVal = fn_plotROC(trueLabels, posScore, positiveClass, modelName, outPath)
%FN_PLOTROC  Save a ROC curve as a PNG and return the AUC.
%
%   aucVal = fn_plotROC(trueLabels, posScore, positiveClass, modelName, outPath)
%
%   Uses perfcurve to compute the ROC, plots it against the chance diagonal,
%   annotates the AUC, writes the figure to outPath, then closes it.

    [Xroc, Yroc, ~, aucVal] = perfcurve(trueLabels, posScore, char(positiveClass));

    fig = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 600 520]);
    plot(Xroc, Yroc, 'b-', 'LineWidth', 2); hold on;
    plot([0 1], [0 1], 'k--', 'LineWidth', 1);     % chance line
    hold off;
    grid on; axis square;
    xlabel('False Positive Rate');
    ylabel('True Positive Rate');
    title(sprintf('ROC - %s (AUC = %.4f)', modelName, aucVal));
    legend({'ROC', 'Chance'}, 'Location', 'southeast');

    exportgraphics(fig, outPath, 'Resolution', 150);
    close(fig);
    fprintf('   saved %s\n', outPath);
end
