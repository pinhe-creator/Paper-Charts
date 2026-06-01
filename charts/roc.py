from . import base

META = {
    "id": "roc",
    "name": base.T("ROC 曲线", "ROC curve"),
    "category": base.T("生物医学", "Biomedical"),
    "description": base.T("由预测分数与真实标签算 ROC 与 AUC；可比较多个模型。",
                          "ROC and AUC from predicted scores and true labels; compare multiple models."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "show_diagonal", "label": base.T("对角参考线", "Chance diagonal"), "type": "bool"},
        {"key": "show_auc", "label": base.T("图例显示 AUC", "Show AUC in legend"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {
            "key": "series", "label": base.T("模型", "Models"), "type": "series",
            "item_label": base.T("模型", "Model"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "data", "label": base.T("数据（分数 / 标签 1=正,0=负）", "Data (score / label 1=pos, 0=neg)"), "type": "numtable",
                 "columns": [{"key": "score", "label": base.T("分数", "Score")},
                             {"key": "label", "label": base.T("标签", "Label")}]},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "ROC curve",
    "xlabel": "False positive rate",
    "ylabel": "True positive rate",
    "show_diagonal": True,
    "show_auc": True,
    "grid": True,
    "series": [
        {"name": "Model A", "color": "#0072B2",
         "data": [{"score": 0.90, "label": 1}, {"score": 0.85, "label": 1}, {"score": 0.80, "label": 1},
                  {"score": 0.70, "label": 1}, {"score": 0.65, "label": 0}, {"score": 0.60, "label": 1},
                  {"score": 0.55, "label": 1}, {"score": 0.50, "label": 0}, {"score": 0.45, "label": 0},
                  {"score": 0.40, "label": 1}, {"score": 0.35, "label": 0}, {"score": 0.30, "label": 0},
                  {"score": 0.20, "label": 0}, {"score": 0.10, "label": 0}]},
        {"name": "Model B", "color": "#E69F00",
         "data": [{"score": 0.80, "label": 1}, {"score": 0.75, "label": 0}, {"score": 0.70, "label": 1},
                  {"score": 0.65, "label": 1}, {"score": 0.60, "label": 0}, {"score": 0.55, "label": 1},
                  {"score": 0.50, "label": 0}, {"score": 0.45, "label": 1}, {"score": 0.40, "label": 0},
                  {"score": 0.35, "label": 0}, {"score": 0.30, "label": 1}, {"score": 0.25, "label": 0},
                  {"score": 0.20, "label": 0}, {"score": 0.15, "label": 0}]},
    ],
}


def build_code(p, lang="en"):
    show_diag = bool(p.get("show_diagonal", True))
    show_auc = bool(p.get("show_auc", True))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("ROC 曲线", "ROC curve"),
        [base.T("每个模型逐样本输入 (分数, 标签)，标签 1=正例、0=负例；代码按分数排序算 FPR/TPR 与 AUC（梯形法）。",
                "Enter (score, label) per sample for each model (label 1 = positive, 0 = negative); the code sorts by score to compute FPR/TPR and AUC (trapezoid).")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        rows = s.get("data", [])
        sc = [r.get("score", 0) for r in rows]
        lb = [r.get("label", 0) for r in rows]
        L.append("    dict(name={}, color={}, score={}, label={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color), base.numlist(sc), base.numlist(lb)))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("def roc_curve(score, label):")
    L.append("    s = np.asarray(score, dtype=float); y = np.asarray(label, dtype=float)")
    L.append("    order = np.argsort(-s); y = y[order]")
    L.append("    P, N = y.sum(), len(y) - y.sum()")
    L.append("    tpr = np.concatenate([[0.0], np.cumsum(y) / P])")
    L.append("    fpr = np.concatenate([[0.0], np.cumsum(1 - y) / N])")
    L.append("    auc = np.sum((fpr[1:] - fpr[:-1]) * (tpr[1:] + tpr[:-1]) / 2)")
    L.append("    return fpr, tpr, auc")
    L.append("fig, ax = plt.subplots(figsize=(5.4, 5.0))")
    if show_diag:
        L.append("ax.plot([0, 1], [0, 1], color='#999999', linestyle='--', linewidth=1.0)")
    L.append("for s in series:")
    L.append("    fpr, tpr, auc = roc_curve(s['score'], s['label'])")
    if show_auc:
        L.append("    lbl = s['name'] + f' (AUC = {auc:.2f})'")
    else:
        L.append("    lbl = s['name']")
    L.append("    ax.plot(fpr, tpr, color=s['color'], linewidth=1.8, label=lbl)")
    L.append("ax.set_xlim(0, 1); ax.set_ylim(0, 1.02)")
    L.append("ax.set_aspect('equal')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.legend(loc='lower right')")
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
