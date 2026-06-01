"use strict";

const PALETTE = ["#0072B2", "#E69F00", "#009E73", "#D55E00",
                 "#CC79A7", "#56B4E9", "#F0E442", "#000000"];

let LANG = "zh";
let STATS = null;
let ALL_CHARTS = [];
let PAGE = 0;
const PAGE_SIZE = 20;          // 5 columns × 4 rows per page
const STATE = { chartId: null, schema: null, params: null, meta: null };

// ---------- UI strings (the chrome; chart labels come bilingual from the API) ----------
const UI = {
  tagline: { zh: "论文常用图表 · 在线填数据 · 出版级 matplotlib 图与可复现代码",
             en: "Common paper charts · edit data online · publication-grade matplotlib figures with reproducible code" },
  back: { zh: "← 返回图表库", en: "← Back to gallery" },
  ct_controls: { zh: "数据与样式", en: "Data & style" },
  ct_preview: { zh: "预览", en: "Preview" },
  ct_code: { zh: "代码", en: "Code" },
  download_label: { zh: "下载：", en: "Download:" },
  generate: { zh: "生成图表", en: "Generate" },
  copy: { zh: "复制代码", en: "Copy code" },
  copied: { zh: "已复制 ✓", en: "Copied ✓" },
  rendering: { zh: "渲染中…", en: "Rendering…" },
  render_err: { zh: "渲染出错：", en: "Render error: " },
  download_err: { zh: "下载出错：", en: "Download error: " },
  copy_fail: { zh: "复制失败，请手动选择代码复制。", en: "Copy failed; please select the code manually." },
  add: { zh: "+ 添加", en: "+ Add" },
  add_prefix: { zh: "+ 添加", en: "+ Add " },
  add_row: { zh: "+ 加行", en: "+ Add row" },
  add_col: { zh: "+ 加列", en: "+ Add column" },
  del: { zh: "删除", en: "Delete" },
  del_row: { zh: "删行", en: "Delete row" },
  del_col: { zh: "删列", en: "Delete column" },
  lang_button: { zh: "English", en: "中文" },
  instructions: {
    zh: "<strong>怎么改这段代码：</strong>这段代码与上方预览、与你下载的图来自同一套绘图命令，把它拷回本地运行得到的就是同一张图。代码<em>顶部注释</em>就是改图说明 —— 数据在 <code>DATA</code> 区按列表增删、颜色改 <code>'#0072B2'</code> 这样的色值、标题与坐标轴标签改 <code>set_title</code>/<code>set_xlabel</code>/<code>set_ylabel</code>、图尺寸改 <code>figsize</code>、最底部把 <code>figure.pdf</code> 换成 <code>.png</code>/<code>.svg</code> 即可换格式。",
    en: "<strong>How to edit this code:</strong> this code, the preview above and the file you download all come from the same plotting commands, so running it locally reproduces the identical figure. The <em>comment header</em> is the editing guide — change the data in the <code>DATA</code> block, edit colours like <code>'#0072B2'</code>, set the title and axis labels via <code>set_title</code>/<code>set_xlabel</code>/<code>set_ylabel</code>, change the figure size with <code>figsize</code>, and at the bottom switch <code>figure.pdf</code> to <code>.png</code>/<code>.svg</code> for another format."
  },
  footer: { zh: "字体默认 STIX/衬线以贴近 LaTeX；本地装了 Times/Computer Modern 可在代码里替换。",
            en: "Fonts default to STIX/serif to resemble LaTeX; swap in Times/Computer Modern in the code if installed locally." },
  disclaimer: { zh: "本站图表与代码均由程序自动生成，建议使用前人工核对数据与结果。",
                en: "All figures and code here are auto-generated; please verify the data and results manually before use." },
  contact: { zh: "联系方式：", en: "Contact: " },
};

function tr(label) {
  if (label == null) return "";
  if (typeof label === "object") return label[LANG] ?? label.en ?? label.zh ?? "";
  return label;
}
function u(key) { return tr(UI[key]); }

// ---------- tiny DOM helper ----------
function el(tag, props = {}, children = []) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "class") n.className = v;
    else if (k === "text") n.textContent = v;
    else if (k === "html") n.innerHTML = v;
    else if (k.startsWith("on") && typeof v === "function") n.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined) n.setAttribute(k, v);
  }
  for (const c of [].concat(children)) if (c) n.appendChild(c);
  return n;
}

