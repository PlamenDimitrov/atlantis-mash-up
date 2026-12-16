// Balance manager: a no-build static viewer for balance tables, event logs and the changelog.
// Everything runs in the browser; files are read locally and never uploaded.
"use strict";

const state = {
  tables: {},        // name -> { rows: [...], columns: [...], source: "path" }
  events: [],        // all log events; each gets ._log = log file name
  logs: [],          // log file names
  changelog: "",
  currentTable: null,
  sort: { col: null, dir: 1 },
};

const $ = (sel) => document.querySelector(sel);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const baseName = (path) => path.split(/[\\/]/).pop();
const stem = (path) => baseName(path).replace(/\.[^.]+$/, "");
const fmt = (n) => (Number.isInteger(n) ? n.toLocaleString() : n.toLocaleString(undefined, { maximumFractionDigits: 2 }));

/* ---------- Parsing ---------- */

function parseCSV(text) {
  const rows = []; let row = []; let field = ""; let inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (inQuotes) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') inQuotes = false;
      else field += c;
    } else if (c === '"') inQuotes = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field); field = "";
      if (row.some((f) => f !== "")) rows.push(row);
      row = [];
    } else field += c;
  }
  row.push(field);
  if (row.some((f) => f !== "")) rows.push(row);
  if (!rows.length) return [];
  // Unreal DataTable CSV exports name the row-name column "---".
  const header = rows[0].map((h, i) => (i === 0 && (h === "---" || h === "") ? "Name" : h.trim()));
  return rows.slice(1).map((r) => Object.fromEntries(header.map((h, i) => [h, autoType(r[i] ?? "")])));
}

function autoType(v) {
  const t = v.trim();
  if (t !== "" && !isNaN(t)) return Number(t);
  if (/^(true|false)$/i.test(t)) return t.toLowerCase() === "true";
  return v;
}

function parseJSONTable(text) {
  const data = JSON.parse(text);
  if (Array.isArray(data)) return data;
  // { RowName: { ... } } map style, or { rows: [...] }
  if (data && Array.isArray(data.rows)) return data.rows;
  if (data && typeof data === "object") {
    return Object.entries(data).filter(([k]) => !k.startsWith("_"))
      .map(([k, v]) => (v && typeof v === "object" ? { Name: k, ...v } : { Name: k, Value: v }));
  }
  return [];
}

function parseJSONL(text, logName) {
  const out = []; let bad = 0;
  for (const line of text.split(/\r?\n/)) {
    if (!line.trim()) continue;
    try { const e = JSON.parse(line); e._log = logName; out.push(e); } catch { bad++; }
  }
  if (bad) console.warn(`${logName}: skipped ${bad} unreadable line(s)`);
  return out;
}

/* ---------- Loading ---------- */

function resetData() {
  state.tables = {}; state.events = []; state.logs = []; state.changelog = ""; state.currentTable = null;
}

// files: array of { path, text }
function ingest(files) {
  resetData();
  const errors = [];
  for (const { path, text } of files) {
    const name = baseName(path).toLowerCase();
    try {
      if (name === "changelog.md") state.changelog = text;
      else if (name.endsWith(".jsonl")) { state.logs.push(stem(path)); state.events.push(...parseJSONL(text, stem(path))); }
      else if (name === "manifest.json" || name.startsWith(".")) continue;
      else if (name.endsWith(".json")) addTable(stem(path), parseJSONTable(text), path);
      else if (name.endsWith(".csv")) addTable(stem(path), parseCSV(text), path);
    } catch (err) { errors.push(`${path}: ${err.message}`); }
  }
  if (errors.length) alert("Some files could not be read:\n\n" + errors.join("\n"));
  state.events.sort((a, b) => String(a.t ?? "").localeCompare(String(b.t ?? "")));
  renderAll();
}

function addTable(name, rows, source) {
  if (!rows.length) return;
  const columns = [];
  for (const r of rows) for (const k of Object.keys(r)) if (!columns.includes(k)) columns.push(k);
  // Keep Name first if present.
  const i = columns.indexOf("Name"); if (i > 0) { columns.splice(i, 1); columns.unshift("Name"); }
  state.tables[name] = { rows, columns, source };
}

const wanted = (p) => /\.(json|csv|jsonl|md)$/i.test(p);

async function readFileList(fileList) {
  const files = [...fileList].filter((f) => wanted(f.name));
  return Promise.all(files.map(async (f) => ({ path: f.webkitRelativePath || f.name, text: await f.text() })));
}

