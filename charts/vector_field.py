import numpy as _np

from . import base

META = {
    "id": "vector_field",
    "name": base.T("矢量场 (quiver)", "Vector field (quiver)"),
    "category": base.T("物理", "Physics"),
    "description": base.T("网格点上的箭头场；可按模长着色。",
                          "Arrow field on grid points; optionally coloured by magnitude."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("箭头颜色", "Arrow colour"), "type": "color"},
        {"key": "color_by_magnitude", "label": base.T("按模长着色", "Colour by magnitude"), "type": "bool"},
        {"key": "cmap", "label": base.T("色图（着色时）", "Colormap (when coloured)"), "type": "select",
         "options": [{"value": "viridis", "label": "viridis"},
                     {"value": "magma", "label": "magma"},
                     {"value": "cividis", "label": base.T("cividis（色盲友好）", "cividis (colorblind-safe)")},
                     {"value": "coolwarm", "label": base.T("coolwarm（双向）", "coolwarm (diverging)")}]},
        {"key": "equal_aspect", "label": base.T("等比例坐标", "Equal aspect"), "type": "bool"},
        {"key": "data", "label": base.T("数据（x / y / u / v）", "Data (x / y / u / v)"), "type": "numtable",
         "columns": [{"key": "x", "label": base.T("x", "x")},
                     {"key": "y", "label": base.T("y", "y")},
                     {"key": "u", "label": base.T("u", "u")},
                     {"key": "v", "label": base.T("v", "v")}]},
    ]
}

# default: rotational field u=-y, v=x on a 4x4 grid
_g = _np.array([-1.5, -0.5, 0.5, 1.5])
_X, _Y = _np.meshgrid(_g, _g)
DEFAULTS = {
    "title": "Rotational field  (u, v) = (-y, x)",
    "xlabel": "x",
    "ylabel": "y",
    "color": "#0072B2",
    "color_by_magnitude": False,
    "cmap": "viridis",
    "equal_aspect": True,
    "data": [{"x": float(x), "y": float(y), "u": float(-y), "v": float(x)}
             for x, y in zip(_X.ravel(), _Y.ravel())],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    by_mag = bool(p.get("color_by_magnitude"))
    cmap = p.get("cmap", "viridis")
    equal = bool(p.get("equal_aspect", True))
    rows = p.get("data", [])
    xs = [r.get("x", 0) for r in rows]
    ys = [r.get("y", 0) for r in rows]
    us = [r.get("u", 0) for r in rows]
    vs = [r.get("v", 0) for r in rows]

    L = [base.header(
        base.T("矢量场（quiver 箭头图）", "Vector field (quiver plot)"),
        [base.T("每行一个网格点：位置 (x, y) 与该点的矢量分量 (u, v)。",
                "Each row is one grid point: position (x, y) and the vector components (u, v) there.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("x = " + base.numlist(xs))
    L.append("y = " + base.numlist(ys))
    L.append("u = " + base.numlist(us))
    L.append("v = " + base.numlist(vs))
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(5.6, 5.0))")
    if by_mag:
        L.append("mag = np.hypot(u, v)")
        L.append("q = ax.quiver(x, y, u, v, mag, cmap={}, angles='xy')".format(base.pyval(cmap)))
        L.append("fig.colorbar(q, ax=ax, shrink=0.85, label='|V|')")
    else:
        L.append("ax.quiver(x, y, u, v, color={}, angles='xy')".format(base.pyval(color)))
    if equal:
        L.append("ax.set_aspect('equal')")
        L.append("x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()")
        L.append("cx, cy = (x0 + x1) / 2, (y0 + y1) / 2")
        L.append("half = max(x1 - x0, y1 - y0) / 2 * 1.05")
        L.append("ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