async function api(path, opts) {
  const r = await fetch(path, opts);
  if (!r.ok) {
    let msg = r.statusText;
    try { msg = (await r.json()).detail || msg; } catch (_) {}
    throw new Error(msg);
  }
  return r;
}

// ---------- static i18n ----------
function applyStaticI18n() {
  document.getElementById("tagline").textContent = u("tagline");
  document.getElementById("back").textContent = u("back");
  document.getElementById("ct-controls").textContent = u("ct_controls");
  document.getElementById("ct-preview").textContent = u("ct_preview");
  document.getElementById("ct-code").textContent = u("ct_code");
  document.getElementById("dl-label").textContent = u("download_label");
  document.getElementById("generate").textContent = u("generate");
  document.getElementById("instructions").innerHTML = u("instructions");
  document.getElementById("footer-note").textContent = u("footer");
  document.getElementById("disclaimer").textContent = u("disclaimer");
  const email = "pinhechen698@gmail.com";
  document.getElementById("contact").innerHTML =
    u("contact") + '<a href="mailto:' + email + '">' + email + "</a>";
  document.getElementById("langToggle").textContent = u("lang_button");
  const copyBtn = document.getElementById("copy");
  if (!copyBtn.classList.contains("done")) copyBtn.textContent = u("copy");
  renderStats();
}

function setLang(lang) {
  LANG = lang;
  applyStaticI18n();
  renderGalleryPage();
  if (!document.getElementById("editor").classList.contains("hidden")) {
    setEditorMeta();
    buildControls();
    generate();          // refresh preview + code comments in the new language
  }
}

// ============================================================ Gallery
async function loadGallery() {
  ALL_CHARTS = await (await api("/api/charts")).json();
  renderGalleryPage();
}

function renderGalleryPage() {
  const g = document.getElementById("gallery");
  g.innerHTML = "";
  const pages = Math.max(1, Math.ceil(ALL_CHARTS.length / PAGE_SIZE));
  PAGE = Math.min(Math.max(PAGE, 0), pages - 1);
  const start = PAGE * PAGE_SIZE;
  for (const c of ALL_CHARTS.slice(start, start + PAGE_SIZE)) {
    g.appendChild(el("div", { class: "card", onclick: () => openChart(c.id) }, [
      el("div", { class: "cat", text: tr(c.category) }),
      el("h3", { text: tr(c.name) }),
      el("p", { text: tr(c.description) }),
    ]));
  }
  renderPager(pages);
}

function renderPager(pages) {
  const pager = document.getElementById("pager");
  pager.innerHTML = "";
  if (pages <= 1) return;
  const go = (pg) => { PAGE = pg; renderGalleryPage(); window.scrollTo(0, 0); };
  const prev = el("button", { class: "pg", text: "‹", onclick: () => go(PAGE - 1) });
  prev.disabled = PAGE === 0;
  pager.appendChild(prev);
  for (let i = 0; i < pages; i++) {
    const b = el("button", { class: "pg" + (i === PAGE ? " active" : ""), text: String(i + 1) });
    if (i !== PAGE) b.addEventListener("click", () => go(i));
    pager.appendChild(b);
  }
  const next = el("button", { class: "pg", text: "›", onclick: () => go(PAGE + 1) });
  next.disabled = PAGE === pages - 1;
  pager.appendChild(next);
}

// ============================================================ Editor
async function openChart(id) {
  const data = await (await api("/api/charts/" + id)).json();
  STATE.chartId = id;
  STATE.schema = data.schema;
  STATE.meta = data.meta;
  STATE.params = structuredClone(data.defaults);

  setEditorMeta();
  document.getElementById("gallery-view").classList.add("hidden");
  document.getElementById("editor").classList.remove("hidden");
  window.scrollTo(0, 0);

  buildControls();
  generate();
}

function setEditorMeta() {
  document.getElementById("editor-title").textContent = tr(STATE.meta.name);
  document.getElementById("editor-desc").textContent = tr(STATE.meta.description);
}

function buildControls() {
  const root = document.getElementById("controls");
  root.innerHTML = "";
  for (const field of STATE.schema.fields) {
    const wrap = el("div", { class: "field" });
    renderField(wrap, field, STATE.params);
    root.appendChild(wrap);
  }
}

