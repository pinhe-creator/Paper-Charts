from . import base

META = {
    "id": "heatmap",
    "name": base.T("热图", "Heatmap"),
    "category": base.T("矩阵 / 二维", "Matrix / 2-D"),
    "description": base.T("二维强度、相关矩阵、混淆矩阵；可标注数值。",
                          "2-D intensity, correlation and confusion matrices; optional cell labels."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "cbar_label", "label": base.T("色条标签", "Colorbar label"), "type": "text"},
        {"key": "cmap", "label": base.T("色图", "Colormap"), "type": "select",
         "options": [{"value": "viridis", "label": "viridis"},
                     {"value": "magma", "label": "magma"},
                     {"value": "cividis", "label": base.T("cividis（色盲友好）", "cividis (colorblind-safe)")},
                     {"value": "coolwarm", "label": base.T("coolwarm（双向）", "coolwarm (diverging)")},
                     {"value": "RdBu_r", "label": base.T("RdBu_r（双向）", "RdBu_r (diverging)")},
                     {"value": "Blues", "label": "Blues"}]},
        {"key": "annotate", "label": base.T("格子内标注数值", "Annotate cell values"), "type": "bool"},
        {"key": "matrix", "label": base.T("数据矩阵", "Data matrix"), "type": "matrix"},
    ]
}

DEFAULTS = {
    "title": "Correlation matrix",
    "cbar_label": "Correlation",
    "cmap": "coolwarm",
    "annotate": True,
    "matrix": {
        "row_labels": ["A", "B", "C", "D"],
        "col_labels": ["A", "B", "C", "D"],
        "values": [
            [1.00, 0.42, -0.13, 0.55],
            [0.42, 1.00, 0.28, -0.07],
            [-0.13, 0.28, 1.00, 0.36],
            [0.55, -0.07, 0.36, 1.00],
        ],
    },
}


def build_code(p, lang="en"):
    annotate = bool(p.get("annotate"))
    cmap = p.get("cmap", "viridis")
    m = p.get("matrix", {}) or {}
    rows = m.get("row_labels", [])
    cols = m.get("col_labels", [])
    values = m.get("values", [])

    L = [base.header(
        base.T("热图（可选格内标注）", "Heatmap with optional cell annotations"),
        [base.T("逐行编辑矩阵数值；行/列标签是下面的列表。",
                "Edit the matrix values row by row; row/column labels are lists below.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("row_labels = " + base.strlist(rows))
    L.append("col_labels = " + base.strlist(cols))
    L.append("M = np.array([")
    for row in values:
        L.append("    " + base.numlist(row) + ",")
    L.append("])")
    L.append("")
    L.append(base.plot_mark(lang))
    L.append("nrow, ncol = M.shape")
    L.append("fig, ax = plt.subplots(figsize=(0.7 * ncol + 2.2, 0.7 * nrow + 1.8))")
    L.append("im = ax.imshow(M, cmap={}, aspect='auto')".format(base.pyval(cmap)))
    L.append("ax.set_xticks(range(ncol)); ax.set_xticklabels(col_labels, rotation=45, ha='right')")
    L.append("ax.set_yticks(range(nrow)); ax.set_yticklabels(row_labels)")
    if annotate:
        L.append("rng = M.max() - M.min()")
        L.append("norm = (M - M.min()) / (rng if rng else 1.0)")
        L.append("for i in range(nrow):")
        L.append("    for j in range(ncol):")
        L.append("        ax.text(j, i, f'{M[i, j]:.2g}', ha='center', va='center',")
        L.append("                fontsize=9, color=('white' if norm[i, j] > 0.5 else 'black'))")
    L.append("cbar = fig.colorbar(im, ax=ax, shrink=0.85)")
    L.append("cbar.set_label({})".format(base.pyval(p.get("cbar_label", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
