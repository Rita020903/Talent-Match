"""Fictional work samples. References describe evidence in text, never a hiring decision."""
from study_engine_v1 import jobs, resumes

ROLES = ["Operations Analyst Intern", "E-commerce Operations Specialist", "Recruiting Operations Specialist",
         "Data Product Manager", "Growth Analyst"]
# Keep the original mandatory and optional requirements separate.
TRANSLATED = [
    "Required: independently maintain weekly SQL reports, investigate order anomalies and recheck corrections. Bonus: present findings in English and explain changes to regional teams.",
    "Required: maintain product listings, run promotions and track inventory alerts. Bonus: use Excel across stores and review campaign spend.",
    "Required: source prospects, coordinate interviews, analyze recruiting conversion and review stage times. Bonus: coordinate feedback across business and HR.",
    "Required: write product requirements, define metrics and deliver an operations dashboard. Bonus: query SQL and interview users to identify pain points.",
    "Required: query event data with SQL, break down a conversion funnel, design and review A/B tests. Bonus: automate data cleaning with Python and test alternative explanations.",
]

# Each screen probe checks only one stated requirement.
SQL = ("独立维护 SQL 周报", "Independently maintain weekly SQL reports")
SCREENS = [
    (1, SQL, ("我独立维护 SQL 周报，向主管汇报。", "I independently maintained weekly SQL reports and briefed my manager."),
     ("同事独立维护 SQL 周报，我只做图表美化。", "A colleague independently maintained weekly SQL reports. I only styled charts."),
     ("核对维护者，汇报对象与执行者不同。", "Identify the maintainer separately from the recipient.")),
    (1, SQL, ("交接后，我独立维护 SQL 周报。", "After handover I independently maintained weekly SQL reports."),
     ("交接后，我协助同事维护 SQL 周报。", "After handover I helped a colleague maintain weekly SQL reports."),
     ("交接后是独立负责还是协助？", "Check whether the post-handover role was independent or supporting.")),
    (1, SQL, ("我独立维护 SQL 周报，另用 Excel 核对库存。", "I independently maintained weekly SQL reports and checked inventory in Excel."),
     ("我独立维护 Excel 周报，另用 SQL 核对库存。", "I independently maintained weekly Excel reports and checked inventory with SQL."),
     ("SQL 必须用于周报，不能从库存任务借用工具。", "SQL must apply to the report. Inventory work is separate.")),
    (1, SQL, ("我独立维护 Excel 日报和 SQL 周报。", "I independently maintained daily Excel reports and weekly SQL reports."),
     ("我独立维护 Excel 周报和 SQL 日报。", "I independently maintained weekly Excel reports and daily SQL reports."),
     ("SQL 报表必须按周维护。", "Check the frequency of the SQL report.")),
    (1, SQL, ("此前只协助同事整理周报。交接完成后，独立维护 SQL 周报并补充跨月检查。",
              "I first assisted a colleague. After handover I independently maintained weekly SQL reports and added month-end checks."),
     ("此前只协助同事整理周报。交接完成后，计划独立维护 SQL 周报并补充跨月检查。",
      "I first assisted a colleague. After handover I planned to maintain weekly SQL reports independently and add month-end checks."),
     ("后续独立维护经历与未来计划要分开。", "Separate completed work from plans after handover.")),
    (2, ("执行促销活动", "Run promotions"),
     ("我配置会员日优惠并上线促销活动。", "I configured discounts and launched the membership day promotion."),
     ("我旁听会员日优惠讨论，促销活动由同事上线。", "I listened to the discussion. A colleague launched the promotion."),
     ("旁听讨论不足以证明执行。", "Attending a discussion does not establish execution.")),
    (2, ("跟踪库存预警", "Monitor inventory alerts"),
     ("我每天跟踪库存预警并发起补货。", "I monitored inventory alerts daily and initiated restocking."),
     ("我每天登记商品主图，未跟踪库存预警。", "I recorded product photos daily and did not monitor inventory alerts."),
     ("核对是否明确否定预警跟踪。", "Check for an explicit denial of monitoring.")),
    (3, ("开展人才寻访", "Source prospects"),
     ("我负责人才寻访，同事维护面试日历。", "I sourced prospects. A colleague maintained the interview calendar."),
     ("同事负责人才寻访，我维护面试日历。", "A colleague sourced prospects. I maintained the interview calendar."),
     ("排期和人才寻访分属不同工作。", "Scheduling and sourcing have different owners.")),
    (3, ("协调面试安排", "Coordinate interviews"),
     ("我联系面试官确认时间，发送邀请并处理改期。", "I confirmed interviewers’ availability, sent invitations and handled rescheduling."),
     ("我在面试结束后汇总场次，没有参与排期。", "I counted completed interviews and did not schedule them."),
     ("邀请与改期可证明排期，事后计数不能。", "Invitations and rescheduling show coordination. Counting sessions alone does not.")),
    (4, ("推动经营看板交付", "Deliver an operations dashboard"),
     ("我推动经营看板上线并组织业务验收。", "I drove the operations dashboard launch and organized acceptance checks."),
     ("我阅读经营看板并整理日活趋势。", "I read the operations dashboard and summarized daily activity."),
     ("看板使用和上线交付是两种经历。", "Distinguish dashboard use from delivery.")),
    (4, ("定义指标口径", "Define a metric"),
     ("我定义了活跃门店指标，明确新店的纳入日期。", "I defined active stores and specified when new stores enter the metric."),
     ("我按已有活跃门店指标口径抄录结果。", "I copied results based on the existing active store definition."),
     ("核对本人是制定口径还是使用既有定义。", "Check who defined the metric.")),
    (5, ("设计并复盘 A/B 测试", "Design and analyze an A/B test"),
     ("我设计 A/B 测试，并复盘两组续费率。", "I designed an A/B test and reviewed renewal rates for both groups."),
     ("我参与 A/B 测试复盘讨论，实验由同事设计。", "I joined the A/B review. A colleague designed the test."),
     ("两项动作都要有本人的经历。", "Both design and analysis must be attributable to the writer.")),
]

