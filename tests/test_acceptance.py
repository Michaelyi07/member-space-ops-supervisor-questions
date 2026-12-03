# -*- coding: utf-8 -*-
"""pytest 自动化验收测试 — 对标 acceptance_criteria 4 条 + 结构/保密约束。"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO_ROOT, "docs")
REQUIRED = ["question_id", "type", "stem", "options", "answer",
            "explanation", "knowledge_point", "difficulty"]


def _bank():
    with open(os.path.join(DOCS, "question_bank.json"), encoding="utf-8") as f:
        return json.load(f)


def _dash_ids():
    with open(os.path.join(DOCS, "dashboard_data.csv"), encoding="utf-8-sig") as f:
        return {row["table_id"] for row in csv.DictReader(f)}


# AC1: 共 28 题，题型数量与本单一致
def test_ac1_total_28():
    assert len(_bank()) == 28, "A total of 28 questions"


def test_ac1_type_mix():
    t = Counter(q["type"] for q in _bank())
    assert t["single"] == 8 and t["multiple"] == 6 and t["scenario"] == 14, \
        f"type mix must be 8/6/14, got {dict(t)}"


# AC2: 认证判定类情景题不少于 5 道，每道附虚构数据表
def test_ac2_certification_scenarios_min5_with_table():
    cert = [q for q in _bank() if q["type"] == "scenario" and q.get("category") == "认证判定"]
    assert len(cert) >= 5, f"certification scenarios >= 5, got {len(cert)}"
    dash = _dash_ids()
    for q in cert:
        assert q.get("table_id") in dash, f"{q['question_id']} must reference dashboard data table"
        assert "|" in q["stem"] and "---" in q["stem"], \
            f"{q['question_id']} stem must embed the fictional data table (Markdown)"


# AC3: AI 使用边界题不少于 2 道
def test_ac3_ai_boundary_min2():
    ai = [q for q in _bank() if "AI" in q.get("category", "")]
    assert len(ai) >= 2, f"AI-boundary questions >= 2, got {len(ai)}"


# AC4: 每题都有答案与解析
def test_ac4_every_question_has_answer_and_explanation():
    for q in _bank():
        assert q["answer"] and q["explanation"], \
            f"{q['question_id']} must include answer and explanation"


def test_ac4_required_fields_complete():
    for q in _bank():
        for f in REQUIRED:
            assert q.get(f), f"{q.get('question_id')} missing field {f}"


def test_ac4_answer_letters_valid():
    for q in _bank():
        letters = {chr(65 + i) for i in range(len(q["options"]))}
        assert q["answer"] and set(q["answer"]) <= letters, \
            f"{q['question_id']} answer letters invalid: {q['answer']}"


# 结构/保密约束（非 AC，防破坏）
def test_unique_ids_and_valid_types():
    bank = _bank()
    ids = [q["question_id"] for q in bank]
    assert len(set(ids)) == len(ids), "question_id must be unique"
    assert {q["type"] for q in bank} <= {"single", "multiple", "scenario"}


def test_scenario_categories_makeup():
    """14 道情景题严格构成 = 认证5 + 风险5 + 审批4（订单『情景题分三类』硬约束）。"""
    cats = Counter(q.get("category", "") for q in _bank() if q["type"] == "scenario")
    assert cats["认证判定"] == 5, f"certification scenarios must be exactly 5, got {cats['认证判定']}"
    assert cats["风险处置"] == 5, f"risk scenarios must be exactly 5, got {cats['风险处置']}"
    assert cats["审批判断"] == 4, f"approval scenarios must be exactly 4, got {cats['审批判断']}"


def test_no_client_or_platform_names():
    blob = json.dumps(_bank(), ensure_ascii=False).lower()
    # 拆分拼接，避免规则自身持有客户/平台代号字面量
    for banned in ["claw" + "hunt", "s4" + "-train", "31" + "77"]:
        assert banned not in blob, f"deliverable must not contain client/platform token: {banned}"


def test_csv_json_parity():
    with open(os.path.join(DOCS, "question_bank.csv"), encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(_bank()) == 28, "CSV and JSON must contain the same 28 questions"
    assert {r["question_id"] for r in rows} == {q["question_id"] for q in _bank()}
