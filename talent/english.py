"""English demo sources and review language. Imported documents are never translated."""

JOBS = {
    "J01": (
        "Operations Analyst Intern",
        "The retail analytics team reviews weekly store sales across three regions.\n"
        "Required: Independently maintain a weekly SQL report, investigate order anomalies and verify fixes.\n"
        "Preferred: Present findings in English and explain trends to regional teams.",
    ),
    "J02": (
        "E-commerce Operations Specialist",
        "The consumer goods team runs stores and schedules sales events.\n"
        "Required: Maintain product listings, run a promotional campaign and track inventory alerts.\n"
        "Preferred: Reconcile store records in Excel and review campaign spending.",
    ),
    "J03": (
        "Recruiting Operations Specialist",
        "The recruiting team coordinates interviews for sales, procurement and other business functions.\n"
        "Required: Manage candidate sourcing and interview scheduling, analyze the hiring funnel and review time at each stage.\n"
        "Preferred: Lead cross-functional work and align feedback deadlines with hiring teams and HR.",
    ),
    "J04": (
        "Data Product Manager",
        "The product team builds self-service analytics tools for frontline staff.\n"
        "Required: Write product requirements, agree on metric definitions and deliver business dashboards.\n"
        "Preferred: Use SQL queries and user interviews to find problems in real workflows.",
    ),
    "J05": (
        "Growth Analyst",
        "The subscription growth team studies changes in trial and renewal behavior.\n"
        "Required: Extract events with SQL, analyze the conversion funnel and design and review A/B tests.\n"
        "Preferred: Automate data cleaning in Python and conduct root cause analysis that checks alternative explanations.",
    ),
}

RESUMES = {
    "C01": (
        "Retail operations · Weekly reports",
        "Compiled weekly sales data and handled the weekly report. "
        "Checked order IDs in a table, investigated duplicate records and shared results with regional staff.",
    ),
    "C02": (
        "Store analytics · Business reviews",
        "Maintained a weekly SQL report independently, aggregating net sales after refunds by store and calendar week. "
        "Investigated duplicate order entries and replayed refund scenarios to verify the fix. "
        "Presented store sales trends in English at a monthly meeting and explained the impact of new stores on annual growth.",
    ),
    "C03": (
        "Reporting support · Data collection",
        "Helped a colleague maintain a weekly SQL report and compiled promotions added by stores. "
        "Did not investigate order anomalies and passed discrepancies to settlement staff. "
        "Plan to learn how to present findings in English.",
    ),
    "C04": (
        "Channel operations · Store management",
        "Managed product listings for two stores and checked specifications and primary images by batch. "
        "Ran a promotional campaign for members and reviewed coupon redemptions. "
        "Tracked inventory alerts and requested replenishment for items close to selling out. "
        "Reconciled daily sales by store using Excel pivot tables.",
    ),
    "C05": (
        "Supply chain · Replenishment",
        "Reconciled warehouse inventory weekly and adjusted replenishment plans using four weeks of sales. "
        "Coordinated cross-functional work between procurement and warehouse teams to confirm arrival times. "
        "Participated in promotional campaign scheduling and did not handle store uploads.",
    ),
    "C06": (
        "Recruiting operations · Business roles",
        "Owned candidate sourcing for business roles and organized public leads using job keywords. "
        "Coordinated interview scheduling, confirmed interviewer availability and sent invitations. "
        "Analyzed the hiring funnel by department and found long waits for second-round feedback. "
        "Led cross-functional work to set up weekly checks on delayed feedback.",
    ),
    "C07": (
        "HR support · Interview scheduling",
        "Scheduled interviews, tracked last-minute changes and checked feedback after each session. "
        "Summarized weekly interview counts in Excel and flagged missing fields. "
        "A colleague handled candidate sourcing and I only compiled the channel list.",
    ),
    "C08": (
        "Data products · Sales dashboard",
        "Conducted user interviews to document repeated page switches when stores checked daily sales. "
        "Wrote product requirements covering filters and access controls. "
        "Standardized metric definitions for comparable stores, including new openings and closures. "
        "Launched a sales dashboard and checked the exports. "
        "Queried historical accounts in SQL and spot-checked holiday records.",
    ),
    "C09": (
        "Product operations · Requirements",
        "Helped draft product requirements and logged open questions during engineering reviews. "
        "Read daily active user trends on a dashboard and compiled feedback from stores. "
        "Studied SQL queries and practiced writing Python scripts in coursework.",
    ),
    "C10": (
        "Growth analytics · Subscriptions",
        "Extracted trial and renewal events with SQL and checked for repeated clicks by account. "
        "Analyzed the trial conversion funnel for drop-off by channel at each step. "
        "Designed an A/B test and evaluated renewal reminders. "
        "Cleaned delayed events with Python scripts and conducted root cause analysis to rule out holiday promotions.",
    ),
    # C11 already has an English source.
    "C12": (
        "Order operations · Refund reviews",
        "Queried sales data with SQL and prepared a weekly report. "
        "Investigated refund order anomalies and traced a duplicate to a retry after midnight. "
        "Documented the resolution in an English email for regional staff.",
    ),
    "C13": (
        "User research · Experience improvements",
        "Conducted user interviews and documented how new users found discounts. "
        "Wrote a PRD specifying when to close and restore a discount pop-up. "
        "Participated in A/B test discussions and plan to learn Python analytics.",
    ),
    "C14": (
        "Business support · Records",
        "Compiled channel feedback and store quotes and kept visit records by city. "
        "Reconciled returned sample counts and recorded shipment dates in a spreadsheet. "
        "Archived partnership records monthly.",
    ),
    "C15": (
        "Operations analytics · Reporting handover",
        "Initially helped a colleague compile the weekly report. "
        "After handover, maintained a weekly SQL report independently and added month-end checks. "
        "Presented weekend campaign sales in English and explained differences across store types.",
    ),
}

