from . import base

META = {
    "id": "volcano",
    "name": base.T("火山图", "Volcano plot"),
    "category": base.T("生物医学", "Biomedical"),
    "description": base.T("差异表达：log2 倍数变化 vs −log10 p；按阈值着色上调/下调/不显著。",
                          "Differential expression: log2 fold change vs −log10 p; coloured up/down/n.s. by thresholds."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "fc_threshold", "label": base.T("|log2FC| 阈值", "|log2FC| threshold"), "type": "number"},
        {"key": "p_threshold", "label": base.T("p 值阈值", "p-value threshold"), "type": "number"},
        {"key": "color_up", "label": base.T("上调颜色", "Up colour"), "type": "color"},
        {"key": "color_down", "label": base.T("下调颜色", "Down colour"), "type": "color"},
        {"key": "color_ns", "label": base.T("不显著颜色", "n.s. colour"), "type": "color"},
        {"key": "show_lines", "label": base.T("阈值参考线", "Threshold lines"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据点（log2FC / p 值）", "Points (log2FC / p-value)"), "type": "numtable",
         "columns": [{"key": "log2fc", "label": base.T("log2FC", "log2FC")},
                     {"key": "pvalue", "label": base.T("p 值", "p-value")}]},
    ]
}

DEFAULTS = {
    "title": "Volcano plot",
    "xlabel": "log$_2$ fold change",
    "ylabel": "$-$log$_{10}$ p",
    "fc_threshold": 1,
    "p_threshold": 0.05,
    "color_up": "#C62828",
    "color_down": "#0072B2",
    "color_ns": "#999999",
    "show_lines": True,
    "grid": True,
    "points": [
        {"log2fc": 0.1, "pvalue": 0.8}, {"log2fc": -0.3, "pvalue": 0.6},
        {"log2fc": 0.5, "pvalue": 0.4}, {"log2fc": -0.2, "pvalue": 0.9},
        {"log2fc": 0.3, "pvalue": 0.5}, {"log2fc": -0.6, "pvalue": 0.3},
        {"log2fc": 0.8, "pvalue": 0.2}, {"log2fc": -0.4, "pvalue": 0.7},
        {"log2fc": 0.2, "pvalue": 0.95}, {"log2fc": -0.1, "pvalue": 0.85},
        {"log2fc": 1.5, "pvalue": 0.001}, {"log2fc": 2.1, "pvalue": 0.0005},
        {"log2fc": 1.2, "pvalue": 0.01}, {"log2fc": 2.8, "pvalue": 0.0001},
        {"log2fc": 1.8, "pvalue": 0.002}, {"log2fc": 3.2, "pvalue": 0.00005},
        {"log2fc": -1.6, "pvalue": 0.002}, {"log2fc": -2.3, "pvalue": 0.0003},
        {"log2fc": -1.3, "pvalue": 0.02}, {"log2fc": -2.9, "pvalue": 0.00008},
        {"log2fc": -1.9, "pvalue": 0.001}, {"log2fc": -1.4, "pvalue": 0.015},
    ],
}


def build_code(p, lang="en"):
    fc_th = float(p.get("fc_threshold", 1) or 1)
    p_th = float(p.get("p_threshold", 0.05) or 0.05)
    up_c = p.get("color_up") or "#C62828"
    down_c = p.get("color_down") or "#0072B2"
    ns_c = p.get("color_ns") or "#999999"
    show_lines = bool(p.get("show_lines"))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    fc = [r.get("log2fc", 0) for r in rows]
    pv = [r.get("pvalue", 1) for r in rows]

    L = [base.header(
        base.T("火山图（差异表达）", "Volcano plot (differential expression)"),
        [base.T("逐点输入 (log2 倍数变化, p 值)；|log2FC|>阈值 且 p<阈值 记为显著（上调/下调），其余为不显著。",
                "Enter (log2 fold change, p-value) per point; |log2FC|>threshold and p<threshold counts as significant (up/down), otherwise n.s.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("log2fc = np.array(" + base.numlist(fc) + ")")
    L.append("pvalue = np.array(" + base.numlist(pv) + ")")
    L.append("fc_th, p_th = {}, {}".format(base.pyval(fc_th), base.pyval(p_th)))
    L.append(base.plot_mark(lang))
    L.append("neglogp = -np.log10(pvalue)")
    L.append("sig = (np.abs(log2fc) > fc_th) & (pvalue < p_th)")
    L.append("up = sig & (log2fc > 0); down = sig & (log2fc < 0); ns = ~sig")
    L.append("fig, ax = plt.subplots(figsize=(5.8, 4.6))")
    L.append("ax.scatter(log2fc[ns], neglogp[ns], s=18, color={}, label='n.s.')".format(base.pyval(ns_c)))
    L.append("ax.scatter(log2fc[up], neglogp[up], s=18, color={}, label='Up')".format(base.pyval(up_c)))
    L.append("ax.scatter(log2fc[down], neglogp[down], s=18, color={}, label='Down')".format(base.pyval(down_c)))
    if show_lines:
        L.append("ax.axhline(-np.log10(p_th), color='#999999', linestyle='--', linewidth=0.8)")
        L.append("ax.axvline(fc_th, color='#999999', linestyle='--', linewidth=0.8)")
        L.append("ax.axvline(-fc_th, color='#999999', linestyle='--', linewidth=0.8)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.legend()")
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
