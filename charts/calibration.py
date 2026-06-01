import numpy as _np

from . import base

_rng = _np.random.default_rng(0)
_p = _np.clip(_rng.beta(2.0, 2.0, 60), 0.02, 0.98)
_y = (_rng.random(60) < _p ** 1.25).astype(int)   # slightly over-confident
_PTS = [{"prob": round(float(a), 3), "label": int(b)} for a, b in zip(_p, _y)]

META = {
    "id": "calibration",
    "name": base.T("校准曲线", "Calibration curve"),
    "category": base.T("机器学习", "Machine learning"),
    "description": base.T("将预测概率分箱，画箱内平均预测 vs 实际频率；对角线为完美校准。",
                          "Bin predicted probabilities and plot mean prediction vs observed frequency; the diagonal is perfect calibration."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "color", "label": base.T("曲线颜色", "Curve colour"), "type": "color"},
        {"key": "n_bins", "label": base.T("分箱数", "Number of bins"), "type": "number"},
        {"key": "show_diagonal", "label": base.T("完美校准对角线", "Perfect-calibration diagonal"), "type": "bool"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "points", "label": base.T("数据（预测概率 / 标签）", "Data (predicted prob / label)"), "type": "numtable",
         "columns": [{"key": "prob", "label": base.T("预测概率", "Pred. prob")},
                     {"key": "label", "label": base.T("标签", "Label")}]},
    ]
}

DEFAULTS = {
    "title": "Calibration curve",
    "xlabel": "Mean predicted probability",
    "ylabel": "Observed frequency",
    "color": "#0072B2",
    "n_bins": 10,
    "show_diagonal": True,
    "grid": True,
    "points": _PTS,
}


def build_code(p, lang="en"):
    color = p.get("color") or "#0072B2"
    n_bins = int(p.get("n_bins", 10) or 10)
    show_diag = bool(p.get("show_diagonal", True))
    grid = bool(p.get("grid"))
    rows = p.get("points", [])
    prob = [r.get("prob", 0) for r in rows]
    label = [r.get("label", 0) for r in rows]

    L = [base.header(
        base.T("校准曲线 / 可靠性图", "Calibration curve / reliability diagram"),
        [base.T("逐样本输入 (预测概率, 标签 1/0)；按概率分箱，画箱内平均预测概率对实际正例频率，越贴近对角线越校准。",
                "Enter (predicted probability, label 1/0) per sample; bin by probability and plot mean predicted vs observed positive rate; closer to the diagonal is better calibrated.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("prob = np.array(" + base.numlist(prob) + ")")
    L.append("label = np.array(" + base.numlist(label) + ")")
    L.append("n_bins = {}".format(base.pyval(n_bins)))
    L.append(base.plot_mark(lang))
    L.append("bins = np.linspace(0, 1, n_bins + 1)")
    L.append("idx = np.clip(np.digitize(prob, bins) - 1, 0, n_bins - 1)")
    L.append("xs, ys = [], []")
    L.append("for b in range(n_bins):")
    L.append("    m = idx == b")
    L.append("    if m.sum() > 0:")
    L.append("        xs.append(prob[m].mean()); ys.append(label[m].mean())")
    L.append("fig, ax = plt.subplots(figsize=(5.4, 5.0))")
    if show_diag:
        L.append("ax.plot([0, 1], [0, 1], color='#999999', linestyle='--', linewidth=1.0)")
    L.append("ax.plot(xs, ys, marker='o', color={}, linewidth=1.6, zorder=3)".format(base.pyval(color)))
    L.append("ax.set_xlim(0, 1); ax.set_ylim(0, 1)")
    L.append("ax.set_aspect('equal')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, linestyle=':', linewidth=0.6, alpha=0.7)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
