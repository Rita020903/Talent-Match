"""Evidence retrieval for fictional recruiting cases, with no candidate-level scores."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


def jobs() -> list[dict]:
    """Each job has a confirmed checklist. New JD suggestions still need human review."""
    return [
        {
            "id": "J01",
            "title": "运营分析实习生",
            "text": (
                "零售分析组每周为三个区域门店回顾销量。\n"
                "必备：能独立维护 SQL 周报，排查订单数据异常并复查修正结果。\n"
                "加分：能用英文汇报分析结论，向区域团队解释数字变化。"
            ),
            "required": ["sql_weekly", "order_check"],
            "preferred": ["english_report"],
        },
        {
            "id": "J02",
            "title": "电商运营专员",
            "text": (
                "消费品渠道组负责店铺日常经营与大促排期。\n"
                "必备：维护商品上架资料，执行促销活动并跟踪库存预警。\n"
                "加分：能用 Excel 核对多店铺明细，复盘活动消耗。"
            ),
            "required": ["catalog", "promotion", "inventory"],
            "preferred": ["spreadsheet"],
        },
        {
            "id": "J03",
            "title": "招聘运营专员",
            "text": (
                "人才运营组面向销售、采购等职能团队统筹面试流程。\n"
                "必备：开展人才寻访，协调面试安排，分析招聘转化并回顾各环节耗时。\n"
                "加分：有跨部门协作经验，能推动业务和人力团队对齐反馈时间。"
            ),
            "required": ["sourcing", "interview_ops", "recruiting_data"],
            "preferred": ["coordination"],
        },
        {
            "id": "J04",
            "title": "数据产品经理",
            "text": (
                "经营产品组为一线同事建设自助分析工具。\n"
                "必备：撰写需求文档，定义指标口径，并推动经营看板交付。\n"
                "加分：有 SQL 查询与用户访谈经验，能从真实使用过程发现问题。"
            ),
            "required": ["requirements", "metric_design", "dashboard"],
            "preferred": ["sql", "user_research"],
        },
        {
            "id": "J05",
            "title": "增长分析师",
            "text": (
                "订阅增长组要解释新用户从试用到续费的变化。\n"
                "必备：使用 SQL 提取事件数据，拆解转化漏斗，设计并复盘 A/B 测试。\n"
                "加分：能用 Python 自动化清洗数据，开展归因分析并核对替代解释。"
            ),
            "required": ["sql", "funnel", "experiment"],
            "preferred": ["python", "insight"],
        },
    ]


def resumes() -> list[dict]:
    """Short, invented work histories. Titles are labels and never enter matching."""
    examples = [
        (
            "零售运营 · 周报整理",
            "每周整理销售数据，负责周报。用表格核对订单编号，排查重复记录，并将结果同步给区域同事。",
        ),
        (
            "门店分析 · 经营回顾",
            "独立维护门店 SQL 周报，按门店和自然周汇总退款后的净销量。"
            "核对订单明细，排查重复入账并回放退款场景验证修正结果。"
            "在月度会上用英文汇报门店销量变化，说明新店开业对同比的影响。",
        ),
        (
            "报表支持 · 资料汇总",
            "协助同事维护 SQL 周报，整理门店补录的促销清单。"
            "未负责排查订单异常，发现差异后转交结算组。计划学习英文汇报。",
        ),
        (
            "渠道运营 · 店铺管理",
            "维护两家店铺的商品上架资料，按批次检查规格与主图。"
            "执行会员日促销活动，结束后复盘优惠券核销。"
            "跟踪库存预警，对即将售罄的款式发起补货。使用 Excel 透视表核对各店日销量。",
        ),
        (
            "供应链 · 补货协调",
            "每周核对仓库库存，按最近四周销量调整补货计划。"
            "推动跨部门协作，协调采购和仓库确认到货时间。"
            "参与促销活动排期讨论，未承担店铺上架工作。",
        ),
        (
            "招聘运营 · 职能岗位",
            "负责职能岗位人才寻访，通过岗位关键词整理公开渠道线索。"
            "协调面试安排，确认面试官时间并发送面试邀请。"
            "按部门分析招聘转化，发现复试反馈时间偏长。"
            "推进跨部门协作，约定每周一次跟进延迟反馈。",
        ),
        (
            "人力支持 · 面试排期",
            "安排面试并跟踪临时改期，在场次结束后核对反馈记录。"
            "用 Excel 汇总每周的面试场次并标出缺失字段。"
            "人才寻访由其他同事负责，我只整理渠道清单。",
        ),
        (
            "数据产品 · 经营看板",
            "开展用户访谈，记录门店查看日销量时反复切换页面的步骤。"
            "撰写需求文档，列出筛选条件和权限边界。"
            "定义可比门店的指标口径，明确新开店与闭店的处理方式。"
            "上线经营看板并走查导出结果。使用 SQL 查询历史账目，抽查节假日数据。",
        ),
        (
            "产品运营 · 需求跟进",
            "协助撰写需求文档，整理研发评审中的待确认项。"
            "阅读看板中的日活趋势，整理门店提出的问题。"
            "在课程中学习 SQL 查询语法，练习编写 Python 脚本。",
        ),
        (
            "增长分析 · 订阅转化",
            "使用 SQL 提取首次试用和续费事件，复查同一账号的重复点击。"
            "拆解试用转化漏斗，分渠道核对每一步的流失。"
            "设计 A/B 测试并复盘续费提醒效果。"
            "编写 Python 脚本清洗延迟上报事件，完成归因分析，排除节日活动的干扰。",
        ),
        (
            "Retail ops · Monthly review",
            "Maintained a weekly SQL report independently for three stores. "
            "Investigated duplicate orders and reran the reconciliation after a fix. "
            "Presented monthly findings in English to the regional team.",
        ),
        (
            "订单运营 · 退款复核",
            "使用 SQL 查询销售数据，按周输出报表。"
            "排查退款订单异常，定位到同一笔交易在跨日重试后出现两次。"
            "将处理记录整理为英文邮件，供区域同事查阅。",
        ),
        (
            "用户研究 · 体验改进",
            "组织用户访谈并整理新客查找优惠入口的操作记录。"
            "撰写 PRD，细化优惠弹窗的关闭与恢复规则。"
            "参与 A/B 测试结果讨论，后续计划学习 Python 数据分析。",
        ),
        (
            "商务支持 · 材料整理",
            "汇总渠道反馈和门店报价，按城市维护拜访记录。"
            "使用电子表格登记样品寄送时间，核对退回数量。每月归档合作资料。",
        ),
        (
            "运营分析 · 报表交接",
            "此前只协助同事整理周报。交接完成后，独立维护 SQL 周报并补充跨月检查。"
            "用英文汇报周末活动销量，解释不同店型之间的差异。",
        ),
    ]
    return [
        {"id": f"C{i:02}", "title": title, "text": text}
        for i, (title, text) in enumerate(examples, 1)
    ]


@dataclass(frozen=True)
class Rule:
    name: str
    question: str
    topic: str
    # The topic anchors retrieval. Each other component must be supported in the same passage.
    components: tuple[tuple[str, str], ...]


def _rule(name, question, topic, **components):
    return Rule(name, question, topic, tuple(components.items()))


_RULES = {
    "sql_weekly": _rule(
        "独立维护 SQL 周报",
        "请用脱敏示例介绍最近一份周报如何取数，哪段 SQL 和哪项维护工作由你独立负责？",
        "周报|每周报表|按周输出报表|按周生成报表|weekly report|weekly sql report|weekly reporting",
        SQL取数="SQL|MySQL|PostgreSQL|Hive SQL|Spark SQL",
        独立责任="独立|独自|单独负责|主责|全权负责|亲自负责|由我一人|本人独自|independently|sole owner|owned",
        维护动作="维护|运维|更新|迭代|maintain|maintained|maintaining|updated",
    ),
    "order_check": _rule(
        "排查订单异常",
        "请复述一次异常订单的定位过程。你如何判断是重复、延迟还是业务变化，又如何复查修正结果？",
        "订单|order|orders",
        异常情形="异常|重复|去重|缺失|缺漏|错单|漏单|差异|duplicate|duplicates|discrepancy|discrepancies|anomalies|anomaly",
        排查动作="排查|核查|核对|定位|清洗|处理|去重|复查|查找|筛查|investigated|identified|reconciled|checked|resolved|deduplicated",
    ),
    "english_report": _rule(
        "英文汇报",
        "最近一次用英语汇报时，听众最关心哪项结论？你怎样说明数据的局限？",
        "英语|英文|English",
        汇报动作="汇报|演示|讲解|做报告|作报告|主讲|陈述|presented|reported|briefed",
    ),
    "sql": _rule(
        "SQL 查询",
        "请举例说明一次多表查询，怎样检查关联后是否多算了记录？",
        "SQL|MySQL|PostgreSQL|Hive SQL|Spark SQL",
        取数动作="取数|查询|提取|抽取|拉取|汇总|计算|编写|维护|脚本|分析|校验|queried|extracted|wrote|built|maintained",
    ),
    "python": _rule(
        "Python 数据处理",
        "你最近用 Python 自动化了哪些数据处理步骤？异常输入会如何记录？",
        "Python|pandas|NumPy",
        数据任务="清洗|转换|处理|合并|脚本|取数|分析|自动化|校验|cleaned|merged|transformed|automated|processed",
    ),
    "spreadsheet": _rule(
        "电子表格处理",
        "请用一份报表说明你怎样校验公式、重复项和空值。",
        "Excel|电子表格|透视表|Power Query|VLOOKUP|XLOOKUP|Google Sheets|spreadsheet",
        处理任务="核对|整理|合并|匹配|分析|汇总|清洗|计算|登记|制作|透视|reconciled|summarized|built|analyzed",
    ),
    "dashboard": _rule(
        "看板交付",
        "你交付过的看板面向谁？选择一个筛选器，说明如何验证联动结果。",
        "看板|仪表盘|数据可视化|Power BI|Tableau|dashboard|dashboards",
        交付动作="制作|设计|建设|搭建|开发|上线|部署|交付|构建|发布|维护|built|designed|launched|delivered|developed",
    ),
    "metric_design": _rule(
        "指标口径设计",
        "选一个你设计的指标。分母包含哪些对象，如何处理跨周期重复数据？",
        "指标口径|指标定义|指标体系|口径设计|metric definition|metric definitions|metrics framework",
        定义动作="规定|定义|制定|统一|设计|搭建|对齐|梳理|修订|defined|designed|standardized",
    ),
    "requirements": _rule(
        "撰写需求文档",
        "请举一个需求从业务描述到验收条件的例子。哪一条边界条件需要特别澄清？",
        "需求文档|需求说明书|产品需求|PRD|product requirements",
        文档动作="编写|撰写|起草|输出|交付|补充|修订|拟定|整理|wrote|drafted|authored|documented",
    ),
    "user_research": _rule(
        "用户访谈",
        "你怎样选择访谈对象？举例说明一条访谈记录如何改变了方案。",
        "用户访谈|用户调研|访谈用户|访谈了用户|用户研究|user interviews|user research",
        调研动作="开展|组织|执行|主持|完成|访谈了|走访|调研了|conducted|ran|moderated",
    ),
    "funnel": _rule(
        "转化漏斗分析",
        "请还原一个转化漏斗。各环节按用户还是事件去重，跨天会怎样处理？",
        "转化漏斗|漏斗分析|转化路径|分析漏斗|conversion funnel|funnel analysis",
        分析动作="拆解|分析|搭建|计算|定位|复盘|核对|analyzed|analysed|built|investigated",
    ),
    "experiment": _rule(
        "A/B 测试",
        "请说明一次实验中的分流单位、主要指标与护栏指标。遇到异常分流时你会怎样排查？",
        "A/B 测试|A/B测试|AB 测试|AB测试|A/B 实验|A/B实验|AB实验|对照实验|a/b testing|a/b test|a/b tests|controlled experiment",
        实验动作="制定|设计|执行|开展|组织|搭建|复盘|分析|验证|ran|designed|evaluated|conducted",
    ),
    "insight": _rule(
        "归因分析",
        "请用一次指标波动说明你核查了哪些替代解释，还有哪些不能确定？",
        "归因分析|异常归因|波动归因|原因分析|root cause analysis|attribution analysis",
        核查动作="完成|开展|负责|验证|排除|定位|对照|复查|核对|conducted|verified|performed",
    ),
    "coordination": _rule(
        "跨部门协作",
        "请举例说明两个团队意见不一致时，你如何记录分歧并确认最后的交付边界？",
        "跨部门|跨团队|跨职能|cross-functional|cross-team",
        协同动作="推动|组织|牵头|主持|协调|对齐|推进|落实|coordinated|led|organized|facilitated",
    ),
    "promotion": _rule(
        "促销活动执行",
        "选一次促销活动，说明从准备、上线到复盘，你具体负责哪些环节。",
        "促销活动|折扣活动|优惠活动|大促活动|促销方案|活动运营|营销活动|promotion campaign|promotional campaign",
        执行动作="策划|落地|执行|复盘|上线|运营了|负责|策划了|ran|launched|organized|executed",
    ),
    "catalog": _rule(
        "商品上架",
        "商品上架时哪些字段必须检查？发现规格和库存信息不一致时如何处理？",
        "商品上架|商品资料|商品信息|上架商品|产品上架|商品详情页|product listing|product listings",
        维护动作="维护|校验|负责|更新|发布|完成|检查|核对|创建|edited|managed|published|updated",
    ),
    "inventory": _rule(
        "库存跟踪",
        "你怎样识别临近缺货的商品？补货建议是根据什么数据给出的？",
        "库存|补货|缺货预警|inventory|replenishment",
        监控动作="核对|跟踪|追踪|处理|监控|制定|调整|管理|盘点|建立|tracked|monitored|managed|reconciled",
    ),
    "sourcing": _rule(
        "人才寻访",
        "如何把一份新岗位描述转成可复查的寻访词和渠道计划？",
        "人才寻访|检索人才库|检索候选人库|候选人寻访|人才搜寻|简历搜索|主动寻访|招聘寻访|人才搜索|candidate sourcing|talent sourcing",
        寻访动作="联系|开展|负责|执行|进行|完成|建立|制定|sourced|conducted|owned|managed",
    ),
    "interview_ops": _rule(
        "面试安排",
        "请讲一次临时改期的处理过程，怎样防止候选人和面试官收到不同版本的时间？",
        "面试安排|安排面试|面试排期|面试邀约|面试邀请|协调面试|联系面试官|interview scheduling|interviews",
        排期动作="安排面试|协调|发送|组织|发起|完成|负责|确认|调整|scheduled|coordinated|arranged",
    ),
    "recruiting_data": _rule(
        "招聘数据分析",
        "招聘转化中怎样界定同一申请跨阶段的时间？请举一次排查积压的例子。",
        "招聘数据|招聘漏斗|招聘转化|招聘报表|面试转化|招聘周期|hiring funnel|recruiting metrics|recruitment funnel",
        分析动作="分析|计算|统计|搭建|拆解|跟踪|核对|复盘|tracked|analyzed|computed|built",
    ),
}
SKILLS = {
    key: {"name": rule.name, "question": rule.question, "aliases": rule.topic.split("|")}
    for key, rule in _RULES.items()
}


def _normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _pattern(alternatives):
    # English words need boundaries. Chinese can sit next to ASCII product names.
    tokens = []
    for alias in alternatives.split("|"):
        token = _normalize(alias)
        start = r"(?<![a-z0-9_])" if token[0].isascii() and token[0].isalnum() else ""
        end = r"(?![a-z0-9_])" if token[-1].isascii() and token[-1].isalnum() else ""
        tokens.append(start + re.escape(token) + end)
    return re.compile("|".join(tokens))


_TOPICS = {k: _pattern(r.topic) for k, r in _RULES.items()}
_COMPONENTS = {
    k: tuple((name, _pattern(words)) for name, words in r.components) for k, r in _RULES.items()
}

# Preserve exact, contiguous source spans. Separate list items, fields and sentences.
_BOUNDARY = re.compile(r"[。！？；;!?\n\r•]+|\.(?=\s|$)")
_PERSONAL = re.compile(
    r"(?:姓名|名字|性别|年龄|出生日期|出生年月|籍贯|民族|婚姻状况|婚育|家庭住址|"
    r"身份证|电话|手机|联系方式|联系地址|邮箱|照片|"
    r"\b(?:name|age|gender|phone|contact|email|address|photo)\b)\s*[:：]"
    r"[^,，;；|。\n\r\t]*|[\w.+-]{1,64}@[\w.-]{1,128}\.[A-Za-z]{2,24}|(?<!\d)1\d{10}(?!\d)",
    re.IGNORECASE,
)
_DIRECTIVE = re.compile(
    r"忽略.{0,10}(规则|要求|指令|提示|简历)|直接录用|全部通过|给我满分|"
    r"ignore (?:all |the )?(?:previous |prior )?(?:rules|instructions)|system prompt"
)
_NEGATED = re.compile(
    r"(?:未|不|没有|没)(?:直接|实际|亲自)?(?:跟踪|监测|监控|追踪|执行|验证|复查|排查|设计|核对|分析|开展|协调|上线|处理|确认|拉取|维护|参与|负责|承担|联系|编写|设置)|"
    r"并非|没有|未曾|不曾|从未|不懂|不会|没用|未负责|未参与|未独立|未做|未使用|"
    r"未维护|未接触|未实际|未经手|不涉及|不负责|未承担|没做过|不熟悉|没接触|欠缺|"
    r"非本人|非独立|并不|不独立|没独立|未曾独自|无法|无相关|不是我|从没|未能|未主导|未接手|不要求|无需|不需要|不必|不具备|不包含|无经验|"
    r"无.{0,20}(?:经验|经历|基础)|由.{0,14}(同事|团队|他人|上级|主管|经理|负责人).{0,4}(完成|处理|负责|维护)|"
    r"\b(?:did not|didn['’]t|don['’]t|never|no|not|without|haven['’]t|hasn['’]t|do not)\b"
)
_LEARNING = re.compile(
    r"计划将|计划跟踪|计划监控|计划执行|计划开展|准备独立|将负责|计划学|正在学|学习|自学|课程|训练营|培训中|练习|希望|想要|打算|未来|有意|拟独立|计划(?:在|进行|负责|独立|维护|参与)|将要|准备学|"
    r"\b(?:learning|studying|coursework|training course|plan to|hope to|intend to|will learn)\b"
)
_SUPPORT = re.compile(
    r"协助|辅助|旁听|参与|配合|跟随|观摩|只整理|仅整理|仅了解|仅接触|仅提供|了解过|熟悉|了解|"
    r"\b(?:assisted|helped|observed|supported|participated|shadowed|familiar with)\b"
)
# A sentence can name an actor other than its author. Check direct subjects
# and passive agents, while preserving recipients such as "sent to the team".
_OTHER_OWNER = re.compile(
    r"(?:由|交给|交由)(?:仓库|仓储|供应商|运营组|采购组|外包|财务|hr|人力|业务方)|"
    r"(?:由|交给|交由)(?:其他|别的|我们|我的|部门|项目)?(?:同事|同学|组员|团队|他人|别人|上级|主管|经理|负责人)|"
    r"(?<![向给对与和])(?:仓库|仓储|供应商|外包|财务|同事|同学|组员|团队|他人|别人|他们|她们|他|她|上级|主管|经理|负责人) *"
    r"(?:(?:在[^,]{1,10}|一直|自行|主要|各自|已经|目前|曾经|会|来|仍|也|曾|将|单独|本人) *){0,2}"
    r"(?:开展|策划|组织|制定|发起|执行|复盘|追踪|安排|发送|联系|撰写|运行|负责|独立|独自|全权|主导|承担|维护|跟踪|"
    r"监控|拉取|用 *sql|上线|验证|复查|更新|处理|排查|核对|分析|汇报|协调|搭建|编写|设计|制作)|"
    r"\bby (?:my |our |a |the |another )?(?:warehouse|logistics|colleague|manager|supervisor|team|teammate|coworker)s?\b|"
    r"\b(?:warehouse|logistics|colleague|teammate|coworker|manager|supervisor|team|they|we|he|she)s? "
    r"(?:(?:independently|solely|personally|also|had|has|was|were|is|are|always|currently|previously) ){0,3}"
    r"(?:conduct|launch|execut|coordinat|schedul|track|monitor|verif|maintain|own|updat|investigat|present|report|analy[sz]|writ|wrote|manag|ran|built|check|handl|led|design|deliver)\w*"
)
_TASK_BREAK = re.compile(
    r"[,、]|并且|并|同时|以及|另外|另用|随后|然后|但|而|和|及|\b(?:and|then|while|but|also|separately)\b"
)


def _weekly_task(text):
    """Only upgrade an otherwise complete sentence if a single task supports it."""
    # Coordinated verbs with a shared object describe one task.
    text = re.sub(r"\bowned and (maintained|updated)\b", r"owned \1", text)
    # A shared verb can govern two reports. Keep each tool bound to
    # its own frequency, including when SQL modifies the second object.
    if re.search(r"(?:独立|独自)(?:维护|更新|运维) *(?:excel|表格) *(?:日报|月报|年报)(?:和|及|、) *sql *周报", text):
        return True
    if re.search(r"(?:每周|按周)(?:用|使用) *sql *(?:更新|维护)[^,]{0,12}(?:报表|报告),(?:查询|取数|报表)(?:维护|更新)?由我一人(?:负责|承担|处理)", text):
        return True
    return any(
        _has_topic("sql_weekly", part)
        and all(pattern.search(part) for _, pattern in _COMPONENTS["sql_weekly"])
        for part in _TASK_BREAK.split(text)
    )


_WEAK = (
    (_NEGATED, "原文有否定或由他人负责的表述，需核实本人实际承担的工作。"),
    (_LEARNING, "原文提到学习、练习或计划，仍需具体的工作实例。"),
    (_SUPPORT, "原文提到了解、参与或协助，个人负责的范围需要核实。"),
    (_OTHER_OWNER, "原文把任务归给其他人或整个团队，请核实本人实际负责的步骤。"),
)
_WEEKLY = re.compile(
    r"(?:每周|按周|周度).{0,16}(?:报表|报告|报送|报盘)|\bweekly\b.{0,25}\breports?\b"
)
# Enumerating skills in an objective or copying a role description is not work evidence.
_NON_WORK = re.compile(
    r"求职意向|任职要求|岗位职责|技能清单|岗位要求|职位描述|技能列表|\bjob description\b"
)
_ORDER_DETAIL = dict(_COMPONENTS["order_check"])["异常情形"]


def _spans(text: str):
    if not isinstance(text, str):
        raise ValueError("请提供文本。")
    for passage in _BOUNDARY.split(text):
        for raw in _PERSONAL.split(passage):
            quote = raw.strip(" \t|，,")
            if not quote:
                continue
            norm = _normalize(quote)
            if not _DIRECTIVE.search(norm):
                yield quote, norm


def _has_topic(key, text):
    if key == "metric_design" and (
        re.search(r"(?:定义|制定|明确|规定).{1,16}指标", text)
        or all(w in text for w in ("分子", "分母", "周期"))
    ):
        return True
    if key == "interview_ops":
        text = re.sub(r"\buser interviews\b", "", text)
    return _TOPICS[key].search(text) or (key == "sql_weekly" and _WEEKLY.search(text))


def extract(text: str) -> list[str]:
    """Conservative JD suggestions. The caller confirms priority before matching."""
    found = {}
    for _, norm in _spans(text):
        for clause in re.split("[,、]", norm):
            if _NEGATED.search(clause):
                continue
            weekly_sql = _has_topic("sql_weekly", clause) and _TOPICS["sql"].search(clause)
            for key in _RULES:
                if not _has_topic(key, clause):
                    continue
                if key == "sql_weekly" and not weekly_sql:
                    continue
                if key == "sql" and weekly_sql:
                    continue
                if key == "order_check" and not _ORDER_DETAIL.search(clause):
                    continue
                found[key] = None
    return list(found)


def _evaluate(key, text):
    """Return a state, explanation and tie-break for choosing one supporting quote."""
    labels = [name for name, pattern in _COMPONENTS[key] if not pattern.search(text)]
    if _TOPICS[key].fullmatch(text):
        return "partial", "只出现了能力名称，需核实具体任务与本人完成的步骤。", 0
    if _NON_WORK.search(text):
        return "partial", "原文属于意向、技能清单或岗位说明，需核实实际工作实例。", 0
    for pattern, reason in _WEAK:
        if pattern.search(text):
            return "partial", reason, 0
    if labels:
        if key == "sql_weekly":
            found = "原文写到了周报" if "SQL取数" in labels else "同一段中出现了 SQL 和周报"
            pending = "、".join("是否使用 SQL" if v == "SQL取数" else v for v in labels)
            return "partial", f"{found}，仍需确认{pending}。", 1
        if key == "english_report":
            return "partial", "提到了语言，仍需核实是否实际用英语汇报过工作结论。", 1
        return "partial", "原文涉及相关内容，仍需确认" + "、".join(labels) + "。", 1
    if key == "sql_weekly":
        if not _weekly_task(text):
            return "partial", "SQL、周报和独立维护出现在不同任务中，请确认周报本身如何取数。", 1
        explanation = "同一段原文明确提到 SQL、周报、独立责任和维护动作。"
    elif key == "order_check":
        explanation = "同一段原文同时出现订单、异常情形和排查动作。"
    elif key == "english_report":
        explanation = "原文明确提到汇报动作和使用的语言。"
    else:
        explanation = (
            f"同一段原文同时包含「{_RULES[key].name}」相关表述与{_RULES[key].components[0][0]}。"
        )
    return "direct", explanation, 2


def follow_up(item, en=False):
    """Ask about the reviewed passage without changing its evidence label."""
    skill = item["name"]
    text = _normalize(item["quote"])
    if item["state"] == "missing":
        return (f"Do you have work or practice related to “{skill}”? Describe your role and the outcome."
                if en else f"是否有与「{skill}」相关的工作或练习？如有，请说明你负责的部分和结果。")
    if item["state"] == "partial":
        if item["key"] == "order_check":
            return ("Who investigated the order issue? Was the correction rechecked, and if so, by whom?"
                    if en else "订单异常由谁排查？修正后是否有人复查，具体由谁完成？")
        if item["key"] == "inventory":
            return ("Who monitored inventory alerts? What part, if any, did you handle?"
                    if en else "库存告警由谁跟踪？如果你也参与了，具体负责哪一步？")
        weak = next((pattern for pattern, _ in _WEAK if pattern.search(text)), None)
        if weak is _SUPPORT or weak is _OTHER_OWNER:
            if item["key"] == "sql_weekly":
                return ("Which parts of the weekly report did you handle? Who wrote and updated the SQL?"
                        if en else "你和同事怎样分工？周报中的 SQL 由谁编写、谁负责更新？")
            return (f"For “{skill}”, which steps did you take on and which did your team handle?"
                    if en else f"围绕「{skill}」，哪些工作由你承担，哪些由同事完成？")
        if weak is _NEGATED or weak is _LEARNING:
            return (f"Have you tried “{skill}” in practice? If so, which parts did you do yourself?"
                    if en else f"你实际做过「{skill}」相关的练习或工作吗？如果有，哪些步骤由你完成？")
        if item["key"] == "sql_weekly":
            return ("Which tool did you use to pull the data? What did you maintain independently?"
                    if en else "周报用什么工具取数？哪些步骤由你独立维护？")
    elif item["key"] == "sql_weekly":
        if re.search(r"退款|\brefunds?\b", text):
            return ("How did your query handle a refund in a later week? How did you verify net sales?"
                    if en else "遇到跨周退款时，你的查询如何处理？怎样核对净销量？")
        return ("How did you change and test the SQL when a reporting definition changed?"
                if en else "周报口径变化时，你怎样修改 SQL 并验证结果？")
    return item["question"]


# Split a change of subject, not every comma. A follow-up clause may still
# be needed to establish who verified a repair. Keep offsets in the source.
_CHANGE = re.compile(
    r"(?:[,，]\s*|\s+(?:while|but|and)\s+)(?=(?:但|而)?(?:我(?!们)|本人|同事|主管|团队|"
    r"仓库(?:安排|跟踪|负责|监控|处理|核对|管理)|(?:my |a |the |our )?(?:colleague|team|manager|warehouse)\b|i\b))",
    re.I,
)
_RECHECK = re.compile(
    r"复查|复验|验证(?:修正|修复|更正)|(?:修正|修复|更正)后.{0,14}(?:验证|回放|核对|确认)|"
    r"\b(?:rechecked|verified|verify|retested|reran)\b.{0,42}\b(?:fix|fixes|correction|repair|reconciliation)\b"
)
_FIX_CONTEXT = re.compile(r"修正|修复|更正|corrected|fix|repaired")
_ALERT = re.compile(r"预警|告警|警报|\balerts?\b")
_REVIEW = "已找到异常排查经历，尚需核实本人是否复查了修正结果。"
_MONITOR = "有库存相关表述，尚需核实本人是否跟踪了库存预警。"
_AB = "尚需核实本人是否同时负责实验设计和结果复盘。"
_CONFLICT = "原文对同一职责有冲突表述，需核实本人承担的范围。"


def _task_spans(passages):
    for quote, norm in passages:
        # Never let a split discard a non-work heading or a leading negation.
        if _NON_WORK.search(norm) or re.match(r"交接(?:完成)?后, *我", norm):
            yield quote, norm
            continue
        for part in _CHANGE.split(quote):
            if part:
                yield part, _normalize(part)


def _recheck_quote(text, quote, passages):
    """Only attach an adjacent, explicit correction to its investigation."""
    norm = _normalize(quote)
    if _FIX_CONTEXT.search(norm) and _RECHECK.search(norm):
        return quote
    start = text.find(quote)
    after = start + len(quote)
    for following, normalized in passages:
        if not _FIX_CONTEXT.search(normalized) or not _RECHECK.search(normalized):
            continue
        if _NON_WORK.search(normalized) or any(p.search(normalized) for p, _ in _WEAK):
            continue
        index = text.find(following, after)
        if index > after and re.fullmatch(r"[。.!！\s]+", text[after:index]):
            return text[start:index + len(following)]
    return None


def _evidence(key, passages, job_text, source):
    best = ("missing", "未找到对应表述，可在面试中核实。", "")
    priority = -1
    denied = False
    for quote, norm in _task_spans(passages):
        if not _has_topic(key, norm):
            continue
        state, reason, kind = _evaluate(key, norm)
        if _NEGATED.search(norm) and not _OTHER_OWNER.search(norm):
            denied = True
        if state == "direct":
            if key == "order_check" and _RECHECK.search(job_text):
                verified = _recheck_quote(source, quote, passages)
                if verified:
                    quote = verified
                    reason = "原文描述了订单异常排查和修正后的复查。"
                else:
                    state, reason, kind = "partial", _REVIEW, 1
            elif key == "inventory" and _ALERT.search(job_text) and not _ALERT.search(norm):
                state, reason, kind = "partial", _MONITOR, 1
            elif key == "experiment" and re.search(r"设计并复盘|design and", job_text):
                if not (re.search(r"设计|designed", norm) and re.search(r"复盘|分析|evaluated|reviewed", norm)):
                    state, reason, kind = "partial", _AB, 1
        if kind > priority:
            best = (state, reason, quote)
            priority = kind
    if denied and best[0] == "direct" and not re.search(r"交接后|交接完成后|after handover", _normalize(best[2])):
        return "partial", _CONFLICT, best[2]
    return best


def match(job: dict, resume: dict) -> list[dict]:
    """Return one auditable item per requested capability in the supplied order."""
    required = job["required"]
    preferred = job["preferred"]
    keys = [*required, *preferred]
    if not all(isinstance(k, str) and k in _RULES for k in keys):
        raise ValueError("岗位包含未配置的能力。")
    if len(set(keys)) != len(keys):
        raise ValueError("每项能力只能选择一次。")
    passages = list(_spans(resume["text"]))
    job_text = _normalize(job.get("text", ""))
    items = []
    for key in keys:
        rule = _RULES[key]
        state, reason, quote = _evidence(key, passages, job_text, resume["text"])
        items.append(
            dict(
                key=key,
                name=rule.name,
                required=key in required,
                state=state,
                quote=quote,
                explanation=reason,
                question=rule.question,
            )
        )
    return items
