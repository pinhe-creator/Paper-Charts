import numpy as _np

from . import base

META = {
    "id": "polar",
    "name": base.T("极坐标图", "Polar plot"),
    "category": base.T("物理", "Physics"),
    "description": base.T("r 随角度变化；可输入配对数据点、可选公式，或两者叠加。",
                          "r as a function of angle; paired data points, an optional formula, or both."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "formula", "label": base.T("公式 r(θ)（可选，θ 用弧度，如 1 + cos(theta)）",
                                           "Formula r(θ) (optional, θ in radians, e.g. 1 + cos(theta))"), "type": "text"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "point_color", "label": base.T("数据点颜色", "Data point colour"), "type": "color"},
        {"key": "fill", "label": base.T("填充曲线下方", "Fill under curve"), "type": "bool"},
        {"key": "legend", "label": base.T("图例", "Legend"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据点（角度 / 半径）", "Data points (angle / radius)"), "type": "numtable",
         "columns": [{"key": "theta", "label": base.T("角度 θ（度）", "Angle θ (deg)")},
                     {"key": "r", "label": base.T("半径 r", "Radius r")}]},
    ]
}

# default data: cardioid r = 1 + cos(theta) sampled every 30 degrees.
# Formula is intentionally left blank (not auto-filled).
_th = _np.arange(0, 361, 30)
_r = 1 + _np.cos(_np.radians(_th))
DEFAULTS = {
    "title": "Polar curve",
    "formula": "",
    "color": "#0072B2",
    "point_color": "#D55E00",
    "fill": True,
    "legend": True,
    "grid": True,
    "points": [{"theta": float(t), "r": round(float(v), 3)} for t, v in zip(_th, _r)],
}


def build_code(p, lang="en"):
    formula = base.validate_formula(p.get("formula", ""))
    has_formula = bool(formula)
    rows = p.get("points", [])
    has_data = len(rows) > 0
    theta_data = [r.get("theta", 0) for r in rows]
    r_data = [r.get("r", 0) for r in rows]
    color = p.get("color") or "#0072B2"
    pt_color = p.get("point_color") or "#D55E00"
    fill = bool(p.get("fill"))
    legend = bool(p.get("legend", True))
    grid = bool(p.get("grid", True))

    L = [base.header(
        base.T("极坐标图（公式 + 数据点）", "Polar plot (formula + data points)"),
        [base.T("公式可选、θ 为弧度；数据点的角度用度。两者都给时画出公式曲线并叠加数据点。",
                "Formula is optional with θ in radians; data-point angles are in degrees. If both are given, the formula curve is drawn with the data points overlaid.")],
        lang)]
    L.append(base.preamble())
    if has_formula:
        L.append(base._FORMULA_IMPORT)
    L.append(base.data_mark(lang))
    if has_data:
        L.append("theta_data = " + base.numlist(theta_data) + "  # degrees")
        L.append("r_data = " + base.numlist(r_data))
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(5.4, 5.2), subplot_kw={'projection': 'polar'})")
    if has_formula:
        L.append("theta = np.linspace(0, 2 * np.pi, 361)  # radians")
        L.append("r = " + formula)
        L.append("ax.plot(theta, r, color={}, label={})".format(base.pyval(color), base.pyval(formula)))
        if fill:
            L.append("ax.fill(theta, r, color={}, alpha=0.15)".format(base.pyval(color)))
    if has_data:
        L.append("th = np.radians(theta_data)")
        if has_formula:
            L.append("ax.plot(th, r_data, 'o', color={}, label='Data')".format(base.pyval(pt_color)))
        else:
            L.append("ax.plot(th, r_data, '-o', color={}, label='Data')".format(base.pyval(color)))
            if fill:
                L.append("ax.fill(th, r_data, color={}, alpha=0.15)".format(base.pyval(color)))
    if not grid:
        L.append("ax.grid(False)")
    if legend:
        L.append("ax.legend(loc='upper right', bbox_to_anchor=(1.16, 1.10))")
    L.append("ax.set_title({}, pad=16)".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
