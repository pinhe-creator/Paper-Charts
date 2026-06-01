from . import base

META = {
    "id": "line",
    "name": base.T("折线图（置信带）", "Line chart (CI band)"),
    "category": base.T("关系 / 趋势", "Relationship / trend"),
    "description": base.T("时间序列、收敛曲线；可叠加阴影置信带。",
                          "Time series and convergence curves; optional shaded confidence band."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "show_markers", "label": base.T("显示数据点标记", "Show point markers"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {
            "key": "series", "label": base.T("数据系列", "Data series"), "type": "series",
            "item_label": base.T("系列", "Series"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "band", "label": base.T("显示置信带（用下方 下界/上界 两列）",
                                                "Show band (uses lower/upper columns)"), "type": "bool"},
                {"key": "points", "label": base.T("数据点", "Data points"), "type": "numtable",
                 "columns": [{"key": "x", "label": base.T("x", "x")},
                             {"key": "y", "label": base.T("y", "y")},
                             {"key": "lower", "label": base.T("下界", "Lower")},
                             {"key": "upper", "label": base.T("上界", "Upper")}]},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Convergence of the estimator",
    "xlabel": "Iteration",
    "ylabel": "Estimate",
    "show_markers": True,
    "grid": True,
    "legend": True,
    "series": [
        {"name": "Method A", "color": "#0072B2", "band": True,
         "points": [
             {"x": 1, "y": 0.62, "lower": 0.55, "upper": 0.69},
             {"x": 2, "y": 0.78, "lower": 0.72, "upper": 0.84},
             {"x": 3, "y": 0.85, "lower": 0.80, "upper": 0.90},
             {"x": 4, "y": 0.90, "lower": 0.86, "upper": 0.94},
             {"x": 5, "y": 0.93, "lower": 0.90, "upper": 0.96},
             {"x": 6, "y": 0.94, "lower": 0.91, "upper": 0.97}]},
        {"name": "Method B", "color": "#E69F00", "band": False,
         "points": [
             {"x": 1, "y": 0.50, "lower": 0, "upper": 0},
             {"x": 2, "y": 0.60, "lower": 0, "upper": 0},
             {"x": 3, "y": 0.70, "lower": 0, "upper": 0},
             {"x": 4, "y": 0.77, "lower": 0, "upper": 0},
             {"x": 5, "y": 0.82, "lower": 0, "upper": 0},
             {"x": 6, "y": 0.85, "lower": 0, "upper": 0}]},
    ],
}


def build_code(p, lang="en"):
    show_markers = bool(p.get("show_markers"))
    grid = bool(p.get("grid"))
    legend = bool(p.get("legend", True))

    L = [base.header(
        base.T("折线图（含置信带）", "Line chart with optional confidence band"),
        [base.T("每条系列用一张表逐点输入 (x, y)；勾选该系列的“置信带”后，用同表的 下界/上界 两列画阴影带。",
                "Enter each series point by point as (x, y) in its table; tick a series' band box to shade a band from its lower/upper columns.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        pts = s.get("points", [])
        x = [r.get("x", 0) for r in pts]
        y = [r.get("y", 0) for r in pts]
        if bool(s.get("band")):
            lower = [r.get("lower", 0) for r in pts]
            upper = [r.get("upper", 0) for r in pts]
        else:
            lower = upper = None
        L.append("    dict(name={}, color={}, x={}, y={}, lower={}, upper={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color),
            base.numlist(x), base.numlist(y), base.numlist(lower), base.numlist(upper)))
    L.append("]")
    L.append("")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.0))")
    L.append("for s in series:")
    marker = "'o'" if show_markers else "None"
    L.append("    ax.plot(s['x'], s['y'], marker={}, color=s['color'], label=s['name'])".format(marker))
    L.append("    if s['lower'] is not None and s['upper'] is not None:")
    L.append("        ax.fill_between(s['x'], s['lower'], s['upper'],")
    L.append("                        color=s['color'], alpha=0.18, linewidth=0)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    if legend:
        L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
