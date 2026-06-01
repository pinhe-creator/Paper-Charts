from . import base

META = {
    "id": "pr_curve",
    "name": base.T("Precision–Recall 曲线", "Precision–Recall curve"),
    "category": base.T("机器学习", "Machine learning"),
    "description": base.T("由分数与标签算查准率-查全率曲线与平均精度(AP)；适合不平衡分类。",
                          "Precision–recall curve and average precision (AP) from scores and labels; for imbalanced classification."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "show_baseline", "label": base.T("基线（正例比例）", "Baseline (prevalence)"), "type": "bool"},
        {"key": "show_ap", "label": base.T("图例显示 AP", "Show AP in legend"), "type": "bool"},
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
    "title": "Precision–Recall curve",
    "xlabel": "Recall",
    "ylabel": "Precision",
    "show_baseline": True,
    "show_ap": True,
    "grid": True,
    "series": [
        {"name": "Model A", "color": "#0072B2",
         "data": [{"score": 0.95, "label": 1}, {"score": 0.90, "label": 1}, {"score": 0.86, "label": 1},
                  {"score": 0.80, "label": 1}, {"score": 0.74, "label": 0}, {"score": 0.69, "label": 1},
                  {"score": 0.61, "label": 1}, {"score": 0.55, "label": 0}, {"score": 0.50, "label": 1},
                  {"score": 0.44, "label": 0}, {"score": 0.39, "label": 1}, {"score": 0.31, "label": 0},
                  {"score": 0.25, "label": 0}, {"score": 0.18, "label": 0}, {"score": 0.10, "label": 0}]},
        {"name": "Model B", "color": "#E69F00",
         "data": [{"score": 0.92, "label": 1}, {"score": 0.81, "label": 0}, {"score": 0.74, "label": 1},
                  {"score": 0.68, "label": 1}, {"score": 0.60, "label": 0}, {"score": 0.54, "label": 1},
                  {"score": 0.49, "label": 0}, {"score": 0.43, "label": 1}, {"score": 0.38, "label": 0},
                  {"score": 0.33, "label": 1}, {"score": 0.27, "label": 0}, {"score": 0.22, "label": 0},
                  {"score": 0.16, "label": 1}, {"score": 0.09, "label": 0}, {"score": 0.04, "label": 0}]},
    ],
}


def build_code(p, lang="en"):
    show_base = bool(p.get("show_baseline", True))
    show_ap = bool(p.get("show_ap", True))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("Precision–Recall 曲线", "Precision–Recall curve"),
        [base.T("每个模型逐样本输入 (分数, 标签)，1=正例、0=负例；按分数降序扫阈值算查准/查全率，AP 为阶梯式平均精度。",
                "Enter (score, label) per sample for each model (1 = positive, 0 = negative); sweep thresholds by descending score; AP is the step-wise average precision.")],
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
    L.append("def pr_curve(score, label):")
    L.append("    s = np.asarray(score, dtype=float); y = np.asarray(label, dtype=float)")
    L.append("    order = np.argsort(-s); y = y[order]")
    L.append("    tp = np.cumsum(y); fp = np.cumsum(1 - y)")
    L.append("    recall = tp / y.sum()")
    L.append("    precision = tp / (tp + fp)")
    L.append("    ap = np.sum(np.diff(recall, prepend=0.0) * precision)")
    L.append("    return recall, precision, ap")
    L.append("fig, ax = plt.subplots(figsize=(5.6, 5.0))")
    if show_base:
        L.append("base_y = np.mean(np.asarray(series[0]['label'], dtype=float))")
        L.append("ax.axhline(base_y, color='#999999', linestyle='--', linewidth=1.0)")
    L.append("for s in series:")
    L.append("    recall, precision, ap = pr_curve(s['score'], s['label'])")
    L.append("    rr = np.concatenate([[0.0], recall]); pp = np.concatenate([[precision[0]], precision])")
    if show_ap:
        L.append("    lbl = s['name'] + f' (AP = {ap:.2f})'")
    else:
        L.append("    lbl = s['name']")
    L.append("    ax.plot(rr, pp, color=s['color'], linewidth=1.8, label=lbl)")
    L.append("ax.set_xlim(0, 1); ax.set_ylim(0, 1.02)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.legend(loc='lower left')")
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