// Drag and drop of a whole folder.
async function readEntry(entry, prefix = "") {
  if (entry.isFile) {
    if (!wanted(entry.name)) return [];
    const file = await new Promise((res, rej) => entry.file(res, rej));
    return [{ path: prefix + entry.name, text: await file.text() }];
  }
  const reader = entry.createReader(); const all = [];
  for (;;) {
    const batch = await new Promise((res, rej) => reader.readEntries(res, rej));
    if (!batch.length) break;
    for (const e of batch) all.push(...(await readEntry(e, prefix + entry.name + "/")));
  }
  return all;
}

// When served by a local web server, load the files listed in data/manifest.json.
async function tryAutoLoad() {
  if (location.protocol === "file:") return;
  try {
    const res = await fetch("data/manifest.json", { cache: "no-store" });
    if (!res.ok) return;
    const m = await res.json();
    const paths = [...(m.balance || []), ...(m.logs || []), ...(m.changelog ? [m.changelog] : [])];
    const files = await Promise.all(paths.map(async (p) => {
      const r = await fetch("data/" + p, { cache: "no-store" });
      return r.ok ? { path: p, text: await r.text() } : null;
    }));
    ingest(files.filter(Boolean));
  } catch { /* no manifest: wait for the user to pick files */ }
}

/* ---------- Balance view ---------- */

function rowMatches(row, columns, q) {
  return columns.some((c) => cellText(row[c]).toLowerCase().includes(q));
}
function cellText(v) {
  if (v === null || v === undefined) return "";
  return typeof v === "object" ? JSON.stringify(v) : String(v);
}
function highlight(text, q) {
  if (!q) return esc(text);
  const i = text.toLowerCase().indexOf(q);
  if (i < 0) return esc(text);
  return esc(text.slice(0, i)) + "<mark>" + esc(text.slice(i, i + q.length)) + "</mark>" + esc(text.slice(i + q.length));
}

function renderTableTabs() {
  const q = $("#search").value.trim().toLowerCase();
  const names = Object.keys(state.tables).sort();
  $("#tableTabs").innerHTML = names.map((n) => {
    const t = state.tables[n];
    const count = q ? t.rows.filter((r) => rowMatches(r, t.columns, q)).length : t.rows.length;
    return `<button data-table="${esc(n)}" class="${n === state.currentTable ? "active" : ""}">${esc(n)}<span class="count">${count}</span></button>`;
  }).join("");
}

function renderTable() {
  renderTableTabs();
  const t = state.tables[state.currentTable];
  const el = $("#balanceTable");
  if (!t) { el.innerHTML = ""; $("#tableInfo").textContent = ""; return; }
  const q = $("#search").value.trim().toLowerCase();
  let rows = q ? t.rows.filter((r) => rowMatches(r, t.columns, q)) : [...t.rows];
  const { col, dir } = state.sort;
  if (col && t.columns.includes(col)) {
    rows.sort((a, b) => {
      const x = a[col], y = b[col];
      if (typeof x === "number" && typeof y === "number") return (x - y) * dir;
      return cellText(x).localeCompare(cellText(y), undefined, { numeric: true }) * dir;
    });
  }
  const head = t.columns.map((c) => `<th data-col="${esc(c)}">${esc(c)} <span class="arrow">${c === col ? (dir > 0 ? "▲" : "▼") : ""}</span></th>`).join("");
  const body = rows.map((r) => "<tr>" + t.columns.map((c) => {
    const v = r[c];
    return `<td class="${typeof v === "number" ? "num" : ""}">${highlight(typeof v === "number" ? fmt(v) : cellText(v), q)}</td>`;
  }).join("") + "</tr>").join("");
  el.innerHTML = `<thead><tr>${head}</tr></thead><tbody>${body}</tbody>`;
  $("#tableInfo").textContent = `${rows.length} of ${t.rows.length} rows · from ${t.source} · click a column header to sort`;
}

/* ---------- Analysis view ---------- */

