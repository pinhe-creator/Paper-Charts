from . import base

META = {
    "id": "scatter_reg",
    "name": base.T("散点图 + 回归", "Scatter + regression"),
    "category": base.T("关系 / 趋势", "Relationship / trend"),
    "description": base.T("相关性；最小二乘拟合线，可加置信带与方程标注。",
                          "Correlation; OLS fit line with optional CI band and equation label."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("散点颜色", "Point color"), "type": "color"},
        {"key": "point_size", "label": base.T("点大小", "Point size"), "type": "number"},
        {"key": "show_ci", "label": base.T("回归置信带", "Regression CI band"), "type": "bool"},
        {"key": "ci_level", "label": base.T("置信水平", "Confidence level"), "type": "select",
         "options": [{"value": 0.90, "label": "90%"},
                     {"value": 0.95, "label": "95%"},
                     {"value": 0.99, "label": "99%"}]},
        {"key": "show_equation", "label": base.T("标注方程与 R²", "Annotate equation & R²"), "type": "bool"},
        {"key": "points", "label": base.T("数据点 (X, Y)", "Data points (X, Y)"), "type": "numtable",
         "columns": [{"key": "x", "label": base.T("X", "X")},
                     {"key": "y", "label": base.T("Y", "Y")}]},
    ]
}

DEFAULTS = {
    "title": "Relationship between X and Y",
    "xlabel": "X",
    "ylabel": "Y",
    "color": "#0072B2",
    "point_size": 28,
    "show_ci": True,
    "ci_level": 0.95,
    "show_equation": True,
    "points": [
        {"x": 1.0, "y": 2.3}, {"x": 2.1, "y": 3.0}, {"x": 2.9, "y": 4.1},
        {"x": 4.2, "y": 4.0}, {"x": 5.0, "y": 5.6}, {"x": 5.8, "y": 6.2},
        {"x": 7.1, "y": 6.0}, {"x": 8.0, "y": 7.8}, {"x": 8.9, "y": 8.1},
        {"x": 10.2, "y": 8.6}, {"x": 11.0, "y": 10.0}, {"x": 12.1, "y": 10.3},
    ],
}


def build_code(p, lang="en"):
    show_ci = bool(p.get("show_ci"))
    show_eq = bool(p.get("show_equation"))
    level = float(p.get("ci_level", 0.95) or 0.95)
    size = float(p.get("point_size", 28) or 28)
    color = p.get("color") or "#0072B2"
    pts = p.get("points", [])
    xs = [pt.get("x", 0) for pt in pts]
    ys = [pt.get("y", 0) for pt in pts]

    L = [base.header(
        base.T("散点图 + 最小二乘拟合", "Scatter plot with ordinary-least-squares fit"),
        [base.T("每个点是一行 (x, y)；回归与置信带在本脚本中计算，因此复制代码可精确复现。",
                "Each point is one (x, y) row; the regression and confidence band are"
                " computed in this script, so the copied code reproduces them exactly.")],
        lang)]
    L.append(base.preamble())
    if show_ci:
        L.append("from scipy import stats")
    L.append(base.data_mark(lang))
    L.append("x = np.array({})".format(base.numlist(xs)))
    L.append("y = np.array({})".format(base.numlist(ys)))
    L.append("")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(5.6, 4.2))")
    L.append("ax.scatter(x, y, s={}, color={}, edgecolor='white',".format(size, base.pyval(color)))
    L.append("           linewidth=0.4, zorder=3)")
    L.append("slope, intercept = np.polyfit(x, y, 1)")
    L.append("xs = np.linspace(x.min(), x.max(), 200)")
    L.append("ys = intercept + slope * xs")
    L.append("ax.plot(xs, ys, color='#333333', linewidth=1.6, zorder=2)")
    if show_ci:
        L.append("n = len(x); dof = n - 2")
        L.append("resid = y - (intercept + slope * x)")
        L.append("s_err = np.sqrt(np.sum(resid ** 2) / dof)")
        L.append("xbar = x.mean(); sxx = np.sum((x - xbar) ** 2)")
        L.append("se = s_err * np.sqrt(1.0 / n + (xs - xbar) ** 2 / sxx)")
        L.append("tval = stats.t.ppf(1 - (1 - {}) / 2, dof)".format(level))
        L.append("ax.fill_between(xs, ys - tval * se, ys + tval * se,")
        L.append("                color='#333333', alpha=0.15, linewidth=0)")
    if show_eq:
        L.append("r = np.corrcoef(x, y)[0, 1]")
        L.append("sign = '-' if intercept < 0 else '+'")
        L.append("eqn = f\"y = {slope:.3g}x {sign} {abs(intercept):.3g}\"")
        L.append("ax.text(0.05, 0.95, eqn + f\"\\n$R^2$ = {r ** 2:.3f}\",")
        L.append("        transform=ax.transAxes, va='top', fontsize=10)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
