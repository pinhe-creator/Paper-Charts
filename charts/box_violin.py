from . import base

META = {
    "id": "box_violin",
    "name": base.T("箱线 / 小提琴图", "Box / violin plot"),
    "category": base.T("分布", "Distribution"),
    "description": base.T("多组分布对比；可切换箱线或小提琴，可叠加抖动散点。",
                          "Compare distributions across groups; box or violin, optional jittered points."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "kind", "label": base.T("类型", "Type"), "type": "select",
         "options": [{"value": "box", "label": base.T("箱线图", "Box")},
                     {"value": "violin", "label": base.T("小提琴图", "Violin")}]},
        {"key": "show_points", "label": base.T("叠加抖动散点", "Overlay jittered points"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {
            "key": "groups", "label": base.T("分组数据", "Groups"), "type": "series",
            "item_label": base.T("组", "Group"),
            "item_fields": [
                {"key": "name", "label": base.T("名称", "Name"), "type": "text"},
                {"key": "color", "label": base.T("颜色", "Color"), "type": "color"},
                {"key": "values", "label": base.T("样本值", "Sample values"), "type": "numlist"},
            ],
        },
    ]
}

DEFAULTS = {
    "title": "Distribution by group",
    "xlabel": "",
    "ylabel": "Value",
    "kind": "box",
    "show_points": True,
    "grid": True,
    "groups": [
        {"name": "Control", "color": "#0072B2",
         "values": [4.1, 4.5, 3.8, 4.9, 5.2, 4.3, 4.7, 3.9, 5.0, 4.4]},
        {"name": "Low dose", "color": "#E69F00",
         "values": [5.0, 5.6, 4.8, 6.1, 5.4, 5.9, 5.2, 6.3, 5.5, 5.0]},
        {"name": "High dose", "color": "#009E73",
         "values": [6.2, 7.0, 6.5, 7.4, 6.8, 7.1, 6.0, 7.6, 6.9, 7.2]},
    ],
}


def build_code(p, lang="en"):
    kind = p.get("kind", "box")
    show_points = bool(p.get("show_points"))
    grid = bool(p.get("grid"))

    L = [base.header(
        base.T("箱线 / 小提琴分布图", "Box / violin distribution plot"),
        [base.T("用 kind 切换图类型；各组样本数可不同。",
                "Switch the chart type with `kind`; groups may have different lengths.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("groups = [")
    for i, g in enumerate(p.get("groups", [])):
        color = base.color_for(i, g.get("color"))
        L.append("    dict(name={}, color={}, values={}),".format(
            base.pyval(g.get("name", "")), base.pyval(color),
            base.numlist(g.get("values"))))
    L.append("]")
    L.append("")
    L.append(base.plot_mark(lang))
    L.append("data = [g['values'] for g in groups]")
    L.append("colors = [g['color'] for g in groups]")
    L.append("positions = np.arange(1, len(groups) + 1)")
    L.append("fig, ax = plt.subplots(figsize=(6.0, 4.0))")
    if kind == "violin":
        L.append("vp = ax.violinplot(data, positions=positions, showmedians=True)")
        L.append("for body, c in zip(vp['bodies'], colors):")
        L.append("    body.set_facecolor(c); body.set_alpha(0.5); body.set_edgecolor('#333333')")
        L.append("for key in ('cbars', 'cmins', 'cmaxes', 'cmedians'):")
        L.append("    if key in vp:")
        L.append("        vp[key].set_edgecolor('#333333'); vp[key].set_linewidth(1.0)")
    else:
        L.append("bp = ax.boxplot(data, positions=positions, widths=0.55,")
        L.append("                patch_artist=True, showfliers=True)")
        L.append("for patch, c in zip(bp['boxes'], colors):")
        L.append("    patch.set_facecolor(c); patch.set_alpha(0.6); patch.set_edgecolor('#333333')")
        L.append("for med in bp['medians']:")
        L.append("    med.set_color('#333333')")
    if show_points:
        L.append("rng = np.random.default_rng(0)")
        L.append("for pos, g in zip(positions, groups):")
        L.append("    jitter = rng.normal(0, 0.045, size=len(g['values']))")
        L.append("    ax.scatter(np.full(len(g['values']), pos) + jitter, g['values'],")
        L.append("               s=12, color=g['color'], edgecolor='white',")
        L.append("               linewidth=0.3, alpha=0.9, zorder=3)")
    L.append("ax.set_xticks(positions)")
    L.append("ax.set_xticklabels([g['name'] for g in groups])")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, axis='y', linestyle=':', linewidth=0.6, alpha=0.7)")
        L.append("ax.set_axisbelow(True)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
