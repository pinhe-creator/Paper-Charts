from . import base

META = {
    "id": "timeseries_shaded",
    "name": base.T("时间序列（衰退阴影）", "Time series (shaded periods)"),
    "category": base.T("金融 / 经济", "Finance / economics"),
    "description": base.T("一条或多条时间序列，叠加阴影区间（如衰退期）。",
                          "One or more time series with shaded intervals (e.g. recessions)."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "shade_color", "label": base.T("阴影颜色", "Shade colour"), "type": "color"},
        {"key": "shade_label", "label": base.T("阴影图例名", "Shade legend label"), "type": "text"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {
            "key": "series", "label": base.T("曲线（系列）", "Lines (series)"), "type": "series",
            "item_label": base.T("系列", "Series"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "points", "label": base.T("数据点（x=时间 / y）", "Points (x=time / y)"), "type": "numtable",
                 "columns": [{"key": "x", "label": base.T("x", "x")},
                             {"key": "y", "label": base.T("y", "y")}]},
            ],
        },
        {"key": "shades", "label": base.T("阴影区间（起 / 止）", "Shaded intervals (start / end)"), "type": "numtable",
         "columns": [{"key": "start", "label": base.T("起", "Start")},
                     {"key": "end", "label": base.T("止", "End")}]},
    ]
}

_years = list(range(2005, 2025))
_vals = [1200, 1310, 1480, 900, 1110, 1250, 1260, 1430, 1840, 2050,
         2040, 2230, 2670, 2500, 3230, 3760, 4770, 3840, 4770, 5900]
DEFAULTS = {
    "title": "Index level with recessions",
    "xlabel": "Year",
    "ylabel": "Index",
    "shade_color": "#888888",
    "shade_label": "Recession",
    "legend": True,
    "grid": True,
    "series": [
        {"name": "Index", "color": "#0072B2",
         "points": [{"x": float(yr), "y": float(v)} for yr, v in zip(_years, _vals)]},
    ],
    "shades": [
        {"start": 2007.9, "end": 2009.5},
        {"start": 2020.0, "end": 2020.5},
    ],
}


def build_code(p, lang="en"):
    legend = bool(p.get("legend", True))
    grid = bool(p.get("grid"))
    shade_color = p.get("shade_color") or "#888888"
    shade_label = p.get("shade_label", "")

    L = [base.header(
        base.T("带阴影区间的时间序列", "Time series with shaded intervals"),
        [base.T("每条系列用一张表逐点输入 (x, y)，x 一般是时间；阴影区间另用起/止两列。第一个区间带图例标签。",
                "Enter each series point by point as (x, y) in its table (x is usually time); shaded intervals use the start/end columns. The first interval carries the legend label.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        pts = s.get("points", [])
        x = [r.get("x", 0) for r in pts]
        y = [r.get("y", 0) for r in pts]
        L.append("    dict(name={}, color={}, x={}, y={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color),
            base.numlist(x), base.numlist(y)))
    L.append("]")
    L.append("shades = [")
    for sh in p.get("shades", []):
        L.append("    dict(start={}, end={}),".format(
            base.pyval(float(sh.get("start", 0) or 0)), base.pyval(float(sh.get("end", 0) or 0))))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.8, 4.0))")
    L.append("for k, sh in enumerate(shades):")
    L.append("    ax.axvspan(sh['start'], sh['end'], color={}, alpha=0.18, linewidth=0,".format(base.pyval(shade_color)))
    L.append("               label=({} if k == 0 else None))".format(base.pyval(shade_label)))
    L.append("for s in series:")
    L.append("    ax.plot(s['x'], s['y'], color=s['color'], label=s['name'])")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    if legend:
        L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
