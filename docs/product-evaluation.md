# Can a correct verdict hide two wrong reasons?

[中文](#中文) · [Try the demo](https://rita020903.github.io/Talent-Match/?lang=en) · [Model study](model-evaluation.md) · [Replay code and keys](../evaluate_product.py)

**M07 was marked “Verify” for the wrong reason.** The original product credited the applicant with the warehouse’s inventory alerts and missed their promotional campaign. The overall verdict stayed the same after both errors were fixed. A recruiter reading the old brief would have asked about the wrong job duty.

Try **J02 → Import resume → Try warehouse handoff → Save resume and match**. Select the imported résumé and generate a manager brief. E2 supports promotions. E3 should quote the warehouse’s role and ask a question without claiming the applicant monitored alerts. This bilingual example is adapted from M07.

## Replay

From the repository root with Python 3.10+ and SQLite, run offline.

```sh
python3 -B evaluate_product.py
python3 -B evaluate_product.py --details
python3 -B evaluate_model.py --check
```

The first command runs the [frozen matcher](../study_engine_v1.py) and the [current product](../talent/engine.py) with no reviewer edits, using the same default brief generator. The second prints both summaries, labels, quotes and reasons per case. The last validates the [archived local Qwen2.5-1.5B-Instruct run](qwen-local.json). No inference is repeated. The new examples have no model predictions.

| Same fictional inputs | Archived Qwen | Qwen with rewritten prompt | Original rules | Current rules |
| --- | ---: | ---: | ---: | ---: |
| One requirement | 12/24 | 21/24 | 19/24 | 24/24 |
| All core requirements supported, yes or no | 10/20 | 19/20 | 14/20 | 20/20 |
| Combined verdicts | 22/44 | 40/44 | 33/44 | 44/44 |
| Whole roles with every individual requirement correct | — | — | 13/20 | 20/20 |
| Additional development examples | — | — | 15/24 | 21/24 |

The model returned one verdict per question. Only the product produces individual evidence labels for each duty. “Verify” and “Not mentioned” both mean the writing is insufficient to assert the full requirement. The 24 single checks and 56 duties in the 20 role checks give 80 decisions. Among 22 insufficient cases, false claims fell from **3 to 0**. Among 58 documented duties, misses fell from **10 to 0**. The fixes distinguish negation (S14), changes of actor (M07) and partial completion (M02, a colleague verified the fix).

## What can a manager repeat?

For the 12 original draft inputs, the replay checks 46 required and optional items. A passing brief must identify every supported duty, omit unsupported claims from its positive summary, quote the source verbatim with the keyed supporting words, and keep a follow-up for each item. The old product made 18 claims, 16 supported. The current product made 16, all supported. Complete briefs went from **10/12 to 12/12**. G01 detected duplicates without confirming the fix. G05 covered replenishment without monitoring alerts.

The archived model wrote free text. Its separate assisted review found 2/12 fully grounded, 0/12 with the required standalone quote and 8/12 with a useful question. None met all three. Template checks establish traceability, not writing quality. These two rubrics cannot be compared as a single score.

## Where it still fails

The 12 additional pairs include one positive and one insufficient example each. False claims fell from 6/12 to 0/12. Both versions missed 3/12 documented duties, including specifying metric components (V09a), watching alerts (V11a) and rescheduling interviews (V12a). Review the original text before excluding any experience.

All cases are synthetic. The original inputs informed the fixes and the additional probes were written during development. The evidence keys are developer annotations. These are regression results, with no independent test or hiring outcome data. A next check would freeze the rules and ask independent recruiters to annotate unseen paraphrases.

## 中文

**M07 的总判断正确，两条理由却都错了。** 旧版把仓库跟踪库存预警算给了本人，又漏掉本人做的促销。修好两处后，整岗结论仍为「待核实」，但招聘人员需要追问的职责已经变了。

[在线体验](https://rita020903.github.io/Talent-Match/?lang=zh)选择 **J02 → 导入简历 → 试用仓库分工示例 → 保存简历并匹配**。选中新简历并生成推荐理由。E2 应写明促销有直接证据，E3 引用仓库分工并追问，不把监控预警写成本人的工作。中英文示例由 M07 改写。

在仓库根目录运行 `python3 -B evaluate_product.py`，加 `--details` 可逐条查看摘要、标签、引文与理由。需要 Python 3.10+ 和 SQLite。脚本离线运行[原版规则快照](../study_engine_v1.py)和[当前匹配逻辑](../talent/engine.py)，两组都用默认推荐稿生成器，不加人工修订。运行 `python3 -B evaluate_model.py --check` 可核验[原始实验](model-evaluation.md#中文)。Qwen 只读取已保存的实际输出，本次没有重新推理，也没有给新增题补模型分数。

| 同一批虚构履历 | Qwen 原提示 | Qwen 改写提示 | 原版规则 | 当前规则 |
| --- | ---: | ---: | ---: | ---: |
| 单项筛选 | 12/24 | 21/24 | 19/24 | 24/24 |
| 整岗核心要求是否全部满足 | 10/20 | 19/20 | 14/20 | 20/20 |
| 两类总判断 | 22/44 | 40/44 | 33/44 | 44/44 |
| 整岗每一项都判断正确 | — | — | 13/20 | 20/20 |
| 新增开发变体 | — | — | 15/24 | 21/24 |

原模型每题仅给一个判断。产品能进一步核对单项。「待核实」和「未提及」都不足以直接声称符合要求。24 个筛选项和 20 道整岗题中的 56 个核心项合计 80 项。22 项证据不足的经历中，误认从 **3 项降至 0 项**。58 项有据经历中，漏识别从 **10 项降至 0 项**。修订覆盖否定句（S14）、主体切换（M07）、只完成部分任务（M02 的修正结果由同事验证）。

**用人经理能复述哪些经历？** 原 12 份推荐稿输入包含 46 个核心项和加分项。逐项检查有据工作是否漏掉、摘要有无多写、直接证据引文是否连续且含关键动作、每项是否保留追问。旧版写出 18 项直接证据，其中 16 项成立。新版写出 16 项，均成立。整份通过从 **10/12 到 12/12**。G01 只查出重复，未验证修正。G05 只安排补货，未跟踪预警。

原模型自由生成稿另有辅助审阅。2/12 全文有据，0/12 按要求单列引文，8/12 有可用追问，三项同时达标为 0/12。产品模板检查验证可追溯性，不评价写作质量。两种口径不能直接比较。

**仍会漏掉什么？** 新增 12 对正反例中，误认从 6/12 降至 0/12，两版都漏识别 3/12 条有据经历。V09a 写清分子、分母和周期，V11a 写了值守库存预警，V12a 描述发送邀请与重排面试。筛选时需回看原文，不能据此淘汰候选人。

全部输入为模拟样例。原题用于定位和修复问题，新增变体在开发中编写，分项依据也由开发者标注。以上是回归检查，未经独立盲测，不代表真实招聘准确率。下一步应冻结规则，由招聘人员独立标注未见过的改写样本。
