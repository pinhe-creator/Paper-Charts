from . import base

META = {
    "id": "stress_strain",
    "name": base.T("应力-应变曲线", "Stress–strain curve"),
    "category": base.T("工程", "Engineering"),
    "description": base.T("拉伸试验的应力随应变变化；可标出抗拉强度点。",
                          "Stress vs strain from a tensile test; can mark the ultimate tensile strength."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "show_markers", "label": base.T("显示数据点标记", "Show point markers"), "type": "bool"},
        {"key": "mark_uts", "label": base.T("标出抗拉强度(UTS)", "Mark ultimate strength (UTS)"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据点（应变 / 应力）", "Data points (strain / stress)"), "type": "numtable",
         "columns": [{"key": "strain", "label": base.T("应变 x", "Strain x")},
                     {"key": "stress", "label": base.T("应力 y", "Stress y")}]},
    ]
}

DEFAULTS = {
    "title": "Stress–strain curve",
    "xlabel": "Strain",
    "ylabel": "Stress (MPa)",
    "color": "#0072B2",
    "show_markers": True,
    "mark_uts": True,
    "grid": True,
    "points": [
        {"strain": 0.0, "stress": 0}, {"strain": 0.001, "stress": 125},
        {"strain": 0.002, "stress": 250}, {"strain": 0.005, "stress": 290},
        {"strain": 0.01, "stress": 320}, {"strain": 0.03, "stress": 360},
        {"strain": 0.06, "stress": 385}, {"strain": 0.10, "stress": 398},
        {"strain": 0.15, "stress": 400}, {"strain": 0.18, "stress": 395},
        {"strain": 0.21, "stress": 385}, {"strain": 0.23, "stress": 360},
    ],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    show_markers = bool(p.get("show_markers"))
    mark_uts = bool(p.get("mark_uts"))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    strain = [r.get("strain", 0) for r in rows]
    stress = [r.get("stress", 0) for r in rows]

    L = [base.header(
        base.T("应力-应变曲线", "Stress–strain curve"),
        [base.T("逐点输入 (应变, 应力)；可选标出应力最大处作为抗拉强度 (UTS)。",
                "Enter (strain, stress) point by point; optionally mark the maximum-stress point as the ultimate tensile strength (UTS).")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("strain = " + base.numlist(strain))
    L.append("stress = " + base.numlist(stress))
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.2))")
    marker = "'o'" if show_markers else "None"
    L.append("ax.plot(strain, stress, marker={}, color={}, linewidth=1.8)".format(marker, base.pyval(color)))
    if mark_uts:
        L.append("i = int(np.argmax(stress))")
        L.append("ax.plot(strain[i], stress[i], 'o', color='#C62828', markersize=7, zorder=5)")
        L.append("ax.annotate('UTS', (strain[i], stress[i]), textcoords='offset points',")
        L.append("            xytext=(6, -12), color='#C62828', fontsize=10)")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
