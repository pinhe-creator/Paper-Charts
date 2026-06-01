from . import base

META = {
    "id": "energy_levels",
    "name": base.T("能级图", "Energy level diagram"),
    "category": base.T("化学", "Chemistry"),
    "description": base.T("在各能量处画水平能级线并标注；如原子/分子能级。",
                          "Horizontal energy levels drawn at given energies with labels; e.g. atomic/molecular levels."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("能级线颜色", "Level colour"), "type": "color"},
        {"key": "show_values", "label": base.T("显示能量数值", "Show energy values"), "type": "bool"},
        {"key": "grid", "label": base.T("水平网格线", "Horizontal gridlines"), "type": "bool"},
        {"key": "levels", "label": base.T("能级（能量 / 标签）", "Levels (energy / label)"), "type": "numtable",
         "columns": [{"key": "energy", "label": base.T("能量", "Energy")},
                     {"key": "label", "label": base.T("标签", "Label"), "type": "text"}]},
    ]
}

DEFAULTS = {
    "title": "Hydrogen energy levels",
    "ylabel": "Energy (eV)",
    "color": "#0072B2",
    "show_values": True,
    "grid": False,
    "levels": [
        {"energy": -13.6, "label": "n = 1"},
        {"energy": -3.4, "label": "n = 2"},
        {"energy": -1.51, "label": "n = 3"},
        {"energy": -0.85, "label": "n = 4"},
        {"energy": 0.0, "label": "n = \u221e  (ionization)"},
    ],
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    show_values = bool(p.get("show_values"))
    grid = bool(p.get("grid"))
    rows = p.get("levels", [])

    L = [base.header(
        base.T("能级图", "Energy level diagram"),
        [base.T("每个能级一行：能量 + 标签；在该能量处画一条水平线并在右侧标注。",
                "One row per level: energy + label; a horizontal line is drawn at that energy with the label on the right.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("levels = [")
    for lv in rows:
        L.append("    dict(energy={}, label={}),".format(
            base.pyval(float(lv.get("energy", 0) or 0)), base.pyval(lv.get("label", ""))))
    L.append("]")
    L.append(base.plot_mark(lang))
    L.append("fig, ax = plt.subplots(figsize=(5.6, 4.6))")
    L.append("for lv in levels:")
    L.append("    ax.hlines(lv['energy'], 0.30, 0.70, color={}, linewidth=2.2)".format(base.pyval(color)))
    L.append("    ax.text(0.73, lv['energy'], lv['label'], va='center', fontsize=10)")
    if show_values:
        L.append("    ax.text(0.27, lv['energy'], f\"{lv['energy']:.2f}\", va='center', ha='right',")
        L.append("            fontsize=9, color='#666666')")
    L.append("ax.set_xlim(0, 1.15)")
    L.append("ax.set_xticks([])")
    L.append("ax.spines['bottom'].set_visible(False)")
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, axis='y', linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