function renderField(wrap, field, obj) {
  wrap.innerHTML = "";
  const t = field.type;
  if (t === "text" || t === "number") return renderInput(wrap, field, obj);
  if (t === "color") return renderColor(wrap, field, obj);
  if (t === "bool") return renderBool(wrap, field, obj);
  if (t === "select") return renderSelect(wrap, field, obj);
  if (t === "stringlist") return renderList(wrap, field, obj, "str");
  if (t === "numlist") return renderList(wrap, field, obj, "num");
  if (t === "numtable") return renderNumTable(wrap, field, obj);
  if (t === "series") return renderSeries(wrap, field, obj);
  if (t === "matrix") return renderMatrix(wrap, field, obj);
}

function labelEl(field) { return el("label", { class: "flabel", text: tr(field.label) }); }

function renderInput(wrap, field, obj) {
  wrap.appendChild(labelEl(field));
  const isNum = field.type === "number";
  const inp = el("input", { type: isNum ? "number" : "text", step: "any" });
  inp.value = obj[field.key] ?? "";
  inp.addEventListener("input", () => {
    if (isNum) { const v = inp.value; obj[field.key] = v === "" ? 0 : (Number.isNaN(+v) ? 0 : +v); }
    else obj[field.key] = inp.value;
  });
  wrap.appendChild(inp);
}

function renderColor(wrap, field, obj) {
  wrap.appendChild(labelEl(field));
  const inp = el("input", { type: "color", value: obj[field.key] || "#0072B2" });
  const hex = el("span", { class: "hex", text: inp.value });
  inp.addEventListener("input", () => { obj[field.key] = inp.value; hex.textContent = inp.value; });
  wrap.appendChild(el("div", { class: "color-row" }, [inp, hex]));
}

function renderBool(wrap, field, obj) {
  const cb = el("input", { type: "checkbox" });
  cb.checked = !!obj[field.key];
  cb.addEventListener("change", () => { obj[field.key] = cb.checked; });
  const id = "cb_" + Math.random().toString(36).slice(2);
  cb.id = id;
  wrap.appendChild(el("div", { class: "check" }, [cb, el("label", { for: id, text: tr(field.label) })]));
}

function renderSelect(wrap, field, obj) {
  wrap.appendChild(labelEl(field));
  const sel = el("select");
  for (const o of field.options) {
    const opt = el("option", { value: String(o.value), text: tr(o.label) });
    if (String(o.value) === String(obj[field.key])) opt.selected = true;
    sel.appendChild(opt);
  }
  sel.addEventListener("change", () => {
    const chosen = field.options.find(o => String(o.value) === sel.value);
    obj[field.key] = chosen ? chosen.value : sel.value;
  });
  wrap.appendChild(sel);
}

// string / number list with add & remove
function renderList(wrap, field, obj, mode) {
  wrap.appendChild(labelEl(field));
  if (!Array.isArray(obj[field.key])) obj[field.key] = [];
  const arr = obj[field.key];
  const box = el("div", { class: "list-items" });
  arr.forEach((val, i) => {
    const inp = el("input", { type: mode === "num" ? "number" : "text", step: "any" });
    inp.value = val ?? "";
    inp.addEventListener("input", () => {
      if (mode === "num") { const v = inp.value; arr[i] = v === "" ? 0 : (Number.isNaN(+v) ? 0 : +v); }
      else arr[i] = inp.value;
    });
    const x = el("button", { class: "xbtn", title: u("del"), text: "×",
      onclick: () => { arr.splice(i, 1); renderField(wrap, field, obj); } });
    box.appendChild(el("span", { class: "list-row " + (mode === "str" ? "str" : "") }, [inp, x]));
  });
  wrap.appendChild(box);
  wrap.appendChild(el("button", { class: "addbtn", text: u("add"),
    onclick: () => { arr.push(mode === "num" ? 0 : ""); renderField(wrap, field, obj); } }));
}

