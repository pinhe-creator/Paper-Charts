import numpy as _np

from . import base

META = {
    "id": "contour",
    "name": base.T("等高线 / 等势线", "Contour / equipotential"),
    "category": base.T("物理", "Physics"),
    "description": base.T("二维标量场的等值线；可填充、可标注等值。",
                          "Iso-lines of a 2-D scalar field; can be filled or labelled."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "filled", "label": base.T("填充等高线", "Filled contours"), "type": "bool"},
        {"key": "levels", "label": base.T("等高线条数", "Number of levels"), "type": "number"},
        {"key": "clabels", "label": base.T("标注等值（非填充时）", "Label values (unfilled)"), "type": "bool"},
        {"key": "cmap", "label": base.T("色图", "Colormap"), "type": "select",
         "options": [{"value": "viridis", "label": "viridis"},
                     {"value": "magma", "label": "magma"},
                     {"value": "cividis", "label": base.T("cividis（色盲友好）", "cividis (colorblind-safe)")},
                     {"value": "coolwarm", "label": base.T("coolwarm（双向）", "coolwarm (diverging)")}]},
        {"key": "matrix", "label": base.T("标量场 Z（行/列标签=y/x 坐标）", "Scalar field Z (row/col labels = y/x coords)"), "type": "matrix"},
    ]
}

# default: 2-D Gaussian peak on a 6x6 grid over [-2, 2]
_x = _np.linspace(-2, 2, 6)
_y = _np.linspace(-2, 2, 6)
_X, _Y = _np.meshgrid(_x, _y)
_Z = _np.exp(-(_X ** 2 + _Y ** 2) / 2.0)
DEFAULTS = {
    "title": "Scalar field",
    "xlabel": "x",
    "ylabel": "y",
    "filled": True,
    "levels": 10,
    "clabels": True,
    "cmap": "viridis",
    "matrix": {
        "row_labels": ["{:.1f}".format(v) for v in _y],
        "col_labels": ["{:.1f}".format(v) for v in _x],
        "values": [[round(float(z), 3) for z in row] for row in _Z],
    },
}


def _tofloat(seq, n):
    out = []
    for k, s in enumerate(seq):
        try:
            out.append(float(s))
        except (TypeError, ValueError):
            out.append(float(k))
    while len(out) < n:
        out.append(float(len(out)))
    return out[:n]


def build_code(p, lang="en"):
    filled = bool(p.get("filled"))
    levels = int(p.get("levels", 10) or 10)
    clabels = bool(p.get("clabels"))
    cmap = p.get("cmap", "viridis")
    m = p.get("matrix", {}) or {}
    Z = m.get("values", [])
    ncol = len(Z[0]) if Z else 0
    nrow = len(Z)
    xs = _tofloat(m.get("col_labels", []), ncol)
    ys = _tofloat(m.get("row_labels", []), nrow)

    L = [base.header(
        base.T("等高线 / 等势线图", "Contour / equipotential plot"),
        [base.T("Z 是二维标量场，逐行编辑；列标签是 x 坐标、行标签是 y 坐标。",
                "Z is a 2-D scalar field edited row by row; column labels are x coords, row labels are y coords.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("x = " + base.numlist(xs))
    L.append("y = " + base.numlist(ys))
    L.append("Z = np.array([")
    for row in Z:
        L.append("    " + base.numlist(row) + ",")
    L.append("])")
    L.append(base.plot_mark(lang))
    L.append("X, Y = np.meshgrid(x, y)")
    L.append("fig, ax = plt.subplots(figsize=(5.8, 4.6))")
    if filled:
        L.append("cs = ax.contourf(X, Y, Z, levels={}, cmap={})".format(levels, base.pyval(cmap)))
        L.append("fig.colorbar(cs, ax=ax, shrink=0.9)")
    else:
        L.append("cs = ax.contour(X, Y, Z, levels={}, cmap={})".format(levels, base.pyval(cmap)))
        if clabels:
            L.append("ax.clabel(cs, inline=True, fontsize=8)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
