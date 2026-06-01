from . import base

META = {
    "id": "candlestick",
    "name": base.T("K 线 / OHLC", "Candlestick / OHLC"),
    "category": base.T("金融 / 经济", "Finance / economics"),
    "description": base.T("价格的开高低收；收≥开为涨色，否则跌色。",
                          "Open-high-low-close prices; up-colour when close≥open, else down-colour."),
}

SCHEMA = {
    "fields": [
        {"key": "title", "label": base.T("标题", "Title"), "type": "text"},
        {"key": "xlabel", "label": base.T("X 轴标签", "X axis label"), "type": "text"},
        {"key": "ylabel", "label": base.T("Y 轴标签", "Y axis label"), "type": "text"},
        {"key": "up_color", "label": base.T("涨色", "Up colour"), "type": "color"},
        {"key": "down_color", "label": base.T("跌色", "Down colour"), "type": "color"},
        {"key": "grid", "label": base.T("网格线", "Gridlines"), "type": "bool"},
        {"key": "data", "label": base.T("数据（日期 + 开高低收）", "Data (date + OHLC)"), "type": "numtable",
         "columns": [{"key": "date", "label": base.T("日期", "Date"), "type": "text"},
                     {"key": "open", "label": base.T("开", "Open")},
                     {"key": "high", "label": base.T("高", "High")},
                     {"key": "low", "label": base.T("低", "Low")},
                     {"key": "close", "label": base.T("收", "Close")}]},
    ]
}

DEFAULTS = {
    "title": "Price (OHLC)",
    "xlabel": "",
    "ylabel": "Price",
    "up_color": "#2CA02C",
    "down_color": "#D62728",
    "grid": True,
    "data": [
        {"date": "Mon", "open": 100, "high": 103, "low": 99, "close": 102},
        {"date": "Tue", "open": 102, "high": 103, "low": 100, "close": 101},
        {"date": "Wed", "open": 101, "high": 105, "low": 100, "close": 104},
        {"date": "Thu", "open": 104, "high": 105, "low": 102, "close": 103},
        {"date": "Fri", "open": 103, "high": 106, "low": 102, "close": 105},
        {"date": "Mon", "open": 105, "high": 108, "low": 104, "close": 107},
        {"date": "Tue", "open": 107, "high": 108, "low": 105, "close": 106},
        {"date": "Wed", "open": 106, "high": 109, "low": 105, "close": 108},
    ],
}


def build_code(p, lang="en"):
    up = p.get("up_color") or "#2CA02C"
    down = p.get("down_color") or "#D62728"
    grid = bool(p.get("grid"))
    rows = p.get("data", [])
    dates = [r.get("date", "") for r in rows]
    o = [r.get("open", 0) for r in rows]
    h = [r.get("high", 0) for r in rows]
    lo = [r.get("low", 0) for r in rows]
    cl = [r.get("close", 0) for r in rows]

    L = [base.header(
        base.T("K 线 / OHLC 图", "Candlestick / OHLC chart"),
        [base.T("每行一个交易周期：日期、开、高、低、收；收≥开用涨色，否则跌色。",
                "Each row is one period: date, open, high, low, close; up-colour when close≥open, else down-colour.")],
        lang)]
    L.append(base.preamble())
    L.append(base.data_mark(lang))
    L.append("dates = " + base.strlist(dates))
    L.append("open_ = " + base.numlist(o))
    L.append("high  = " + base.numlist(h))
    L.append("low   = " + base.numlist(lo))
    L.append("close = " + base.numlist(cl))
    L.append("up_color, down_color = {}, {}".format(base.pyval(up), base.pyval(down)))
    L.append(base.plot_mark(lang))
    L.append("x = np.arange(len(dates))")
    L.append("colors = [up_color if c >= o else down_color for o, c in zip(open_, close)]")
    L.append("fig, ax = plt.subplots(figsize=(6.6, 4.2))")
    L.append("ax.vlines(x, low, high, color=colors, linewidth=1.0)")
    L.append("ax.bar(x, np.array(close) - np.array(open_), bottom=open_, width=0.6,")
    L.append("       color=colors, edgecolor=colors)")
    L.append("ax.set_xticks(x); ax.set_xticklabels(dates, rotation=45, ha='right')")
    L.append("ax.set_xlabel({})".format(base.pyval(p.get("xlabel", ""))))
    L.append("ax.set_ylabel({})".format(base.pyval(p.get("ylabel", ""))))
    L.append("ax.set_title({})".format(base.pyval(p.get("title", ""))))
    if grid:
        L.append("ax.grid(True, axis='y', linestyle=':', linewidth=0.6, alpha=0.7)")
        L.append("ax.set_axisbelow(True)")
    L.append("fig.tight_layout()")
    return "\n".join(L)
