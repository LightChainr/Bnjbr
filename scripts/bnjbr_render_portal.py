#!/usr/bin/env python3
"""Render BNJBR HTML result portals for a run directory."""
from __future__ import annotations

import argparse
import csv
import json
import html
from pathlib import Path
from typing import Dict, List, Tuple


STYLE = """
      :root {
        color-scheme: light;
        --bg: #eef2f6;
        --panel: #ffffff;
        --panel-alt: #f7f9fb;
        --line: #d7dde5;
        --line-strong: #bac4cf;
        --text: #1f2933;
        --muted: #5f6c7b;
        --accent: #2d3f57;
        --accent-soft: #e9eef4;
        --ok: #315a3d;
        --warn: #7a5b24;
      }

      * { box-sizing: border-box; }
      body {
        margin: 0;
        background: var(--bg);
        color: var(--text);
        font: 13px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
          "Hiragino Sans GB", sans-serif;
      }
      a { color: var(--accent); text-decoration: none; }
      a:hover { text-decoration: underline; }
      .shell { max-width: 1360px; margin: 0 auto; padding: 24px; }
      .masthead { background: var(--panel); border: 1px solid var(--line); padding: 18px 20px; }
      .eyebrow { color: var(--muted); font-size: 11px; letter-spacing: 0.04em; text-transform: uppercase; }
      h1 { margin: 6px 0 10px; font-size: 24px; font-weight: 600; }
      .subline { color: var(--muted); margin: 0; }
      .topbar, .nav, .button-row { display: flex; flex-wrap: wrap; gap: 8px; }
      .topbar { margin-top: 14px; }
      .nav { margin: 16px 0 20px; }
      .chip, .nav a, .button-link {
        display: inline-flex; align-items: center; min-height: 28px; padding: 0 10px;
        border: 1px solid var(--line); background: var(--panel); color: var(--text);
        white-space: nowrap;
      }
      .chip { background: var(--panel-alt); }
      .chip.ok { color: var(--ok); border-color: #cadbcc; background: #f3f8f4; }
      .chip.warn { color: var(--warn); border-color: #e2d7bf; background: #faf6ec; }
      .grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 20px; }
      .metric { background: var(--panel); border: 1px solid var(--line); padding: 14px; min-height: 104px; }
      .metric .label { color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; }
      .metric .value { margin-top: 8px; font-size: 26px; font-weight: 600; }
      .metric .note { margin-top: 8px; color: var(--muted); }
      .section { margin-bottom: 20px; background: var(--panel); border: 1px solid var(--line); }
      .section-header { padding: 14px 16px; border-bottom: 1px solid var(--line); background: var(--panel-alt); }
      .section-header h2 { margin: 0; font-size: 16px; font-weight: 600; }
      .section-header p { margin: 6px 0 0; color: var(--muted); }
      .section-body { padding: 16px; }
      table { width: 100%; border-collapse: collapse; }
      th, td { padding: 10px 10px; border-bottom: 1px solid var(--line); vertical-align: top; text-align: left; }
      th { color: var(--muted); font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }
      tbody tr:last-child td { border-bottom: 0; }
      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }
      .muted { color: var(--muted); }
      details { border: 1px solid var(--line); background: var(--panel-alt); }
      details + details { margin-top: 10px; }
      summary { cursor: pointer; padding: 12px 14px; font-weight: 600; }
      .detail-body { padding: 0 14px 14px; color: var(--muted); }
      .callout { border: 1px solid var(--line); background: var(--accent-soft); padding: 12px 14px; margin-bottom: 14px; }
      .footer { color: var(--muted); font-size: 12px; padding: 4px 0 20px; }
      @media (max-width: 1100px) { .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
      @media (max-width: 700px) {
        .shell { padding: 14px; }
        .grid { grid-template-columns: 1fr; }
        .topbar, .nav, .button-row { flex-direction: column; }
        .button-link, .nav a { width: 100%; }
      }
"""