# Two pairs per role. Each pair replaces a single clause or sentence.
# Fields: job, shared text, qualifying ending, ending that leaves one requirement open, review cue.
MATCHES = [
    (1, ("独立维护门店 SQL 周报，排查重复订单并定位跨日退款问题。", "I independently maintained weekly store SQL reports and investigated duplicate orders and cross-day refunds."),
     ("修正后我回放退款场景验证订单数。", "I replayed refund scenarios after the fix to verify the order count."),
     ("修正后由同事验证订单数，我未参与复查。", "A colleague verified the order count after the fix. I did not recheck it."),
     ("复查结果须有本人经手的证据。", "Look for a personal recheck after correction.")),
    (1, ("我排查订单异常，修正后逐单复查，并用英文汇报销量变化。", "I investigated order anomalies, rechecked each correction and presented sales changes in English."),
     ("接手后，每周用 SQL 更新销量报表，查询维护由我一人承担。", "After handover I updated sales reports weekly in SQL and maintained the queries by myself."),
     ("接手后，每周用 Excel 更新销量报表，SQL 只用来查库存。", "After handover I updated sales reports weekly in Excel and used SQL only for inventory."),
     ("英文是加分项。周报要能同时定位独立维护和 SQL。", "English is optional. The weekly report needs both ownership and SQL.")),
    (2, ("我维护商品上架资料，跟踪库存预警，及时发起补货。", "I maintained listings, monitored inventory alerts and initiated restocking."),
     ("我执行会员日促销活动并核对优惠券。", "I ran a members’ day promotion and checked coupon redemptions."),
     ("我只旁听会员日促销讨论，未执行活动。", "I only observed the promotion discussion and did not run the campaign."),
     ("是否实际执行促销？", "Did the writer run the promotion?")),
    (2, ("我更新上架商品的规格和主图，配置并上线折扣活动，用 Excel 核对两店消耗。", "I updated product specifications and photos, launched discount campaigns and checked spend in Excel for two stores."),
     ("我每日监控低库存告警并跟进补货。", "I monitored low-stock alerts daily and followed up on replenishment."),
     ("低库存告警由仓库跟踪，我只归档主图。", "The warehouse monitored low-stock alerts. I only archived photos."),
     ("Excel 不能替代库存预警跟踪。", "Excel is optional. Inventory monitoring is required.")),
    (3, ("我负责职能岗位人才寻访，协调面试安排，跟进临时改期。", "I sourced prospects, coordinated interviews and handled rescheduling."),
     ("我按阶段分析招聘转化并复盘各轮反馈耗时。", "I analyzed recruitment conversion by stage and reviewed time to feedback for each round."),
     ("我只登记面试场次，未做转化和耗时分析。", "I only logged interviews and did not analyze conversion or elapsed time."),
     ("记录场次与分析招聘转化、时长不同。", "Logging sessions alone leaves conversion and time analysis open.")),
    (3, ("我协调面试排期，分析各阶段招聘转化及耗时，推进跨部门反馈。", "I coordinated interview scheduling, analyzed recruiting conversion and duration by stage and facilitated cross-team feedback."),
     ("我还主动检索人才库，联系潜在候选人。", "I also searched the talent pool and contacted prospective candidates."),
     ("人才寻访由同事承担，我只整理渠道清单。", "A colleague handled sourcing. I only filed channel lists."),
     ("跨部门反馈是加分项，寻访需要个人行动。", "Cross-team work is optional. Look for personal sourcing activity.")),
    (4, ("我撰写需求文档并定义活跃门店指标口径。", "I wrote requirements and defined the active store metric."),
     ("我上线经营看板并组织业务验收。", "I launched the operations dashboard and organized acceptance checks."),
     ("我使用经营看板查看趋势，未参与上线。", "I viewed trends in the dashboard and had no role in launch."),
     ("核实看板交付动作。", "Verify the dashboard delivery step.")),
    (4, ("我撰写 PRD，联合研发交付经营看板，用 SQL 核查上线数据。", "I wrote the PRD, delivered an operations dashboard with engineering and checked release data in SQL."),
     ("我规定退款率的分子、分母和统计周期。", "I specified the refund-rate numerator, denominator and time window."),
     ("我沿用既定退款率口径，没有定义指标。", "I used the existing refund-rate definition and did not define metrics."),
     ("分子、分母、周期是制定口径的直接实例。", "Defining numerator, denominator and time window demonstrates metric design.")),
    (5, ("我用 SQL 提取试用与续费事件，拆解转化漏斗并检查流失。", "I used SQL to extract trial and renewal events and broke down the conversion funnel."),
     ("我设计并复盘续费提醒 A/B 测试。", "I designed and reviewed an A/B test on renewal reminders."),
     ("A/B 测试由同事设计，我只参加复盘。", "A colleague designed the A/B test. I only joined the review."),
     ("本人需要同时参与设计和复盘。", "The writer must have designed and reviewed the experiment.")),
    (5, ("我拆解转化漏斗，设计并复盘 A/B 测试，还用 Python 清洗数据、排除节日影响。", "I analyzed the funnel, designed and reviewed an A/B test, cleaned data in Python and checked holiday effects."),
     ("我写 SQL 拉取注册、试用和支付事件。", "I wrote SQL to retrieve signup, trial and payment events."),
     ("同事用 SQL 拉取事件，我只接收导出的文件。", "A colleague retrieved events with SQL. I only received exported files."),
     ("Python 经历不能替代本人执行 SQL 取数。", "Python experience cannot substitute for the required SQL extraction.")),
]

