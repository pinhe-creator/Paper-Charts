from . import base

META = {
    "id": "dose_response",
    "name": base.T("剂量-反应曲线", "Dose–response curve"),
    "category": base.T("生物医学", "Biomedical"),
    "description": base.T("反应对剂量（对数轴）作图，拟合 4 参数 logistic 并标出 EC50。",
                          "Response versus dose (log axis) with a 4-parameter logistic fit and EC50."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("散点颜色", "Point colour"), "type": "color"},
        {"key": "log_x", "label": base.T("X 轴对数刻度", "Log-scale X axis"), "type": "bool"},
        {"key": "show_fit", "label": base.T("拟合 4 参数 logistic", "Fit 4-parameter logistic"), "type": "bool"},
        {"key": "mark_ec50", "label": base.T("标出 EC50", "Mark EC50"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据点（剂量 / 反应）", "Data points (dose / response)"), "type": "numtable",
         "columns": [{"key": "dose", "label": base.T("剂量 x", "Dose x")},
                     {"key": "response", "label": base.T("反应 y", "Response y")}]},
    ]
}

DEFAULTS = {
    "title": "Dose–response curve",
    "xlabel": "Dose",
    "ylabel": "Response (%)",
    "color": "#0072B2",
    "log_x": True,
    "show_fit": True,
    "mark_ec50": True,
    "grid": True,
    "points": [
        {"dose": 0.01, "response": 1}, {"dose": 0.03, "response": 3},
        {"dose": 0.1, "response": 9}, {"dose": 0.3, "response": 23},
        {"dose": 1, "response": 50}, {"dose": 3, "response": 75},
        {"dose": 10, "response": 91}, {"dose": 30, "response": 97},
        {"dose": 100, "response": 99},
    ],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    log_x = bool(p.get("log_x", True))
    show_fit = bool(p.get("show_fit"))
    mark_ec50 = bool(p.get("mark_ec50"))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    dose = [r.get("dose", 0) for r in rows]
    resp = [r.get("response", 0) for r in rows]

    L = [base.header(
        base.T("剂量-反应曲线（4 参数 logistic）", "Dose–response curve (4-parameter logistic)"),
        [base.T("逐点输入 (剂量, 反应)；拟合 S 形曲线 bottom+(top-bottom)/(1+(x/EC50)^hill)，EC50 为半最大效应剂量。",
                "Enter (dose, response) point by point; fit bottom+(top-bottom)/(1+(x/EC50)^hill); EC50 is the half-maximal dose.")],
        lang)]
    L.append(base.preamble())
    L.append("from scipy.optimize import curve_fit")
    L.append(base.data_mark(lang))
    L.append("dose = np.array(" + base.numlist(dose) + ")")
    L.append("response = np.array(" + base.numlist(resp) + ")")
    L.append(base.plot_mark(lang))
    L.append("def logistic4(x, bottom, top, ec50, hill):")
    L.append("    return bottom + (top - bottom) / (1 + (x / ec50) ** hill)")
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.2))")
    L.append("ax.scatter(dose, response, s=34, color={}, edgecolor='white', linewidth=0.4, zorder=3)".format(base.pyval(color)))
    if show_fit:
        L.append("p0 = [float(response.min()), float(response.max()), float(np.median(dose)), 1.0]")
        L.append("popt, _ = curve_fit(logistic4, dose, response, p0=p0, maxfev=10000)")
        L.append("xs = np.logspace(np.log10(dose.min()), np.log10(dose.max()), 200)")
        L.append("ax.plot(xs, logistic4(xs, *popt), color='#333333', linewidth=1.6, zorder=2)")
        if mark_ec50:
            L.append("ax.axvline(popt[2], color='#C62828', linestyle='--', linewidth=1.0)")
            L.append("ax.text(popt[2], ax.get_ylim()[0], f'  EC50 = {popt[2]:.3g}', color='#C62828', va='bottom', fontsize=9)")
    if log_x:
        L.append("ax.set_xscale('log')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