STRINGS = {
    "en": {
        "lang": "en",
        "title": "BNJBR Evaluation Record",
        "eyebrow": "Submission Evaluation Console",
        "subline": "Run date: {run_date} | Evaluation route: blinded near-journal benchmarking review | Target paper ID: {target}",
        "nav_summary": "Summary",
        "nav_setup": "Step 0",
        "nav_comp": "Step 1",
        "nav_dossier": "Step 2",
        "nav_deid": "Step 3",
        "nav_packet": "Step 4",
        "nav_scores": "Step 5",
        "nav_agg": "Step 6",
        "chip_deid": "De-identification gate: {value}",
        "chip_formal": "Formal evaluation: {value}",
        "chip_scored": "Scored comparators: {value}",
        "chip_full_text": "Full-text comparators: {value}",
        "chip_target_n": "Target comparators: {value}",
        "chip_risk": "Publication risk: {value}",
        "chip_rec": "Recommendation: {value}",
        "metric_merit": "Scientific Merit Percentile",
        "metric_fit": "Journal Fit Percentile",
        "metric_ready": "Submission Readiness",
        "metric_agree": "Agent Agreement",
        "note_merit": "Target scientific position in the scored main analysis.",
        "note_fit": "Target-journal compatibility under blind scoring.",
        "note_ready": "Composite readiness after risk control and revision feasibility.",
        "note_agree": "Overall agreement across core dimensions.",
        "step0_title": "Step 0. Run Setup",
        "step0_text": "Configuration, run notes, and installed skill references.",
        "open_notes": "Open run notes",
        "open_config": "Open config.json",
        "open_skill": "Open BNJBR skill",
        "step1_title": "Step 1. Comparator Pool",
        "step1_text": "Full pool file plus the subset actually scored in the current round.",
        "step1_callout": "Eligible pool comparators before score-completeness filter: {pool}. Scored comparators used in the formal round: {scored}. Target comparator count for the workflow: {target_n}.",
        "open_pool": "Open full comparator_pool.csv",
        "th_paper": "Paper ID",
        "th_role": "Role",
        "th_tier": "Tier",
        "th_status": "Round status",
        "th_notes": "Notes",
        "role_target": "Target",
        "role_comp": "Comparator",
        "status_scored": "Scored",
        "status_pool_only": "Pool only",
        "remaining_summary": "View remaining eligible and sensitivity-only records",
        "remaining_body": "Eligible but not yet scored in this round: {eligible}. Sensitivity-only records: {sensitivity}.",
        "step2_title": "Step 2. Anonymized Dossier Output",
        "step2_text": "Target anonymized text and any retained earlier draft artifacts.",
        "open_target_dossier": "Open current target anonymized dossier",
        "open_extra_dossier": "Open retained earlier draft artifact",
        "step3_title": "Step 3. De-identification Attack Test",
        "step3_text": "Blind rule is text-only exposure, not internet searchability.",
        "step3_callout": "Current blind rule: identity must not be recoverable from the anonymized text alone without external retrieval or tool use.",
        "open_deid_old": "Open earlier failed report",
        "open_deid_new": "Open current effective report",
        "th_version": "Version",
        "th_interpretation": "Interpretation",
        "th_outcome": "Outcome",
        "th_current": "Current status",
        "failed": "Failed",
        "passed": "Pass",
        "superseded": "Superseded",
        "effective": "Effective",
        "step4_title": "Step 4. Blind Scoring Packet",
        "step4_text": "Anonymous dossier packet provided to the scoring agents.",
        "open_packet": "Open scoring_packet_round1.md",
        "packet_body": "Included anonymous records: {papers}.",
        "step5_title": "Step 5. Raw Reviewer Outputs",
        "step5_text": "Merged sheet and reviewer-specific exports.",
        "open_scores": "Open merged score_sheet.csv",
        "th_reviewer": "Reviewer",
        "th_rows": "Rows",
        "th_scope": "Scope",
        "scope_text": "{papers} papers across {dims} BNJBR dimensions.",
        "step6_title": "Step 6. Aggregation and Final Output",
        "step6_text": "Formal run outputs from the local BNJBR aggregation script.",
        "open_report": "Open aggregated report",
        "open_metrics": "Open metrics JSON",
        "open_md": "Open Markdown portal",
        "field": "Field",
        "result": "Value",
        "field_merit_rank": "Scientific merit ranking",
        "field_fit_rank": "Journal fit ranking",
        "field_rec": "Recommendation",
        "interpretation": "Interpretation note",
        "interpret_body": "This record reports a blinded benchmark position against near-journal comparators. It is not an acceptance-probability estimate and does not substitute for editorial decision-making.",
        "footer": "Local file:",
    },
    "zh": {
        "lang": "zh-CN",
        "title": "BNJBR 评测记录",
        "eyebrow": "Submission Evaluation Console",
        "subline": "运行日期：{run_date} | 评测路径：盲法近刊基准评审 | 目标稿件编号：{target}",
        "nav_summary": "概览",
        "nav_setup": "步骤 0",
        "nav_comp": "步骤 1",
        "nav_dossier": "步骤 2",
        "nav_deid": "步骤 3",
        "nav_packet": "步骤 4",
        "nav_scores": "步骤 5",
        "nav_agg": "步骤 6",
        "chip_deid": "脱敏门禁：{value}",
        "chip_formal": "正式评估：{value}",
        "chip_scored": "已评分对照：{value}",
        "chip_full_text": "全文对照：{value}",
        "chip_target_n": "目标对照数：{value}",
        "chip_risk": "发表风险：{value}",
        "chip_rec": "建议：{value}",
        "metric_merit": "Scientific Merit Percentile",
        "metric_fit": "Journal Fit Percentile",
        "metric_ready": "Submission Readiness",
        "metric_agree": "Agent Agreement",
        "note_merit": "本轮主分析中目标稿件的科学质量位置。",
        "note_fit": "盲评条件下与目标期刊的适配度位置。",
        "note_ready": "综合风险控制与修订可行性的投稿成熟度。",
        "note_agree": "核心维度上的整体评审一致性。",
        "step0_title": "步骤 0. 运行配置",
        "step0_text": "查看配置、运行说明与已安装的 BNJBR 技能。",
        "open_notes": "打开运行说明",
        "open_config": "打开 config.json",
        "open_skill": "打开 BNJBR 技能说明",
        "step1_title": "步骤 1. 对照论文池",
        "step1_text": "包含完整候选池，以及本轮实际进入评分的子集。",
        "step1_callout": "评分完整性过滤前的合格对照数：{pool}。本轮正式评分实际使用的对照数：{scored}。本流程目标对照数：{target_n}。",
        "open_pool": "打开完整 comparator_pool.csv",
        "th_paper": "论文编号",
        "th_role": "角色",
        "th_tier": "层级",
        "th_status": "本轮状态",
        "th_notes": "说明",
        "role_target": "目标稿件",
        "role_comp": "对照",
        "status_scored": "已评分",
        "status_pool_only": "仅入池",
        "remaining_summary": "查看其余合格候选与敏感性分析条目",
        "remaining_body": "本轮未进入评分的合格候选：{eligible}。仅用于敏感性分析的条目：{sensitivity}。",
        "step2_title": "步骤 2. 脱敏评审文本",
        "step2_text": "目标稿件当前使用的匿名文本，以及保留的早期草稿。",
        "open_target_dossier": "打开当前目标稿脱敏文本",
        "open_extra_dossier": "打开保留的早期草稿",
        "step3_title": "步骤 3. 脱敏攻击测试",
        "step3_text": "当前门禁标准是“文本本身能否暴露身份”，不是“能否搜索定位”。",
        "step3_callout": "当前盲法规则：不依赖外部检索或工具，仅根据匿名文本本身，不能直接恢复作者、单位、期刊或其他身份线索。",
        "open_deid_old": "打开旧版失败报告",
        "open_deid_new": "打开当前有效报告",
        "th_version": "版本",
        "th_interpretation": "判定口径",
        "th_outcome": "结果",
        "th_current": "当前状态",
        "failed": "未通过",
        "passed": "通过",
        "superseded": "已废弃",
        "effective": "当前有效",
        "step4_title": "步骤 4. 评分包",
        "step4_text": "发送给盲评 Agent 的匿名 dossier 打包文件。",
        "open_packet": "打开 scoring_packet_round1.md",
        "packet_body": "本轮包含的匿名条目：{papers}。",
        "step5_title": "步骤 5. 原始评分结果",
        "step5_text": "合并评分表，以及按评审拆分后的独立文件。",
        "open_scores": "打开合并 score_sheet.csv",
        "th_reviewer": "评审",
        "th_rows": "记录行数",
        "th_scope": "范围",
        "scope_text": "{papers} 篇论文，{dims} 个 BNJBR 维度。",
        "step6_title": "步骤 6. 聚合输出",
        "step6_text": "本地 BNJBR 聚合脚本生成的正式报告与指标文件。",
        "open_report": "打开聚合报告",
        "open_metrics": "打开指标 JSON",
        "open_md": "打开 Markdown 门户",
        "field": "字段",
        "result": "结果",
        "field_merit_rank": "科学质量排序",
        "field_fit_rank": "期刊适配排序",
        "field_rec": "投稿建议",
        "interpretation": "说明",
        "interpret_body": "本记录给出的是近刊盲法对照下的相对定位，不是接收概率估计，也不替代编辑部决策。",
        "footer": "本地文件：",
    },
}