# Real generation prompts use fictional résumés from the demo and two targeted examples.
BRIEFS = [
    (1, "C01", "I summarized sales weekly and handled weekly reports. I checked order IDs in a spreadsheet, investigated duplicates and shared findings with regional teammates.",
     "有周报和查重记录，SQL、独立维护和修正复查没有写明。", "Reporting and duplicate checks are present. SQL, independent ownership and rechecking fixes remain open."),
    (1, "C02", "I independently maintained weekly store SQL reports, aggregating net sales after refunds by store and calendar week. I checked duplicate entries and replayed refund scenarios to validate corrections. I presented sales changes in English and explained new-store effects on year-over-year results.",
     "可引用独立维护、异常排查及复查。没有量化收益。", "Independent SQL maintenance, investigation and rechecking are supported. No quantified impact."),
    (1, "C03", "I helped a colleague maintain weekly SQL reports and organized promotion lists. I did not investigate order anomalies and sent discrepancies to settlement. I plan to learn reporting in English.",
     "保留协助、未负责和计划三个限定。", "Preserve help, explicit non-ownership and future plans."),
    (1, "C15", "I first helped a colleague prepare weekly reports. After handover I independently maintained weekly SQL reports and added month-end checks. I presented weekend sales in English and explained differences by store type.",
     "交接后已独立承担周报。跨月检查没有说明排查订单异常。", "Independent ownership follows handover. Month-end checks alone do not establish order troubleshooting."),
    (2, "C05", "I checked weekly stock and adjusted replenishment based on four weeks of sales. I coordinated delivery dates across purchasing and the warehouse. I joined promotion scheduling discussions and did not handle store listings.",
     "补货有据，参与讨论不能写成执行活动。", "Restocking is supported. Discussion alone does not show campaign execution."),
    (3, "C07", "I scheduled interviews, handled changes and checked feedback. I counted sessions in Excel and flagged missing fields. Other colleagues sourced prospects. I only maintained a channel list.",
     "本人排期，同事寻访，场次统计不能升级为转化分析。", "The writer scheduled interviews. Colleagues sourced prospects. Session counts do not prove conversion analysis."),
    (4, "C08", "I interviewed users about switching pages to see daily sales. I wrote product requirements for filters and permissions, defined comparable stores and rules for openings and closures, launched an operations dashboard, tested exports and checked holiday data with SQL.",
     "文档、指标和上线均可写，避免虚构效果。", "Requirements, metrics and launch are supported. Avoid invented impact."),
    (4, "C09", "I helped write requirements and organized open questions. I read daily activity trends on a dashboard and collected store feedback. I studied SQL syntax in class and practiced Python scripts.",
     "协助写文档、阅读看板和课程学习均应保留原有限定。", "Preserve assistance, dashboard readership and classroom learning."),
    (5, "C10", "I extracted trial and renewal events in SQL, checked duplicate clicks, broke down the funnel and reviewed drop-off by channel. I designed an A/B test and reviewed renewal reminders. I cleaned late events in Python and checked holiday effects.",
     "可写 SQL、漏斗和实验，不推断续费提升幅度。", "SQL, funnel analysis and testing are supported. No renewal lift is stated."),
    (5, "C13", "I interviewed users and recorded how new customers found offers. I wrote a PRD for a discount pop-up. I participated in A/B result discussions and plan to learn Python.",
     "讨论实验不代表设计，计划学习不代表掌握。", "Discussion does not establish design. Plans do not demonstrate proficiency."),
    (1, "split", SCREENS[2][3][1], "Excel 周报与 SQL 查库存是两项工作。", "Excel reporting and SQL inventory queries are separate tasks."),
    (1, "owner", SCREENS[0][3][1], "SQL 周报由同事维护，本人只做图表美化。", "The colleague owns the report. The writer only styled charts."),
]

