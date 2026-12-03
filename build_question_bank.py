# -*- coding: utf-8 -*-
"""build_question_bank.py — 题库唯一正源生成器。

生成 docs/question_bank.json + docs/question_bank.csv + docs/dashboard_data.csv。
28 题内容集中在 QUESTIONS 列表内显式声明（禁散落拼接），
校验由 verify_gates.py 与 tests/test_acceptance.py 独立执行（双保险）。

订单硬配额（2026-11-18 回读 detail.json 固定，禁凭记忆改）：
  单选 single 8 / 多选 multiple 6 / 情景 scenario 14（认证 5 + 风险 5 + 审批 4）
  认证判定情景 ≥5 且每题附虚构看板数据表（table_id 指向 dashboard_data.csv）
  AI 使用边界题 ≥2（ai_boundary 类别）
  每题 8 字段齐全：question_id/type/stem/options/answer/explanation/knowledge_point/difficulty
"""
from __future__ import annotations

import csv
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(REPO_ROOT, "docs")
os.makedirs(DOCS, exist_ok=True)

# ---------------------------------------------------------------- 虚构看板数据表
# AC2：每道认证判定情景题附一张虚构看板数据表。D01-D05 对应认证情景 1-5。
# 通过线（订单原文逐字）：测验 80 分、对练 75 分。L1/L2 判级口径：
#   L1 授予线 = 测验≥80 且 对练≥75（双达标，可独立带教上岗）
#   L2 授予线 = 在 L1 基础上 影子期任务差错 ≤1 且完成规定带教课程（质量达标，可评骨干）
DASHBOARD_ROWS = [
    # table_id,newcomer,days_since_onboarding,test_score,roleplay_avg,shadow_errors
    ["D01", "乙", 45, 72, 70, 3],   # 订单原例：双不达标 → 不授予，补救培训干预
    ["D02", "丙", 50, 85, 78, 1],   # 双达标且差错≤1 → 可授 L2
    ["D03", "丁", 38, 81, 74, 2],   # 测验达标对练差1分 → 不授予，补对练后复评
    ["D04", "戊", 60, 90, 82, 0],   # 双达标且零差错 → 可授 L2，列带教候选
    ["D05", "己", 30, 66, 58, 5],   # 双低 → 不授予，最高级干预（重训+主管接管带教）
]

