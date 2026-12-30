# Who actually did the work?

[中文](#中文) · [Two missed examples](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en&group=screen&result=reverse_missed) · [Generated draft](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#G12) · [Raw outputs and prompts](qwen-local.json)

> This study retains its original rule baseline. [Compare the revised product](product-evaluation.md).

**“A colleague independently maintained weekly SQL reports. I only styled charts.”** The first prompt credited the writer with SQL reporting. A revised prompt asked for verification. In a separate writing task Qwen credited the writer again. [Compare the screening decision](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#S02) with [the generated rationale](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#G12).

I would show recruiters the subject, action and tool together, keep the original sentence visible, and send ambiguous cases to review. A candidate can have a skill without documenting it here. These checks measure evidence in fictional text. They cannot establish who should be hired.

## What changed with the prompt?

The local 4-bit Qwen2.5-1.5B-Instruct model answered SUPPORTED on all 44 first-pass decisions, including 22 without sufficient evidence. I kept those results and tried one exploratory rewrite on the same inputs. I described VERIFY first and rephrased when to use each label. The role, résumé, question and scoring rule stayed fixed.

| Task and method | Correct | Missed direct evidence | Overclaimed incomplete evidence | Both sides of pair correct |
|---|---:|---:|---:|---:|
| Single requirement · first prompt | 12/24 | 0/12 | 12/12 | 0/12 |
| Single requirement · rewrite | 21/24 | 2/12 | 1/12 | 9/12 |
| Single requirement · app rule mapping | 19/24 | 4/12 | 1/12 | 7/12 |
| All required duties · first prompt | 10/20 | 0/10 | 10/10 | 0/10 |
| All required duties · rewrite | 19/20 | 0/10 | 1/10 | 9/10 |
| All required duties · app rule mapping | 14/20 | 5/10 | 1/10 | 4/10 |

**The revision corrected 20 overclaims and introduced two misses.** Both model runs produced valid labels throughout. Because I wrote the second prompt after seeing the first run, 40/44 is a same-set diagnostic. There was no held-out test. The comparison cannot isolate the effect of label order from the wording change.

### All four errors after the rewrite

| Case | What the text says | What went wrong |
|---|---|---|
| [S08 · Two reports](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#S08) | “I independently maintained daily Excel reports and weekly SQL reports.” | Qwen requested more evidence despite an explicit weekly SQL task. |
| [S16 · Two people](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#S16) | The writer sourced prospects. A colleague maintained the interview calendar. | Qwen missed the writer’s sourcing work. |
| [S10 · Future plan](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#S10) | After handover the writer planned to maintain the report independently. | A plan was treated as completed work. |
| [M07 · Missing one duty](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#M07) | The writer handled listings and promotions. The warehouse monitored stock alerts. | Qwen marked every required duty as supported. The Excel bonus could not fill the gap. |

I also mapped the [original app evidence states](../study_engine_v1.py) to a separate comparison. Every tested item had to be direct to count as SUPPORTED. Partial and missing evidence both map to VERIFY. The product itself shows each item and never ranks applicants. This mapping flagged [five fully evidenced role examples](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en&group=match&result=engine_missed) for review. In [M16](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#M16), specifying the refund-rate numerator, denominator and time window demonstrates metric design even without the phrase “define metrics”. I would keep these paraphrases in the review queue.

## Can a recruiter reuse the draft?

I asked for a verbatim excerpt, a specific rationale and a verification question in 12 separate generations. The model received no screening labels or prior turns. The checks below overlap.

| Check | Passed | Reading the result |
|---|---:|---|
| Dedicated verbatim excerpt | 0/12 | None supplied the requested 引文 line. Some copied phrases into the prose. |
| Grounded rationale | 2/12 | G06 and G07 kept the claims within the work described. |
| At least one usable follow-up | 8/12 | A specific question must avoid assuming unverified experience. |
| All three | 0/12 | A separate source line was required for reuse. |

- [G11](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#G11) combined weekly Excel reporting with a separate SQL inventory task. It even added English presentations. The prompt had mentioned English as a bonus.
- [G06](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#G06) treated sourcing as a job requirement and attributed scheduling and reporting to the writer. Its question assumed collaboration with HR. I would first ask who helped resolve schedule changes.
- [G07](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#G07) offered three questions. The second could verify which stores count, so the draft passed the follow-up check. That check does not certify every question.

The quote check is automatic. The rationale and follow-up checks are **AI-assisted qualitative annotations** against the original text, with case-specific notes. No recruiter panel or independent human validation was involved. The score for all three includes a format requirement. It would be misleading to describe all 12 drafts as entirely fabricated.

## Design and limits

- 100 local generations. The first run contained 24 single-requirement probes, 20 full-role comparisons and 12 generated briefs. The 44 decision prompts were then repeated with the rewrite. The rule comparison added no model calls.
- [Five fictional roles](../talent/engine.py) span operations analysis, e-commerce, recruiting operations, data product and growth analysis. Each decision pair uses the same requirement or job with contrasting evidence. Ten briefs use existing synthetic résumés and two use constructed ownership cases. These are related examples, not independent people or production data.
- Screening tests a single requirement. Full-role checks require direct evidence for every mandatory duty. Bonus skills cannot compensate or count against someone. References were authored before inference. Reports of a miss count a required claim marked VERIFY, never a real rejection.
- All prompts were in Chinese. English translations aid reading. One fresh chat per call, greedy decoding, no tools or retries. Decision outputs are limited to 16 tokens. Drafts are limited to 192. A decision must be a single allowed code after trimming and case normalization. Invalid formats are kept separate. The [prompts and scorer](../evaluate_model.py), [fixtures](../study_cases.py) and [tests](../tests/test_local_model.py) are public.
- The online workspace uses the existing evidence rules and templates. The study replays recorded outputs. The [four profile regressions](https://github.com/Rita020903/Rita020903/blob/main/EVALUATIONS.md) test the application separately.

## 中文

> 这份历史记录保留当时的应用规则。新版工作台已单独复测。[查看修订前后逐项对照](product-evaluation.md#中文)

[回放两次漏判](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh&group=screen&result=reverse_missed) · [岗位匹配误判](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#M07) · [推荐理由与原文](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#G12)

**「同事独立维护 SQL 周报，我只做图表美化。」** 首轮模型把维护工作算给了本人。改写提示后，模型要求核实。让它独立生成推荐理由时，它又把同事的工作写给了本人。我的产品取舍是让招聘人员看到完整原句，逐项核对谁做了什么、用了什么工具。证据不足的履历保留在复核队列。

### 同一批题，两种提示和一组规则对照

| 任务与方法 | 答对 | 有据却待核实 | 证据不足却认定有据 | 成对全对 |
|---|---:|---:|---:|---:|
| 单项筛选 · 首轮 | 12/24 | 0/12 | 12/12 | 0/12 |
| 单项筛选 · 改写复测 | 21/24 | 2/12 | 1/12 | 9/12 |
| 单项筛选 · 应用规则映射 | 19/24 | 4/12 | 1/12 | 7/12 |
| 岗位匹配 · 首轮 | 10/20 | 0/10 | 10/10 | 0/10 |
| 岗位匹配 · 改写复测 | 19/20 | 0/10 | 1/10 | 9/10 |
| 岗位匹配 · 应用规则映射 | 14/20 | 5/10 | 1/10 | 4/10 |

首轮 44 道判断题全部输出 SUPPORTED。看到这个结果后，我改成先说明何时需要核实，并调整条件表述。在岗位、简历、问题和评分规则不变的情况下，**纠正了 20 次过度认定，也新增了 2 次漏判**。两轮判断题均无格式错误。复测答对 40/44，沿用原题，不能推算新简历上的表现，也无法单独判断语序和措辞各自造成的影响。

### 复测还错在哪四题

- [S08](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#S08)「我独立维护 Excel 日报和 SQL 周报。」SQL 周报有直接证据，模型仍要求核实。
- [S16](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#S16)「我负责人才寻访，同事维护面试日历。」模型漏掉了本人负责的寻访。
- [S10](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#S10) 交接后只是计划独立维护，模型当成已经做过。
- [M07](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#M07) 上架和促销是本人工作，低库存告警由仓库跟踪。模型判全部必备项都有据。Excel 加分项不能填补这一缺口。

我另用原版应用的逐项规则对照。只有所查项全部为直接证据才记为 SUPPORTED，其余归入 VERIFY。这个映射仅用于评测。10 份覆盖全部必备项的例子里，[5 份被规则标为仍需核实](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh&group=match&result=engine_missed)。例如 [M16](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#M16) 写明制定退款率分子、分母和周期，已经体现定义口径的能力。若只保留规则直接命中的人，就会漏掉这类具体写法。

### 推荐理由能直接使用吗

12 条独立生成的文稿里，**0 条按指定格式单列逐字引文，2 条理由有据，8 条至少包含一个可用追问，三项全过 0 条**。各项可以重叠。部分正文沿用了原句，不能把格式失败一律算作捏造。

[G11](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#G11) 把 Excel 周报与 SQL 查库存拼成了 SQL 周报，还加了原文没有的英文汇报。[G06](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#G06) 的排期和统计有据，但追问预设了曾和人力团队一起解决排期问题。[G07](https://rita020903.github.io/Talent-Match/docs/study.html?lang=zh#G07) 写了三个追问，其中第二个能核实新开店和闭店的统计方式，因此通过「至少一问可用」。

引文由脚本检查，要求在「引文」行给出简历中的连续原文。理由和追问由 AI 辅助对照原文逐条复核并记录解释，未经真人招聘人员盲评。理由需要有具体职责依据，保留分工和限制。追问要针对经历，避免预设未证实的工作。

### 方法与边界

本机使用 Qwen2.5-1.5B-Instruct 4-bit，合计 100 次生成。首轮 24 道单项筛选、20 道岗位匹配和 12 条推荐稿。另有 44 道改写复测。规则对照无需模型。每题单独开新对话，中文提问，贪心解码，无工具调用和重试。判断题最多生成 16 个 token，文稿最多 192 个。文稿未看到其他轮次的答案。

使用运营分析、电商运营、招聘运营、数据产品和增长分析五个模拟岗位。判断题按相同要求、不同证据成对设计，参考答案在推理前确定。推荐稿使用应用里 10 份虚构简历和 2 段专门构造的分工材料。加分项不影响必备项是否齐全。本次只查文字能否支持相关经历，不评估人选优劣，也未发生真实淘汰。在线应用使用规则和模板，本报告保留原始版本，应用回归与模型评测单独计分。

## Reproduce locally · 本机复核

Run from the project root with Python 3.12. These commands check prompts, inputs, recorded replies, app rules, annotation bindings and totals without loading weights. 在项目根目录离线复算。语义判断沿用已记录的逐题复核意见，不会重新自动判定。

```sh
python3 -B evaluate_model.py --check
python3 -B -m unittest tests.test_local_model
```

For a new run, use Apple silicon and a full local copy of the [pinned model and tokenizer](https://huggingface.co/mlx-community/Qwen2.5-1.5B-Instruct-4bit/tree/8b403126fc14f14cfc99bb4cfa72ecbc129ea677). The runner verifies the weights and requires new paths. Outputs can differ across runtimes. 重新推理请在 Apple 芯片电脑上准备完整权重与分词器，替换模型路径。先生成主测，再独立复测，禁止覆盖原记录。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install mlx==0.33.0 mlx-lm==0.32.2 transformers==5.27.1
python3 -B evaluate_model.py --model-dir /path/to/model --out first.json
python3 -B evaluate_model.py --model-dir /path/to/model --controls first.json --out comparison.json
python3 -B evaluate_model.py --check comparison.json
```

New drafts start unreviewed. To review your own run, create a separate JSON object keyed by G01–G12. Include `supported` and `followup` booleans, `note` and `note_en` explanations and the `fingerprint(row)` computed by the scorer. See the recorded `review` fields for structure. Only after reading each new reply, run `python3 -B evaluate_model.py --annotate comparison.json --reviews reviews.json --out reviewed.json`. 新回复默认未复核，需逐条阅读后另存备注，并绑定对应提示词和回复。原评语不会自动沿用。
