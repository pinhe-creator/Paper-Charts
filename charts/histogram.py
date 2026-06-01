from . import base

META = {
    "id": "histogram",
    "name": base.T("直方图（可选 KDE）", "Histogram (optional KDE)"),
    "category": base.T("分布", "Distribution"),
    "description": base.T("单组或多组样本的分布；可叠加核密度曲线。",
                          "Distribution of one or more samples; optional kernel-density overlay."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "bins", "label": base.T("分箱数", "Number of bins"), "type": "number"},
        {"key": "density", "label": base.T("归一化为密度", "Normalize to density"), "type": "bool"},
        {"key": "show_kde", "label": base.T("叠加 KDE 曲线", "Overlay KDE curve"), "type": "bool"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {
            "key": "groups", "label": base.T("分组数据", "Groups"), "type": "series",
            "item_label": base.T("组", "Group"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "values", "label": base.T("样本值", "Sample values"), "type": "numlist"},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Distribution of measurements",
    "xlabel": "Value",
    "ylabel": "Density",
    "bins": 18,
    "density": True,
    "show_kde": True,
    "legend": True,
    "grid": True,
    "groups": [
        {"name": "Group A", "color": "#0072B2",
         "values": [4.8, 5.2, 4.5, 5.9, 5.1, 4.7, 5.5, 6.1, 4.9, 5.3, 5.7, 4.4,
                    5.0, 5.8, 4.6, 5.4, 6.0, 4.2, 5.6, 5.2, 4.8, 5.1, 5.9, 4.7, 5.3]},
        {"name": "Group B", "color": "#E69F00",
         "values": [6.2, 6.8, 6.0, 7.1, 6.5, 6.9, 6.3, 7.4, 6.1, 6.7, 7.0, 6.4,
                    6.6, 7.2, 6.0, 6.8, 7.3, 6.2, 6.9, 6.5, 6.7, 7.1, 6.3, 6.6, 7.0]},
    ],
}


def build_code(p, lang="en"):
    bins = int(p.get("bins", 18) or 18)
    density = bool(p.get("density"))
    show_kde = bool(p.get("show_kde"))
    legend = bool(p.get("legend", True))
    grid = bool(p.get("grid"))
    dens = density or show_kde

    L = [base.header(
        base.T("直方图（可选 KDE 叠加）", "Histogram with optional KDE overlay"),
        [base.T("开启 KDE 时直方图按密度归一化，以便曲线与柱对齐。",
                "With KDE on, the histogram is density-normalized so the curve lines up.")],
        lang)]
    L.append(base.preamble())
    if show_kde:
        L.append("from scipy.stats import gaussian_kde")
    L.append(base.data_mark(lang))
    L.append("groups = [")
    for i, g in enumerate(p.get("groups", [])):
        color = base.color_for(i, g.get("color"))
        L.append("    dict(name={}, color={}, values={}),".format(
            base.pyval(g.get("name", "")), base.pyval(color), base.numlist(g.get("values"))))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.0))")
    L.append("for g in groups:")
    L.append("    ax.hist(g['values'], bins={}, density={}, alpha=0.5,".format(bins, dens))
    L.append("            color=g['color'], label=g['name'], edgecolor='white', linewidth=0.5)")
    if show_kde:
        L.append("    vals = np.array(g['values'])")
        L.append("    xs = np.linspace(vals.min(), vals.max(), 200)")
        L.append("    ax.plot(xs, gaussian_kde(vals)(xs), color=g['color'], linewidth=1.6)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, axis='y', linestyle=':', linewidth=0.6, alpha=0.7)")
        L.append("ax.set_axisbelow(True)")
    if legend:
        L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
