from . import base

META = {
    "id": "confusion",
    "name": base.T("混淆矩阵", "Confusion matrix"),
    "category": base.T("矩阵 / 二维", "Matrix / 2-D"),
    "description": base.T("分类模型的真实 vs 预测；可按行归一化。",
                          "True vs predicted for a classifier; optional row normalization."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "normalize", "label": base.T("按行归一化", "Row-normalize"), "type": "bool"},
        {"key": "cmap", "label": base.T("色图", "Colormap"), "type": "select",
         "options": [{"value": "Blues", "label": "Blues"},
                     {"value": "Greens", "label": "Greens"},
                     {"value": "viridis", "label": "viridis"},
                     {"value": "cividis", "label": base.T("cividis（色盲友好）", "cividis (colorblind-safe)")}]},
        {"key": "matrix", "label": base.T("混淆矩阵（行=真实，列=预测）", "Confusion matrix (rows=true, cols=pred)"), "type": "matrix"},
    ]
}

DEFAULTS = {
    "title": "Confusion matrix",
    "xlabel": "Predicted label",
    "ylabel": "True label",
    "normalize": False,
    "cmap": "Blues",
    "matrix": {
        "row_labels": ["A", "B", "C"],
        "col_labels": ["A", "B", "C"],
        "values": [[25, 3, 2], [4, 30, 1], [1, 2, 28]],
    },
}


def build_code(p, lang="en"):
    normalize = bool(p.get("normalize"))
    cmap = p.get("cmap", "Blues")
    m = p.get("matrix", {}) or {}
    rows = m.get("row_labels", [])
    cols = m.get("col_labels", [])
    values = m.get("values", [])

    L = [base.header(
        base.T("混淆矩阵", "Confusion matrix"),
        [base.T("行是真实类别、列是预测类别；勾选归一化则每行除以该行总数。",
                "Rows are true classes, columns are predictions; normalization divides each row by its total.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("row_labels = " + base.strlist(rows))
    L.append("col_labels = " + base.strlist(cols))
    L.append("M = np.array([")
    for row in values:
        L.append("    " + base.numlist(row) + ",")
    L.append("], dtype=float)")
    if normalize:
        L.append("M = M / M.sum(axis=1, keepdims=True)")
    L.append(base.plot_mark(lang))
    L.append("nrow, ncol = M.shape")
    L.append("fig, ax = plt.subplots(figsize=(0.8 * ncol + 2.2, 0.8 * nrow + 1.8))")
    L.append("im = ax.imshow(M, cmap={})".format(base.pyval(cmap)))
    L.append("ax.set_xticks(range(ncol)); ax.set_xticklabels(col_labels)")
    L.append("ax.set_yticks(range(nrow)); ax.set_yticklabels(row_labels)")
    L.append("rng = M.max() - M.min()")
    L.append("norm = (M - M.min()) / (rng if rng else 1.0)")
    L.append("for i in range(nrow):")
    L.append("    for j in range(ncol):")
    fmt = "{M[i, j]:.2f}" if normalize else "{M[i, j]:.0f}"
    L.append("        ax.text(j, i, f'" + fmt + "', ha='center', va='center',")
    L.append("                fontsize=10, color=('white' if norm[i, j] > 0.5 else 'black'))")
    L.append("cbar = fig.colorbar(im, ax=ax, shrink=0.85)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
