import numpy as _np

from . import base

META = {
    "id": "phase_portrait",
    "name": base.T("相图轨迹", "Phase portrait"),
    "category": base.T("物理", "Physics"),
    "description": base.T("状态空间中的轨迹；可加方向箭头。",
                          "Trajectories in state space; optional flow-direction arrows."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "arrows", "label": base.T("方向箭头", "Direction arrows"), "type": "bool"},
        {"key": "equal_aspect", "label": base.T("等比例坐标", "Equal aspect"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {
            "key": "series", "label": base.T("轨迹（系列）", "Trajectories (series)"), "type": "series",
            "item_label": base.T("轨迹", "Trajectory"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "points", "label": base.T("数据点（x / y）", "Points (x / y)"), "type": "numtable",
                 "columns": [{"key": "x", "label": base.T("x", "x")},
                             {"key": "y", "label": base.T("y", "y")}]},
            ],
        },
    ]
}


def _traj(x0, y0, n=20, dt=0.36, a=-0.2):
    xs, ys, x, y = [x0], [y0], x0, y0
    for _ in range(n):
        dx, dy = a * x - y, x + a * y
        x, y = x + dx * dt, y + dy * dt
        xs.append(x)
        ys.append(y)
    return [{"x": round(float(xi), 3), "y": round(float(yi), 3)} for xi, yi in zip(xs, ys)]


DEFAULTS = {
    "title": "Phase portrait (stable focus)",
    "xlabel": "x",
    "ylabel": "y",
    "arrows": True,
    "equal_aspect": True,
    "grid": True,
    "legend": True,
    "series": [
        {"name": "Trajectory 1", "color": "#0072B2", "points": _traj(2.0, 0.0)},
        {"name": "Trajectory 2", "color": "#E69F00", "points": _traj(-1.6, 1.3)},
    ],
}


def build_code(p, lang="en"):
    arrows = bool(p.get("arrows", True))
    equal = bool(p.get("equal_aspect", True))
    grid = bool(p.get("grid", True))
    legend = bool(p.get("legend", True))

    L = [base.header(
        base.T("相图轨迹（状态空间）", "Phase portrait (state-space trajectories)"),
        [base.T("每条轨迹用一张表逐点输入 (x, y)；方向箭头画在轨迹中点处。",
                "Enter each trajectory point by point as (x, y) in its table; a direction arrow is drawn at its midpoint.")],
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
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(5.4, 5.0))")
    L.append("for s in series:")
    L.append("    X = np.array(s['x']); Y = np.array(s['y'])")
    L.append("    ax.plot(X, Y, color=s['color'], label=s['name'])")
    if arrows:
        L.append("    k = len(X) // 2")
        L.append("    if 0 <= k < len(X) - 1:")
        L.append("        ax.annotate('', xy=(X[k + 1], Y[k + 1]), xytext=(X[k], Y[k]),")
        L.append("                    arrowprops=dict(arrowstyle='-|>', color=s['color'], lw=1.5))")
    if equal:
        L.append("ax.set_aspect('equal')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    if legend:
        L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
