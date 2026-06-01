from . import base

META = {
    "id": "stacked_bar",
    "name": base.T("堆叠柱状图", "Stacked bar chart"),
    "category": base.T("对比", "Comparison"),
    "description": base.T("各类别的构成 / 占比，分段堆叠。",
                          "Composition per category, stacked segments."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "categories", "label": base.T("类别（X 轴）", "Categories (x axis)"), "type": "stringlist"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {
            "key": "series", "label": base.T("堆叠层（系列）", "Stacked layers (series)"), "type": "series",
            "item_label": base.T("系列", "Series"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "values", "label": base.T("数值（对齐类别）", "Values (aligned to categories)"), "type": "numlist"},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Composition by quarter",
    "xlabel": "",
    "ylabel": "Revenue (M)",
    "categories": ["Q1", "Q2", "Q3", "Q4"],
    "legend": True,
    "grid": True,
    "series": [
        {"name": "Product A", "color": "#0072B2", "values": [20, 24, 22, 26]},
        {"name": "Product B", "color": "#E69F00", "values": [15, 18, 17, 20]},
        {"name": "Product C", "color": "#009E73", "values": [10, 12, 14, 13]},
    ],
}


def build_code(p, lang="en"):
    legend = bool(p.get("legend", True))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("堆叠柱状图", "Stacked bar chart"),
        [base.T("每个系列的 values 与类别一一对应，逐层叠加在前一层之上。",
                "Each series' 'values' align with the categories and stack on top of the previous layer.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("categories = " + base.strlist(p.get("categories", [])))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        L.append("    dict(name={}, color={}, values={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color), base.numlist(s.get("values"))))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("x = np.arange(len(categories))")
    L.append("bottom = np.zeros(len(categories))")
    L.append("fig, ax = plt.subplots(figsize=(6.4, 4.0))")
    L.append("for s in series:")
    L.append("    v = np.array(s['values'], dtype=float)")
    L.append("    ax.bar(x, v, bottom=bottom, color=s['color'], label=s['name'])")
    L.append("    bottom = bottom + v")
    L.append("ax.set_xticks(x)")
    L.append("ax.set_xticklabels(categories)")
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