// paired table: each row is one record with named columns (number or text)
function renderNumTable(wrap, field, obj) {
  wrap.appendChild(labelEl(field));
  if (!Array.isArray(obj[field.key])) obj[field.key] = [];
  const rows = obj[field.key];
  const cols = field.columns;
  const tbl = el("table", { class: "matrix-tbl" });
  const head = el("tr");
  for (const c of cols) head.appendChild(el("td", {}, [el("div", { class: "col-h", text: tr(c.label) })]));
  head.appendChild(el("td"));
  tbl.appendChild(head);
  rows.forEach((row, i) => {
    const trow = el("tr");
    for (const c of cols) {
      const isText = c.type === "text";
      const inp = el("input", isText ? { type: "text" } : { type: "number", step: "any" });
      inp.value = row[c.key] ?? (isText ? "" : 0);
      inp.addEventListener("input", () => {
        if (isText) row[c.key] = inp.value;
        else { const v = inp.value; row[c.key] = v === "" ? 0 : (Number.isNaN(+v) ? 0 : +v); }
      });
      trow.appendChild(el("td", {}, [inp]));
    }
    const x = el("button", { class: "xbtn", title: u("del"), text: "×",
      onclick: () => { rows.splice(i, 1); renderField(wrap, field, obj); } });
    trow.appendChild(el("td", {}, [x]));
    tbl.appendChild(trow);
  });
  wrap.appendChild(el("div", { class: "scroll-x" }, [tbl]));
  wrap.appendChild(el("button", { class: "addbtn", text: u("add"),
    onclick: () => {
      const o = {};
      for (const c of cols) o[c.key] = c.type === "text" ? "" : 0;
      rows.push(o); renderField(wrap, field, obj);
    } }));
}

function newItem(itemFields, index) {
  const it = {};
  for (const f of itemFields) {
    if (f.type === "color") it[f.key] = PALETTE[index % PALETTE.length];
    else if (f.type === "number") it[f.key] = 0;
    else if (f.type === "numlist") it[f.key] = [];
    else if (f.type === "numtable") it[f.key] = [];
    else it[f.key] = "";
  }
  return it;
}

// repeatable series / groups / rows
function renderSeries(wrap, field, obj) {
  wrap.appendChild(labelEl(field));
  if (!Array.isArray(obj[field.key])) obj[field.key] = [];
  const items = obj[field.key];
  items.forEach((item, i) => {
    const card = el("div", { class: "item-card" });
    card.appendChild(el("div", { class: "item-head" }, [
      el("span", { class: "item-name", text: tr(field.item_label) + " " + (i + 1) }),
      el("button", { class: "xbtn", title: u("del"), text: "×",
        onclick: () => { items.splice(i, 1); renderField(wrap, field, obj); } }),
    ]));
    for (const f of field.item_fields) {
      const fw = el("div", { class: "field" });
      renderField(fw, f, item);
      card.appendChild(fw);
    }
    wrap.appendChild(card);
  });
  wrap.appendChild(el("button", { class: "addbtn", text: u("add_prefix") + tr(field.item_label),
    onclick: () => { items.push(newItem(field.item_fields, items.length)); renderField(wrap, field, obj); } }));
}

// labelled 2-D matrix with add / remove row & column (scrolls horizontally)
function renderMatrix(wrap, field, obj) {
  wrap.appendChild(labelEl(field));
  let m = obj[field.key];
  if (!m || !Array.isArray(m.values)) m = obj[field.key] = { row_labels: [], col_labels: [], values: [[0]] };
  const rl = m.row_labels, cl = m.col_labels, V = m.values;
  const ncol = V[0] ? V[0].length : 0;

  const tbl = el("table", { class: "matrix-tbl" });
  const head = el("tr");
  head.appendChild(el("td"));
  for (let j = 0; j < ncol; j++) {
    const inp = el("input", { type: "text" });
    inp.value = cl[j] ?? "";
    inp.addEventListener("input", () => { cl[j] = inp.value; });
    const x = el("button", { class: "xbtn", title: u("del_col"), text: "×",
      onclick: () => { cl.splice(j, 1); V.forEach(r => r.splice(j, 1)); renderField(wrap, field, obj); } });
    head.appendChild(el("td", {}, [el("div", { class: "list-row" }, [inp, x])]));
  }
  tbl.appendChild(head);

  V.forEach((row, i) => {
    const trow = el("tr");
    const linp = el("input", { type: "text" });
    linp.value = rl[i] ?? "";
    linp.addEventListener("input", () => { rl[i] = linp.value; });
    const xrow = el("button", { class: "xbtn", title: u("del_row"), text: "×",
      onclick: () => { V.splice(i, 1); rl.splice(i, 1); renderField(wrap, field, obj); } });
    trow.appendChild(el("td", {}, [el("div", { class: "list-row" }, [linp, xrow])]));
    row.forEach((val, j) => {
      const cell = el("input", { type: "number", step: "any" });
      cell.value = val ?? 0;
      cell.addEventListener("input", () => { const v = cell.value; row[j] = v === "" ? 0 : (Number.isNaN(+v) ? 0 : +v); });
      trow.appendChild(el("td", {}, [cell]));
    });
    tbl.appendChild(trow);
  });
  wrap.appendChild(el("div", { class: "scroll-x" }, [tbl]));

  const addRow = el("button", { class: "addbtn", text: u("add_row"),
    onclick: () => { V.push(new Array(Math.max(ncol, 1)).fill(0)); rl.push(""); renderField(wrap, field, obj); } });
  const addCol = el("button", { class: "addbtn", text: u("add_col"),
    onclick: () => { if (V.length === 0) V.push([]); V.forEach(r => r.push(0)); cl.push(""); renderField(wrap, field, obj); } });
  wrap.appendChild(el("div", { class: "matrix-tools" }, [addRow, addCol]));
}