// Ready-made breakdowns. Each one shows only if the logs contain matching events.
const PRESETS = [
  { title: "Events by type", sub: "How many of each event", key: "type" },
  { title: "Damage by cause", sub: "Total damage per skill or attack", type: "damage", key: "cause", sum: "amount" },
  { title: "Damage dealt by class", sub: "Total damage per attacker class", type: "damage", key: "sourceClass", sum: "amount" },
  { title: "Average hit by cause", sub: "Mean damage per hit", type: "damage", key: "cause", avg: "amount" },
  { title: "Healing by skill", sub: "Total healing per skill", type: "heal", key: "cause", sum: "amount" },
  { title: "Drops per actor", sub: "Drop events per monster", type: "drop", key: "actor" },
  { title: "Drops by item", sub: "Total quantity dropped", type: "drop", key: "item", sum: "qty" },
  { title: "Kills by class", sub: "Kills per player class", type: "kill", key: "killerClass" },
  { title: "Kills by monster", sub: "How often each monster died", type: "kill", key: "victimType" },
  { title: "Player deaths by cause", sub: "What killed players", type: "death", key: "cause" },
];

function filteredEvents() {
  const m = $("#mapFilter").value;
  if (!m) return state.events;
  return state.events.filter((e) => e._log === m || e.map === m);
}

function breakdown(events, { type, key, sum, avg }) {
  const groups = new Map();
  for (const e of events) {
    if (type && e.type !== type) continue;
    const k = e[key] === undefined ? "(none)" : cellText(e[key]);
    const g = groups.get(k) || { n: 0, s: 0 };
    g.n++; g.s += Number(e[sum || avg]) || 0;
    groups.set(k, g);
  }
  return [...groups].map(([k, g]) => [k, avg ? g.s / g.n : sum ? g.s : g.n]).sort((a, b) => b[1] - a[1]);
}

function bars(entries, limit = 12, showPct = true) {
  if (!entries.length) return `<div class="muted small">No matching events.</div>`;
  const total = entries.reduce((s, [, v]) => s + v, 0);
  const max = Math.max(...entries.map(([, v]) => Math.abs(v))) || 1;
  const shown = entries.slice(0, limit);
  const rest = entries.length - shown.length;
  return `<div class="bars">` + shown.map(([k, v]) =>
    `<div class="lbl" title="${esc(k)}">${esc(k)}</div>
     <div class="track"><div class="fill" style="width:${(Math.abs(v) / max) * 100}%"></div></div>
     <div class="val">${fmt(Math.round(v * 100) / 100)}<span class="pct">${showPct && total ? Math.round((v / total) * 100) + "%" : ""}</span></div>`
  ).join("") + `</div>` + (rest > 0 ? `<div class="muted small">+ ${rest} more</div>` : "");
}

function renderAnalysis() {
  const ev = filteredEvents();
  const times = ev.map((e) => e.t).filter(Boolean);
  $("#logSummary").textContent = state.events.length
    ? `${ev.length.toLocaleString()} events${times.length ? ` · ${times[0]} → ${times[times.length - 1]}` : ""}`
    : "No event logs loaded (.jsonl files).";
  $("#cards").innerHTML = PRESETS.map((p) => {
    const entries = breakdown(ev, p);
    if (!entries.length) return "";
    return `<div class="card"><h3>${esc(p.title)}</h3><div class="sub">${esc(p.sub)}</div>${bars(entries, 12, !p.avg)}</div>`;
  }).join("");
  renderCustom();
}

function fillSelect(sel, options, keep) {
  const prev = keep ? sel.value : "";
  sel.innerHTML = options.map(([v, label]) => `<option value="${esc(v)}">${esc(label)}</option>`).join("");
  if (options.some(([v]) => v === prev)) sel.value = prev;
}

function setupAnalysisControls() {
  const maps = new Set(state.logs);
  for (const e of state.events) if (e.map) maps.add(e.map);
  fillSelect($("#mapFilter"), [["", "All logs"], ...[...maps].sort().map((m) => [m, m])], true);
  const types = [...new Set(state.events.map((e) => e.type).filter(Boolean))].sort();
  fillSelect($("#cType"), [["", "Any type"], ...types.map((t) => [t, t])], true);
  updateCustomFields();
}

function updateCustomFields() {
  const type = $("#cType").value;
  const ev = state.events.filter((e) => !type || e.type === type);
  const keys = new Set(), nums = new Set();
  for (const e of ev.slice(0, 2000)) for (const [k, v] of Object.entries(e)) {
    if (k === "_log" || k === "t") continue;
    keys.add(k); if (typeof v === "number") nums.add(k);
  }
  keys.add("_log");
  fillSelect($("#cKey"), [...keys].sort().map((k) => [k, k === "_log" ? "log file" : k]), true);
  fillSelect($("#cMeasure"), [["", "count"], ...[...nums].sort().flatMap((k) => [["sum:" + k, "sum of " + k], ["avg:" + k, "average " + k]])], true);
}

