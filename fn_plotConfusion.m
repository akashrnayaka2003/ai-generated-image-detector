function fn_plotConfusion(trueLabels, predLabels, modelName, outPath)
%FN_PLOTCONFUSION  Save a confusion-matrix chart as a PNG.
%
%   fn_plotConfusion(trueLabels, predLabels, modelName, outPath)
%
%   Creates an invisible figure, draws a confusionchart with row/column
%   summaries, writes it to outPath, then closes the figure.

    fig = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 600 520]);
    cm = confusionchart(trueLabels, predLabels, ...
        'Title',           sprintf('Confusion Matrix - %s', modelName), ...
        'RowSummary',      'row-normalized', ...
        'ColumnSummary',   'column-normalized');
    cm.FontSize = 11;

    exportgraphics(fig, outPath, 'Resolution', 150);
    close(fig);
    fprintf('   saved %s\n', outPath);
end