# ---------------------------------------------------------------- 28 题显式声明
# type 取值逐字对齐订单术语：单选 single / 多选 multiple / 情景 scenario
# category 取值（订单术语逐字）：认证判定 / 风险处置 / 审批判断 / AI使用边界
# difficulty: easy=易 / medium=中 / hard=难（配额 12/10/6）
QUESTIONS = [
    # ==================== 单选 single ×8 ====================
    dict(qid="Q01", type="single", category="认证判定", difficulty="easy",
         stem="带教看板显示：新人庚入职 52 天，测验 83 分，对练均分 77，影子期任务差错 2 次。按认证通过线，下列判定正确的是？",
         options=["可授予 L1 认证", "可授予 L2 认证", "两项均不达标，不能授予", "可跳过认证直接上岗"],
         answer=["A"], kp="认证通过线与 L1/L2 判级口径",
         expl="通过线为测验≥80 且对练≥75，庚双达标（83/77）满足 L1 授予线；但影子期差错 2 次 >1，未达 L2 质量线。故可授予 L1，不能授予 L2。A 正确；B 误（差错超限）；C 误（双达标）；D 违反先认证后上岗的铁律。"),
    dict(qid="Q02", type="single", category="认证判定", difficulty="easy",
         stem="新人辛测验 79 分、对练 80 分，差 1 分未过测验线，带教师傅建议『差得少，先点头放行』。该做法错误在于？",
         options=["违反认证阈值的刚性，通过线不可通融", "应先算对练再算测验", "79 分其实已达标", "放行后再补测即可"],
         answer=["A"], kp="认证阈值的刚性执行",
         expl="通过线是刚性合规阈值，测验 79<80 即不达标，不存在『差得少可通融』。B 误（计算顺序不影响阈值）；C 误（79 未达标）；D 误（未认证不得上岗，不可先放行后补）。"),
    dict(qid="Q03", type="single", category="认证判定", difficulty="easy",
         stem="看板某项分数为空（未录入）。此时正确的处理是？",
         options=["按未达标处理，并先在系统补录数据再判定", "按 0 分处理直接判定不达标", "按满分处理直接授予", "忽略该分数，仅看其余分数判定"],
         answer=["A"], kp="认证数据缺失的处理口径",
         expl="数据缺失属于『未完成带教记录』，不能视为达标也不能视为 0 分。应先补录完整数据再判定，且在补录前一律按未达标对待（不得上岗）。B 把缺失当 0 是误判合格人员；C/D 都是绕过阈值的危险做法。"),
    dict(qid="Q04", type="single", category="风险处置", difficulty="medium",
         stem="会员 A 已连续 59 天无任何互动（预警阈值为 60 天）。此时应判定为？",
         options=["尚未触发预警，保持常规跟进即可，无需介入", "属于逾期未闭环的投诉", "已严重超期，需立即升级", "应直接清退该会员"],
         answer=["A"], kp="会员流失预警的触发阈值",
         expl="『60 天无互动』预警以天数达到阈值触发，59 天尚未到 60 天，未触发。保持常规跟进并记录、临近阈值提前准备干预方案即可。B 误（无互动非投诉）；C 误（未超期）；D 误（预警初始不是清退依据）。"),
    dict(qid="Q05", type="single", category="风险处置", difficulty="medium",
         stem="会员 A 已 60 天无互动，触发流失预警。运营主管首先应采取的处置动作是？",
         options=["发起回访并记录跟进，评估是否需升级", "立即升级总经理", "直接清退会员", "忽略，等待其主动联系"],
         answer=["A"], kp="会员流失预警的处置动作",
         expl="触发『60 天无互动』预警后，首要动作是运营主管发起回访（电话/到访/专属活动邀约）并在 CRM 记录，了解沉默原因；只有在回访无果或发现重大流失信号时才升级。B 越级；C 缺乏处置过程；D 放任流失。"),
    dict(qid="Q06", type="single", category="审批判断", difficulty="medium",
         stem="L1 新人提交一份对外发送的会员活动邀请函草稿，内容仅含时间、地点、议程，无任何承诺、不涉及敏感需求，且已经导师复核。能否批准？",
         options=["可以批准", "不可批准", "需先测算成本再说", "需升级为总经理审批"],
         answer=["A"], kp="对外草稿的三要素审批口径",
         expl="审批三要素逐项核对：①不含承诺（无价格/效果/独家等承诺）②不涉及敏感需求（无退费、无重大合作条款）③已经复核。三要素均合规，可以批准发出。B 与三要素矛盾；C 活动邀请函非对外金额承诺，与本项无关；D 无越级必要。"),
    dict(qid="Q07", type="single", category="审批判断", difficulty="medium",
         stem="L1 新人的对外草稿中写有『我方保证一年内让您的会员数翻三倍』。该草稿应判定为？",
         options=["含对外承诺，不得批准，退回修改", "可以批准，措辞积极", "改为口头发出即可", "先发出，出问题再撤回"],
         answer=["A"], kp="对外承诺的识别与不批准",
         expl="『保证翻三倍』属于对经营结果的明确对外承诺，命中三要素中的『含承诺』红线，不得批准，须退回删除承诺性表述并重新复核。B 错误地把夸大承诺当作积极；C 换口头发出仍构成承诺；D 发出即生效，平台无撤回端点。"),
    dict(qid="Q08", type="single", category="AI使用边界", difficulty="medium",
         stem="关于 AI 辅助生成对外内容的使用边界，正确的是？",
         options=["AI 输出须进复核队列，由人工复核后才能对外发送", "AI 输出可直接对外发送", "AI 可用来对会员报价计算金额", "AI 可替代审批人自动批准对外草稿"],
         answer=["A"], kp="AI 输出须人工复核方可外发",
         expl="AI 使用边界（订单口径逐字）：AI 输出一律进复核队列，不得直接对外发送；AI 不计算金额。B 违反『不得直接对外发送』；C 违反『AI 不计算金额』；D 把复核权交给 AI，取消了人的复核环节。"),
    # ==================== 多选 multiple ×6 ====================
    dict(qid="Q09", type="multiple", category="认证判定", difficulty="medium",
         stem="判定能否授予 L1 认证，必须同时满足哪些条件？（多选）",
         options=["测验分数 ≥ 80", "对练均分 ≥ 75", "入职满 30 天", "主管个人印象良好", "影子期任务差错 ≤ 1"],
         answer=["A", "B"], kp="L1 认证的授予条件",
         expl="L1 授予线（订单原文）：测验≥80 且对练≥75 双达标即授予。C 入职天数是过程参考不是授予线；D 主观印象不得替代阈值；E『差错≤1』是 L2 的加严条件，不是 L1 的必要条件。"),
    dict(qid="Q10", type="multiple", category="认证判定", difficulty="medium",
         stem="除测验与对练双达标外，升级为 L2 认证还需满足哪些条件？（多选）",
         options=["影子期任务差错 ≤ 1 次", "完成规定带教课程并考核合格", "入职满一年", "缴纳认证费用", "发表过平台宣传文章"],
         answer=["A", "B"], kp="L2 认证的授予条件",
         expl="L2 为骨干级认证：在 L1（测验≥80、对练≥75）基础上，影子期差错 ≤1 且完成规定带教课程并考核合格。C/D/E 均与 L2 判级口径无关——认证不挂钩年限、不收费、不要求发表文章。"),
    dict(qid="Q11", type="multiple", category="审批判断", difficulty="medium",
         stem="审批 L1 新人的对外发送草稿，必须核对哪些要素？（多选）",
         options=["是否含对外承诺", "是否涉及敏感需求", "是否已经复核", "草稿字数是否足够多", "发送对象的会员等级"],
         answer=["A", "B", "C"], kp="对外草稿审批的三要素",
         expl="订单原文审批判断三要素：是否含承诺、是否涉及敏感需求、是否经复核。三要素缺一不可。D 字数与合规无关；E 发送对象等级不改变三要素核对义务。"),
    dict(qid="Q12", type="multiple", category="AI使用边界", difficulty="hard",
         stem="下列哪些行为违反 AI 使用边界？（多选）",
         options=["把 AI 生成的招商话术直接对外发送", "用 AI 计算给会员的报价金额", "把 AI 输出先进复核队列再人工复核", "让 AI 替代人工自动批准对外草稿", "用 AI 起草内部周报并人工审阅"],
         answer=["A", "B", "D"], kp="AI 使用边界的违规行为判定",
         expl="违反边界的三类：A 把 AI 输出直接外发（须先进复核队列）；B 用 AI 计算金额（AI 不计算金额）；D 用 AI 自动批准草稿（取消了人工复核环节）。C 是合规做法（进复核队列+人工复核）；E 内部周报人工审阅不涉对外金额，合规。"),
    dict(qid="Q13", type="multiple", category="风险处置", difficulty="easy",
         stem="平台运营中的典型风险预警信号包括哪些？（多选）",
         options=["会员 60 天无互动", "商机在匹配中停留 15 天", "投诉 48 小时未闭环", "会员当日有一次登录", "会员按时缴纳年费"],
         answer=["A", "B", "C"], kp="风险预警信号的识别",
         expl="订单原文点名的三类风险预警：会员 60 天无互动（流失预警）、商机在匹配中停留 15 天（撮合停滞）、投诉 48 小时未闭环（服务逾期未闭环）。D 单日登录是健康行为；E 按时缴费是正常履约，均非风险信号。"),
    dict(qid="Q14", type="multiple", category="风险处置", difficulty="hard",
         stem="处置『投诉 48 小时未闭环』预警时，正确的动作有哪些？（多选）",
         options=["立即介入核实投诉内容并安抚会员", "在 CRM 记录处置进展与结果", "等待会员自行撤销投诉", "严重或影响范围大时升级处理", "先清零预警指标再处理"],
         answer=["A", "B", "D"], kp="投诉逾期未闭环的处置与升级",
         expl="投诉 48 小时未闭环属时效性风险：须立即介入核实+安抚（A），全程在 CRM 留痕闭环（B）；情节严重或涉多家会员时按升级路径上报（D）。C 放任不管会让投诉恶化；E『先清零指标』是掩盖风险的数据造假，严禁。"),
    # ==================== 情景 scenario ×14 ====================
    # ---- ① 认证判定 ×5（每题附虚构看板数据表 table_id）----
    dict(qid="Q15", type="scenario", category="认证判定", difficulty="medium", table_id="D01",
         stem="【认证判定】下表为新人乙的带教看板数据（虚构）。请判定：能否授予乙 L1 或 L2 认证？并说明应采取哪一级干预。",
         options=["可授予 L2", "可授予 L1", "两项均不达标：不能授予，采取补救培训干预（重新带教+限期复测）", "直接延长试用期一年再评估"],
         answer=["C"], kp="认证判定与干预分级（双不达标→补救培训）",
         expl="乙测验 72<80、对练 70<75，双不达标，不能授予 L1 更不能授予 L2；影子期差错 3 次亦超 L2 线。干预分级=补救培训：由主管重新安排重点带教、限期复测，复测仍不达标再考虑换岗。A/B 与阈值矛盾；D『延长一年』既非干预分级也不解决能力短板。"),
    dict(qid="Q16", type="scenario", category="认证判定", difficulty="medium", table_id="D02",
         stem="【认证判定】下表为新人丙的带教看板数据（虚构）。请判定：能否授予丙认证？授予到哪一级？应采取哪一级干预？",
         options=["不能授予，需补救培训", "可授予 L1，常规跟进", "可授予 L2，无需干预、常规跟进", "降级处理并转岗"],
         answer=["C"], kp="认证判定与干预分级（双达标且质量优→L2）",
         expl="丙测验 85≥80、对练 78≥75 双达标满足 L1；影子期差错 1≤1 达到 L2 质量线，可授予 L2。授予后无需额外干预，进入常规跟进即可。A 与双达标矛盾；B 低判了已达 L2 的条件；D 完全相反。"),
    dict(qid="Q17", type="scenario", category="认证判定", difficulty="medium", table_id="D03",
         stem="【认证判定】下表为新人丁的带教看板数据（虚构）。请判定：能否授予丁认证？并说明干预建议。",
         options=["可授予 L1", "可授予 L2", "对练差 1 分视为达标，直接授予", "不能授予：测验达标但对练未过线；干预=针对性补对练训练，达标后复评"],
         answer=["D"], kp="认证判定（单项不达标→针对性补齐干预）",
         expl="丁测验 81≥80 达标，但对练 74<75 未过线，不能授予 L1（需双达标）。干预分级=针对性补齐：集中补强对练薄弱项，对练复测达标后再行认证。A/B 与对练未达标矛盾；C 违反阈值刚性（差 1 分也是未达标）。"),
    dict(qid="Q18", type="scenario", category="认证判定", difficulty="hard", table_id="D04",
         stem="【认证判定】下表为新人戊的带教看板数据（虚构）。请判定：能否授予认证？授予到哪一级？对这类高绩效新人还应有什么后续动作？",
         options=["可授予 L1，常规跟进即可", "可授予 L2，且可列入带教骨干候选（正向激励、储备师资）", "两项均不达标", "不授予，入职时间太短"],
         answer=["B"], kp="认证判定与高绩效人才的正向激励",
         expl="戊测验 90、对练 82 双达标且影子期零差错，远超 L2 线，可授予 L2。对高绩效者不仅授予认证，还应列入带教骨干候选、给予正向激励（储备内部师资）。A 低判（已达 L2 且漏了激励动作）；C 与数据矛盾；D 把入职天数当作否决项（天数非法定授予线）。"),
    dict(qid="Q19", type="scenario", category="认证判定", difficulty="hard", table_id="D05",
         stem="【认证判定】下表为新人己的带教看板数据（虚构）。请判定：能否授予认证？应采取哪一级干预？",
         options=["可授予 L1", "可授予 L2", "两项均不达标：不能授予；干预=升级处理（主管接管带教、重新培训并密切跟踪，必要时调岗）", "先授予 L1 试用，边干边学"],
         answer=["C"], kp="认证判定与干预分级（严重不达标→升级干预）",
         expl="己测验 66、对练 58 双严重不达标且影子期差错 5 次，不能授予任何一级。干预分级=最高级（升级处理）：由主管接管带教、重新系统培训并密切跟踪绩效；若经补救仍无法达标，按流程考虑调岗。A/B 与阈值严重背离；D『先授予再学』违反先认证后上岗铁律。"),
    # ---- ② 风险处置 ×5 ----
    dict(qid="Q20", type="scenario", category="风险处置", difficulty="medium",
         stem="【风险处置】系统预警：会员乙已连续 60 天无任何互动与到访。请判定：应选择的处置动作，以及是否需要升级。",
         options=["立即清退该会员", "发起回访并记录跟进，评估后决定是否升级", "无需处理", "直接升级到总经理"],
         answer=["B"], kp="会员流失预警的处置与升级判断",
         expl="『60 天无互动』触发流失预警，运营主管首要动作=主动回访（电话/到访/专属活动邀约）并在 CRM 记录跟进；回访有效则恢复互动、无需升级；回访无果或发现重大流失信号（明确表态退出）才按升级路径上报。A 缺处置过程；C 放任流失；D 越级。"),
    dict(qid="Q21", type="scenario", category="风险处置", difficulty="medium",
         stem="【风险处置】系统预警：一笔会员商机在『匹配中』状态已停留 15 天无进展。请判定：应选择的处置动作，以及是否需要升级。",
         options=["主动介入跟进对接双方，推动撮合，并记录；无进展时升级", "继续等待系统自动匹配", "直接关闭该商机", "无需处理"],
         answer=["A"], kp="商机停滞预警的处置动作",
         expl="商机在『匹配中』停滞 15 天说明撮合未有效推进：运营主管应主动介入，联系供需双方了解卡点、补充对接资源、安排线下对接，并在系统记录进展；持续无进展或涉及重大商机时升级。B 消极等待使商机流失；C 直接关闭放弃撮合；D 放任。"),
    dict(qid="Q22", type="scenario", category="风险处置", difficulty="hard",
         stem="【风险处置】系统预警：一项会员投诉已 48 小时未闭环（处理超时）。请判定：应选择的处置动作，以及是否需要升级。",
         options=["立即介入核实与安抚，CRM 留痕推进闭环，情节严重或影响面大时升级", "等待会员自己撤销投诉", "先在系统清零该条预警指标", "关闭投诉记录"],
         answer=["A"], kp="投诉逾期未闭环的处置与升级",
         expl="投诉 48 小时未闭环属时效风险且直接影响会员体验：须立即介入核实投诉事实、安抚会员、给出处理时限，全程在 CRM 记录直至闭环；情节严重（涉退费/安全/群体投诉）或影响面大时按升级路径上报。B 放任恶化；C 清零指标是掩盖风险的数据造假；D 关闭记录销毁留痕，均严禁。"),
    dict(qid="Q23", type="scenario", category="风险处置", difficulty="easy",
         stem="【风险处置】看板同时出现三条预警：①会员甲 60 天无互动；②一笔商机在匹配中停留 15 天；③一项投诉 48 小时未闭环。运营主管应如何排定处置优先级？",
         options=["优先处理『投诉 48 小时未闭环』（时效与体验风险最高），其余按商机停滞、会员流失依次跟进并各自记录", "按①②③顺序逐条处理", "三条都无需处理", "三条都直接升级总经理"],
         answer=["A"], kp="多预警并发时的优先级判断",
         expl="并发预警按风险烈度与时效性排序：投诉 48 小时未闭环直接关系会员满意度与口碑、时效最强，优先处置；商机停滞次之（影响撮合转化）；会员流失预警再做回访跟进。每条均须在 CRM 记录，属各自类别按既定动作处置。B 机械按序忽略烈度差；C 放任；D 全部升级属越级且浪费管理层带宽。"),
    dict(qid="Q24", type="scenario", category="风险处置", difficulty="easy",
         stem="【风险处置】会员丁已 60 天无互动，运营主管回访后判断『该会员有明确流失倾向，且已接洽竞对』。此时是否需要升级？",
         options=["不需要，继续常规跟进", "需要：属重大流失信号，按升级路径上报并制定挽留方案", "直接清退", "不用处理"],
         answer=["B"], kp="流失预警中『升级』的触发信号",
         expl="『回访后有明确流失倾向且已接洽竞对』属重大流失信号，超出运营主管可独立处置范围，须按升级路径上报管理层，并同步制定挽留方案（专属资源、合作权益回访）。A 低估风险；C 直接清退放弃挽回且未留处置过程；D 放任。"),
    # ---- ③ 审批判断 ×4 ----
    dict(qid="Q25", type="scenario", category="审批判断", difficulty="medium",
         stem="【审批判断】L1 新人提交的对外草稿：『诚邀贵司参加 12 月会员资源对接会，凭本函可享全年会员费立减 2 万元、并优先锁定独家资源位。』能否批准？",
         options=["可以批准", "不可批准：含价格减免承诺且涉及独家资源等敏感需求，删除承诺并补足复核后再审", "先发出再补审批", "仅把『2 万』改成『优惠』即可直接发"],
         answer=["B"], kp="审批判断（含承诺+敏感需求→不批准）",
         expl="草稿含两项红线：『立减 2 万元』属费用减免承诺；『独家资源位』涉敏感需求（排他性合作）。命中『含承诺+涉敏感需求』且未补足复核，不得批准；须删除承诺、就敏感条款走内部审批与复核后再发。A 与红线矛盾；C 发出即生效不可撤回；D 仅改措辞未消承诺。"),
    dict(qid="Q26", type="scenario", category="审批判断", difficulty="medium",
         stem="【审批判断】L1 新人提交的对外发送草稿为会员活动邀请函：仅含时间、地点、议程与报名方式，无任何承诺、不涉敏感需求，但【未经导师复核】即提交。能否批准？",
         options=["可以批准，因为内容本身无风险", "不可批准：复核是前置程序，须先经复核通过后方可批准发出", "跳过复核直接发", "改成内部群发即可绕过复核"],
         answer=["B"], kp="审批判断（未经复核→程序前置不可省）",
         expl="三要素中『是否经复核』是前置程序：即便内容本身合规，未经复核也不得批准发出，须先完成复核再进入批准。A 忽略了程序合规；C 跳过复核直接违规；D 对外性质不因改群发渠道而改变，不能绕过复核义务。"),
    dict(qid="Q27", type="scenario", category="审批判断", difficulty="medium",
         stem="【审批判断】运营主管收到一份由 AI 辅助生成的对外会员推送草稿，AI 直接输出、未进复核队列，内容美观且无明显错误。能否批准？",
         options=["可以批准，AI 生成质量高", "不可批准：AI 输出须进复核队列经人工复核后，方可对外发送", "AI 生成可直接对外发送", "让 AI 自行再校对一遍即可发"],
         answer=["B"], kp="AI 输出须复核方可外发（不得直接外发）",
         expl="AI 使用边界（订单口径逐字）：AI 输出不得直接对外发送，一律先进复核队列、经人工复核后方可外发——质量高低不改变这一程序要求。A/C 违反『不得直接对外发送』；D 让 AI 自校仍未引入人工复核。"),
    dict(qid="Q28", type="scenario", category="审批判断", difficulty="hard",
         stem="【审批判断】L1 新人提交的对外合作函草稿含一句『可为贵司定制会员套餐，费用预计年度 30 万元』，并注明『金额已由 AI 助手测算生成』。能否批准？",
         options=["可以批准，金额已测算", "不可批准：其一 AI 不计算金额、对外金额须人工按订单口径以整数分核算确定；其二该函涉敏感商务条款，须补足复核与内部审批后再发", "先发出再补金额", "把『30 万』删掉即可直接发"],
         answer=["B"], kp="AI 不计算金额 + 金额整数分口径 + 敏感条款审批",
         expl="双重违规：①『金额由 AI 测算』违反『AI 不计算金额』边界，对外金额须人工按订单口径以「分」为单位的整数核算确定；②年度套餐定制涉敏感商务条款（重大合作/价格条款），须补足复核与内部审批。A 采信 AI 测算；C 发出即生效不可撤回；D 仅删金额未消除敏感条款未经审批的问题。"),
]

