"use strict";
const panel = $("#panel"),
  sourcePanel = $("#sourcePanel");
let timer,
  serial = 0,
  currentDraft;
function say(text) {
  const toast = $("#toast");
  const parent = [sourcePanel, panel].find((el) => el.open) || document.body;
  parent.append(toast);
  toast.textContent = text;
  toast.hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => {
    toast.hidden = true;
  }, 4700);
}
function error(e) {
  say(e.message || "请检查本机服务。");
}
function modal(title, sub, content, el = panel) {
  if (el.contains($("#toast"))) document.body.append($("#toast"));
  el.innerHTML = `<div class="modalTitle"><div><small>${sub instanceof Array ? sub.join("") : h(sub)}</small><h2>${title instanceof Array ? title.join("") : h(title)}</h2></div><button aria-label="关闭" data-act="close">${icon("close")}</button></div><div class="body">${content}</div>`;
  if (!el.open) el.showModal();
  el.scrollTop = 0;
}
for (const el of [panel, sourcePanel])
  el.addEventListener("close", () => {
    if (!el.open && el.contains($("#toast"))) {
      $("#toast").hidden = true;
      document.body.append($("#toast"));
    }
  });
async function api(path, data) {
  const res = await fetch(
    "/api/" + path,
    data
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-Talent": "1" },
          body: JSON.stringify({ ...data, lang: locale() }),
        }
      : {},
  );
  const value = await res.json();
  if (!res.ok) throw new Error(value.error || "请求未完成。");
  return value;
}
async function load(j = D?.job || "", c = active) {
  const id = ++serial,
    value = await api("view?" + new URLSearchParams({ job: j, candidate: c, lang: locale() }));
  if (id !== serial) return;
  active = value.candidate;
  D = value;
  draw();
}
function go(next, clear = false) {
  if (panel.open) panel.close();
  if (clear || ["history", "jobs", "info"].includes(next)) f = defaults();
  if (next === "match" && tab === "inbox") {
    requirement = f.skill || requirement;
    if (Object.values(f).some(Boolean)) columnIds = [];
  }
  single = false;
  tab = next;
  draw();
  window.scrollTo(0, 0);
}
async function switchTo(j, c = active, record = true) {
  if (panel.open) panel.close();
  f = defaults();
  tab = "match";
  if (j !== D.job) requirement = "";
  single = record;
  await load(j, c);
  window.scrollTo(0, 0);
}
const sourceText = (r, q = "") => `<div class="raw" translate="no">${mark(r.text, q)}${r.alternate ? "<hr>" + mark(r.alternate,q) : ""}</div>`;
function cite(id) {
  const item = pair.items.find((x) => x.id === id);
  modal(
    id + " · " + item.name,
    [resume.id + "　 /　 ", verbatim(resume.title)],
    `<div class="row">${state(item)}${item.revised ? tag("人工修订") : ""}</div><h3>原始履历</h3>${sourceText(resume, item.quote)}<p>${verbatim(item.explanation)}</p><h3>建议追问</h3><p>${h(item.question)}</p>`,
    sourcePanel,
  );
}
function jd(id) {
  const j = jobOf(id);
  modal(
    [verbatim(j.title)],
    j.id + "　 /　 岗位说明",
    sourceText(j) +
      `<h3>已确认要求</h3>${keys(j)
        .map(
          (k) =>
            `<div class="line">${tag(j.required.includes(k) ? "核心" : "加分")} <strong>${h(D.skills[k].name)}</strong><p>${h(D.skills[k].question)}</p></div>`,
        )
        .join(
          "",
        )}<div class="row space">${btn("switch", "进入匹配", id, "primary")}${btn("job", "复制并编辑", id)}</div>`,
  );
}
async function compare() {
  if (active !== D.candidate) await load(D.job, active);
  modal(
    "同一份履历 · 不同岗位",
    [resume.id + "　 /　 ", verbatim(resume.title)],
    sourceText(resume) +
      D.other
        .map(
          (p) =>
            `<div class="line"><div class="row"><h3>${verbatim(jobOf(p.job).title)}</h3>${btn("switch", p.job === job.id ? "当前岗位" : "查看此岗位", p.job, "link end")}</div>${p.items.map((item) => `<div class="row between">${h(item.name)}${state(item)}</div>`).join("")}</div>`,
        )
        .join(""),
  );
}
function jobForm(id) {
  const j = jobOf(id);
  modal(
    j ? "复制岗位" : "新建岗位",
    "岗位管理　 /　 确认 JD",
    `<form id="jobForm" class="form">
 <label>岗位名称<input required name="title" maxlength="64" placeholder="例如 运营分析实习生" value="${h(j?.title)}"></label>
 <label>岗位说明<textarea name="text" rows="6" maxlength="12000" required placeholder="粘贴职责任务与岗位要求，例如独立维护 SQL 周报，排查订单异常。">${h(j?.text)}</textarea></label>
 <div class="row">${btn("extract", "提取岗位要求")}<small id="extracted">识别后请核对职责范围，再区分核心与加分。</small></div>
 <details class="about" open><summary>能力清单 · 至少一项核心，最多十项</summary>
 <div class="skillset">${Object.entries(D.skills)
   .map(
     ([k, s]) =>
       `<label>${h(s.name)}<select data-skill="${h(k)}" name="${h(k)}">${options({ "": "不使用", required: "核心", preferred: "加分" }, j?.required.includes(k) ? "required" : j?.preferred.includes(k) ? "preferred" : "")}</select></label>`,
   )
   .join("")}</div></details>
 <div class="row save"><button class="primary">保存岗位并匹配</button>${btn("close", "取消")}</div></form>`,
  );
}
async function extract() {
  const form = $("#jobForm");
  const result = await api("extract", { text: form.elements.text.value });
  const selected = new Set(result.keys);
  for (const el of form.querySelectorAll("[data-skill]")) {
    el.value = selected.has(el.dataset.skill) ? el.value || "required" : "";
  }
  form.querySelector("#extracted").textContent = `找到 ${selected.size} 项，请检查核心与加分设置。`;
}
function importForm(copy) {
  modal(
    copy ? "另存为新简历" : "导入简历",
    "简历库　 /　 匿名工作经历",
    `<p class="hint">请用虚构或经授权、已脱敏的工作经历。勿填姓名、联系方式或敏感个人信息。相同正文只保存一次。</p>
 ${!copy && job?.id === "J01" ? btn("ownershipCase", "试用分工示例", "", "link") : ""}
 ${!copy && job?.id === "J02" ? btn("warehouseCase", "试用仓库分工示例", "", "link") : ""}
 <form id="resumeForm" class="form"><label>履历标题<input name="title" value="${copy ? h(resume.title) : ""}" required maxlength="64" placeholder="例如 零售运营 · 活动策划"></label>
 <label>履历正文<textarea name="text" required maxlength="12000" rows="8" placeholder="粘贴项目、任务和成果。">${copy ? h(resume.text) : ""}</textarea></label>
 <label class="file">或读取 TXT 文件<input type="file" id="txt" accept="text/plain,.txt"></label>
 <div class="row"><button class="primary">保存简历并匹配</button>${btn("close", "取消")}</div></form>
 <details class="line" ${copy ? "" : "open"}><summary>批量导入 CSV</summary><form id="csvForm" class="form"><p>UTF-8 编码，保留 title、text 两列，每次最多 100 份。任一行校验失败则整批不写入。</p>
 <input type="file" name="file" required aria-label="选择 CSV" accept=".csv,text/csv"><div class="row"><button>导入表格</button><a href="/api/export?kind=template&lang=${locale()}">下载 CSV 模板</a></div></form></details>`,
  );
}
function reviewForm() {
  modal(
    "人工复核",
    [verbatim(job.title),"　 /　 " + resume.id + "　 /　 当前版本 V" + pair.rev],
    `<form id="reviewForm" class="form" data-job="${job.id}" data-candidate="${resume.id}" data-rev="${pair.rev}">
 ${sourceText(resume)}<p>按需勾选修订。引用请逐字选取上方履历中的一段，未提及时留空。取消勾选会恢复初始判断。</p>
 ${pair.items
   .map(
     (
       x,
     ) => `<div class="edit"><div class="row"><strong>${x.id}　${h(x.name)}</strong>${tag("初始 · " + D.states[x.auto])}<label class="check end"><input type="checkbox" name="fix.${x.key}" ${x.revised ? "checked" : ""}>修订</label></div>
 <p>${h(x.auto_reason)}</p><div class="correction"><label>证据状态<select name="state.${x.key}">${options(D.states, x.state)}</select></label>
 <label>原文引用<textarea name="quote.${x.key}" rows="2" maxlength="800">${h(x.quote)}</textarea></label>
 <label>修订依据<input name="reason.${x.key}" maxlength="400" placeholder="说明证据为何足够或仍需补充" value="${x.revised ? h(x.explanation) : ""}"></label></div></div>`,
   )
   .join("")}
 <label>复核状态<select name="status">${options(D.statuses, pair.status === "pending" ? "reviewed" : pair.status)}</select></label>
 <label>复核说明<textarea rows="3" name="note" required maxlength="800" placeholder="例：订单去重有实例，SQL 工具和独立维护范围待确认。">${h(pair.note)}</textarea></label>
 <div class="row save"><button class="primary">保存复核</button>${btn("close", "取消")}</div></form>`,
  );
}
function audit(id) {
  const [c, rev] = id.split("-"),
    p = D.matches.find((x) => x.candidate === c),
    v = p.history[Number(rev) - 1];
  modal(
    c + " · 复核记录 V" + v.rev,
    [verbatim(job.title),"　 /　 " + dateTime(v.at)],
    `${status(v)}<p>${verbatim(v.note)}</p><h3>本版证据</h3>${p.items
      .map((x) => {
        const update = v.corrections[x.key];
        return `<div class="line"><strong>${h(x.name)}</strong>　${tag(D.states[update?.state || x.auto])} ${update ? "人工修订" : "初始判断"}<p>${verbatim(update ? update.quote : x.original)}</p><p>${verbatim(update?.explanation || x.auto_reason)}</p></div>`;
      })
      .join("")}${btn("open", "打开最新匹配", c, "primary")}`,
  );
}
let composing = 0;
async function draft(mode, useModel = false) {
  const id = ++composing;
  modal("生成推荐理由", [resume.id + "　 /　 ",verbatim(job.title)], empty("正在核对引文与复核版本…"));
  const payload = { job: job.id, candidate: resume.id, rev: pair.rev, mode, use_model: useModel };
  const value = await api("generate", payload);
  if (!panel.open || id !== composing || !$("#panel .empty")) return;
  currentDraft = value;
  modal(
    "推荐理由",
    [verbatim(value.heading),"　 /　 V" + value.rev],
    `<div class="row between"><div class="seg">${Object.entries(D.modes)
      .map(([k, v]) => btn("draft", h(v), k, k === mode ? "selected" : ""))
      .join("")}</div>${btn("copy", "复制全文")}</div>
 <div class="hint"><small>${h(value.source)} · ${D.statuses[pair.status]}</small><p>${verbatim(value.summary)}</p></div>
 ${pair.items.filter(x => x.revised).map(x => `<details class="line"><summary>${x.id} · 人工修订 · ${h(D.states[x.auto])} → ${h(D.states[x.state])}</summary>
 <p>初始判断 · ${verbatim(x.auto_reason)}</p><p>修订依据 · ${verbatim(x.explanation)}</p></details>`).join("")}
 ${value.sections
   .map(
     (
       s,
     ) => `<div class="line"><div class="row">${btn("cite", s.id + "　" + h(s.name), s.id, "link")}${state(s)}</div>
 ${mode === "brief" ? `<p>${verbatim(s.text)}</p>${s.state === "direct" ? "" : `<p class="sub">建议追问　${h(s.question)}</p>`}` : `<p>${h(s.question)}</p><p class="sub">核查依据　${verbatim(s.text)}</p>`}</div>`,
   )
   .join("")}
 <p class="sub">点击能力编号查看原句。内容仅供人工核对。</p>
 ${D.model ? `<p class="sub">可选本机模型会接收要求、状态与对应引文，用于编排顺序和追问方式。</p>${btn("model", "使用本机模型重新编排", mode)}` : ""}
 <div class="row save">${btn("download", "下载文本", "", "primary")}${btn("review", "人工复核")}</div>`,
  );
}
function saveDraft() {
  const url = URL.createObjectURL(new Blob([currentDraft.text], { type: "text/plain;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${currentDraft.job}-${currentDraft.candidate}-${currentDraft.mode}-v${currentDraft.rev}.txt`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 500);
}
async function click(b) {
  const { act, id } = b.dataset;
  if (act === "warehouseCase") {
    const { title, text } = $("#resumeForm").elements;
    if (title.value || text.value) return say("请先清空标题和正文，避免覆盖已填写的内容。");
    title.value = Lang.en ? "Example · Promotions and stock alerts" : "分工示例 · 促销与库存";
    text.value = Lang.en
      ? "I updated product listings, launched a promotional campaign and reconciled store spend in Excel. The warehouse monitored inventory alerts. I only filed product images."
      : "我更新上架商品的规格和主图，配置并上线折扣活动，用 Excel 核对两店消耗。低库存告警由仓库跟踪，我只归档主图。";
    return text.focus();
  }
  if (act === "ownershipCase") {
    const { title, text } = $("#resumeForm").elements;
    if (title.value || text.value) return say("请先清空标题和正文，避免覆盖已填写的内容。");
    title.value = Lang.en ? "Example · Reporting roles" : "分工示例 · 周报维护";
    text.value = Lang.en
      ? "My colleague independently maintained a weekly SQL report, I formatted charts."
      : "同事独立维护 SQL 周报，我只做图表美化。";
    return text.focus();
  }
  const column = b.closest("[data-resume]");
  if (column) {
    active = column.dataset.resume;
    pair = rows.find((p) => p.candidate === active);
    resume = resumeOf(active);
  }
  if (act === "requirement") {
    requirement = id;
    draw();
    $('.requirements [aria-pressed="true"]').focus({ preventScroll: true });
  }
  if (act === "pool") {
    f.skill = requirement;
    go("inbox");
  }
  if (act === "back") {
    go("match");
    $(`[data-resume="${active}"] [data-act="open"]`)?.focus({ preventScroll: true });
  }
  if (act === "close") return b.closest("dialog").close();
  if (act === "go") go(id);
  if (act === "reset") {
    f = defaults();
    columnIds = [];
    draw();
  }
  if (act === "core") {
    f.core = id;
    draw();
  }
  if (act === "switch") await switchTo(id, active, single);
  if (act === "open") {
    if (tab === "history") return switchTo(job.id, id);
    if (panel.open) panel.close();
    if (tab === "inbox" && f.skill) requirement = f.skill;
    active = id;
    single = true;
    tab = "match";
    draw();
    window.scrollTo(0, 0);
    $('[data-act="back"]')?.focus({ preventScroll: true });
  }
  if (act === "compare") await compare();
  if (act === "cite") cite(id);
  if (act === "jd") jd(id);
  if (act === "job") jobForm(id);
  if (act === "extract") await extract();
  if (act === "resume" || act === "copyResume") importForm(act === "copyResume");
  if (act === "review") reviewForm();
  if (act === "audit") audit(id);
  if (act === "draft" || act === "model") await draft(id, act === "model");
  if (act === "download") saveDraft();
  if (act === "copy") {
    try {
      await navigator.clipboard.writeText(currentDraft.text);
      say("已复制全文。");
    } catch {
      modal(
        "选择并复制全文",
        [verbatim(currentDraft.heading)],
        `<textarea rows="18" aria-label="全文" readonly>${h(currentDraft.text)}</textarea>`,
        sourcePanel,
      );
      $("#sourcePanel textarea").select();
    }
  }
}
async function fileText(file) {
  if (!file || !file.size || file.size > 3500000)
    throw new Error("请选择非空且小于 3.5 MB 的 UTF-8 文本文件。");
  try {
    return new TextDecoder("utf-8", { fatal: true }).decode(await file.arrayBuffer());
  } catch {
    throw new Error("无法读取文件，请检查 UTF-8 编码。");
  }
}
async function submit(form) {
  const data = Object.fromEntries(new FormData(form));
  if (form.id === "searchForm") {
    f.search = data.search;
    draw();
    return;
  }
  if (form.id === "jobForm") {
    const body = { title: data.title, text: data.text, required: [], preferred: [] };
    for (const el of form.querySelectorAll("[data-skill]"))
      if (el.value) body[el.value].push(el.dataset.skill);
    const result = await api("job", body);
    await switchTo(result.added[0] || result.duplicate[0]);
    say(result.added.length ? "岗位已保存并更新证据。" : "该岗位已存在，已打开原记录。");
  }
  if (["resumeForm", "csvForm"].includes(form.id)) {
    const result = await api("resume", form.id === "csvForm" ? { csv: await fileText(data.file) } : data);
    await switchTo(D.job, result.added[0] || result.duplicate[0]);
    say(`新增 ${result.added.length} 份，重复 ${result.duplicate.length} 份。`);
  }
  if (form.id === "reviewForm") {
    const corrections = {};
    for (const x of pair.items)
      if (data["fix." + x.key]) {
        const state = data["state." + x.key];
        corrections[x.key] = {
          state,
          quote: state === "missing" ? "" : data["quote." + x.key],
          explanation: data["reason." + x.key],
        };
      }
    const p = await api("review", {
      ...form.dataset,
      rev: Number(form.dataset.rev),
      corrections,
      status: data.status,
      note: data.note,
    });
    await switchTo(p.job, p.candidate);
    say(`已保存 V${p.rev}。重新生成将采用更新后的证据。`);
  }
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-act]");
  if (b) click(b).catch(error);
});
document.addEventListener("change", async (e) => {
  const el = e.target;
  try {
    if (el.id === "txt" && el.files.length) {
      const text = await fileText(el.files[0]);
      if (text.length > 12000) throw new Error("正文最多 12,000 字。");
      el.form.elements.text.value = text;
    }
    const slot = el.dataset.slot;
    if (slot !== undefined) {
      if (slot === "one") active = el.value;
      else {
        // Choosing a document already on screen swaps the two columns.
        const other = columnIds.indexOf(el.value);
        if (other >= 0) columnIds[other] = columnIds[slot];
        columnIds[slot] = el.value;
      }
      draw();
      $(`[data-slot="${slot}"]`).focus({ preventScroll: true });
      return;
    }
    const key = el.dataset.pick;
    if (key === "job") {
      f = defaults();
      requirement = "";
      await load(el.value, active);
      $('[data-pick="job"]')?.focus({ preventScroll: true });
    } else if (key) {
      f[key] = el.value;
      draw();
    }
  } catch (err) {
    error(err);
  }
});
document.addEventListener("submit", (e) => {
  e.preventDefault();
  const b = e.submitter;
  if (b?.disabled) return;
  if (b) b.disabled = true;
  submit(e.target)
    .catch(error)
    .finally(() => {
      if (b) b.disabled = false;
    });
});
window.addEventListener("langchange", () => {
  const query = $("#searchForm input")?.value;
  load().then(() => {
    if (query !== undefined && $("#searchForm input")) $("#searchForm input").value = query;
  }).catch(error);
});
load().catch((e) => {
  $("#view").textContent = e.message;
});
