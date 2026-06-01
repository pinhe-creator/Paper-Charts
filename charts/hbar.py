from . import base

META = {
    "id": "hbar",
    "name": base.T("水平条形图", "Horizontal bar chart"),
    "category": base.T("对比", "Comparison"),
    "description": base.T("带标签的数值，适合排名；可按值排序、条末标注数值。",
                          "Labelled values, good for rankings; optional sort and value labels."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签（数值轴）", "X axis label (value)"), "type": "text"},
        {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
        {"key": "sort", "label": base.T("按数值排序", "Sort by value"), "type": "bool"},
        {"key": "show_values", "label": base.T("条末标注数值", "Annotate values at bar end"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "data", "label": base.T("数据（名称 + 数值）", "Data (label + value)"), "type": "numtable",
         "columns": [{"key": "label", "label": base.T("名称", "Label"), "type": "text"},
                     {"key": "value", "label": base.T("数值", "Value"), "type": "number"}]},
    ]
}

DEFAULTS = {
    "title": "Model accuracy",
    "xlabel": "Accuracy",
    "color": "#0072B2",
    "sort": True,
    "show_values": True,
    "grid": True,
    "data": [
        {"label": "Model A", "value": 0.71},
        {"label": "Model B", "value": 0.78},
        {"label": "Model C", "value": 0.83},
        {"label": "Model D", "value": 0.86},
        {"label": "Model E", "value": 0.91},
    ],
}


def build_code(p, lang="en"):
    show_values = bool(p.get("show_values"))
    grid = bool(p.get("grid"))
    color = p.get("color") or "#0072B2"
    rows = list(p.get("data", []))
    if bool(p.get("sort")):
        rows.sort(key=lambda r: r.get("value", 0), reverse=True)
    labels = [r.get("label", "") for r in rows]
    values = [r.get("value", 0) for r in rows]

    L = [base.header(
        base.T("水平条形图", "Horizontal bar chart"),
        [base.T("数据已按当前设置排好；y 轴自上而下对应列表顺序。",
                "Data is ordered per the current settings; the y axis runs top-to-bottom in list order.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("labels = " + base.strlist(labels))
    L.append("values = " + base.numlist(values))
    L.append(base.plot_mark(lang))
    L.append("y = np.arange(len(labels))[::-1]")
    L.append("fig, ax = plt.subplots(figsize=(6.2, 0.45 * len(labels) + 1.6))")
    L.append("ax.barh(y, values, color={})".format(base.pyval(color)))
    L.append("ax.set_yticks(y); ax.set_yticklabels(labels)")
    if show_values:
        L.append("for yi, v in zip(y, values):")
        L.append("    ax.text(v, yi, f' {v:g}', va='center', fontsize=9)")
        L.append("ax.margins(x=0.08)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, axis='x', linestyle=':', linewidth=0.6, alpha=0.7)")
        L.append("ax.set_axisbelow(True)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
