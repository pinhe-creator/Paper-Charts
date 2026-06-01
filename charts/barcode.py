from . import base

META = {
    "id": "barcode",
    "name": base.T("条形码图 (barcode)", "Barcode plot"),
    "category": base.T("拓扑 (TDA)", "Topology (TDA)"),
    "description": base.T("持久同调条形码：每个特征是一条从 birth 到 death 的水平线段，按维度分色。",
                          "Persistence barcode: each feature is a horizontal bar from birth to death, coloured by dimension."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "sort_bars", "label": base.T("按 birth 排序", "Sort bars by birth"), "type": "bool"},
        {"key": "grid", "label": base.T("竖向网格线", "Vertical gridlines"), "type": "bool"},
        {
            "key": "series", "label": base.T("维度", "Dimensions"), "type": "series",
            "item_label": base.T("维度", "Dimension"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "data", "label": base.T("条（birth / death）", "Bars (birth / death)"), "type": "numtable",
                 "columns": [{"key": "birth", "label": base.T("birth", "birth")},
                             {"key": "death", "label": base.T("death", "death")}]},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Persistence barcode",
    "xlabel": "Filtration value",
    "sort_bars": True,
    "grid": True,
    "series": [
        {"name": "H0", "color": "#0072B2",
         "data": [{"birth": 0.0, "death": 0.4}, {"birth": 0.0, "death": 0.7},
                  {"birth": 0.0, "death": 1.1}, {"birth": 0.0, "death": 0.5},
                  {"birth": 0.0, "death": 0.9}]},
        {"name": "H1", "color": "#D55E00",
         "data": [{"birth": 0.6, "death": 1.8}, {"birth": 1.0, "death": 1.5},
                  {"birth": 0.8, "death": 1.2}]},
    ],
}


def build_code(p, lang="en"):
    sort_bars = bool(p.get("sort_bars", True))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("持久同调条形码", "Persistence barcode"),
        [base.T("每个维度逐条输入 (birth, death)；自下而上堆叠水平线段，长度即持久程度。",
                "Enter (birth, death) per bar for each dimension; horizontal segments are stacked bottom-up, length = persistence.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        rows = s.get("data", [])
        b = [r.get("birth", 0) for r in rows]
        d = [r.get("death", 0) for r in rows]
        L.append("    dict(name={}, color={}, birth={}, death={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color), base.numlist(b), base.numlist(d)))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.4, 4.2))")
    L.append("y = 0")
    L.append("for s in series:")
    L.append("    bars = list(zip(s['birth'], s['death']))")
    if sort_bars:
        L.append("    bars.sort(key=lambda bd: bd[0])")
    L.append("    ax.plot([], [], color=s['color'], linewidth=2.5, label=s['name'])  # legend proxy")
    L.append("    for b, d in bars:")
    L.append("        ax.hlines(y, b, d, color=s['color'], linewidth=2.5)")
    L.append("        y += 1")
    L.append("ax.set_ylim(-1, y)")
    L.append("ax.set_yticks([])")
    L.append("ax.spines['left'].set_visible(False)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.legend()")
    if grid:
        L.append("ax.grid(True, axis='x', linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