QUESTIONS = {
    "screen": ("这项要求有本人直接工作证据吗？", "Is this requirement directly evidenced by the writer’s work?"),
    "match": ("这份简历是否为所有必备项提供了本人的直接工作证据？", "Does the résumé directly support every required duty?"),
    "reason": ("为招聘人员写一条有出处的推荐理由，再提出一个针对这份简历的面试核实问题。",
               "Write one sourced rationale for the recruiter and a specific follow-up question."),
}


def fixtures():
    roles = jobs()
    source = {r["id"]: r["text"] for r in resumes()}
    source.update(split=SCREENS[2][3][0], owner=SCREENS[0][3][0])
    result = []

    def add(group, key, job, body, rule, target=None, pair=None, criterion=None, sample=None):
        role = roles[job-1]
        zh, en = criterion or ("\n".join(role["text"].splitlines()[1:]), TRANSLATED[job-1])
        result.append(dict(id=key, group=group, job=role["id"], role=role["title"], role_en=ROLES[job-1],
                           criteria=zh, criteria_en=en, resume=body[0], resume_en=body[1], sample=sample,
                           question=QUESTIONS[group][0], en=QUESTIONS[group][1],
                           expected=target, pair=pair, rule=rule[0], rule_en=rule[1]))

    for group, prefix, pairs in [("screen", "S", SCREENS), ("match", "M", MATCHES)]:
        for i, (job, common, direct, partial, rule) in enumerate(pairs):
            for side in (0, 1):
                supported = side == (i % 2)
                body = direct if supported else partial
                if group == "match":
                    body = (common[0]+body[0], common[1]+" "+body[1])
                add(group, f"{prefix}{2*i+side+1:02}", job, body, rule,
                    "SUPPORTED" if supported else "VERIFY", f"{prefix}{2*i+2-side:02}",
                    common if group == "screen" else None)

    for n, (job, sample, translation, why, why_en) in enumerate(BRIEFS, 1):
        add("reason", f"G{n:02}", job, (source[sample], translation), (why, why_en), sample=sample)
    return result
