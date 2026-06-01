from . import base

META = {
    "id": "grouped_bar",
    "name": base.T("分组柱状图（误差棒）", "Grouped bar (error bars)"),
    "category": base.T("对比", "Comparison"),
    "description": base.T("多组、多条件横向对比；可加误差棒。",
                          "Compare groups across conditions; optional error bars."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "categories", "label": base.T("类别（X 轴分组）", "Categories (x groups)"), "type": "stringlist"},
        {"key": "capsize", "label": base.T("误差棒帽宽", "Error bar cap size"), "type": "number"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {
            "key": "series", "label": base.T("数据系列", "Data series"), "type": "series",
            "item_label": base.T("系列", "Series"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "values", "label": base.T("数值（对齐类别）", "Values (aligned to categories)"), "type": "numlist"},
                {"key": "errors", "label": base.T("误差（可空）", "Errors (optional)"), "type": "numlist"},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Accuracy by dataset",
    "xlabel": "",
    "ylabel": "Accuracy",
    "categories": ["Dataset I", "Dataset II", "Dataset III"],
    "capsize": 3,
    "grid": True,
    "legend": True,
    "series": [
        {"name": "Baseline", "color": "#0072B2",
         "values": [0.71, 0.65, 0.80], "errors": [0.03, 0.04, 0.02]},
        {"name": "Ours", "color": "#E69F00",
         "values": [0.82, 0.79, 0.88], "errors": [0.02, 0.03, 0.02]},
    ],
}


def build_code(p, lang="en"):
    grid = bool(p.get("grid"))
    legend = bool(p.get("legend", True))
    cap = float(p.get("capsize", 3) or 0)

    L = [base.header(
        base.T("分组柱状图（含误差棒）", "Grouped bar chart with error bars"),
        [base.T("每个系列的 values 要与类别列表一一对应；errors 可留空。",
                "Each series' 'values' must line up with the category list; 'errors'"
                " may be left empty.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("categories = " + base.strlist(p.get("categories", [])))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        errors = s.get("errors") or None
        L.append("    dict(name={}, color={}, values={}, errors={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color),
            base.numlist(s.get("values")), base.numlist(errors)))
    L.append("]")
    L.append("")
    L.append(base.plot_mark(lang))
    L.append("x = np.arange(len(categories))")
    L.append("n = max(len(series), 1)")
    L.append("width = 0.8 / n")
    L.append("fig, ax = plt.subplots(figsize=(6.4, 4.0))")
    L.append("for i, s in enumerate(series):")
    L.append("    offset = (i - (n - 1) / 2) * width")
    L.append("    ax.bar(x + offset, s['values'], width, yerr=s['errors'],")
    L.append("           capsize={}, color=s['color'], label=s['name'])".format(cap))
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
