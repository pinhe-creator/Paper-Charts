from . import base

META = {
    "id": "kaplan_meier",
    "name": base.T("生存曲线 (Kaplan–Meier)", "Survival curve (Kaplan–Meier)"),
    "category": base.T("生物医学", "Biomedical"),
    "description": base.T("由生存时间与事件/删失计算 KM 阶梯曲线；可比较多组、标删失点。",
                          "Kaplan–Meier step curves from event/censoring times; compare groups and mark censored points."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "show_censored", "label": base.T("标记删失点", "Mark censored points"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {
            "key": "series", "label": base.T("分组", "Groups"), "type": "series",
            "item_label": base.T("分组", "Group"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "data", "label": base.T("数据（时间 / 事件 1=发生,0=删失）", "Data (time / event 1=event, 0=censored)"), "type": "numtable",
                 "columns": [{"key": "time", "label": base.T("时间", "Time")},
                             {"key": "event", "label": base.T("事件", "Event")}]},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Kaplan–Meier survival",
    "xlabel": "Time",
    "ylabel": "Survival probability",
    "show_censored": True,
    "grid": True,
    "legend": True,
    "series": [
        {"name": "Treatment", "color": "#0072B2",
         "data": [{"time": 5, "event": 1}, {"time": 8, "event": 1}, {"time": 12, "event": 0},
                  {"time": 15, "event": 1}, {"time": 18, "event": 0}, {"time": 22, "event": 1},
                  {"time": 25, "event": 1}, {"time": 30, "event": 0}, {"time": 32, "event": 1},
                  {"time": 35, "event": 0}]},
        {"name": "Control", "color": "#E69F00",
         "data": [{"time": 3, "event": 1}, {"time": 5, "event": 1}, {"time": 7, "event": 1},
                  {"time": 9, "event": 1}, {"time": 11, "event": 1}, {"time": 14, "event": 0},
                  {"time": 16, "event": 1}, {"time": 18, "event": 1}, {"time": 20, "event": 1},
                  {"time": 24, "event": 1}]},
    ],
}


def build_code(p, lang="en"):
    show_censored = bool(p.get("show_censored"))
    grid = bool(p.get("grid"))
    legend = bool(p.get("legend", True))

    L = [base.header(
        base.T("Kaplan–Meier 生存曲线", "Kaplan–Meier survival curve"),
        [base.T("每组逐人输入 (时间, 事件)，事件 1=发生、0=删失；代码用 KM 估计量算阶梯生存曲线。",
                "Enter (time, event) per subject for each group (event 1 = event, 0 = censored); the code builds the KM step estimator.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("series = [")
    for i, s in enumerate(p.get("series", [])):
        color = base.color_for(i, s.get("color"))
        rows = s.get("data", [])
        t = [r.get("time", 0) for r in rows]
        e = [r.get("event", 0) for r in rows]
        L.append("    dict(name={}, color={}, time={}, event={}),".format(
            base.pyval(s.get("name", "")), base.pyval(color), base.numlist(t), base.numlist(e)))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("def km_curve(time, event):")
    L.append("    t = np.asarray(time, dtype=float); e = np.asarray(event, dtype=float)")
    L.append("    order = np.argsort(t); t, e = t[order], e[order]")
    L.append("    xs, ys, surv = [0.0], [1.0], 1.0")
    L.append("    for ti in np.unique(t):")
    L.append("        d = np.sum((t == ti) & (e == 1))")
    L.append("        at_risk = np.sum(t >= ti)")
    L.append("        if at_risk > 0:")
    L.append("            surv *= 1 - d / at_risk")
    L.append("        xs.append(float(ti)); ys.append(surv)")
    L.append("    return np.array(xs), np.array(ys)")
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.4))")
    L.append("for s in series:")
    L.append("    x, y = km_curve(s['time'], s['event'])")
    L.append("    ax.step(x, y, where='post', color=s['color'], linewidth=1.8, label=s['name'])")
    if show_censored:
        L.append("    t = np.asarray(s['time'], dtype=float); e = np.asarray(s['event'], dtype=float)")
        L.append("    cens = t[e == 0]")
        L.append("    cy = [y[np.searchsorted(x, ct, side='right') - 1] for ct in cens]")
        L.append("    ax.plot(cens, cy, '|', color=s['color'], markersize=9, markeredgewidth=1.5, zorder=4)")
    L.append("ax.set_ylim(0, 1.05)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    if legend:
        L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