// ============================================================ render / download / copy
async function generate() {
  const preview = document.getElementById("preview");
  const code = document.getElementById("code");
  preview.innerHTML = '<span class="muted">' + u("rendering") + "</span>";
  try {
    const r = await api("/api/render", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_id: STATE.chartId, params: STATE.params, lang: LANG }),
    });
    const data = await r.json();
    preview.innerHTML = "";
    preview.appendChild(el("img", { src: "data:image/png;base64," + data.image_b64, alt: "chart preview" }));
    code.textContent = data.code;
    return true;
  } catch (e) {
    preview.innerHTML = '<span class="err">' + u("render_err") + e.message + "</span>";
    return false;
  }
}

async function download(fmt) {
  try {
    const r = await api("/api/download", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_id: STATE.chartId, params: STATE.params, format: fmt, lang: LANG }),
    });
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const a = el("a", { href: url, download: STATE.chartId + "." + fmt });
    document.body.appendChild(a); a.click(); a.remove();
    URL.revokeObjectURL(url);
  } catch (e) {
    alert(u("download_err") + e.message);
  }
}

function copyCode() {
  const txt = document.getElementById("code").textContent;
  const btn = document.getElementById("copy");
  navigator.clipboard.writeText(txt).then(() => {
    btn.textContent = u("copied"); btn.classList.add("done");
    setTimeout(() => { btn.classList.remove("done"); btn.textContent = u("copy"); }, 1600);
    bumpUsage();          // a code copy counts as one use
  }).catch(() => alert(u("copy_fail")));
}

// ---------- usage counter (access on load; usage on generate or copy) ----------
function renderStats(d) {
  if (d) STATS = d;
  const node = document.getElementById("stats-note");
  if (!node || !STATS) return;
  node.textContent = LANG === "zh"
    ? `访问 ${STATS.access} 次 · 累计生成/复制 ${STATS.usage} 次`
    : `${STATS.access} visits · ${STATS.usage} generations/copies`;
}

async function initStats() {
  try {
    const r = await fetch("/api/visit", { method: "POST" });   // one access per load
    if (r.ok) renderStats(await r.json());
  } catch (_) { /* stats are non-critical */ }
}

async function bumpUsage() {
  try {
    const r = await fetch("/api/used", { method: "POST" });
    if (r.ok) renderStats(await r.json());
  } catch (_) { /* stats are non-critical */ }
}

// ============================================================ wiring
document.getElementById("back").addEventListener("click", () => {
  document.getElementById("editor").classList.add("hidden");
  document.getElementById("gallery-view").classList.remove("hidden");
});
document.getElementById("generate").addEventListener("click", async () => {
  if (await generate()) bumpUsage();   // an explicit online generation counts as one use
});
document.getElementById("copy").addEventListener("click", copyCode);
document.getElementById("langToggle").addEventListener("click", () => setLang(LANG === "zh" ? "en" : "zh"));
document.querySelectorAll(".dl").forEach(b => b.addEventListener("click", () => download(b.dataset.fmt)));

applyStaticI18n();
loadGallery();
initStats();
