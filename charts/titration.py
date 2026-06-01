from . import base

META = {
    "id": "titration",
    "name": base.T("滴定曲线", "Titration curve"),
    "category": base.T("化学", "Chemistry"),
    "description": base.T("pH 随滴定剂体积变化；可自动标出等当点。",
                          "pH versus titrant volume; the equivalence point can be marked automatically."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "show_markers", "label": base.T("显示数据点标记", "Show point markers"), "type": "bool"},
        {"key": "mark_equiv", "label": base.T("标出等当点", "Mark equivalence point"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据点（体积 / pH）", "Data points (volume / pH)"), "type": "numtable",
         "columns": [{"key": "volume", "label": base.T("体积 x", "Volume x")},
                     {"key": "ph", "label": base.T("pH y", "pH y")}]},
    ]
}

DEFAULTS = {
    "title": "Titration curve",
    "xlabel": "Volume of titrant (mL)",
    "ylabel": "pH",
    "color": "#0072B2",
    "show_markers": True,
    "mark_equiv": True,
    "grid": True,
    "points": [
        {"volume": 0, "ph": 1.0}, {"volume": 5, "ph": 1.2}, {"volume": 10, "ph": 1.5},
        {"volume": 15, "ph": 1.8}, {"volume": 20, "ph": 2.3}, {"volume": 23, "ph": 3.0},
        {"volume": 24, "ph": 3.8}, {"volume": 24.5, "ph": 4.5}, {"volume": 25, "ph": 7.0},
        {"volume": 25.5, "ph": 9.5}, {"volume": 26, "ph": 10.2}, {"volume": 28, "ph": 11.0},
        {"volume": 30, "ph": 11.5}, {"volume": 35, "ph": 12.0}, {"volume": 40, "ph": 12.3},
        {"volume": 50, "ph": 12.6},
    ],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    show_markers = bool(p.get("show_markers"))
    mark_equiv = bool(p.get("mark_equiv"))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    vol = [r.get("volume", 0) for r in rows]
    ph = [r.get("ph", 0) for r in rows]

    L = [base.header(
        base.T("滴定曲线", "Titration curve"),
        [base.T("逐点输入 (体积, pH)。等当点取 pH 对体积变化最陡处（|d(pH)/dV| 最大）。",
                "Enter (volume, pH) point by point. The equivalence point is taken where pH changes fastest (largest |d(pH)/dV|).")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("volume = " + base.numlist(vol))
    L.append("pH = " + base.numlist(ph))
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.4))")
    marker = "'o'" if show_markers else "None"
    L.append("ax.plot(volume, pH, marker={}, color={}, linewidth=1.8)".format(marker, base.pyval(color)))
    if mark_equiv:
        L.append("v = np.array(volume, dtype=float); pq = np.array(pH, dtype=float)")
        L.append("i = int(np.argmax(np.abs(np.gradient(pq, v))))")
        L.append("ax.plot(v[i], pq[i], 'o', color='#C62828', markersize=8, zorder=5)")
        L.append("ax.annotate('Equivalence point', (v[i], pq[i]), textcoords='offset points',")
        L.append("            xytext=(8, -2), color='#C62828', fontsize=9)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
