from . import base

META = {
    "id": "arrhenius",
    "name": base.T("阿伦尼乌斯图", "Arrhenius plot"),
    "category": base.T("化学", "Chemistry"),
    "description": base.T("ln k 对 1/T 作图；线性拟合的斜率给出活化能。",
                          "ln k versus 1/T; the slope of the linear fit gives the activation energy."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("散点颜色", "Point colour"), "type": "color"},
        {"key": "show_fit", "label": base.T("线性拟合线", "Linear fit line"), "type": "bool"},
        {"key": "show_ea", "label": base.T("标注活化能 Ea", "Annotate activation energy Ea"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据（温度 T(K) / 速率常数 k）", "Data (temperature T(K) / rate constant k)"), "type": "numtable",
         "columns": [{"key": "T", "label": base.T("T (K)", "T (K)")},
                     {"key": "k", "label": base.T("k", "k")}]},
    ]
}

DEFAULTS = {
    "title": "Arrhenius plot",
    "xlabel": "1/T (K$^{-1}$)",
    "ylabel": "ln k",
    "color": "#0072B2",
    "show_fit": True,
    "show_ea": True,
    "grid": True,
    "points": [
        {"T": 300, "k": 0.00196}, {"T": 310, "k": 0.00374}, {"T": 320, "k": 0.00688},
        {"T": 330, "k": 0.01210}, {"T": 340, "k": 0.02070}, {"T": 350, "k": 0.03450},
    ],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    show_fit = bool(p.get("show_fit"))
    show_ea = bool(p.get("show_ea"))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    T = [r.get("T", 0) for r in rows]
    k = [r.get("k", 0) for r in rows]

    L = [base.header(
        base.T("阿伦尼乌斯图", "Arrhenius plot"),
        [base.T("输入每个温度 T(K) 与速率常数 k；代码算 1/T 与 ln k 并线性拟合，斜率 = −Ea/R。",
                "Enter temperature T(K) and rate constant k for each point; the code computes 1/T and ln k and fits a line whose slope is −Ea/R.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("T = np.array(" + base.numlist(T) + ")   # Kelvin")
    L.append("k = np.array(" + base.numlist(k) + ")   # rate constant")
    L.append(base.plot_mark(lang))
    L.append("invT = 1.0 / T")
    L.append("lnk = np.log(k)")
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.2))")
    L.append("ax.scatter(invT, lnk, s=36, color={}, edgecolor='white', linewidth=0.4, zorder=3)".format(base.pyval(color)))
    if show_fit:
        L.append("slope, intercept = np.polyfit(invT, lnk, 1)")
        L.append("xs = np.linspace(invT.min(), invT.max(), 100)")
        L.append("ax.plot(xs, slope * xs + intercept, color='#333333', linewidth=1.4, zorder=2)")
        if show_ea:
            L.append("Ea = -slope * 8.314          # J/mol  (slope = -Ea/R, R = 8.314 J/mol/K)")
            L.append("ax.text(0.05, 0.08, f'Ea = {Ea / 1000:.1f} kJ/mol', transform=ax.transAxes, fontsize=10)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