SKILLS = {
    "sql_weekly": ("Own weekly SQL reporting", "Using an anonymized example, how did you source a recent report? Which queries and maintenance tasks did you handle independently?"),
    "order_check": ("Investigate order anomalies", "Walk me through an order issue. How did you distinguish duplicates from delays or business changes and verify the fix?"),
    "english_report": ("Present findings in English", "In your last presentation in English, which finding mattered most to the audience? How did you explain the limits of the data?"),
    "sql": ("SQL queries", "Describe a multi-table query. How did you check for double counting after the join?"),
    "python": ("Python data processing", "Which data tasks have you recently automated with Python? How do you log unexpected input?"),
    "spreadsheet": ("Spreadsheet analysis", "Using a recent report, explain how you check formulas, duplicates and missing values."),
    "dashboard": ("Dashboard delivery", "Who used your dashboard? Pick a filter and explain how you verified its effect across views."),
    "metric_design": ("Metric definitions", "Describe a metric you designed. Who counts in the denominator and how do you handle duplicates across periods?"),
    "requirements": ("Write product requirements", "Walk through a request from the initial business need to acceptance criteria. Which edge case needed clarification?"),
    "user_research": ("User interviews", "How did you recruit interviewees? Give an example of an observation that changed your proposal."),
    "funnel": ("Conversion funnel analysis", "Reconstruct a conversion funnel. Did you deduplicate users or events at each step? How did you handle activity spanning days?"),
    "experiment": ("A/B testing", "Describe an experiment’s unit of assignment, primary metric and guardrails. How would you investigate an unexpected traffic split?"),
    "insight": ("Root cause analysis", "Describe a metric change. Which alternative explanations did you check and what remains uncertain?"),
    "coordination": ("Cross-functional collaboration", "When two teams disagreed, how did you record their concerns and confirm the final scope?"),
    "promotion": ("Run promotional campaigns", "Choose a promotion. What did you own during preparation, launch and review?"),
    "catalog": ("Product listings", "Which fields do you check before listing a product? How do you resolve conflicting specifications and inventory details?"),
    "inventory": ("Inventory tracking", "How do you identify items at risk of selling out? Which data informs your replenishment plan?"),
    "sourcing": ("Candidate sourcing", "How do you turn a new job description into a reproducible search strategy and channel plan?"),
    "interview_ops": ("Interview scheduling", "Describe a last-minute change. How did you make sure the candidate and interviewer got the same updated time?"),
    "recruiting_data": ("Recruiting analytics", "How do you measure time between hiring stages for one application? Give an example of investigating a backlog."),
}
STATES = {"direct": "Direct evidence", "partial": "Verify", "missing": "Unmentioned"}
STATUS = {"pending": "Pending", "followup": "Follow up", "reviewed": "Reviewed"}
MODES = {"brief": "Manager brief", "interview": "Interview guide"}

