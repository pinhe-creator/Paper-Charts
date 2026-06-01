from . import base

META = {
    "id": "event_study",
    "name": base.T("事件研究 (CAR)", "Event study (CAR)"),
    "category": base.T("金融 / 经济", "Finance / economics"),
    "description": base.T("事件窗内的累计异常收益，事件日为 0；可加置信带。",
                          "Cumulative abnormal return around an event (day 0); optional confidence band."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
        {"key": "show_band", "label": base.T("置信带", "Confidence band"), "type": "bool"},
        {"key": "event_line", "label": base.T("事件日竖线", "Event-day line"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "data", "label": base.T("数据（事件时间 / CAR / 下界 / 上界）", "Data (event time / CAR / lower / upper)"), "type": "numtable",
         "columns": [{"key": "t", "label": base.T("时间", "Time")},
                     {"key": "car", "label": base.T("CAR", "CAR")},
                     {"key": "lower", "label": base.T("下界", "Lower")},
                     {"key": "upper", "label": base.T("上界", "Upper")}]},
    ]
}

DEFAULTS = {
    "title": "Cumulative abnormal return",
    "xlabel": "Event time (days)",
    "ylabel": "CAR",
    "color": "#0072B2",
    "show_band": True,
    "event_line": True,
    "grid": True,
    "data": [
        {"t": -5, "car": 0.0, "lower": -0.3, "upper": 0.3},
        {"t": -4, "car": 0.1, "lower": -0.2, "upper": 0.4},
        {"t": -3, "car": 0.0, "lower": -0.3, "upper": 0.3},
        {"t": -2, "car": -0.1, "lower": -0.4, "upper": 0.2},
        {"t": -1, "car": 0.2, "lower": -0.1, "upper": 0.5},
        {"t": 0, "car": 1.2, "lower": 0.8, "upper": 1.6},
        {"t": 1, "car": 1.5, "lower": 1.0, "upper": 2.0},
        {"t": 2, "car": 1.6, "lower": 1.0, "upper": 2.2},
        {"t": 3, "car": 1.7, "lower": 1.1, "upper": 2.3},
        {"t": 4, "car": 1.65, "lower": 1.05, "upper": 2.25},
        {"t": 5, "car": 1.7, "lower": 1.1, "upper": 2.3},
    ],
}


def build_code(p, lang="en"):
    show_band = bool(p.get("show_band"))
    event_line = bool(p.get("event_line"))
    grid = bool(p.get("grid"))
    color = p.get("color") or "#0072B2"
    rows = p.get("data", [])
    t = [r.get("t", 0) for r in rows]
    car = [r.get("car", 0) for r in rows]
    lower = [r.get("lower", 0) for r in rows]
    upper = [r.get("upper", 0) for r in rows]

    L = [base.header(
        base.T("事件研究：累计异常收益 (CAR)", "Event study: cumulative abnormal return (CAR)"),
        [base.T("横轴为相对事件日的时间，事件日为 0；置信带为可选。",
                "X is time relative to the event day (the event is at 0); the band is optional.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("t     = " + base.numlist(t))
    L.append("car   = " + base.numlist(car))
    L.append("lower = " + base.numlist(lower))
    L.append("upper = " + base.numlist(upper))
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.0))")
    L.append("ax.axhline(0, color='#999999', linewidth=0.8)")
    if event_line:
        L.append("ax.axvline(0, color='#888888', linestyle='--', linewidth=1.0)")
    if show_band:
        L.append("ax.fill_between(t, lower, upper, color={}, alpha=0.18, linewidth=0)".format(base.pyval(color)))
    L.append("ax.plot(t, car, color={}, marker='o', linewidth=1.6, zorder=3)".format(base.pyval(color)))
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
