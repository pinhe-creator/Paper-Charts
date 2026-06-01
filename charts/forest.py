from . import base

META = {
    "id": "forest",
    "name": base.T("森林图", "Forest plot"),
    "category": base.T("统计", "Statistics"),
    "description": base.T("回归系数 / meta 分析，点估计加置信区间；可对数横轴。",
                          "Regression coefficients / meta-analysis; estimates with CIs, optional log x."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
        {"key": "ref_value", "label": base.T("参考线位置", "Reference line value"), "type": "number"},
        {"key": "log_x", "label": base.T("对数横轴（比值类）", "Log x axis (for ratios)"), "type": "bool"},
        {"key": "show_values", "label": base.T("右侧标注数值", "Annotate values on right"), "type": "bool"},
        {
            "key": "rows", "label": base.T("条目", "Entries"), "type": "series",
            "item_label": base.T("条目", "Entry"),
            "item_fields": [
                {"key": "label", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "estimate", "label": base.T("点估计", "Estimate"), "type": "number"},
                {"key": "lower", "label": base.T("下界", "Lower"), "type": "number"},
                {"key": "upper", "label": base.T("上界", "Upper"), "type": "number"},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Effect of covariates",
    "xlabel": "Coefficient (95% CI)",
    "color": "#0072B2",
    "ref_value": 0.0,
    "log_x": False,
    "show_values": True,
    "rows": [
        {"label": "Size", "estimate": 0.32, "lower": 0.18, "upper": 0.46},
        {"label": "Leverage", "estimate": -0.15, "lower": -0.29, "upper": -0.01},
        {"label": "Momentum", "estimate": 0.08, "lower": -0.04, "upper": 0.20},
        {"label": "Value", "estimate": 0.21, "lower": 0.05, "upper": 0.37},
        {"label": "Volatility", "estimate": -0.27, "lower": -0.44, "upper": -0.10},
    ],
}


def build_code(p, lang="en"):
    log_x = bool(p.get("log_x"))
    show_values = bool(p.get("show_values"))
    color = p.get("color") or "#0072B2"
    ref = float(p.get("ref_value", 0.0) or 0.0)
    rows = p.get("rows", [])

    labels = [r.get("label", "") for r in rows]
    est = [r.get("estimate", 0.0) for r in rows]
    lo = [r.get("lower", 0.0) for r in rows]
    hi = [r.get("upper", 0.0) for r in rows]

    L = [base.header(
        base.T("森林图（点估计与置信区间）", "Forest plot (point estimates with confidence intervals)"),
        [base.T("每个条目一行；比值类(OR/HR)可设 ref_value=1 并开启对数横轴。",
                "Each entry is one row; for odds/hazard ratios set ref_value=1 and"
                " enable the log axis.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("labels   = " + base.strlist(labels))
    L.append("estimate = " + base.numlist(est))
    L.append("lower    = " + base.numlist(lo))
    L.append("upper    = " + base.numlist(hi))
    L.append("")
    L.append(base.plot_mark(lang))
    L.append("y = np.arange(len(labels))[::-1]")
    L.append("fig, ax = plt.subplots(figsize=(6.2, 0.5 * len(labels) + 1.6))")
    L.append("for yi, e, l, h in zip(y, estimate, lower, upper):")
    L.append("    ax.plot([l, h], [yi, yi], color={}, linewidth=1.4)".format(base.pyval(color)))
    L.append("    ax.plot(e, yi, marker='s', color={}, markersize=6)".format(base.pyval(color)))
    L.append("ax.axvline({}, color='#888888', linestyle='--', linewidth=1.0)".format(ref))
    L.append("ax.set_yticks(y); ax.set_yticklabels(labels)")
    if log_x:
        L.append("ax.set_xscale('log')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("ax.margins(y=0.12)")
    if show_values:
        L.append("for yi, e, l, h in zip(y, estimate, lower, upper):")
        L.append("    ax.text(1.02, yi, f'{e:.2f} [{l:.2f}, {h:.2f}]',")
        L.append("            transform=ax.get_yaxis_transform(), va='center', fontsize=9)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
