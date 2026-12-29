/* The guide only moves focus. Each change to the sample workspace is a user action. */
(() => {
  "use strict";
  const copy = {
    "en": {
      "title": "Who independently maintained a weekly SQL report?",
      "steps": [
        [
          "Read the requirement",
          "Select Operations Analyst Intern (J01). C01 mentions weekly reports. What is missing?"
        ],
        [
          "Compare the wording",
          "Check C02 and C03. One maintained the report independently. The other assisted a colleague."
        ],
        [
          "Verify a claim",
          "Choose Generate brief. Open an evidence reference to check the original wording before sharing it."
        ]
      ],
      "locate": "Locate the job selector"
    },
    "zh": {
      "title": "谁能证明自己独立维护过 SQL 周报？",
      "steps": [
        [
          "核对岗位要求",
          "在「岗位匹配」选择运营分析实习生（J01）。C01 提到了周报，还缺什么证据？"
        ],
        [
          "比较原句",
          "切换到 C02 和 C03。一个独立维护周报，另一个协助同事完成。"
        ],
        [
          "检查推荐理由",
          "点「生成推荐理由」，再点一条证据编号。对照简历原文，判断这句话能否写进推荐意见。"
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
  tour.append(summary, steps);
  document.querySelector("main").prepend(tour);

  function translate() {
    const english = window.Lang?.en !== false;
    const content = english ? copy.en : copy.zh;
    label.textContent = english ? "60-second tour" : "60 秒上手";
    title.textContent = content.title;
    Array.from(steps.children).forEach((item, i) => {
      const [heading, instruction] = content.steps[i];
      item.children[0].textContent = heading;
      item.children[1].textContent = instruction;
    });
    locate.textContent = content.locate + " ↓";
  }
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
