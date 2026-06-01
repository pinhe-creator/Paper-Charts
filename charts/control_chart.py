from . import base

META = {
    "id": "control_chart",
    "name": base.T("控制图", "Control chart"),
    "category": base.T("工程", "Engineering"),
    "description": base.T("过程测量序列，含中心线与 ±kσ 控制限；可高亮越界点。",
                          "A sequence of process measurements with a centre line and ±kσ control limits; out-of-control points can be highlighted."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "sigma", "label": base.T("控制限宽度（σ 的倍数）", "Control-limit width (× σ)"), "type": "number"},
        {"key": "highlight_out", "label": base.T("高亮越界点", "Highlight out-of-control points"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "values", "label": base.T("测量值（按顺序）", "Measurements (in order)"), "type": "numlist"},
    ]
}

DEFAULTS = {
    "title": "Control chart (X chart)",
    "xlabel": "Sample",
    "ylabel": "Measurement",
    "color": "#0072B2",
    "sigma": 3,
    "highlight_out": True,
    "grid": True,
    "values": [9.8, 10.1, 9.9, 10.2, 9.7, 10.0, 10.3, 9.9, 10.1, 9.8,
               11.8, 10.0, 9.9, 10.2, 9.7, 10.1, 9.9, 10.0, 10.2, 9.8],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    sigma = float(p.get("sigma", 3) or 3)
    highlight = bool(p.get("highlight_out"))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("控制图（统计过程控制）", "Control chart (statistical process control)"),
        [base.T("按顺序输入测量值；中心线为均值，控制限为 均值 ± kσ（样本标准差）。越界点可高亮。",
                "Enter measurements in order; the centre line is the mean and the limits are mean ± k·σ (sample standard deviation). Out-of-control points can be highlighted.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("values = np.array({})".format(base.numlist(p.get("values"))))
    L.append("k = {}".format(base.pyval(sigma)))
    L.append(base.plot_mark(lang))
    L.append("x = np.arange(1, len(values) + 1)")
    L.append("mean = values.mean()")
    L.append("sd = values.std(ddof=1)")
    L.append("ucl, lcl = mean + k * sd, mean - k * sd")
    L.append("fig, ax = plt.subplots(figsize=(6.8, 4.0))")
    L.append("ax.plot(x, values, marker='o', color={}, zorder=3)".format(base.pyval(color)))
    L.append("ax.axhline(mean, color='#333333', linewidth=1.0)")
    L.append("ax.axhline(ucl, color='#C62828', linewidth=1.0, linestyle='--')")
    L.append("ax.axhline(lcl, color='#C62828', linewidth=1.0, linestyle='--')")
    if highlight:
        L.append("out = (values > ucl) | (values < lcl)")
        L.append("ax.plot(x[out], values[out], 'o', color='#C62828', markersize=9, zorder=4)")
    L.append("ax.text(len(values) + 0.2, ucl, 'UCL', color='#C62828', va='center', fontsize=9)")
    L.append("ax.text(len(values) + 0.2, mean, 'CL', color='#333333', va='center', fontsize=9)")
    L.append("ax.text(len(values) + 0.2, lcl, 'LCL', color='#C62828', va='center', fontsize=9)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