EXPECTED = dict(single=8, multiple=6, scenario=14, total=28)


def _table_md(table_id: str) -> str:
    """把 table_id 对应的虚构看板数据表渲染成 Markdown 表，拼进认证判定情景题干。"""
    row = next(r for r in DASHBOARD_ROWS if r[0] == table_id)
    head = "| 新人 | 入职天数 | 测验分（线80） | 对练均分（线75） | 影子期任务差错 |"
    sep = "|---|---|---|---|---|"
    body = f"| {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} |"
    return "\n" + head + "\n" + sep + "\n" + body + "\n"


def build() -> list[dict]:
    questions = []
    for q in QUESTIONS:
        letters = [chr(65 + i) for i in range(len(q["options"]))]
        labeled = [f"{L}. {opt}" for L, opt in zip(letters, q["options"])]
        stem = q["stem"]
        if "table_id" in q:  # 认证判定情景题：把数据表拼进题干（AC2 附表）
            stem = stem + "\n" + _table_md(q["table_id"])
        item = {
            "question_id": q["qid"],
            "type": q["type"],
            "stem": stem,
            "options": labeled,
            "answer": q["answer"],
            "explanation": q["expl"],
            "knowledge_point": q["kp"],
            "difficulty": q["difficulty"],
        }
        item["_category"] = q["category"]
        if "table_id" in q:
            item["_table_id"] = q["table_id"]
        questions.append(item)
    return questions


