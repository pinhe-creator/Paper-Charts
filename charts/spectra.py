from . import base

META = {
    "id": "spectra",
    "name": base.T("谱图", "Spectrum"),
    "category": base.T("化学", "Chemistry"),
    "description": base.T("由峰位与强度生成谱图：棒状线谱或高斯展宽的连续谱。",
                          "Build a spectrum from peak positions and intensities: a stick spectrum or a Gaussian-broadened curve."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("颜色", "Colour"), "type": "color"},
        {"key": "mode", "label": base.T("样式", "Style"), "type": "select",
         "options": [{"value": "curve", "label": base.T("连续谱（高斯展宽）", "Continuous (Gaussian)")},
                     {"value": "sticks", "label": base.T("棒状线谱", "Stick spectrum")}]},
        {"key": "width", "label": base.T("峰宽（连续谱时，x 单位）", "Peak width (curve mode, x units)"), "type": "number"},
        {"key": "invert_x", "label": base.T("X 轴反向（如红外）", "Reverse X axis (e.g. IR)"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "peaks", "label": base.T("峰（位置 / 强度）", "Peaks (position / intensity)"), "type": "numtable",
         "columns": [{"key": "position", "label": base.T("位置 x", "Position x")},
                     {"key": "intensity", "label": base.T("强度 y", "Intensity y")}]},
    ]
}

DEFAULTS = {
    "title": "IR spectrum",
    "xlabel": "Wavenumber (cm$^{-1}$)",
    "ylabel": "Absorbance",
    "color": "#0072B2",
    "mode": "curve",
    "width": 40,
    "invert_x": True,
    "grid": True,
    "peaks": [
        {"position": 3300, "intensity": 0.8},
        {"position": 2950, "intensity": 0.5},
        {"position": 1700, "intensity": 1.0},
        {"position": 1450, "intensity": 0.4},
        {"position": 1100, "intensity": 0.6},
    ],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    mode = p.get("mode", "curve")
    width = float(p.get("width", 40) or 40)
    invert = bool(p.get("invert_x"))
    grid = bool(p.get("grid"))
    rows = p.get("peaks", [])
    pos = [r.get("position", 0) for r in rows]
    inten = [r.get("intensity", 0) for r in rows]

    L = [base.header(
        base.T("谱图（峰位 + 强度）", "Spectrum (peak positions + intensities)"),
        [base.T("逐峰输入 (位置, 强度)。连续谱把每个峰展成高斯并叠加；棒状谱在每个位置画竖线。",
                "Enter peaks as (position, intensity). The continuous mode sums a Gaussian per peak; the stick mode draws a vertical line at each position.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("position = " + base.numlist(pos))
    L.append("intensity = " + base.numlist(inten))
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.6, 4.0))")
    if mode == "sticks":
        L.append("ax.vlines(position, 0, intensity, color={}, linewidth=1.4)".format(base.pyval(color)))
        L.append("ax.set_ylim(bottom=0)")
    else:
        L.append("width = {}".format(base.pyval(width)))
        L.append("pos = np.array(position); inten = np.array(intensity)")
        L.append("x = np.linspace(pos.min() - 4 * width, pos.max() + 4 * width, 1000)")
        L.append("y = np.zeros_like(x)")
        L.append("for p0, a in zip(pos, inten):")
        L.append("    y += a * np.exp(-((x - p0) ** 2) / (2 * width ** 2))")
        L.append("ax.plot(x, y, color={}, linewidth=1.6)".format(base.pyval(color)))
        L.append("ax.fill_between(x, y, color={}, alpha=0.12)".format(base.pyval(color)))
        L.append("ax.set_ylim(bottom=0)")
    if invert:
        L.append("ax.invert_xaxis()")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
