# Paper Charts · 论文图表生成器

在线填数据 → 出版级 matplotlib 图（PNG/SVG/PDF/EPS 下载）→ 可复现的完整代码。

**预览图、下载的文件、复制代码跑出来的图，三者逐字节一致** —— 因为它们都来自同一段
绘图代码。每种图表的 `build_code(params)` 生成一段完整绘图脚本，服务器执行它得到预览/下载图，
而「复制代码」只是在同一段脚本末尾加上保存/显示语句。

## 包含的图表
关系/趋势：折线图（置信带）· 散点图 + 回归
对比：分组柱状图（误差棒）· 堆叠柱状图 · 水平条形图
分布：箱线/小提琴图 · 直方图（KDE）· ECDF · Q–Q 图
矩阵：热图 · 混淆矩阵
统计：森林图
金融/经济：K 线 OHLC · 时间序列（衰退阴影）· 事件研究（CAR）· 洛伦兹曲线
物理：矢量场（quiver）· 等高线/等势线 · 极坐标 · 相图轨迹
工程：伯德图 · 奈奎斯特图 · 应力-应变曲线 · 控制图（SPC）
化学：谱图 · 滴定曲线 · 阿伦尼乌斯图 · 能级图
生物医学：生存曲线(Kaplan–Meier) · 剂量-反应 · 火山图 · ROC
机器学习：Precision–Recall 曲线 · 校准曲线
拓扑(TDA)：持久图 · 条形码图
（分布组新增：六边形/二维密度 hexbin）

每种都支持：编辑标题与坐标轴标签、增删数据点 / 系列 / 行列、逐系列改颜色，以及各自的开关项。
散点图按 (X, Y) 成对录入每个点。热图加列时数据区横向滚动、图随行列数自动调整尺寸。

主页右上角可切换**中文 / English**：界面文字与图表名称、字段标签都会切换（生成代码本身是 Python，保持英文）。

## 计数器（Upstash Redis，本地与线上共享同一个数）
页脚显示「访问数」与「累计使用数（在线生成或复制代码各 +1）」。计数存放在 **Upstash Redis**，
通过其 REST API 读写（用 Python 标准库，无额外依赖）。只要本地和线上配置**同一对环境变量**，
两边就共享同一个计数，并且持久化、重启/重新部署都不会清零。

1. 到 [upstash.com](https://upstash.com) 新建一个 Redis 数据库（免费档即可）。
2. 在数据库页面找到 **REST API** 区，复制 `UPSTASH_REDIS_REST_URL` 和 `UPSTASH_REDIS_REST_TOKEN`。
3. 设为环境变量（本地与 Render 用**同一对值**即可共享）：

```bash
export UPSTASH_REDIS_REST_URL="https://xxxx.upstash.io"
export UPSTASH_REDIS_REST_TOKEN="xxxxxxxx"
```

> 未配置这两个变量时，会自动退回本地 `counter.json`（仅本机、重新部署会清零），方便纯本地开发。
> 可选：`COUNTER_PREFIX`（默认 `paper_charts`）用于在同一个 Redis 里区分不同站点的键名。

## 本地运行
```bash
pip install -r requirements.txt
# 想和线上共享计数就先 export 上面两个 Upstash 变量（可选）
uvicorn app:app --reload
# 打开 http://127.0.0.1:8000
```

## 部署到 Render
1. 把本目录推到一个 GitHub 仓库。
2. render.com → New → Web Service → 连上该仓库。
3. Render 自动识别 `Dockerfile` 构建，端口、启动命令都不用填（已用 `$PORT`）。
4. 在 **Environment** 里加上 `UPSTASH_REDIS_REST_URL` 和 `UPSTASH_REDIS_REST_TOKEN`
   （与本地相同的值）。仓库里的 `render.yaml` 已声明这两个变量，值在 Render 面板填写、不入库。
5. 部署完成后拿到 `https://xxx.onrender.com`，别人打开即可用，计数与你本地共享。

免费档闲置会休眠，首次访问需几十秒冷启动。

## 项目结构
```
app.py                FastAPI：列表 / schema / 渲染 / 下载
charts/
  base.py             出版样式、调色板、代码渲染（一致性保证所在）
  line.py  scatter_reg.py  grouped_bar.py
  box_violin.py  heatmap.py  forest.py
  __init__.py         图表注册表
static/
  index.html  style.css  app.js   schema 驱动的单页界面
Dockerfile  requirements.txt
```

## 加一种新图表
在 `charts/` 新建一个模块，提供四样东西：
- `META`：`{id, name, category, description}`
- `SCHEMA`：`{"fields": [...]}`，字段 `type` 可用 `text / number / color / bool /
  select / stringlist / numlist / series / matrix`（前端会据此自动生成编辑控件）
- `DEFAULTS`：一份示例数据（点进图表时的初始内容）
- `build_code(params) -> str`：把数据填进 matplotlib 模板，返回完整绘图脚本

然后在 `charts/__init__.py` 的 `REGISTRY` 和 `ORDER` 里登记即可，前端与后端无需改动。
学科图（化学谱图、生存曲线、伯德图等）大多就是核心图换默认设置和标注，按此模式新增即可。

## 字体
默认 STIX/衬线以贴近 LaTeX 且无需安装 TeX。本地装了 Times New Roman 或 Computer Modern，
可在 `charts/base.py` 的 `_RCPARAMS` 里改 `font.serif`，或自行开启 `text.usetex`。

## 备注
生成代码用 `exec` 执行，但模板固定、用户输入只作为 `repr()` 转义后的字面量插入（数字、字符串、
列表），不存在从数据注入代码的路径。若要长期公开，可自行加访问频率限制。