function renderCustom() {
  const m = $("#cMeasure").value;
  const spec = { type: $("#cType").value, key: $("#cKey").value };
  if (m.startsWith("sum:")) spec.sum = m.slice(4);
  if (m.startsWith("avg:")) spec.avg = m.slice(4);
  $("#cResult").innerHTML = spec.key ? bars(breakdown(filteredEvents(), spec), 30, !spec.avg) : "";
}

/* ---------- Changelog view (small Markdown renderer) ---------- */

function inlineMd(s) {
  return esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*([^*]+)\*/g, "$1<i>$2</i>")
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, t, u) => /^(https?:|#|\.{0,2}\/)/.test(u) ? `<a href="${u}">${t}</a>` : t);
}

function renderMarkdown(md) {
  const out = []; let inList = false;
  for (const line of md.split(/\r?\n/)) {
    const h = line.match(/^(#{1,4})\s+(.*)/), li = line.match(/^\s*[-*]\s+(.*)/);
    if (!li && inList) { out.push("</ul>"); inList = false; }
    if (h) out.push(`<h${h[1].length}>${inlineMd(h[2])}</h${h[1].length}>`);
    else if (li) { if (!inList) { out.push("<ul>"); inList = true; } out.push(`<li>${inlineMd(li[1])}</li>`); }
    else if (line.trim()) out.push(`<p>${inlineMd(line)}</p>`);
  }
  if (inList) out.push("</ul>");
  return out.join("\n");
}

/* ---------- Glue ---------- */

function renderAll() {
  const tableNames = Object.keys(state.tables).sort();
  if (!state.tables[state.currentTable]) state.currentTable = tableNames[0] || null;
  const loaded = tableNames.length || state.events.length || state.changelog;
  $("#dropHint").hidden = !!loaded;
  $("#status").textContent = loaded
    ? `${tableNames.length} tables · ${state.events.length.toLocaleString()} events · ${state.changelog ? "changelog" : "no changelog"}`
    : "No data loaded";
  renderTable();
  setupAnalysisControls();
  renderAnalysis();
  $("#changelog").innerHTML = state.changelog
    ? renderMarkdown(state.changelog)
    : `<p class="muted">No <code>CHANGELOG.md</code> found in the loaded files.</p>`;
}

function showView(name) {
  if (!document.getElementById("view-" + name)) name = "balance";
  if (location.hash.slice(1) !== name) history.replaceState(null, "", "#" + name);
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.view === name));
  document.querySelectorAll(".view").forEach((v) => (v.hidden = v.id !== "view-" + name));
}

document.addEventListener("DOMContentLoaded", () => {
  $("#tabs").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) showView(b.dataset.view); });
  $("#tableTabs").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    state.currentTable = b.dataset.table; state.sort = { col: null, dir: 1 }; renderTable();
  });
  $("#balanceTable").addEventListener("click", (e) => {
    const th = e.target.closest("th"); if (!th) return;
    const col = th.dataset.col;
    state.sort = { col, dir: state.sort.col === col ? -state.sort.dir : 1 };
    renderTable();
  });
  $("#search").addEventListener("input", renderTable);
  $("#mapFilter").addEventListener("change", renderAnalysis);
  $("#cType").addEventListener("change", () => { updateCustomFields(); renderCustom(); });
  $("#cKey").addEventListener("change", renderCustom);
  $("#cMeasure").addEventListener("change", renderCustom);

  for (const id of ["#folderInput", "#filesInput"]) {
    $(id).addEventListener("change", async (e) => { ingest(await readFileList(e.target.files)); e.target.value = ""; });
  }

  // Drag and drop anywhere on the page.
  const hint = $("#dropHint");
  document.addEventListener("dragover", (e) => { e.preventDefault(); hint.classList.add("dragover"); });
  document.addEventListener("dragleave", () => hint.classList.remove("dragover"));
  document.addEventListener("drop", async (e) => {
    e.preventDefault(); hint.classList.remove("dragover");
    const entries = [...e.dataTransfer.items].map((i) => i.webkitGetAsEntry && i.webkitGetAsEntry()).filter(Boolean);
    const files = (await Promise.all(entries.map((en) => readEntry(en)))).flat();
    ingest(files);
  });

  showView(location.hash.slice(1));
  renderAll();
  tryAutoLoad();
});