def read_json(path: Path) -> Dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def esc(text: object) -> str:
    return html.escape(str(text))


def rel_link(base: Path, path: Path) -> str:
    return path.relative_to(base).as_posix()


def button(href: str, label: str) -> str:
    return f'<a class="button-link" href="{esc(href)}">{esc(label)}</a>'


def nav_link(href: str, label: str) -> str:
    return f'<a href="{esc(href)}">{esc(label)}</a>'


def format_num(value: object, nd: int = 1) -> str:
    if value is None:
        return "NA"
    if isinstance(value, float):
        return f"{value:.{nd}f}"
    return str(value)


def classify_role(is_target: str, strings: Dict[str, str]) -> str:
    return strings["role_target"] if str(is_target).lower() == "true" else strings["role_comp"]


def first_existing(*paths: Path) -> Path | None:
    for path in paths:
        if path.exists():
            return path
    return None


def read_json_if_exists(path: Path | None, default: Dict | None = None) -> Dict:
    if path is None:
        return {} if default is None else default
    return read_json(path)


def read_csv_if_exists(path: Path | None) -> List[Dict[str, str]]:
    if path is None:
        return []
    return read_csv(path)


def maybe_button(base: Path, path: Path | None, label: str) -> str:
    if path is None:
        return ""
    return button(rel_link(base, path), label)


