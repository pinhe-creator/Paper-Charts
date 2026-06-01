from . import base

META = {
    "id": "qqplot",
    "name": base.T("Q–Q 图（正态）", "Q–Q plot (normal)"),
    "category": base.T("分布", "Distribution"),
    "description": base.T("检验样本是否服从正态分布。",
                          "Check whether a sample follows a normal distribution."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("散点颜色", "Point color"), "type": "color"},
        {"key": "point_size", "label": base.T("点大小", "Point size"), "type": "number"},
        {"key": "show_line", "label": base.T("参考拟合线", "Reference fit line"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "values", "label": base.T("样本值", "Sample values"), "type": "numlist"},
    ]
}

DEFAULTS = {
    "title": "Normal Q–Q plot",
    "xlabel": "Theoretical quantiles",
    "ylabel": "Sample quantiles",
    "color": "#0072B2",
    "point_size": 28,
    "show_line": True,
    "grid": True,
    "values": [-2.1, -1.8, -1.2, -0.9, -0.6, -0.5, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2,
               0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.1, 1.3, 1.5, 1.8, 2.0],
}


def build_code(p, lang="en"):
    show_line = bool(p.get("show_line"))
    grid = bool(p.get("grid"))
    size = float(p.get("point_size", 28) or 28)
    color = p.get("color") or "#0072B2"

    L = [base.header(
        base.T("正态 Q–Q 图", "Normal Q–Q plot"),
        [base.T("用 scipy 的 probplot 算出理论分位数与样本分位数；点贴近直线即近似正态。",
                "Theoretical vs sample quantiles via scipy's probplot; points near the line indicate approximate normality.")],
        lang)]
    L.append(base.preamble())
    L.append("from scipy import stats")
    L.append(base.data_mark(lang))
    L.append("values = np.array({})".format(base.numlist(p.get("values"))))
    L.append(base.plot_mark(lang))
    L.append("(osm, osr), (slope, intercept, r) = stats.probplot(values, dist='norm')")
    L.append("fig, ax = plt.subplots(figsize=(5.4, 4.4))")
    L.append("ax.scatter(osm, osr, s={}, color={}, edgecolor='white',".format(size, base.pyval(color)))
    L.append("           linewidth=0.4, zorder=3)")
    if show_line:
        L.append("ax.plot(osm, slope * osm + intercept, color='#333333', linewidth=1.4, zorder=2)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
