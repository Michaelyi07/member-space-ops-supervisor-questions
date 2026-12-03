# member-space-ops-supervisor-questions

会员空间平台 · 运营主管练习题题库：新人认证判定与风险预警处置（交付仓库）。

全部数据与人物均为虚构测试数据，不含任何真实个人信息或企业信息，不出现客户名称。

## 交付物清单（对应订单【交付物】2 项）

| 文件 | 说明 | 对应验收标准 |
|---|---|---|
| docs/question_bank.csv | 题库 CSV（28 题，含 8 字段 + category 元数据） | AC1/AC4 |
| docs/question_bank.json | 题库 JSON（28 题，机读同构） | AC1/AC4 |
| docs/dashboard_data.csv | 认证判定情景题所用的虚构看板数据表（D01-D05） | AC2 |
| build_question_bank.py | 题库唯一正源生成器（重新构建全部输出） | — |
| verify_gates.py | 一键闸口核验（7 项机械断言） | 全部 AC |
| tests/test_acceptance.py | pytest 自动化验收测试（11 项） | 全部 AC |
| verification_log.md | 真实运行命令与原始输出记录 | 全部 AC |

## 题库构成（对应订单【本单范围】）

- 共 **28 题**：单选 **8**、多选 **6**、情景 **14**（AC1）
- 情景题分三类（订单原文逐字）：
  - **① 认证判定 5 题**（Q15-Q19）：每题附虚构带教看板数据表（`table_id` 指向 `dashboard_data.csv` 的 D01-D05，题干内嵌 Markdown 数据表），按通过线 **测验 80 分、对练 75 分** 判定能否授予 **L1 / L2** 及干预分级（AC2）
  - **② 风险处置 5 题**（Q20-Q24）：覆盖会员 **60 天无互动**、商机在匹配中停留 **15 天**、投诉 **48 小时未闭环** 三类虚构预警，判定处置动作与是否升级
  - **③ 审批判断 4 题**（Q25-Q28）：判断 L1 新人对外草稿能否批准（是否含承诺、是否涉敏感需求、是否经复核）
- **AI 使用边界题 2 题**（Q08 单选、Q12 多选，AC3 要求 ≥2）：AI 输出进复核队列、不得直接对外发送、AI 不计算金额
- 每题 8 字段齐全：`question_id / type / stem / options / answer / explanation / knowledge_point / difficulty`（AC4）；另加 `category`（类别）与 `table_id`（仅认证情景）两个元数据字段；`difficulty` 分布 = 易 6 / 中 16 / 难 6（按认知负荷评定，情景判定与 AI 边界题偏中/难）

## 判级与处置口径（订单原文锚点）

- **认证通过线（逐字）**：测验 ≥ **80** 分、对练 ≥ **75** 分
- **L1 授予线**：测验 ≥80 **且** 对练 ≥75（双达标，可独立带教上岗）
- **L2 授予线**：在 L1 基础上 **影子期任务差错 ≤ 1**（质量达标，可评带教骨干）
- **干预分级**：常规跟进 → 针对性补齐 → 补救培训 → 升级处理
- **AI 使用边界（逐字）**：AI 输出进复核队列，不得直接对外发送，AI 不计算金额

## 运行与测试

环境：Python 3.11+（实测 3.13.14，Windows）。无第三方依赖（仅标准库）。

```bash
# 一键闸口核验（对标 4 条验收标准，共 7 项断言）
python verify_gates.py
# pytest 自动化验收（11 项）
python -m pytest -v
# 重新构建题库输出（可选，修改 QUESTIONS 后重跑）
python build_question_bank.py
```

真实运行输出见 `verification_log.md`（含环境版本与逐条 PASS/FAIL）。

## 结构说明

- `build_question_bank.py` 是题库的**唯一正源**：全部 28 题内容集中在 `QUESTIONS` 列表内显式声明，重跑即确定性重建 `docs/` 三个输出文件，杜绝 CSV/JSON 不一致。
- `category` 取值（订单术语逐字，未同义改写）：认证判定 / 风险处置 / 审批判断 / AI使用边界。
- **依赖**：本单无外部接口依赖（订单【依赖】：无），不依赖其它工单接口。

## 对接点（培训材料集成）

题库为标准 CSV + JSON，可直接导入知识库与 SOP 工作台或培训考核模块：
- 题干中的 Markdown 数据表（认证判定情景题）在展示端按表格渲染即可；
- `table_id` 字段（D01-D05）关联 `dashboard_data.csv`，供需要独立取数表的平台侧使用。
