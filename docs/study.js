"use strict";

// Static replay. Scores describe evidence decisions and generated text, never people.
const el = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const zh = params.get("lang") === "zh";
const lang = zh ? "zh" : "en";
const t = (en, cn) => zh ? cn : en;
const esc = value => String(value ?? "").replace(/[&<>"']/g, ch =>
  ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"})[ch]);
const groups = {
  screen: t("Résumé screening", "简历筛选"),
  match: t("Role matching", "岗位匹配"),
  reason: t("Recommendation drafts", "推荐理由生成")
};
const labels = {
  correct: t("Correct", "判断正确"),
  missed: t("Missed evidence", "漏判证据"),
  overclaim: t("Overclaim", "过度认定"),
  invalid: t("Invalid format", "格式无效"),
  pass: t("Passed", "通过"),
  review: t("Needs revision", "待修订")
};
const meanings = {
  SUPPORTED: t("Direct evidence", "直接证据"),
  VERIFY: t("Needs verification", "待核实")
};
const criteria = r => t(r.criteria_en, r.criteria);
const resume = r => t(r.resume_en, r.resume);
const role = r => t(r.role_en, r.role);
const rule = r => t(r.rule_en, r.rule);
const output = r => r.output === "" ? t("(empty)", "（空输出）") : r.output;
const statusTag = r => `<strong class="tag ${esc(r.status)}">${labels[r.status]}</strong>`;
let group = Object.hasOwn(groups, params.get("group")) ? params.get("group") : "screen";
const requested = params.get("result") || "all";
let result = requested.replace(/^(engine|reverse)_/, "");
let mode = requested.match(/^(engine|reverse)_/)?.[1] || "primary";
let cases, byId, current, instructions, reversed;
const variants = {
  primary: t("Qwen · Primary", "Qwen 主测"),
  reverse: t("Qwen · Reworded", "Qwen 改写复测"),
  engine: t("Original rules", "原版规则")
};
const skillNames = {
  sql_weekly: "Weekly SQL reporting", order_check: "Investigate order anomalies",
  catalog: "Product listings", promotion: "Campaign execution", inventory: "Inventory tracking",
  sourcing: "Candidate sourcing", interview_ops: "Interview scheduling", recruiting_data: "Recruiting analytics",
  requirements: "Product requirements", metric_design: "Metric definitions", dashboard: "Dashboard delivery",
  sql: "SQL queries", funnel: "Funnel analysis", experiment: "A/B testing"
};
const states = {direct: t("Direct", "直接证据"), partial: t("Partial", "待核实"), missing: t("Missing", "未提及")};
const selected = r => mode === "primary" ? r : r[mode];
const rowLabel = r => labels[selected(r).status];
const firstCase = {screen: "S08", match: "M07", reason: "G12"};

function outcomes() {
  const common = {all: t("All", "全部"), passed: t("Passed", "通过")};
  return group === "reason"
    ? {...common, failed: labels.review, inexact: t("Quote check failed", "引文栏未通过"),
      unsupported: t("Claim issue", "理由未通过"), followup: t("Follow-up issue", "追问未通过")}
    : {...common, missed: labels.missed, overclaim: labels.overclaim, invalid: labels.invalid};
}

function matches(row, key = result) {
  if (row.group !== group) return false;
  const reply = selected(row);
  switch (key) {
    case "passed": return reply.passed;
    case "failed": return !reply.passed;
    case "inexact": return !row.exact;
    case "unsupported": return !row.review.supported;
    case "followup": return !row.review.followup;
    default: return key === "all" || reply.status === key;
  }
}

function link(row, language = lang) {
  const query = new URLSearchParams({lang: language, group: row?.group || group});
  const filter = row && !matches(row) ? "all" : result;
  if (mode !== "primary") query.set("result", mode + "_" + filter);
  else if (filter !== "all") query.set("result", filter);
  return "?" + query + (row ? "#" + encodeURIComponent(row.id) : "");
}

function intro(model) {
  document.documentElement.lang = zh ? "zh-CN" : "en";
  document.title = "Talent Match · " + t("Qwen replay", "Qwen 评测回放");
  el("brand").href = el("demo").href = "../?lang=" + lang;
  el("demo").textContent = t("Demo", "工作台");
  el("report").textContent = t("Report ↗", "报告 ↗");
  if (zh) el("report").href += "#中文";
  el("language").textContent = t("中文", "EN");
  el("language").lang = zh ? "en" : "zh";
  el("picker").setAttribute("aria-label", t("Select case", "选择案例"));
  el("groups").setAttribute("aria-label", t("Passed by task", "各项通过数"));
  el("filters").setAttribute("aria-label", t("Filter by outcome", "按结果筛选"));
  el("intro").innerHTML = `
    <h1>${t("What does the résumé actually support?", "简历原文能支持哪些推荐理由？")}</h1>
    <p>${esc(model)} · ${t("Local run on fictional résumés in Chinese. English translations are for reference. Scores show primary passes for each task.",
      "本机实测回放，使用虚构简历和中文提问。各组分别统计主测通过数，不给候选人打分。")}
      <a href="https://github.com/Rita020903/Talent-Match/blob/main/docs/product-evaluation.md${zh ? '#中文' : ''}">${t("Compare the revised app", "对比修订后的工作台")}</a> · <a href="qwen-local.json">${t("Raw JSON", "原始记录")}</a></p>`;
}

function filters() {
  el("groups").innerHTML = Object.entries(groups).map(([key, name]) => {
    const groupRows = cases.filter(r => r.group === key);
    const passed = groupRows.filter(r => r.passed).length;
    return `<button data-group="${key}" aria-pressed="${group === key}">${name}<b>${passed}<small> / ${groupRows.length}</small></b></button>`;
  }).join("");
  const rows = cases.filter(r => r.group === group);
  const buttons = outcomes();
  if (group !== "reason" && result === "failed") buttons.failed = t("Failed", "未通过");
  const method = group === "reason" ? "" :
    `<select id="method" aria-label="${t("Filter by method", "选择对照方式")}">
      ${Object.entries(variants).map(([key, label]) =>
        `<option value="${key}" ${key === mode ? "selected" : ""}>${label}</option>`).join("")}
    </select>`;
  el("filters").innerHTML = method + Object.entries(buttons).map(([key, name]) => {
    const count = rows.filter(r => matches(r, key)).length;
    if (key === "invalid" && !count && result !== "invalid") return "";
    const target = key === "missed" ? "SUPPORTED" : key === "overclaim" ? "VERIFY" : "";
    const denominator = target ? "/" + rows.filter(r => r.expected === target).length : "";
    return `<button data-result="${key}" aria-pressed="${key === result}">${name} <b>${count}${denominator}</b></button>`;
  }).join("");
  if (group === "reason") {
    const n = rows.length;
    const exact = rows.filter(r => r.exact).length;
    const claims = rows.filter(r => r.review.supported).length;
    const questions = rows.filter(r => r.review.followup).length;
    el("guide").textContent = t(
      `Exact quote in the required field ${exact}/${n}. Supported claim ${claims}/${n}. At least one useful question ${questions}/${n}. Source wording may appear elsewhere. AI-assisted review checked meaning. All three checks must pass.`,
      `指定引文栏逐字引用 ${exact}/${n}，理由有据 ${claims}/${n}，至少一个有效追问 ${questions}/${n}。其他位置仍可能沿用原文。语义由 AI 辅助复核，三项须同时通过。`);
  } else {
    const pairs = rows.filter(r => r.pair && r.id < r.pair);
    const both = pairs.filter(r => r.passed && byId.get(r.pair).passed).length;
    const scope = group === "screen" ? t("Check one requirement.", "只核对一条要求。") :
      t("Check all mandatory requirements. Bonuses are optional.", "只核对全部必备条件，加分项可选。");
    const positives = rows.filter(r => r.output.trim().toUpperCase() === "SUPPORTED").length;
    const engine = rows.filter(r => r.engine.passed).length;
    const reverse = rows.filter(r => r.reverse.passed).length;
    const constant = positives === rows.length
      ? t("The primary run always answered SUPPORTED. ", "主测每题都答 SUPPORTED。") : "";
    el("guide").textContent = scope + " " + constant + (pairs.length ? t(
      `Both answers passed in ${both}/${pairs.length} primary pairs. `, `主测 ${pairs.length} 对中 ${both} 对两题都答对。`) : "") + t(
      `Reworded prompts passed ${reverse}/${rows.length} and the original rules passed ${engine}/${rows.length}. VERIFY means ask a question, never reject.`,
      `改写复测通过 ${reverse}/${rows.length}，原版规则映射通过 ${engine}/${rows.length}。「待核实」需要追问，不能用来淘汰候选人。`);
  }
}

// Highlight a changed clause only when a complete sentence is shared by the two versions.
function excerpt(row, other) {
  const a = resume(row), b = other && resume(other);
  if (b) {
    let i = 0;
    while (i < a.length && a[i] === b[i]) i++;
    const prefix = a.slice(0, i);
    const stop = Math.max(prefix.lastIndexOf("。"), prefix.lastIndexOf(". "));
    if (stop >= 0 && stop + 1 < a.length) {
      return esc(a.slice(0, stop + 1)) + "<mark>" + esc(a.slice(stop + 1)) + "</mark>";
    }
  }
  return esc(a);
}

function highlighted(text, quote) {
  const start = quote ? text.indexOf(quote) : -1;
  if (start < 0) return esc(text);
  return esc(text.slice(0, start)) + "<mark>" + esc(quote) + "</mark>" + esc(text.slice(start + quote.length));
}

function pair(row, other) {
  if (!other) return "";
  return `<section class="pair">
    <div class="pair-heading">
      <a href="${esc(link(other))}" data-case="${esc(other.id)}">${t("Compare", "对照")} ${esc(other.id)} ↗</a>
      ${t("Same role, different evidence", "同一岗位，另一份证据")} ${statusTag(selected(other))}
    </div>
    <p>${excerpt(other, row)}</p>
    <div class="foot">
      <span>${t("Reference", "参考判断")} <b>${esc(other.expected)}</b></span>
      <span>${variants[mode]} <b>${esc(output(selected(other)))}</b></span>
    </div>
  </section>`;
}

function responsePanel(key, reply) {
  return `<div class="answer ${key === mode ? "active" : ""}">
    <h3>${variants[key]}</h3>
    <code class="${reply.status === "invalid" ? "long" : ""}">${esc(output(reply))}</code>
    ${statusTag(reply)}
  </div>`;
}

function decisions(row) {
  const skills = row.engine.items.map(item => {
    const name = zh ? item.name : skillNames[item.key] || item.key;
    const grade = states[item.state] || item.state;
    return `<span>${esc(name)} · <b>${esc(grade)}</b></span>`;
  }).join("");
  return `
    <div class="answers">
      <div class="answer">
        <h3>${t("Reference", "参考判断")}</h3>
        <code>${esc(row.expected)}</code>
        <small>${meanings[row.expected]}</small>
      </div>
      ${responsePanel("primary", row)}
      ${responsePanel("reverse", row.reverse)}
      ${responsePanel("engine", row.engine)}
    </div>
    <div class="result">
      <h3>${t("Evidence check", "核对依据")}</h3>
      <p>${esc(rule(row))}</p>
      <div class="skills"><strong>${t("Original rules", "原版规则逐项核对")}</strong>${skills}</div>
      <p class="note">${t("The exploratory retest puts VERIFY first and rephrases the instructions. For comparison, the rule check shows SUPPORTED only when every tested requirement has direct evidence.",
        "探索性复测先写 VERIFY，并改写标签说明。本次对照将规则逐项核对的结果映射为一个代号，所有待查要求都有直接证据才记为 SUPPORTED。")}</p>
    </div>
    ${pair(row, byId.get(row.pair))}`;
}

function draft(row) {
  const tests = [
    [t("Exact quote in field", "引文栏逐字引用"), row.exact],
    [t("Claim supported", "理由有据"), row.review.supported],
    [t("Useful follow-up", "有效追问"), row.review.followup]
  ];
  const chips = tests.map(([name, ok]) => `<div>${name}
    <strong class="tag ${ok ? "pass" : "review"}">${ok ? t("Yes", "是") : t("No", "否")}</strong>
  </div>`).join("");
  return `<h3>${t("Qwen’s draft · Original Chinese", "Qwen 推荐稿原文")}</h3>
    <pre lang="zh-CN">${highlighted(output(row), row.quote)}</pre>
    <div class="checks">${chips}</div>
    <div class="verdict">${statusTag(row)}<h3>${t("AI-assisted review", "AI 辅助复核")}</h3></div>
    <p>${esc(t(row.review.note_en, row.review.note))}</p>
    <p class="note">${esc(rule(row))}</p>`;
}

function detail(row, rows) {
  const index = rows.indexOf(row);
  const generation = row.group === "reason";
  const sample = /^C\d+$/.test(row.sample) ? " · " + esc(row.sample) : "";
  const source = generation
    ? (zh ? "" : `<p class="note">${esc(resume(row))}</p>`)
    : "";
  const title = generation ? t("Original résumé · Chinese", "简历原文") : t("Résumé excerpt", "简历摘录");
  el("detail").innerHTML = `
    <div class="meta">
      <span><b>${esc(row.id)}</b> · ${esc(row.job)}${sample}</span>
      <div class="pager">
        <button data-step="-1" aria-label="${t("Previous case", "上一题")}" ${index === 0 ? "disabled" : ""}>←</button>
        <span>${index+1}/${rows.length}</span>
        <button data-step="1" aria-label="${t("Next case", "下一题")}" ${index === rows.length-1 ? "disabled" : ""}>→</button>
      </div>
    </div>
    <h2 aria-live="polite" aria-atomic="true">${esc(role(row))}</h2>
    <p>${esc(criteria(row))}</p>
    <section class="passage">
      <h3>${title}</h3>
      <blockquote lang="${generation || zh ? "zh-CN" : "en"}">${generation
        ? highlighted(row.resume, row.quote)
        : excerpt(row, byId.get(row.pair))}</blockquote>${source}
    </section>
    ${generation ? draft(row) : decisions(row)}
    <details>
      <summary>${t("Original instructions and question", "查看原始指令与题目")}</summary>
      <h3>${t("Instructions", "系统指令")}</h3><pre lang="zh-CN">${esc(instructions[row.group])}</pre>
      ${reversed?.[row.group] ? `<h3>${variants.reverse}</h3><pre lang="zh-CN">${esc(reversed[row.group])}</pre>` : ""}
      <h3>${t("Inputs", "题目材料")}</h3><pre lang="zh-CN">岗位：${esc(row.role)}\n要求：${esc(row.criteria)}\n简历：${esc(row.resume)}\n${esc(row.question)}</pre>
      ${zh ? "" : `<p class="note">${esc(row.en)}</p>`}
    </details>`;
}

function render(id) {
  const rows = cases.filter(r => matches(r));
  current = rows.find(r => r.id === id) || rows.find(r => r.id === firstCase[group])
    || rows.find(r => selected(r).status === "missed") || rows.find(r => !selected(r).passed) || rows[0];
  history.replaceState(null, "", link(current));
  el("language").href = link(current, zh ? "en" : "zh");
  const rail = el("rail"), picker = el("picker");
  rail.hidden = picker.hidden = !current;
  el("detail").classList.toggle("empty", !current);
  if (!current) {
    const message = mode === "primary" && result === "missed" && cases.filter(r => r.group === group)
      .every(r => r.output.trim().toUpperCase() === "SUPPORTED")
      ? t("Qwen missed no supported examples because it called every case SUPPORTED. Check the overclaims.",
        "主测对每一题都答 SUPPORTED，所以没有漏判。可查看「过度认定」。")
      : t("No matching cases in this group.", "本组没有符合条件的案例。");
    el("detail").innerHTML = `<p>${message}</p>
      <button data-result="all">${t("Show whole group", "查看本组全部案例")}</button>`;
    return;
  }
  rail.innerHTML = rows.map(r => `
    <a class="row" data-case="${esc(r.id)}" href="${esc(link(r))}" aria-current="${r === current}">
      <div><b>${esc(r.id)} · ${esc(r.job)}</b><strong class="tag ${esc(selected(r).status)}">${rowLabel(r)}</strong></div>
      <span>${esc(resume(r))}</span>
    </a>`).join("");
  picker.innerHTML = rows.map(r =>
    `<option value="${esc(r.id)}">${esc(r.id)} · ${rowLabel(r)} · ${esc(resume(r))}</option>`
  ).join("");
  picker.value = current.id;
  const active = rail.querySelector('[aria-current="true"]');
  const offset = active.getBoundingClientRect().top - rail.getBoundingClientRect().top;
  if (offset < 0 || offset + active.offsetHeight > rail.clientHeight) {
    rail.scrollTop += offset - (rail.clientHeight - active.offsetHeight) / 2;
  }
  detail(current, rows);
}

function visit(id) {
  const row = byId.get(id);
  if (row) group = row.group;
  if (group === "reason") {
    mode = "primary";
    if (result === "review") result = "failed";
  }
  if (!Object.hasOwn(outcomes(), result) && result !== "failed") result = "all";
  if (row && !matches(row)) result = "all";
  filters();
  render(id);
}

function bindEvents() {
  window.addEventListener("hashchange", () => visit(location.hash.slice(1)));
  el("picker").addEventListener("change", event => render(event.target.value));
  el("filters").addEventListener("change", event => {
    if (event.target.id !== "method") return;
    mode = event.target.value;
    if (!cases.some(r => matches(r))) result = "all";
    filters();
    render(current?.id);
    el("method").focus({preventScroll:true});
  });
  el("review").addEventListener("click", event => {
    const target = event.target.closest("button, [data-case]");
    if (!target || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const data = target.dataset;
    if (data.case) {
      event.preventDefault();
      const fromPair = target.closest(".pair");
      visit(data.case);
      if (fromPair) {
        el("detail").querySelector("[data-case]")?.focus({preventScroll:true});
        if (el("detail").getBoundingClientRect().top < 0) el("detail").scrollIntoView({block:"start"});
      } else {
        el("rail").querySelector('[aria-current="true"]').focus({preventScroll:true});
      }
    } else if (data.step) {
      const rows = cases.filter(r => matches(r));
      const next = rows[rows.indexOf(current) + Number(data.step)];
      if (next) render(next.id);
      const pager = el("detail");
      (pager.querySelector(`[data-step="${data.step}"]:enabled`) || pager.querySelector("[data-step]:enabled"))?.focus({preventScroll:true});
    } else if (data.group || data.result) {
      if (data.group) {
        group = data.group;
        mode = "primary";
      }
      result = data.result || "all";
      filters();
      render(current?.id);
      el(data.group ? "groups" : "filters").querySelector('[aria-pressed="true"]')?.focus({preventScroll:true});
    }
  });
}

async function loadReplay() {
  try {
    const response = await fetch("./qwen-local.json");
    if (!response.ok) throw Error(response.status);
    const data = await response.json();
    cases = data.cases;
    byId = new Map(cases.map(row => [row.id, row]));
    instructions = data.protocol.system;
    reversed = data.controls.protocol.system;
    if (!cases.length || !cases.every(r => Object.hasOwn(groups, r.group) && Object.hasOwn(labels, r.status) &&
        Object.hasOwn(instructions, r.group))) throw Error("Invalid replay");
    intro(data.model);
    el("review").hidden = false;
    visit(location.hash.slice(1));
    bindEvents();
  } catch (error) {
    console.error(error);
    el("review").hidden = true;
    el("intro").textContent = t("Could not read the replay. Use HTTP or open the report above.",
      "无法读取评测，请通过 HTTP 打开，或查看上方报告。");
  }
}
loadReplay();
