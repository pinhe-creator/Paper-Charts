from . import base

META = {
    "id": "ecdf",
    "name": base.T("经验累积分布 (ECDF)", "Empirical CDF (ECDF)"),
    "category": base.T("分布", "Distribution"),
    "description": base.T("样本的累积分布；可多组对比。",
                          "Cumulative distribution of samples; compare multiple groups."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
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
    "title": "Empirical cumulative distribution",
    "xlabel": "Value",
    "ylabel": "Cumulative probability",
    "legend": True,
    "grid": True,
    "groups": [
        {"name": "Group A", "color": "#0072B2",
         "values": [4.8, 5.2, 4.5, 5.9, 5.1, 4.7, 5.5, 6.1, 4.9, 5.3, 5.7, 4.4, 5.0, 5.8, 4.6]},
        {"name": "Group B", "color": "#E69F00",
         "values": [6.2, 6.8, 6.0, 7.1, 6.5, 6.9, 6.3, 7.4, 6.1, 6.7, 7.0, 6.4, 6.6, 7.2, 6.0]},
    ],
}


def build_code(p, lang="en"):
    legend = bool(p.get("legend", True))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("经验累积分布函数 (ECDF)", "Empirical cumulative distribution (ECDF)"),
        [base.T("每组的 ECDF 是排序后样本对应的累积比例，画成阶梯线。",
                "Each ECDF is the cumulative proportion of sorted samples, drawn as a step line.")],
        lang)]
    L.append(base.preamble())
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
    L.append("    data = np.sort(g['values'])")
    L.append("    y = np.arange(1, len(data) + 1) / len(data)")
    L.append("    ax.step(data, y, where='post', color=g['color'], label=g['name'], linewidth=1.6)")
    L.append("ax.set_ylim(0, 1.02)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    if legend:
        L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
