import numpy as _np

from . import base

_rng = _np.random.default_rng(1)
_n = 120
_x = _rng.normal(0.0, 1.0, _n)
_y = 0.7 * _x + _rng.normal(0.0, 0.7, _n)
_PTS = [{"x": round(float(a), 3), "y": round(float(b), 3)} for a, b in zip(_x, _y)]

META = {
    "id": "hexbin",
    "name": base.T("六边形密度 / 二维密度", "Hexbin / 2D density"),
    "category": base.T("分布", "Distribution"),
    "description": base.T("大样本两变量密度：六边形分箱计数，或高斯核密度等高线。",
                          "Two-variable density for large samples: hexagonal bin counts, or Gaussian-KDE contours."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "mode", "label": base.T("样式", "Style"), "type": "select",
         "options": [{"value": "hexbin", "label": base.T("六边形分箱", "Hexbin")},
                     {"value": "kde", "label": base.T("核密度等高线", "KDE contour")}]},
        {"key": "gridsize", "label": base.T("六边形数（hexbin 时）", "Grid size (hexbin)"), "type": "number"},
        {"key": "cmap", "label": base.T("色图", "Colormap"), "type": "select",
         "options": [{"value": "viridis", "label": base.T("viridis", "viridis")},
                     {"value": "Blues", "label": base.T("Blues", "Blues")},
                     {"value": "magma", "label": base.T("magma", "magma")},
                     {"value": "cividis", "label": base.T("cividis", "cividis")}]},
        {"key": "colorbar", "label": base.T("颜色条", "Colorbar"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据点（x / y）", "Data points (x / y)"), "type": "numtable",
         "columns": [{"key": "x", "label": base.T("x", "x")},
                     {"key": "y", "label": base.T("y", "y")}]},
    ]
}

DEFAULTS = {
    "title": "2D density",
    "xlabel": "x",
    "ylabel": "y",
    "mode": "hexbin",
    "gridsize": 18,
    "cmap": "viridis",
    "colorbar": True,
    "grid": False,
    "points": _PTS,
}


def build_code(p, lang="en"):
    mode = p.get("mode", "hexbin")
    gridsize = int(p.get("gridsize", 18) or 18)
    cmap = p.get("cmap", "viridis") or "viridis"
    colorbar = bool(p.get("colorbar", True))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    x = [r.get("x", 0) for r in rows]
    y = [r.get("y", 0) for r in rows]

    L = [base.header(
        base.T("六边形密度 / 二维密度", "Hexbin / 2D density"),
        [base.T("逐点输入 (x, y)（适合大样本）。hexbin 用六边形分箱计数；kde 用高斯核密度估计画等高线。",
                "Enter (x, y) point by point (good for large samples). 'hexbin' bins counts into hexagons; 'kde' draws Gaussian kernel-density contours.")],
        lang)]
    L.append(base.preamble())
    if mode == "kde":
        L.append("from scipy.stats import gaussian_kde")
    L.append(base.data_mark(lang))
    L.append("x = np.array(" + base.numlist(x) + ")")
    L.append("y = np.array(" + base.numlist(y) + ")")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.6))")
    if mode == "kde":
        L.append("kde = gaussian_kde(np.vstack([x, y]))")
        L.append("xx, yy = np.mgrid[x.min():x.max():100j, y.min():y.max():100j]")
        L.append("zz = kde(np.vstack([xx.ravel(), yy.ravel()])).reshape(xx.shape)")
        L.append("mappable = ax.contourf(xx, yy, zz, levels=12, cmap={})".format(base.pyval(cmap)))
        cbar_label = "density"
    else:
        L.append("mappable = ax.hexbin(x, y, gridsize={}, cmap={})".format(base.pyval(gridsize), base.pyval(cmap)))
        cbar_label = "count"
    if colorbar:
        L.append("fig.colorbar(mappable, ax=ax, label={})".format(base.pyval(cbar_label)))
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
