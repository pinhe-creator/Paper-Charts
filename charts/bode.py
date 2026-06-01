from . import base

META = {
    "id": "bode",
    "name": base.T("伯德图", "Bode plot"),
    "category": base.T("工程", "Engineering"),
    "description": base.T("传递函数的频率响应：幅值(dB)与相位(°)随频率变化。",
                          "Frequency response of a transfer function: magnitude (dB) and phase (deg) vs frequency."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "num", "label": base.T("分子系数（s 高次→低次）", "Numerator coeffs (high→low power of s)"), "type": "numlist"},
        {"key": "den", "label": base.T("分母系数（s 高次→低次）", "Denominator coeffs (high→low power of s)"), "type": "numlist"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
    ]
}

DEFAULTS = {
    "title": "Bode plot",
    "num": [1],
    "den": [1, 0.5, 1],
    "color": "#0072B2",
    "grid": True,
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("伯德图（频率响应）", "Bode plot (frequency response)"),
        [base.T("用分子/分母多项式系数定义传递函数 H(s)，系数按 s 的高次到低次排列；scipy 计算幅值与相位。",
                "Define H(s) by numerator/denominator polynomial coefficients (highest power of s first); scipy computes magnitude and phase.")],
        lang)]
    L.append(base.preamble())
    L.append("from scipy import signal")
    L.append(base.data_mark(lang))
    L.append("num = " + base.numlist(p.get("num")))
    L.append("den = " + base.numlist(p.get("den")))
    L.append(base.plot_mark(lang))
    L.append("system = signal.TransferFunction(num, den)")
    L.append("w, mag, phase = signal.bode(system)")
    L.append("fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 5.0), sharex=True)")
    L.append("ax1.semilogx(w, mag, color={})".format(base.pyval(color)))
    L.append("ax1.set_ylabel('Magnitude (dB)')")
    L.append("ax2.semilogx(w, phase, color={})".format(base.pyval(color)))
    L.append("ax2.set_ylabel('Phase (deg)')")
    L.append("ax2.set_xlabel('Frequency (rad/s)')")
    if grid:
        L.append("for ax in (ax1, ax2):")
        L.append("    ax.grid(True, which='both', linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("ax1.set_title({})".format(base.pyval(p.get("title", ""))))
    L.append("fig.tight_layout()")
    return "\n".join(L)