def summarize_reviewers(score_rows: List[Dict[str, str]]) -> Tuple[int, int, Dict[str, int]]:
    papers = sorted({row["paper_id"].strip() for row in score_rows})
    dims = sorted({row["dimension"].strip() for row in score_rows})
    by_agent: Dict[str, int] = {}
    for row in score_rows:
        agent = row["agent_id"].strip()
        by_agent[agent] = by_agent.get(agent, 0) + 1
    return len(papers), len(dims), by_agent


def build_html(run_dir: Path, lang: str) -> str:
    strings = STRINGS[lang]
    repo_root = Path(__file__).resolve().parents[1]
    metrics_path = first_existing(run_dir / "reports" / "bnjbr_metrics.json", run_dir / "bnjbr_metrics.json")
    report_path = first_existing(run_dir / "reports" / "bnjbr_report.md", run_dir / "bnjbr_report.md")
    config_path = first_existing(run_dir / "config.json")
    comparator_path = first_existing(run_dir / "comparator_pool.csv")
    score_path = first_existing(run_dir / "score_sheet.csv")
    notes_path = first_existing(run_dir / "README.md")
    packet_path = first_existing(run_dir / "scoring_packet_round1.md")
    metrics = read_json_if_exists(metrics_path)
    config = read_json_if_exists(config_path)
    comparators = read_csv_if_exists(comparator_path)
    score_rows = read_csv_if_exists(score_path)

    run_date = run_dir.name.split("_")[0] if "_" in run_dir.name else run_dir.name
    target = metrics.get("target_paper_id", config.get("target_paper_id", "NA"))
    target_n = int(config.get("target_comparators", metrics.get("target_comparators", 10)))
    scored_papers = {row["paper_id"].strip() for row in score_rows}
    scored_comp_ids = [row["paper_id"].strip() for row in comparators if row["paper_id"].strip() != target and row["paper_id"].strip() in scored_papers]
    eligible_not_scored = [
        row["paper_id"].strip()
        for row in comparators
        if row["paper_id"].strip() != target
        and row.get("inclusion_tier", "").strip() in {"primary", "year_extended", "adjacent_close"}
        and row["paper_id"].strip() not in scored_papers
    ]
    sensitivity = [
        row["paper_id"].strip()
        for row in comparators
        if row.get("inclusion_tier", "").strip() == "sensitivity_only"
    ]
    kept_rows = [row for row in comparators if row["paper_id"].strip() in scored_papers]
    extra_dossiers = sorted(run_dir.glob("anonymized_dossier_*.md"))
    target_dossier = None
    for path in extra_dossiers:
        if target in path.stem:
            target_dossier = path
            break
    extra_dossier = None
    for path in extra_dossiers:
        if path != target_dossier:
            extra_dossier = path
            break
    report_old = run_dir / "deid_attack_report_v1.md"
    report_new = run_dir / "deid_attack_report_v2_operational_blind.md"
    md_portal = run_dir / "RESULTS_PORTAL.md"
    skill_path = first_existing(repo_root / "skill" / "SKILL.md", Path("/Users/lc/.codex/skills/bnjbr/SKILL.md"))
    reviewer_dir = run_dir / "reviewer_scores"
    papers_n, dims_n, by_agent = summarize_reviewers(score_rows)

    scientific_rank = sorted(metrics.get("scientific_merit_scores", {}).items(), key=lambda kv: (-kv[1], kv[0]))
    fit_rank = sorted(metrics.get("journal_fit_scores", {}).items(), key=lambda kv: (-kv[1], kv[0]))
    scientific_top = " > ".join(p for p, _ in scientific_rank[:3]) if scientific_rank else "NA"
    fit_top = " > ".join(p for p, _ in fit_rank[:3]) if fit_rank else "NA"

    en_file = "results_portal.html"
    zh_file = "results_portal.zh.html"

    html_parts = [
        "<!DOCTYPE html>",
        f'<html lang="{strings["lang"]}">',
        "  <head>",
        '    <meta charset="utf-8" />',
        '    <meta name="viewport" content="width=device-width, initial-scale=1" />',
        f"    <title>{esc(strings['title'])}</title>",
        "    <style>",
        STYLE,
        "    </style>",
        "  </head>",
        "  <body>",
        '    <div class="shell">',
        '      <header class="masthead">',
        f'        <div class="eyebrow">{esc(strings["eyebrow"])}</div>',
        f'        <h1>{esc(strings["title"])}</h1>',
        f'        <p class="subline">{esc(strings["subline"].format(run_date=run_date, target=target))}</p>',
        '        <div class="topbar">',
        f'          <span class="chip ok">{esc(strings["chip_deid"].format(value=metrics.get("deid_gate_status", "NA")))}</span>',
        f'          <span class="chip ok">{esc(strings["chip_formal"].format(value=str(metrics.get("formal_evaluation", "NA")).lower()))}</span>',
        f'          <span class="chip">{esc(strings["chip_scored"].format(value=metrics.get("valid_comparator_count", len(scored_comp_ids))))}</span>',
        f'          <span class="chip">{esc(strings["chip_full_text"].format(value=metrics.get("full_text_scored_comparator_count", "NA")))}</span>',
        f'          <span class="chip">{esc(strings["chip_target_n"].format(value=target_n))}</span>',
        f'          <span class="chip warn">{esc(strings["chip_risk"].format(value=metrics.get("target_publication_risk_level", "NA")))}</span>',
        f'          <span class="chip">{esc(strings["chip_rec"].format(value=metrics.get("recommendation", "NA")))}</span>',
        "        </div>",
        "      </header>",
        '      <nav class="nav" aria-label="Sections">',
        nav_link(zh_file, "中文"),
        nav_link(en_file, "English"),
        nav_link("#summary", strings["nav_summary"]),
        nav_link("#setup", strings["nav_setup"]),
        nav_link("#comparators", strings["nav_comp"]),
        nav_link("#dossier", strings["nav_dossier"]),
        nav_link("#deid", strings["nav_deid"]),
        nav_link("#packet", strings["nav_packet"]),
        nav_link("#scores", strings["nav_scores"]),
        nav_link("#aggregate", strings["nav_agg"]),
        "      </nav>",
        '      <section id="summary" class="grid">',
    ]

    metrics_cards = [
        (strings["metric_merit"], format_num(metrics.get("target_scientific_percentile")), strings["note_merit"]),
        (strings["metric_fit"], format_num(metrics.get("target_journal_fit_percentile")), strings["note_fit"]),
        (strings["metric_ready"], format_num(metrics.get("target_submission_readiness")), strings["note_ready"]),
        (strings["metric_agree"], format_num(metrics.get("overall_agent_agreement"), 2), strings["note_agree"]),
    ]
    for label, value, note in metrics_cards:
        html_parts.extend([
            '        <div class="metric">',
            f'          <div class="label">{esc(label)}</div>',
            f'          <div class="value">{esc(value)}</div>',
            f'          <div class="note">{esc(note)}</div>',
            "        </div>",
        ])
    html_parts.append("      </section>")

    html_parts.extend([
        '      <section id="setup" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step0_title"])}</h2>',
        f'          <p>{esc(strings["step0_text"])}</p>',
        "        </div>",
        '        <div class="section-body"><div class="button-row">',
        maybe_button(run_dir, notes_path, strings["open_notes"]),
        maybe_button(run_dir, config_path, strings["open_config"]),
        button(skill_path.as_uri(), strings["open_skill"]) if skill_path is not None else "",
        "        </div></div>",
        "      </section>",
        '      <section id="comparators" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step1_title"])}</h2>',
        f'          <p>{esc(strings["step1_text"])}</p>',
        "        </div>",
        '        <div class="section-body">',
        f'          <div class="callout">{esc(strings["step1_callout"].format(pool=metrics.get("pool_comparator_count", 0), scored=metrics.get("valid_comparator_count", len(scored_comp_ids)), target_n=target_n))}</div>',
        '          <div class="button-row" style="margin-bottom: 14px">',
        maybe_button(run_dir, comparator_path, strings["open_pool"]),
        "          </div>",
        "          <table><thead><tr>",
        f"            <th>{esc(strings['th_paper'])}</th><th>{esc(strings['th_role'])}</th><th>{esc(strings['th_tier'])}</th><th>{esc(strings['th_status'])}</th><th>{esc(strings['th_notes'])}</th>",
        "          </tr></thead><tbody>",
    ])
    for row in kept_rows:
        paper = row["paper_id"].strip()
        html_parts.extend([
            "            <tr>",
            f'              <td class="mono">{esc(paper)}</td>',
            f'              <td>{esc(classify_role(row.get("is_target", ""), strings))}</td>',
            f'              <td class="mono">{esc(row.get("inclusion_tier", ""))}</td>',
            f'              <td>{esc(strings["status_scored"])}</td>',
            f'              <td>{esc(row.get("notes", ""))}</td>',
            "            </tr>",
        ])
    html_parts.extend([
        "          </tbody></table>",
        "          <details>",
        f'            <summary>{esc(strings["remaining_summary"])}</summary>',
        f'            <div class="detail-body">{esc(strings["remaining_body"].format(eligible=", ".join(eligible_not_scored) or "NA", sensitivity=", ".join(sensitivity) or "NA"))}</div>',
        "          </details>",
        "        </div>",
        "      </section>",
        '      <section id="dossier" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step2_title"])}</h2>',
        f'          <p>{esc(strings["step2_text"])}</p>',
        "        </div>",
        '        <div class="section-body"><div class="button-row">',
    ])
    if target_dossier:
        html_parts.append(button(rel_link(run_dir, target_dossier), strings["open_target_dossier"]))
    if extra_dossier:
        html_parts.append(button(rel_link(run_dir, extra_dossier), strings["open_extra_dossier"]))
    html_parts.extend([
        "        </div></div>",
        "      </section>",
        '      <section id="deid" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step3_title"])}</h2>',
        f'          <p>{esc(strings["step3_text"])}</p>',
        "        </div>",
        '        <div class="section-body">',
        f'          <div class="callout">{esc(strings["step3_callout"])}</div>',
        '          <div class="button-row" style="margin-bottom: 14px">',
    ])
    if report_old.exists():
        html_parts.append(button(rel_link(run_dir, report_old), strings["open_deid_old"]))
    if report_new.exists():
        html_parts.append(button(rel_link(run_dir, report_new), strings["open_deid_new"]))
    html_parts.extend([
        "          </div>",
        "          <table><thead><tr>",
        f"            <th>{esc(strings['th_version'])}</th><th>{esc(strings['th_interpretation'])}</th><th>{esc(strings['th_outcome'])}</th><th>{esc(strings['th_current'])}</th>",
        "          </tr></thead><tbody>",
        "            <tr>",
        '              <td class="mono">v1</td>',
        f'              <td>{"Strict anti-search interpretation" if lang == "en" else "严格反搜索口径"}</td>',
        f'              <td>{esc(strings["failed"])}</td>',
        f'              <td>{esc(strings["superseded"])}</td>',
        "            </tr>",
        "            <tr>",
        '              <td class="mono">v2</td>',
        f'              <td>{"Operational blind, text-only exposure standard" if lang == "en" else "操作性盲法，文本内暴露口径"}</td>',
        f'              <td>{esc(strings["passed"])}</td>',
        f'              <td>{esc(strings["effective"])}</td>',
        "            </tr>",
        "          </tbody></table>",
        "        </div>",
        "      </section>",
        '      <section id="packet" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step4_title"])}</h2>',
        f'          <p>{esc(strings["step4_text"])}</p>',
        "        </div>",
        '        <div class="section-body">',
        '          <div class="button-row">',
        maybe_button(run_dir, packet_path, strings["open_packet"]),
        "          </div>",
        f'          <p class="muted">{esc(strings["packet_body"].format(papers=", ".join(sorted(scored_papers))))}</p>',
        "        </div>",
        "      </section>",
        '      <section id="scores" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step5_title"])}</h2>',
        f'          <p>{esc(strings["step5_text"])}</p>',
        "        </div>",
        '        <div class="section-body">',
        '          <div class="button-row" style="margin-bottom: 14px">',
        maybe_button(run_dir, score_path, strings["open_scores"]),
    ])
    for agent in sorted(by_agent):
        html_parts.append(button(rel_link(run_dir, reviewer_dir / f"{agent}.csv"), f"Open {agent}.csv" if lang == "en" else f"打开 {agent}.csv"))
    html_parts.extend([
        "          </div>",
        "          <table><thead><tr>",
        f"            <th>{esc(strings['th_reviewer'])}</th><th>{esc(strings['th_rows'])}</th><th>{esc(strings['th_scope'])}</th>",
        "          </tr></thead><tbody>",
    ])
    for agent, rows_n in sorted(by_agent.items()):
        html_parts.extend([
            "            <tr>",
            f'              <td class="mono">{esc(agent)}</td>',
            f"              <td>{rows_n}</td>",
            f'              <td>{esc(strings["scope_text"].format(papers=papers_n, dims=dims_n))}</td>',
            "            </tr>",
        ])
    html_parts.extend([
        "          </tbody></table>",
        "        </div>",
        "      </section>",
        '      <section id="aggregate" class="section">',
        '        <div class="section-header">',
        f'          <h2>{esc(strings["step6_title"])}</h2>',
        f'          <p>{esc(strings["step6_text"])}</p>',
        "        </div>",
        '        <div class="section-body">',
        '          <div class="button-row" style="margin-bottom: 14px">',
        maybe_button(run_dir, report_path, strings["open_report"]),
        maybe_button(run_dir, metrics_path, strings["open_metrics"]),
    ])
    if md_portal.exists():
        html_parts.append(button(rel_link(run_dir, md_portal), strings["open_md"]))
    html_parts.extend([
        "          </div>",
        "          <table><thead><tr>",
        f"            <th>{esc(strings['field'])}</th><th>{esc(strings['result'])}</th>",
        "          </tr></thead><tbody>",
        "            <tr>",
        f'              <td>{esc(strings["field_merit_rank"])}</td>',
        f'              <td><span class="mono">{esc(scientific_top)}</span></td>',
        "            </tr>",
        "            <tr>",
        f'              <td>{esc(strings["field_fit_rank"])}</td>',
        f'              <td><span class="mono">{esc(fit_top)}</span></td>',
        "            </tr>",
        "            <tr>",
        f'              <td>{esc(strings["field_rec"])}</td>',
        f'              <td>{esc(metrics.get("recommendation", "NA"))}</td>',
        "            </tr>",
        "          </tbody></table>",
        "          <details>",
        f'            <summary>{esc(strings["interpretation"])}</summary>',
        f'            <div class="detail-body">{esc(strings["interpret_body"])}</div>',
        "          </details>",
        "        </div>",
        "      </section>",
        f'      <div class="footer">{esc(strings["footer"])} <span class="mono">{esc(str(run_dir / (zh_file if lang == "zh" else en_file)))}</span></div>',
        "    </div>",
        "  </body>",
        "</html>",
    ])
    return "\n".join(html_parts) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Render BNJBR HTML portals.")
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--bilingual", action="store_true")
    parser.add_argument("--lang", choices=["en", "zh"], default="zh")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    run_dir = args.run_dir
    if args.bilingual:
        (run_dir / "results_portal.html").write_text(build_html(run_dir, "en"), encoding="utf-8")
        (run_dir / "results_portal.zh.html").write_text(build_html(run_dir, "zh"), encoding="utf-8")
        return

    output = args.output
    if output is None:
        output = run_dir / ("results_portal.zh.html" if args.lang == "zh" else "results_portal.html")
    output.write_text(build_html(run_dir, args.lang), encoding="utf-8")


if __name__ == "__main__":
    main()
