from . import base

META = {
    "id": "persistence_diagram",
    "name": base.T("持久图 (persistence diagram)", "Persistence diagram"),
    "category": base.T("拓扑 (TDA)", "Topology (TDA)"),
    "description": base.T("持久同调的 birth–death 散点；离对角线越远越持久，按维度着色。",
                          "Birth–death scatter from persistent homology; farther from the diagonal = more persistent, coloured by dimension."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {
            "key": "series", "label": base.T("维度", "Dimensions"), "type": "series",
            "item_label": base.T("维度", "Dimension"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "data", "label": base.T("点（birth / death）", "Points (birth / death)"), "type": "numtable",
                 "columns": [{"key": "birth", "label": base.T("birth", "birth")},
                             {"key": "death", "label": base.T("death", "death")}]},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Persistence diagram",
    "xlabel": "Birth",
    "ylabel": "Death",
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
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("持久图（持久同调）", "Persistence diagram (persistent homology)"),
        [base.T("每个维度逐点输入 (birth, death)；画在 birth–death 平面，对角线 y=x 为参考，点离对角线越远越持久。",
                "Enter (birth, death) per point for each dimension; plotted on the birth–death plane with the y=x diagonal; farther from it = more persistent.")],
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
    L.append("allv = np.array([v for s in series for v in (s['birth'] + s['death'])], dtype=float)")
    L.append("lo, hi = 0.0, (allv.max() * 1.05 if allv.size else 1.0)")
    L.append("fig, ax = plt.subplots(figsize=(5.4, 5.0))")
    L.append("ax.plot([lo, hi], [lo, hi], color='#999999', linestyle='--', linewidth=1.0)")
    L.append("for s in series:")
    L.append("    ax.scatter(s['birth'], s['death'], s=36, color=s['color'],")
    L.append("               edgecolor='white', linewidth=0.4, label=s['name'], zorder=3)")
    L.append("ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)")
    L.append("ax.set_aspect('equal')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.legend()")
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