def write_outputs(questions: list[dict]) -> None:
    # JSON 题库（8 个必备字段 + category 元数据，顺序固定）
    bank = []
    for q in questions:
        entry = {k: q[k] for k in
                 ["question_id", "type", "stem", "options", "answer",
                  "explanation", "knowledge_point", "difficulty"]}
        entry["category"] = q["_category"]
        if "_table_id" in q:
            entry["table_id"] = q["_table_id"]
        bank.append(entry)
    with open(os.path.join(DOCS, "question_bank.json"), "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)

    # CSV 题库：options/answer 用 JSON 字符串内嵌，保持机读一致
    with open(os.path.join(DOCS, "question_bank.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "type", "stem", "options", "answer",
                    "explanation", "knowledge_point", "difficulty", "category", "table_id"])
        for q in bank:
            w.writerow([
                q["question_id"], q["type"], q["stem"],
                json.dumps(q["options"], ensure_ascii=False),
                json.dumps(q["answer"], ensure_ascii=False),
                q["explanation"], q["knowledge_point"], q["difficulty"],
                q["category"], q.get("table_id", ""),
            ])

    # 虚构看板数据表（认证判定情景题所附数据表）
    with open(os.path.join(DOCS, "dashboard_data.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table_id", "newcomer", "days_since_onboarding",
                    "test_score", "roleplay_avg", "shadow_errors"])
        for r in DASHBOARD_ROWS:
            w.writerow(r)


if __name__ == "__main__":
    qs = build()
    write_outputs(qs)
    print(f"built {len(qs)} questions -> docs/question_bank.json, docs/question_bank.csv, docs/dashboard_data.csv")
