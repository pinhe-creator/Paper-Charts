from . import base

META = {
    "id": "lorenz",
    "name": base.T("洛伦兹曲线", "Lorenz curve"),
    "category": base.T("金融 / 经济", "Finance / economics"),
    "description": base.T("不平等程度：累计人口占比 vs 累计数值占比；可标注基尼系数。",
                          "Inequality: cumulative population vs cumulative value share; optional Gini."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "show_gini", "label": base.T("标注基尼系数", "Annotate Gini"), "type": "bool"},
        {"key": "fill", "label": base.T("填充不平等区域", "Shade inequality area"), "type": "bool"},
        {"key": "values", "label": base.T("数值（如收入）", "Values (e.g. incomes)"), "type": "numlist"},
    ]
}

DEFAULTS = {
    "title": "Income distribution",
    "xlabel": "Cumulative share of population",
    "ylabel": "Cumulative share of income",
    "color": "#0072B2",
    "show_gini": True,
    "fill": True,
    "values": [12, 15, 18, 20, 22, 25, 28, 30, 35, 40, 50, 65, 90, 140],
}


def build_code(p, lang="en"):
    show_gini = bool(p.get("show_gini"))
    fill = bool(p.get("fill"))
    color = p.get("color") or "#0072B2"

    L = [base.header(
        base.T("洛伦兹曲线", "Lorenz curve"),
        [base.T("由排序后的数值算累计占比；对角线为完全平等线；基尼系数用排序公式计算。",
                "Built from sorted values as cumulative shares; the diagonal is perfect equality; Gini uses the sorted-rank formula.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("values = np.array({}, dtype=float)".format(base.numlist(p.get("values"))))
    L.append(base.plot_mark(lang))
    L.append("v = np.sort(values)")
    L.append("n = len(v)")
    L.append("cum = np.cumsum(v)")
    L.append("lx = np.linspace(0, 1, n + 1)")
    L.append("ly = np.concatenate([[0.0], cum / cum[-1]])")
    L.append("fig, ax = plt.subplots(figsize=(5.2, 5.0))")
    L.append("ax.plot([0, 1], [0, 1], color='#999999', linestyle='--', linewidth=1.0, label='Equality')")
    L.append("ax.plot(lx, ly, color={}, linewidth=1.8, label='Lorenz curve')".format(base.pyval(color)))
    if fill:
        L.append("ax.fill_between(lx, ly, lx, color={}, alpha=0.12)".format(base.pyval(color)))
    if show_gini:
        L.append("idx = np.arange(1, n + 1)")
        L.append("gini = np.sum((2 * idx - n - 1) * v) / (n * v.sum())")
        L.append("ax.text(0.05, 0.90, f'Gini = {gini:.3f}', transform=ax.transAxes, fontsize=10)")
    L.append("ax.set_xlim(0, 1); ax.set_ylim(0, 1)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.legend()")
    L.append("fig.tight_layout()")
    return "\n".join(L)
