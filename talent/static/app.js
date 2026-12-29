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
  match: "M3 4h18v16H3zM9 4v16m4-11h5m-5 4h3",
  inbox: "M3 5h18M3 12h10M3 19h6m7-4 2 2 4-5",
  jobs: "M3 7h18v13H3zM8 7V4h8v3M3 12q9 4 18 0m-9 0v3",
  history: "M4 5v5h5M4 10a8.5 8.5 0 1 1 1 7M12 7v5l3 2",
  info: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 11v6m0-10v.6",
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
  inbox: ["简历筛选", "Resume pool"],
  match: ["岗位匹配", "Evidence review"],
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
  scrollYList = 0;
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
    .map(
      ([k, [title, subtitle]]) =>
        `${k === "inbox" ? "<small>招聘流程</small>" : k === "jobs" ? "<small>设置</small>" : ""}<button data-act="go" data-id="${k}" ${k === tab ? 'aria-current="page"' : ""}>${icon(k)}<span>${title}<small>${subtitle}</small></span></button>`,
    )
    .join("");
  $("#source").innerHTML =
    `<strong>本机工作区</strong><small>${D.jobs.length} 个岗位　${D.resumes.length} 份简历</small>`;
  $("#heading").innerHTML =
    `<div><small>人才招聘　 /　 ${tabs[tab][1]}</small><h1>${tabs[tab][0]}</h1></div><div class="row">${tag([...D.jobs, ...D.resumes].some((x) => !x.demo) ? "本机数据" : "模拟数据", "border")}${action()}</div>`;
  const scopeOn = job && !["jobs", "info"].includes(tab),
    useFilter = tab === "inbox" || tab === "match";
  $("#filters").innerHTML = !scopeOn
    ? ""
    : `<div class="filters">${select("job", "当前岗位", toMap(D.jobs, "id", "title"), job.id)}${useFilter ? select("skill", "岗位要求", { "": "全部要求", ...Object.fromEntries(keys(job).map((k) => [k, D.skills[k].name])) }, f.skill) + select("state", "证据状态", { "": "全部状态", ...D.states }, f.state) + select("status", "复核", { "": "全部", ...D.statuses }, f.status) + btn("reset", "重置", "", "link") : ""}${btn("jd", "查看 JD", job.id, "link end")}</div>`;
  let view;
  if (!scopeOn) view = tab === "info" ? guide() : jobsView();
  else if (!D.resumes.length) view = empty("当前还没有简历。", btn("resume", "导入简历"));
  else view = { match: matchView, inbox: inboxView, history: historyView }[tab]();
  $("#view").innerHTML = view;
  if ($(".pool")) $(".pool").scrollTop = scrollYList;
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
function matchView() {
  const pool = card(
    `简历列表 <small>${rows.length} / ${D.resumes.length}</small>`,
    btn("go", "筛选", "inbox", "link"),
    `<div class="pad compact">${searchBox()}</div><div class="pool">${rows.map((p) => `<button data-act="open" data-id="${h(p.candidate)}" ${active === p.candidate ? 'aria-current="true"' : ""}><div>${p.candidate}${status(p)}</div><strong>${verbatim(p.title)}</strong></button>`).join("") || empty("无匹配记录", btn("reset", "重置条件", "", "link"))}</div>`,
    "left",
  );
  if (!pair) return `<div class="split">${pool}${empty("换一个条件查看履历。")}</div>`;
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
  return `<div class="split">${pool}${main}</div>`;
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
