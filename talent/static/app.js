"use strict";
const $ = (s) => document.querySelector(s);
const h = (s) =>
  String(s ?? "").replace(
    /[<>&'"]/g,
    (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&#39;", '"': "&quot;" })[c],
  );
const verbatim = text => `<span translate="no">${h(text)}</span>`;
const locale = () => Lang.en ? "en" : "zh";
const paths = {
  chevron: "M5 9l7 7 7-7",
  ask: "M3 4h18v13H9l-5 4v-4H3zM7 9h10M7 12h7",
  plus: "M12 5v14M5 12h14",
  send: "M12 16V3M7 8l5-5 5 5M4 14v6h16v-6",
  close: "M5 5l14 14M5 19 19 5",
  arrow: "M4 12h15m-6-6 6 6-6 6",
  text: "M5 3h14v18H5zM9 8h6m-6 4h6m-6 4h4",
  down: "M12 3v13m-5-5 5 5 5-5M4 15v5h16v-5",
  direct: "M4 12l5 5L20 6",
  partial: "M12 5v7l4 2M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0",
  missing: "M5 12h14",
};
const icon = (k) =>
  `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[k]}"/></svg>`;
const btn = (act, label, id = "", cls = "") =>
  `<button type="button" data-act="${act}" data-id="${h(id)}" class="${cls}">${label}</button>`;
const options = (list, selected, raw = false) =>
  Object.entries(list)
    .map(([k, label]) => `<option ${raw ? 'translate="no"' : ""} value="${h(k)}" ${selected === k ? "selected" : ""}>${h(label)}</option>`)
    .join("");
const select = (key, title, list, value) =>
  `<label class="filter">${title}<select data-pick="${key}" aria-label="${title}">${options(list, value, key === "job")}</select></label>`;
const tag = (title, cls = "") => `<span class="tag ${cls}">${h(title)}</span>`;
const empty = (title, action = "") => `<div class="empty">${h(title)}${action}</div>`;
const state = (x) => `<span class="state ${x.state}">${icon(x.state)}${D.states[x.state]}</span>`;
const status = (p) =>
  tag(D.statuses[p.status], p.status === "reviewed" ? "blue" : p.status === "followup" ? "amber" : "");
const card = (label, right, inner, cls = "") =>
  `<article class="${cls}"><div class="section"><h2>${label}</h2>${right}</div>${inner}</article>`;
const table = (head, rows) =>
  rows.length
    ? `<div class="scroll"><table><thead><tr>${head.map((x) => `<th>${x}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((x) => `<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`
    : empty("当前条件下没有记录。");
const tabs = {
  match: ["岗位匹配", "Evidence review"],
  inbox: ["简历筛选", "Resume pool"],
  history: ["复核记录", "Review history"],
  jobs: ["岗位管理", "Job profiles"],
  info: ["使用指南", "Guide"],
};
const dateTime = (s) => new Date(s).toLocaleString(Lang.en ? "en-US" : "zh-CN", { hour12: false });
const toMap = (items, key, label) => Object.fromEntries(items.map((x) => [x[key], x[label]]));
const defaults = () => ({ skill: "", state: "", status: "", search: "", core: "" });
let D,
  tab = "match",
  f = defaults(),
  active = "",
  job,
  rows,
  pair,
  resume,
  columnIds = [],
  single = false,
  requirement = "";
const resumeOf = (id) => D.resumes.find((x) => x.id === id);
const jobOf = (id) => D.jobs.find((x) => x.id === id);
const keys = (j) => [...j.required, ...j.preferred];
function filtered() {
  return D.matches.filter((p) => {
    if (f.status && f.status !== p.status) return false;
    if (f.core === "open" && !p.items.some((x) => x.required && x.state !== "direct")) return false;
    if (f.core === "all" && p.items.some((x) => x.required && x.state !== "direct")) return false;
    if (
      f.search &&
      !`${p.candidate} ${p.title} ${resumeOf(p.candidate).text}`
        .toLowerCase()
        .includes(f.search.toLowerCase().trim())
    )
      return false;
    if (f.skill || f.state)
      return p.items.some((x) => (!f.skill || x.key === f.skill) && (!f.state || x.state === f.state));
    return true;
  });
}
const action = () =>
  btn("resume", icon("send") + "导入简历") + btn("job", icon("plus") + "新建岗位", "", "primary");
function draw() {
  job = jobOf(D.job);
  rows = filtered();
  pair = rows.find((p) => p.candidate === active) || rows[0];
  resume = pair && resumeOf(pair.candidate);
  if (pair) active = pair.candidate;
  $("#nav").innerHTML = Object.entries(tabs)
    .map(([k, [title]]) => `<button data-act="go" data-id="${k}" ${k === tab ? 'aria-current="page"' : ""}>${title}</button>`)
    .join("");
  $("#source").textContent = `${D.jobs.length} 个岗位　${D.resumes.length} 份简历`;
  const reviewing = job && tab === "match";
  const heading = reviewing
    ? `<div class="job-title"><small>当前岗位 · ${h(job.id)}</small><div class="row"><h1>${verbatim(job.title)}</h1>
      <label class="job-menu"><span>切换岗位</span>${icon("chevron")}<select data-pick="job" aria-label="当前岗位">${options(toMap(D.jobs, "id", "title"), job.id, true)}</select></label>
      ${btn("jd","查看 JD",job.id,"link")}</div></div>`
    : `<h1>${tabs[tab][0]}</h1>`;
  $("#heading").innerHTML = `${heading}<div class="row">${tag([...D.jobs, ...D.resumes].some((x) => !x.demo) ? "本机数据" : "模拟数据", "border")}${action()}</div>`;
  const scopeOn = job && !["jobs", "info"].includes(tab), useFilter = tab === "inbox";
  $("#filters").innerHTML = !scopeOn || reviewing
    ? ""
    : `<div class="filters">${select("job", "当前岗位", toMap(D.jobs, "id", "title"), job.id)}${useFilter ? select("skill", "岗位要求", { "": "全部要求", ...Object.fromEntries(keys(job).map((k) => [k, D.skills[k].name])) }, f.skill) + select("state", "证据状态", { "": "全部状态", ...D.states }, f.state) + select("status", "复核", { "": "全部", ...D.statuses }, f.status) + btn("reset", "重置", "", "link") : ""}${btn("jd", "查看 JD", job.id, "link end")}</div>`;
  let view;
  if (!scopeOn) view = tab === "info" ? guide() : jobsView();
  else if (!D.resumes.length) view = empty("当前还没有简历。", btn("resume", "导入简历"));
  else view = { match: matchView, inbox: inboxView, history: historyView }[tab]();
  $("#view").innerHTML = view;
}
const searchBox = () =>
  `<form id="searchForm" class="search"><input name="search" aria-label="搜索简历" maxlength="100" type="search" placeholder="搜索编号或履历关键词" value="${h(f.search)}"><button>搜索</button></form>`;
const exportLink = () =>
  rows.length
    ? `<a class="button" href="/api/export?${h(new URLSearchParams({ kind: "evidence", lang: locale(), job: D.job, ids: rows.map((p) => p.candidate).join(",") }))}">${icon("down")}导出证据</a>`
    : "";
const candidate = (p) => btn("open", h(p.candidate) + "　" + verbatim(p.title), p.candidate, "link");
const mark = (text, quote) => {
  const idx = quote ? text.indexOf(quote) : -1;
  return idx < 0
    ? h(text)
    : h(text.slice(0, idx)) + "<mark>" + h(quote) + "</mark>" + h(text.slice(idx + quote.length));
};
// The three slots reflect a reviewer's selection, never a ranking.
function syncSlots() {
  const choices = new Set(rows.map((p) => p.candidate));
  columnIds = [...new Set([...columnIds.filter((id) => choices.has(id)), ...choices])].slice(0, 3);
  if (single && !columnIds.includes(active)) columnIds[columnIds.length - 1] = active;
  if (!keys(job).includes(requirement)) requirement = f.skill || job.required[0];
}
function candidatePicker(id, slot) {
  const choices = Object.fromEntries(rows.map((p) => [p.candidate, p.candidate + " · " + p.title]));
  return `<label class="resume-picker"><span>${slot === "one" ? "切换简历" : "更换简历"}</span>
    <select data-slot="${slot}">${options(choices, id, true)}</select></label>`;
}
// Only emphasize literal words in a returned quotation. The API assigns the
// status, selects the passage and determines the question for this revision.
function highlighted(text) {
  const cues = /(协助|独立维护|独立|负责|参与|配合|帮助|\b(?:helped|independently|handled|assisted|supported|participated)\b)/gi;
  const parts = text.split(cues).map((chunk, i) => i % 2 ? `<mark>${h(chunk)}</mark>` : h(chunk));
  return `<span translate="no">“${parts.join("")}”</span>`;
}
function checklist() {
  const items = keys(job).map((key, i) => {
    const type = job.required.includes(key) ? "核心要求" : "加分项";
    return `<button data-act="requirement" data-id="${h(key)}" aria-pressed="${key === requirement}">
      <span class="index">E${i + 1}</span><span><small>${type}</small>${h(D.skills[key].name)}</span></button>`;
  });
  return `<div class="requirements" role="group" aria-label="岗位要求">${items.join("")}</div>`;
}
function comparisonColumn(id, i) {
  const p = rows.find((row) => row.candidate === id);
  const item = p.items.find((x) => x.key === requirement);
  const citation = item.quote
    ? btn("cite", highlighted(item.quote), item.id, "passage")
    : `<div class="absent">未找到可引用的原句</div>`;
  return `<article class="folio" data-resume="${h(id)}">
    <div class="document-title">${candidatePicker(id, i)}${p.status === "pending" ? "" : status(p)}</div>
    <div class="citation">${citation}</div>
    <div class="finding"><div class="row">${state(item)}${item.revised ? tag("人工修订") : ""}</div>
      <p>${verbatim(item.explanation)}</p></div>
    <div class="interview"><strong>${icon("ask")}面试追问</strong><p>${h(item.question)}</p></div>
    <div class="folio-actions">${btn("open", "完整简历 " + icon("arrow"), id, "link")}
      ${btn("draft", icon("text") + "生成推荐理由", "brief", "primary")}</div>
  </article>`;
}
function matchView() {
  if (!pair) return empty("无匹配记录", btn("reset", "重置条件", "", "link"));
  syncSlots();
  if (single) return singleView();
  const limited = Object.values(f).some(Boolean);
  return `${checklist()}
    <div class="compare-title row"><h2>简历对照</h2>
      <small>点引文查看上下文</small>
      <div class="row end">${limited ? btn("reset", "重置条件", "", "link") : ""}
      ${btn("pool", "筛选简历" + " · " + rows.length, "", "link")}</div>
    </div>
    <div class="documents" style="--columns:${columnIds.length}">${columnIds.map(comparisonColumn).join("")}</div>
    <div class="disclosure">默认按导入顺序展示。证据状态仅描述简历内容，招聘决定由人工作出。</div>`;
}
function singleView() {
  const bar = `<div class="record-tools row">${btn("back", "← 返回对照", "", "link")}
    ${candidatePicker(pair.candidate, "one")}${btn("go", "筛选简历", "inbox", "link")}</div>`;
  const title = `<span class="code">${resume.id}</span>${verbatim(resume.title)} ${status(pair)}`;
  const items = pair.items
    .map(
      (x) =>
        `<div class="evidence"><div><div class="eyebrow">${x.id}　${x.required ? "核心要求" : "加分项"} ${x.revised ? "· 人工修订" : ""}</div><h3>${h(x.name)}</h3>${state(x)}</div><div>${x.quote ? btn("cite", "“" + verbatim(x.quote) + "”", x.id, "quote") : ""}<p>${verbatim(x.explanation)}</p><details><summary>面试追问</summary><p>${h(x.question)}</p></details></div></div>`,
    )
    .join("");
  const main = card(
    title,
    btn("compare", "切换岗位查看 " + icon("arrow"), "", "link"),
    `<div class="excerpt"><div class="row"><small>简历原文</small>${btn("copyResume", "另存为新简历", "", "link end")}</div><p>${verbatim(resume.text)}</p></div>
 <div class="row bar"><h2>岗位证据</h2><div class="row end">${btn("review", "人工复核")}${btn("draft", icon("text") + "生成推荐理由", "brief", "primary")}</div></div>
 ${items}${pair.rev ? `<div class="pad"><small>复核备注 · 第 ${pair.rev} 版</small><p>${verbatim(pair.note)}</p></div>` : ""}
 <div class="foot">点击引文定位原句。未提及表示材料不足，需向本人核实。</div>`,
    "detail",
  );
  return bar + main;
}
function inboxView() {
  const groups = [
    ["", "全部简历"],
    ["open", "核心待核实"],
    ["all", "核心均有证据"],
  ];
  return card(
    `履历证据表 <small>${rows.length} / ${D.resumes.length}</small>`,
    exportLink(),
    `<div class="row pad between"><div class="seg">${groups.map(([id, label]) => btn("core", label, id, f.core === id ? "selected" : "")).join("")}</div>${searchBox()}</div>` +
      table(
        [
          "编号与经历",
          ...keys(job).map(
            (k) => h(D.skills[k].name) + `<small>${job.required.includes(k) ? "核心" : "加分"}</small>`,
          ),
          "复核状态",
          "",
        ],
        rows.map((p) => [
          candidate(p),
          ...p.items.map((x) => state(x)),
          status(p),
          btn("open", "查看证据", p.candidate, "link"),
        ]),
      ) +
      '<div class="foot">按导入顺序展示。筛选只改变当前视图，不会移除简历。选择岗位要求和证据状态可组合筛选。</div>',
  );
}
function jobsView() {
  return card(
    "岗位库",
    "<small>可复制现有 JD 调整要求</small>",
    D.jobs.length
      ? table(
          ["岗位", "核心要求", "加分项", "操作"],
          D.jobs.map((j) => [
            btn("jd", verbatim(j.title), j.id, "link"),
            j.required.map((k) => h(D.skills[k].name)).join(Lang.en ? ", " : "、"),
            j.preferred.map((k) => h(D.skills[k].name)).join(Lang.en ? ", " : "、") || "—",
            `<div class="row">${btn("switch", "进入匹配", j.id, "link")}${btn("job", "复制 JD", j.id, "link")}</div>`,
          ]),
        )
      : empty("请先建立第一份岗位说明。", btn("job", "新建岗位", "", "primary")),
  );
}
function historyView() {
  const logs = D.matches
    .flatMap((p) => p.history.map((v) => ({ ...v, p })))
    .sort((a, b) => b.at.localeCompare(a.at) || b.rev - a.rev);
  return card(
    "岗位复核记录",
    "<small>按保存时间展示</small>",
    logs.length
      ? table(
          ["履历", "版本", "状态", "修订项", "说明", "更新时间", ""],
          logs.map((v) => [
            candidate(v.p),
            "V" + v.rev,
            status(v),
            Object.keys(v.corrections)
              .map((k) => h(D.skills[k].name))
              .join(Lang.en ? ", " : "、") || "—",
            verbatim(v.note),
            dateTime(v.at),
            btn("audit", "查看记录", v.p.candidate + "-" + v.rev, "link"),
          ]),
        )
      : empty(
          "该岗位还没有复核记录。请在岗位匹配中核查引文、填写说明并保存。",
          btn("go", "查看岗位匹配", "match"),
        ),
  );
}
function guide() {
  return card(
    "三分钟试用",
    "",
    `<div class="pad guide">
 <h3>01　按证据筛选</h3><p>选择运营分析实习生，在「简历筛选」将要求设为「独立维护 SQL 周报」，再看「待核实」。按编号查看 C01 和 C03，比较工具未说明与协助他人维护的区别。</p>
 <h3>02　生成有出处的推荐理由</h3><p>打开「岗位匹配」中的 C01。点击原句定位证据，再生成用人经理版或面试提纲。C02 能提供三个工作实例。缺失的说明应向本人核实。</p>
 <h3>03　测试一次改动</h3><p>在 C01 上点「另存为新简历」，把第一句换成「独立维护门店 SQL 周报，按门店汇总销量。」保存后比较变化。复制岗位也可试验新要求，原有复核历史保留。</p>
 <h3>04　复核与纠错</h3><p>人工核对每一项。若系统提取错了，可以更换原文引句和证据状态，说明依据后保存。重新生成会采用最新复核。点击「复核记录」可查看各版调整。</p>
 <h3>使用范围</h3><p>匹配仅覆盖能力库中经确认的要求。多语言规则可能误读语境。按导入顺序列示，不提供人员评分或录用结论。导入前去除真实姓名、联系方式等个人信息，仅使用虚构或经授权的脱敏资料。数据库以明文保存在本机。</p>
 <p>${D.model ? "可选本机模型只编排证据顺序和追问角度，默认关闭。" : "默认使用本机规则生成，所有步骤离线运行。"}</p>${btn("go", "进入简历筛选", "inbox", "primary")}</div>`,
  );
}
