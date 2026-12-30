/* The guide only moves focus. Each change to the sample workspace is a user action. */
(() => {
  "use strict";
  const copy = {
    "en": {
      "title": "Who independently maintained a weekly SQL report?",
      "steps": [
        [
          "Read the requirement",
          "For Operations Analyst Intern (J01), select E1. Compare “handled”, “independently” and “helped” in the three resumes."
        ],
        [
          "Check the source",
          "Click the C03 quote. Which SQL tasks did this person own? Compare the interview questions for C01 and C02."
        ],
        [
          "Draft a brief",
          "Choose Generate brief under C03. Switch to Interview guide, then open E1 to verify the wording."
        ]
      ],
      "locate": "Locate the job selector"
    },
    "zh": {
      "title": "谁能证明自己独立维护过 SQL 周报？",
      "steps": [
        [
          "核对岗位要求",
          "在运营分析实习生（J01）下选择 E1。三份简历分别写了「负责」「独立维护」和「协助」。"
        ],
        [
          "比较原句",
          "点开 C03 的引文，哪些 SQL 工作由本人完成？对比 C01 和 C02 的面试追问。"
        ],
        [
          "检查推荐理由",
          "在 C03 下点「生成推荐理由」。切换至「面试提纲」并点 E1，核对原文是否保留了「协助」。"
        ]
      ],
      "locate": "定位岗位选择"
    }
  };
  const tour = document.createElement("details");
  tour.id = "demo-tour";
  tour.setAttribute("translate", "no");
  tour.open = new URLSearchParams(location.search).get("tour") === "1";

  const summary = document.createElement("summary");
  const label = document.createElement("span");
  const title = document.createElement("span");
  summary.append(label, title);
  const steps = document.createElement("ol");
  for (let i = 0; i < copy.en.steps.length; i++) {
    const item = document.createElement("li");
    item.append(document.createElement("strong"), document.createElement("span"));
    steps.append(item);
  }
  const locate = document.createElement("button");
  locate.type = "button";
  steps.firstElementChild.append(locate);
  locate.className = "tour-locate";
  const controls = document.createElement("div");
  controls.className = "tour-nav";
  const more = document.createElement("button");
  const next = document.createElement("button");
  more.type = next.type = "button";
  next.className = "tour-advance";
  controls.append(next, more);
  tour.append(summary, steps, controls);
  let current = 0;
  let expanded = false;
  function goToStep(index) {
    current = index;
    expanded = false;
    translate();
  }
  next.addEventListener("click", () => goToStep((current + 1) % steps.children.length));
  more.addEventListener("click", () => {
    expanded = !expanded;
    translate();
  });
  const study = document.createElement("a");
  study.id = "study-link";
  study.setAttribute("translate", "no");
  document.querySelector("main").prepend(tour, study);

  function translate() {
    const english = window.Lang?.en !== false;
    const content = english ? copy.en : copy.zh;
    study.href = "./docs/study.html?lang=" + (english ? "en" : "zh");
    study.textContent = english ? "Review Qwen’s résumé checks and drafts →" : "查看 Qwen 的简历核对与推荐稿实测 →";
    label.textContent = english ? "60-second tour" : "60 秒上手";
    title.textContent = content.title;
    Array.from(steps.children).forEach((item, i) => {
      item.classList.toggle("tour-current", current === i);
      item.dataset.guideNumber = String(i + 1).padStart(2, "0");
      const [heading, instruction] = content.steps[i];
      item.children[0].textContent = heading;
      item.children[1].textContent = instruction;
    });
    locate.textContent = content.locate + " ↓";
    tour.classList.toggle("tour-all", expanded);
    more.setAttribute("aria-expanded", String(expanded));
    more.textContent = english ? (expanded ? "One step" : "All steps") : (expanded ? "单步查看" : "查看全部");
    const last = current === steps.children.length - 1;
    next.textContent = (current + 1) + " / " + steps.children.length + "  " +
      (english ? (last ? "First step" : "Next step") : (last ? "回到第一步" : "下一步")) + " →";
  }
  document.addEventListener("click", event => {
    if (!tour.open || expanded) return;
    const action = event.target.closest("button[data-act]")?.dataset.act;
    if (action === "requirement" && current === 0) goToStep(1);
    if (action === "cite" && current < 2) goToStep(2);
  });
  window.addEventListener("langchange", translate);
  translate();

  locate.addEventListener("click", () => {
    const target = document.querySelector("[data-pick=\"job\"]");
    if (!target) return;
    target.classList.add("demo-spotlight");
    target.addEventListener("blur", () => target.classList.remove("demo-spotlight"), { once: true });
    target.focus({ preventScroll: true });
    target.scrollIntoView({ block: "center", inline: "nearest" });
  });
})();