_COMPONENTS = {
    "是否使用 SQL": "use of SQL", "独立责任": "independent ownership", "维护动作": "maintenance tasks",
    "异常情形": "the anomaly", "排查动作": "investigation steps", "取数动作": "the query performed",
    "数据任务": "data tasks", "处理任务": "processing steps", "交付动作": "delivery work",
    "定义动作": "work on metric definitions", "文档动作": "documentation work", "调研动作": "research tasks",
    "分析动作": "analysis performed", "实验动作": "experimental work", "核查动作": "verification steps",
    "协同动作": "coordination tasks", "执行动作": "execution steps", "监控动作": "monitoring tasks",
    "寻访动作": "sourcing work", "排期动作": "scheduling tasks",
}
_REASONS = {
    "已找到异常排查经历，尚需核实本人是否复查了修正结果。": "The issue was investigated. Check whether the writer also verified the fix.",
    "有库存相关表述，尚需核实本人是否跟踪了库存预警。": "Inventory is mentioned. Confirm who monitored alerts.",
    "尚需核实本人是否同时负责实验设计和结果复盘。": "Check who designed the experiment and reviewed its results.",
    "原文对同一职责有冲突表述，需核实本人承担的范围。": "There are conflicting descriptions of ownership. Verify the scope.",
    "原文描述了订单异常排查和修正后的复查。": "The passage describes both the order anomaly and verification of the fix.",
    "原文把任务归给其他人或整个团队，请核实本人实际负责的步骤。": "The passage credits someone else or a team. Check which steps the candidate performed.",
    "SQL、周报和独立维护出现在不同任务中，请确认周报本身如何取数。": "SQL and weekly reporting may refer to different tasks. Check how the report itself got its data.",
    "原文有否定或由他人负责的表述，需核实本人实际承担的工作。": "The passage denies responsibility or credits someone else. Verify the candidate’s role.",
    "原文提到学习、练习或计划，仍需具体的工作实例。": "The passage describes learning, practice or plans. Ask for a work example.",
    "原文提到了解、参与或协助，个人负责的范围需要核实。": "The candidate mentions familiarity or a supporting role. Verify their responsibilities.",
    "只出现了能力名称，需核实具体任务与本人完成的步骤。": "Only the skill is named. Check what the candidate did personally.",
    "原文属于意向、技能清单或岗位说明，需核实实际工作实例。": "The passage describes goals, skills or a job description. Ask for a work example.",
    "提到了语言，仍需核实是否实际用英语汇报过工作结论。": "English is mentioned. Verify whether the candidate presented findings in English.",
    "同一段原文明确提到 SQL、周报、独立责任和维护动作。": "One passage states independent ownership and maintenance of a weekly SQL report.",
    "同一段原文同时出现订单、异常情形和排查动作。": "One passage identifies the orders, the anomaly and the investigation.",
    "原文明确提到汇报动作和使用的语言。": "The passage explicitly describes a presentation and the language used.",
    "未找到对应表述，可在面试中核实。": "No matching passage found. Ask about this in the interview.",
}


def reason(text):
    if text in _REASONS:
        return _REASONS[text]
    if text.startswith("同一段原文同时包含"):
        return "One passage describes both the relevant skill and the work performed."
    intro, _, details = text.partition("仍需确认")
    if details:
        lead = {
            "原文写到了周报，": "Weekly reporting is mentioned.",
            "同一段中出现了 SQL 和周报，": "The passage mentions both SQL and weekly reporting.",
        }.get(intro, "The passage mentions related work.")
        return lead + " Verify " + ", ".join(_COMPONENTS[x] for x in details.rstrip("。").split("、")) + "."
    return text


def localize(docs):
    for kind, samples in (("jobs", JOBS), ("resumes", RESUMES)):
        for doc in docs[kind]:
            if doc.get("demo") and doc["id"] in samples:
                title, text = samples[doc["id"]]
                doc.update(title=title, text=text)


def localize_items(items):
    for item in items:
        item["name"], item["question"] = SKILLS[item["key"]]
        item["auto_reason"] = reason(item["auto_reason"])
        if not item["revised"]:
            item["explanation"] = item["auto_reason"]


def section(item, angle):
    skill, quote = item["name"], item["quote"]
    if item["state"] == "missing":
        return (f"No passage supports “{skill}” yet. Verify it with the candidate.",
                f"Do you have work or practice related to “{skill}”? Describe your role and the outcome.")
    if item["state"] == "direct":
        text = f"“{quote}” supports the requirement “{skill}”."
    else:
        text = (f"Check “{quote}” for “{skill}”. " if quote else f"Verify “{skill}”. ") + item["explanation"]
    question = {
        "task": item["question"],
        "ownership": f"For “{skill}”, which steps did you complete and which did your colleagues handle?",
        "check": f"For “{skill}”, how did you check results and resolve discrepancies?",
    }[angle]
    return text, question


def summary(job, resume, mode, supported, gaps):
    if mode == "interview":
        return "Confirm ownership, then check methods and results. " + (
            f"Focus on {gaps}." if gaps else "Start with the examples provided."
        )
    return (f"For {job}, {resume} provides evidence of {supported}. " if supported
            else "This resume provides no direct work examples for the requirements yet. ") + (
        f"Core requirements to verify include {gaps}." if gaps
        else "All core requirements have supporting text. Verify responsibilities and outcomes."
    )
