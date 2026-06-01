from . import base

META = {
    "id": "nyquist",
    "name": base.T("奈奎斯特图", "Nyquist plot"),
    "category": base.T("工程", "Engineering"),
    "description": base.T("开环频率响应在复平面上的轨迹；标出 −1 临界点。",
                          "Open-loop frequency response in the complex plane; marks the −1 critical point."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "num", "label": base.T("分子系数（s 高次→低次）", "Numerator coeffs (high→low power of s)"), "type": "numlist"},
        {"key": "den", "label": base.T("分母系数（s 高次→低次）", "Denominator coeffs (high→low power of s)"), "type": "numlist"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "equal_aspect", "label": base.T("等比例坐标", "Equal aspect"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
    ]
}

DEFAULTS = {
    "title": "Nyquist plot",
    "num": [1],
    "den": [1, 2, 2, 1],
    "color": "#0072B2",
    "equal_aspect": True,
    "grid": True,
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    equal = bool(p.get("equal_aspect", True))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("奈奎斯特图（复平面频率响应）", "Nyquist plot (frequency response in the complex plane)"),
        [base.T("用分子/分母系数定义传递函数；画 G(jω) 的实部—虚部轨迹（含负频率的镜像虚线），并标出 −1 临界点。",
                "Define the transfer function by coefficients; plot the real–imaginary locus of G(jω) (with the negative-frequency mirror dashed) and mark the −1 critical point.")],
        lang)]
    L.append(base.preamble())
    L.append("from scipy import signal")
    L.append(base.data_mark(lang))
    L.append("num = " + base.numlist(p.get("num")))
    L.append("den = " + base.numlist(p.get("den")))
    L.append(base.plot_mark(lang))
    L.append("system = signal.TransferFunction(num, den)")
    L.append("w = np.logspace(-2, 2, 600)")
    L.append("w, H = signal.freqresp(system, w)")
    L.append("fig, ax = plt.subplots(figsize=(5.4, 5.0))")
    L.append("ax.plot(H.real, H.imag, color={}, label='G(j\\u03c9)')".format(base.pyval(color)))
    L.append("ax.plot(H.real, -H.imag, color={}, linestyle='--', linewidth=1.0, alpha=0.6)".format(base.pyval(color)))
    L.append("ax.plot(-1, 0, marker='x', color='#C62828', markersize=9, zorder=5)")
    L.append("ax.axhline(0, color='#999999', linewidth=0.6)")
    L.append("ax.axvline(0, color='#999999', linewidth=0.6)")
    if equal:
        L.append("ax.set_aspect('equal')")
    L.append("ax.set_xlabel('Real axis')")
    L.append("ax.set_ylabel('Imaginary axis')")
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
