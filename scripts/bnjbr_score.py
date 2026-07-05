#!/usr/bin/env python3
"""BNJBR scoring aggregator.

Standard-library only. Inputs:
- config JSON
- comparator_pool CSV
- score_sheet CSV
- de-identification attack report JSON(s)

Outputs:
- bnjbr_metrics.json
- bnjbr_report.md
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple


ALLOWED_EVIDENCE_LEVELS = {"full_text", "abstract_only", "metadata_only"}
REQUIRED_COMPARATOR_COLUMNS = {
    "paper_id",
    "is_target",
    "year",
    "year_delta",
    "journal_relation",
    "topic_weight",
    "type_weight",
    "inclusion_tier",
    "evidence_level",
    "source_url",
    "cluster_tags",
    "notes",
}
REQUIRED_SCORE_COLUMNS = {
    "paper_id",
    "dimension",
    "agent_id",
    "score",
    "confidence",
    "rank",
    "reason",
    "revision_implication",
}
LEGACY_TIER_MAP = {
    "primary": "primary",
    "year_extended": "year_extended",
    "adjacent_close": "adjacent_expanded",
    "adjacent_moderate": "adjacent_expanded",
    "adjacent_expanded": "adjacent_expanded",
    "supplemental": "adjacent_expanded",
    "sensitivity_only": "sensitivity_only",
    "target": "target",
}


def read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def read_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def as_float(x: Any, default: float = 0.0) -> float:
    if x is None:
        return default
    s = str(x).strip()
    if s == "":
        return default
    try:
        return float(s)
    except ValueError:
        return default


def as_bool(x: Any) -> bool:
    return str(x).strip().lower() in {"1", "true", "yes", "y", "是"}


def split_tags(text: str) -> List[str]:
    if not text:
        return []
    return [part.strip() for part in re.split(r"[;,|]", text) if part.strip()]


def normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    total = sum(float(v) for v in weights.values())
    if total <= 0:
        raise ValueError("Weight sum must be positive.")
    return {k: float(v) / total for k, v in weights.items()}


def confidence_weighted_scores(scores: List[Dict[str, str]]) -> Dict[str, Dict[str, float]]:
    numer = defaultdict(float)
    denom = defaultdict(float)
    for row in scores:
        paper = row["paper_id"].strip()
        dim = row["dimension"].strip()
        score = min(10.0, max(0.0, as_float(row.get("score"))))
        conf = min(1.0, max(0.0, as_float(row.get("confidence"), 1.0)))
        key = (paper, dim)
        numer[key] += conf * score
        denom[key] += conf
    out: Dict[str, Dict[str, float]] = defaultdict(dict)
    for (paper, dim), num in numer.items():
        if denom[(paper, dim)] > 0:
            out[paper][dim] = num / denom[(paper, dim)]
    return dict(out)


def weighted_sum(dim_scores: Dict[str, float], weights: Dict[str, float]) -> float | None:
    vals = []
    for dim, w in weights.items():
        if dim not in dim_scores:
            return None
        vals.append(w * dim_scores[dim])
    return sum(vals)


def canonical_tier(row: Dict[str, str]) -> str:
    raw = row.get("inclusion_tier", "").strip()
    if raw in LEGACY_TIER_MAP:
        return LEGACY_TIER_MAP[raw]
    journal_relation = row.get("journal_relation", "").strip()
    if journal_relation in {"adjacent_close", "adjacent_moderate", "supplemental"}:
        return "adjacent_expanded"
    return raw or "adjacent_expanded"


def evidence_level(row: Dict[str, str]) -> str:
    value = row.get("evidence_level", "").strip().lower()
    if value in ALLOWED_EVIDENCE_LEVELS:
        return value
    return "metadata_only"


def row_weight(row: Dict[str, str], config: Dict[str, Any]) -> float:
    current_year = int(config.get("current_year", 2026))
    h = float(config.get("year_half_life", 1.5))
    lamb = math.log(2.0) / h if h > 0 else 0.0
    journal_map = {k: float(v) for k, v in config.get("journal_weight_map", {}).items()}
    year_delta = row.get("year_delta", "").strip()
    if year_delta == "":
        year_delta_f = max(0.0, current_year - as_float(row.get("year"), current_year))
    else:
        year_delta_f = max(0.0, as_float(year_delta))
    year_w = math.exp(-lamb * year_delta_f)
    journal_w = journal_map.get(row.get("journal_relation", "").strip(), 0.0)
    topic_w = as_float(row.get("topic_weight"), 1.0)
    type_w = as_float(row.get("type_weight"), 1.0)
    evidence_map = config.get("evidence_level_weight_map", {})
    evidence_w = float(evidence_map.get(evidence_level(row), {"full_text": 1.0, "abstract_only": 0.7, "metadata_only": 0.4}.get(evidence_level(row), 0.4)))
    return year_w * journal_w * topic_w * type_w * evidence_w


def candidate_weight_map(
    comparators: List[Dict[str, str]],
    config: Dict[str, Any],
    target: str,
    allowed_tiers: Iterable[str],
) -> Dict[str, float]:
    min_topic = float(config.get("min_topic_weight_main", 0.50))
    allowed = set(allowed_tiers)
    out: Dict[str, float] = {}
    for row in comparators:
        paper = row["paper_id"].strip()
        if paper == target or as_bool(row.get("is_target")):
            continue
        tier = canonical_tier(row)
        if tier == "sensitivity_only":
            continue
        if allowed and tier not in allowed:
            continue
        if as_float(row.get("topic_weight"), 1.0) < min_topic:
            continue
        weight = row_weight(row, config)
        if weight > 0:
            out[paper] = weight
    return out


def auto_select_tiers(
    comparators: List[Dict[str, str]],
    config: Dict[str, Any],
    target: str,
    scored_papers: Iterable[str],
) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
    scored_set = set(scored_papers)
    target_n = int(config.get("target_comparators", 10))
    tier_order = list(config.get("tier_expansion_order", ["primary", "year_extended", "adjacent_expanded"]))
    selected: List[str] = []
    pool_weights: Dict[str, float] = {}
    scored_weights: Dict[str, float] = {}
    for tier in tier_order:
        if tier not in selected:
            selected.append(tier)
        pool_weights = candidate_weight_map(comparators, config, target, selected)
        scored_weights = {paper: weight for paper, weight in pool_weights.items() if paper in scored_set}
        if len(scored_weights) >= target_n:
            break
    return selected, pool_weights, scored_weights


def weighted_percentile(target_score: float, all_scores: Dict[str, float], weights: Dict[str, float], target: str) -> float | None:
    denom = 0.0
    numer = 0.0
    for paper, weight in weights.items():
        if paper == target or paper not in all_scores:
            continue
        denom += weight
        score = all_scores[paper]
        if target_score > score:
            numer += weight
        elif target_score == score:
            numer += 0.5 * weight
    if denom <= 0:
        return None
    return 100.0 * numer / denom


def rank_desc(scores: Dict[str, float]) -> List[Tuple[str, float, int]]:
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [(paper, score, idx + 1) for idx, (paper, score) in enumerate(ordered)]


def average_ranks_from_scores(rows: List[Dict[str, str]], higher_is_better: bool) -> Dict[str, float]:
    scored = [(row["paper_id"].strip(), as_float(row.get("score"))) for row in rows]
    scored.sort(key=lambda item: (-item[1], item[0]) if higher_is_better else (item[1], item[0]))
    out: Dict[str, float] = {}
    idx = 0
    while idx < len(scored):
        j = idx + 1
        while j < len(scored) and scored[j][1] == scored[idx][1]:
            j += 1
        avg_rank = (idx + 1 + j) / 2.0
        for k in range(idx, j):
            out[scored[k][0]] = avg_rank
        idx = j
    return out


def derive_ranks_by_agent(scores: List[Dict[str, str]]) -> Dict[str, Dict[str, Dict[str, float]]]:
    grouped = defaultdict(list)
    for row in scores:
        grouped[(row["dimension"].strip(), row["agent_id"].strip())].append(row)
    result: Dict[str, Dict[str, Dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for (dim, agent), rows in grouped.items():
        explicit = all(str(r.get("rank", "")).strip() != "" for r in rows)
        if explicit:
            for row in rows:
                result[dim][agent][row["paper_id"].strip()] = as_float(row.get("rank"), 0.0)
        else:
            higher_is_better = dim != "publication_risk"
            result[dim][agent] = average_ranks_from_scores(rows, higher_is_better)
    return {dim: dict(agents) for dim, agents in result.items()}


def kendalls_w_for_dimension(agent_ranks: Dict[str, Dict[str, float]]) -> float | None:
    agents = list(agent_ranks.keys())
    if len(agents) < 2:
        return None
    common = set(agent_ranks[agents[0]].keys())
    for agent in agents[1:]:
        common &= set(agent_ranks[agent].keys())
    papers = sorted(common)
    n = len(papers)
    k = len(agents)
    if n < 2 or k < 2:
        return None
    sums = [sum(agent_ranks[agent][paper] for agent in agents) for paper in papers]
    mean_sum = sum(sums) / n
    ss = sum((value - mean_sum) ** 2 for value in sums)
    denom = (k**2) * (n**3 - n)
    if denom <= 0:
        return None
    return 12.0 * ss / denom


def avg_confidence_by_dimension(scores: List[Dict[str, str]]) -> Dict[str, float]:
    vals = defaultdict(list)
    for row in scores:
        vals[row["dimension"].strip()].append(min(1.0, max(0.0, as_float(row.get("confidence"), 1.0))))
    return {dim: (sum(items) / len(items) if items else 0.0) for dim, items in vals.items()}


def classify_risk(risk_score: float | None) -> str:
    if risk_score is None:
        return "Unknown"
    if risk_score >= 7.0:
        return "High"
    if risk_score >= 4.0:
        return "Medium"
    return "Low"


def classify_recommendation(
    p_m: float | None,
    p_f: float | None,
    risk_level: str,
    readiness: float | None,
    agreement: float | None,
    formal_evaluation: bool,
) -> str:
    if not formal_evaluation:
        return "Exploratory assessment only; do not treat this run as a formal benchmark."
    if p_m is None or p_f is None or readiness is None:
        return "Insufficient structured data"
    unstable = agreement is not None and agreement < 0.50
    if risk_level == "High":
        return "Revise before submission; resolve high publication-risk items first"
    if p_m >= 65 and p_f >= 65 and readiness >= 70 and not unstable:
        return "Submit to target journal or after light polish"
    if p_m >= 60 and p_f < 50:
        return "Scientifically viable, but consider journal change or reframing"
    if p_m < 50 and p_f >= 60:
        return "Journal fit is plausible, but strengthen methods/evidence before submission"
    if readiness < 50:
        return "Rebuild or substantially revise before journal selection"
    return "Revise before submission; target journal may be plausible after focused improvements"


def parse_deid_reports(paths: List[Path]) -> List[Dict[str, str]]:
    reports = []
    for path in paths:
        text = read_text(path).strip()
        try:
            obj = json.loads(text)
            reports.append(
                {
                    "path": str(path),
                    "paper_id": str(obj.get("paper_id", "")).strip(),
                    "risk": str(obj.get("re_identification_risk", "")).strip().title(),
                    "gate": str(obj.get("gate_decision", "")).strip(),
                }
            )
            continue
        except json.JSONDecodeError:
            pass
        paper_match = re.search(r"^Paper ID:\s*(.+?)\s*$", text, flags=re.MULTILINE)
        risk_match = re.search(r"^Re-identification risk:\s*(Low|Medium|High)\s*$", text, flags=re.MULTILINE | re.IGNORECASE)
        gate_match = re.search(r"^Gate decision:\s*(Pass|Re-anonymize before scoring)\s*$", text, flags=re.MULTILINE | re.IGNORECASE)
        reports.append(
            {
                "path": str(path),
                "paper_id": paper_match.group(1).strip() if paper_match else "",
                "risk": risk_match.group(1).title() if risk_match else "",
                "gate": gate_match.group(1) if gate_match else "",
            }
        )
    return reports


def gate_deid_reports(reports: List[Dict[str, str]], require_gate: bool) -> Tuple[str, List[str]]:
    issues: List[str] = []
    if require_gate and not reports:
        issues.append("No de-identification attack report was provided.")
        return "blocked", issues
    for report in reports:
        if report["risk"] == "":
            issues.append(f"{report['path']}: missing re_identification_risk.")
        if report["gate"] == "":
            issues.append(f"{report['path']}: missing gate_decision.")
        if report["risk"] == "High":
            issues.append(f"{report['path']}: high re-identification risk.")
        if report["gate"].lower() == "re-anonymize before scoring":
            issues.append(f"{report['path']}: gate decision requires re-anonymization.")
    if issues:
        return "blocked", issues
    return "passed", issues


def percentile_position_label(percentile: float | None) -> str:
    if percentile is None:
        return "NA"
    if percentile >= 99.95:
        return "Top tier; above all included comparators in this run"
    if percentile >= 90:
        return "Top decile in this run"
    if percentile >= 75:
        return "Upper tier in this run"
    if percentile >= 50:
        return "Middle-to-upper tier in this run"
    if percentile >= 25:
        return "Lower-middle tier in this run"
    return "Lower tier in this run"


def comparator_pool_composition(
    comparators: List[Dict[str, str]],
    scored_weights: Dict[str, float],
    pool_weights: Dict[str, float],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    row_map = {row["paper_id"].strip(): row for row in comparators}
    direct_threshold = float(config.get("direct_topic_threshold", 0.85))

    def evidence_counts(papers: Iterable[str]) -> Dict[str, int]:
        counts = Counter(evidence_level(row_map[paper]) for paper in papers if paper in row_map)
        return {level: counts.get(level, 0) for level in sorted(ALLOWED_EVIDENCE_LEVELS)}

    def tier_counts(papers: Iterable[str]) -> Dict[str, int]:
        counts = Counter(canonical_tier(row_map[paper]) for paper in papers if paper in row_map)
        return dict(sorted(counts.items()))

    def journal_counts(papers: Iterable[str]) -> Dict[str, int]:
        counts = Counter(row_map[paper].get("journal_relation", "").strip() for paper in papers if paper in row_map)
        return dict(sorted((k, v) for k, v in counts.items() if k))

    scored_papers = list(scored_weights.keys())
    pool_papers = list(pool_weights.keys())
    return {
        "direct_topic_threshold": direct_threshold,
        "pool_candidate_count": len(pool_papers),
        "scored_candidate_count": len(scored_papers),
        "target_journal_scored_count": sum(1 for paper in scored_papers if row_map[paper].get("journal_relation", "").strip() == "target"),
        "direct_topic_scored_count": sum(1 for paper in scored_papers if as_float(row_map[paper].get("topic_weight"), 0.0) >= direct_threshold),
        "scored_evidence_level_counts": evidence_counts(scored_papers),
        "pool_evidence_level_counts": evidence_counts(pool_papers),
        "scored_tier_counts": tier_counts(scored_papers),
        "scored_journal_relation_counts": journal_counts(scored_papers),
    }


def sensitivity_analyses(
    scientific: Dict[str, float],
    fit: Dict[str, float],
    target: str,
    scored_weights: Dict[str, float],
    comparators: List[Dict[str, str]],
    config: Dict[str, Any],
) -> List[Dict[str, Any]]:
    analyses: List[Dict[str, Any]] = []
    row_map = {row["paper_id"].strip(): row for row in comparators}
    min_comp = int(config.get("minimum_comparators", 6))
    direct_threshold = float(config.get("direct_topic_threshold", 0.85))

    def build_analysis(name: str, subset: Dict[str, float]) -> None:
        remaining = len(subset)
        full_text_remaining = sum(1 for paper in subset if evidence_level(row_map[paper]) == "full_text")
        evaluable = remaining >= min_comp and full_text_remaining >= min_comp
        analyses.append(
            {
                "name": name,
                "remaining_comparators": remaining,
                "remaining_full_text_comparators": full_text_remaining,
                "evaluable": evaluable,
                "scientific_percentile": weighted_percentile(scientific[target], scientific, subset, target) if evaluable and target in scientific else None,
                "journal_fit_percentile": weighted_percentile(fit[target], fit, subset, target) if evaluable and target in fit else None,
            }
        )

    target_journal_subset = {
        paper: weight for paper, weight in scored_weights.items() if row_map[paper].get("journal_relation", "").strip() == "target"
    }
    if target_journal_subset:
        build_analysis("only_target_journal", target_journal_subset)

    direct_topic_subset = {
        paper: weight for paper, weight in scored_weights.items() if as_float(row_map[paper].get("topic_weight"), 0.0) >= direct_threshold
    }
    if direct_topic_subset:
        build_analysis("only_direct_topic", direct_topic_subset)

    cluster_tags: List[str] = []
    configured_tags = config.get("sensitivity_cluster_tags", [])
    if configured_tags:
        cluster_tags = [str(tag).strip() for tag in configured_tags if str(tag).strip()]
    else:
        discovered = set()
        for paper in scored_weights:
            discovered.update(split_tags(row_map[paper].get("cluster_tags", "")))
        cluster_tags = sorted(discovered)

    for tag in cluster_tags:
        subset = {
            paper: weight
            for paper, weight in scored_weights.items()
            if tag not in split_tags(row_map[paper].get("cluster_tags", ""))
        }
        if subset and len(subset) != len(scored_weights):
            build_analysis(f"leave_one_cluster_out:{tag}", subset)
    return analyses


def format_value(value: Any, nd: int = 1) -> str:
    if value is None:
        return "NA"
    if isinstance(value, float):
        return f"{value:.{nd}f}"
    return str(value)


def require_columns(rows: List[Dict[str, str]], required: set[str], label: str) -> None:
    if not rows:
        raise ValueError(f"{label} is empty.")
    observed = set(rows[0].keys())
    missing = sorted(required - observed)
    if missing:
        raise ValueError(f"{label} is missing required columns: {', '.join(missing)}")


def validate_comparators(comparators: List[Dict[str, str]]) -> None:
    require_columns(comparators, REQUIRED_COMPARATOR_COLUMNS, "comparator_pool.csv")
    seen = set()
    duplicate_ids = set()
    invalid_levels = []
    for row in comparators:
        paper_id = row.get("paper_id", "").strip()
        if not paper_id:
            raise ValueError("comparator_pool.csv contains a blank paper_id.")
        if paper_id in seen:
            duplicate_ids.add(paper_id)
        seen.add(paper_id)
        level = evidence_level(row)
        raw_level = row.get("evidence_level", "").strip().lower()
        if raw_level not in ALLOWED_EVIDENCE_LEVELS:
            invalid_levels.append((paper_id, raw_level or "<blank>", level))
    if duplicate_ids:
        raise ValueError("comparator_pool.csv contains duplicate paper_id values: " + ", ".join(sorted(duplicate_ids)))
    if invalid_levels:
        details = "; ".join(f"{paper_id}={raw}->{fallback}" for paper_id, raw, fallback in invalid_levels)
        raise ValueError("comparator_pool.csv contains invalid evidence_level values: " + details)


def validate_scores(score_rows: List[Dict[str, str]], comparators: List[Dict[str, str]], config: Dict[str, Any]) -> None:
    require_columns(score_rows, REQUIRED_SCORE_COLUMNS, "score_sheet.csv")
    comparator_ids = {row["paper_id"].strip() for row in comparators}
    unknown_ids = sorted({row["paper_id"].strip() for row in score_rows if row["paper_id"].strip() not in comparator_ids})
    if unknown_ids:
        raise ValueError("score_sheet.csv references unknown paper_id values: " + ", ".join(unknown_ids))

    required_dims = set(config["scientific_dimensions"].keys()) | set(config["fit_dimensions"].keys())
    required_dims.add(str(config.get("risk_dimension", "publication_risk")))
    required_dims.add(str(config.get("revision_dimension", "revision_feasibility")))

    agent_ids = sorted({row["agent_id"].strip() for row in score_rows if row["agent_id"].strip()})
    min_agents = int(config.get("minimum_reviewer_agents", 2))
    if len(agent_ids) < min_agents:
        raise ValueError(
            f"score_sheet.csv contains {len(agent_ids)} reviewer agents, but at least {min_agents} are required."
        )

    by_paper_agent: Dict[Tuple[str, str], set[str]] = defaultdict(set)
    for row in score_rows:
        key = (row["paper_id"].strip(), row["agent_id"].strip())
        by_paper_agent[key].add(row["dimension"].strip())

    coverage_gaps = []
    for paper_id in sorted(comparator_ids):
        for agent_id in agent_ids:
            dims = by_paper_agent.get((paper_id, agent_id), set())
            missing = sorted(required_dims - dims)
            if missing:
                coverage_gaps.append(f"{paper_id}/{agent_id}: missing required dimensions {', '.join(missing)}")
    if coverage_gaps:
        raise ValueError("score_sheet.csv has incomplete reviewer coverage: " + " | ".join(coverage_gaps[:12]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate BNJBR scores.")
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--comparators", required=True, type=Path)
    parser.add_argument("--scores", required=True, type=Path)
    parser.add_argument("--deid-report", action="append", default=[], type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    config = read_json(args.config)
    comparators = read_csv(args.comparators)
    score_rows = read_csv(args.scores)
    args.out.mkdir(parents=True, exist_ok=True)
    validate_comparators(comparators)
    validate_scores(score_rows, comparators, config)

    require_deid_gate = as_bool(config.get("require_deid_gate", True))
    deid_reports = parse_deid_reports(args.deid_report)
    deid_status, deid_issues = gate_deid_reports(deid_reports, require_deid_gate)
    if deid_status == "blocked":
        raise ValueError("BNJBR gate blocked before scoring: " + " | ".join(deid_issues))

    target = str(config.get("target_paper_id", "")).strip()
    if not target:
        targets = [row["paper_id"].strip() for row in comparators if as_bool(row.get("is_target"))]
        if len(targets) != 1:
            raise ValueError("Set target_paper_id in config or mark exactly one comparator as is_target=true.")
        target = targets[0]
    elif target not in {row["paper_id"].strip() for row in comparators}:
        raise ValueError(f"target_paper_id {target!r} is not present in comparator_pool.csv.")

    sci_w = normalize_weights(config["scientific_dimensions"])
    fit_w = normalize_weights(config["fit_dimensions"])
    risk_dim = config.get("risk_dimension", "publication_risk")
    rev_dim = config.get("revision_dimension", "revision_feasibility")
    target_comparators = int(config.get("target_comparators", 10))
    min_comp = int(config.get("minimum_comparators", 6))
    min_agreement = float(config.get("minimum_formal_agreement", 0.50))

    agg = confidence_weighted_scores(score_rows)
    paper_ids = sorted({row["paper_id"].strip() for row in comparators} | set(agg.keys()))

    scientific: Dict[str, float] = {}
    fit: Dict[str, float] = {}
    risk_score: Dict[str, float] = {}
    risk_control: Dict[str, float] = {}
    revision: Dict[str, float] = {}
    for paper in paper_ids:
        dims = agg.get(paper, {})
        sm = weighted_sum(dims, sci_w)
        sf = weighted_sum(dims, fit_w)
        if sm is not None:
            scientific[paper] = sm
        if sf is not None:
            fit[paper] = sf
        if risk_dim in dims:
            risk_score[paper] = dims[risk_dim]
            risk_control[paper] = 10.0 - dims[risk_dim]
        if rev_dim in dims:
            revision[paper] = dims[rev_dim]

    selected_tiers, pool_weights, scored_weights = auto_select_tiers(comparators, config, target, set(scientific) & set(fit))
    row_map = {row["paper_id"].strip(): row for row in comparators}
    full_text_scored_weights = {
        paper: weight for paper, weight in scored_weights.items() if evidence_level(row_map.get(paper, {})) == "full_text"
    }

    p_m = weighted_percentile(scientific[target], scientific, scored_weights, target) if target in scientific else None
    p_f = weighted_percentile(fit[target], fit, scored_weights, target) if target in fit else None

    readiness_w = config.get("readiness_weights", {})
    readiness = None
    if p_m is not None and p_f is not None and target in revision and target in risk_control:
        readiness = (
            float(readiness_w.get("scientific_percentile", 0.35)) * p_m
            + float(readiness_w.get("fit_percentile", 0.40)) * p_f
            + float(readiness_w.get("revision_feasibility", 0.15)) * 10.0 * revision[target]
            + float(readiness_w.get("risk_control", 0.10)) * 10.0 * risk_control[target]
        )

    ranks = derive_ranks_by_agent(score_rows)
    conf_avg = avg_confidence_by_dimension(score_rows)
    kendall: Dict[str, float] = {}
    reliability: Dict[str, float] = {}
    for dim, agent_ranks in ranks.items():
        w = kendalls_w_for_dimension(agent_ranks)
        if w is not None:
            kendall[dim] = w
            reliability[dim] = w * conf_avg.get(dim, 0.0)

    core_dims = list(sci_w.keys()) + list(fit_w.keys()) + [risk_dim]
    core_ws = [kendall[dim] for dim in core_dims if dim in kendall]
    agreement = sum(core_ws) / len(core_ws) if core_ws else None

    enough_comparators = len(scored_weights) >= min_comp
    enough_full_text = len(full_text_scored_weights) >= min_comp
    enough_agreement = agreement is None or agreement >= min_agreement
    formal_evaluation = enough_comparators and enough_full_text and enough_agreement

    risk_level = classify_risk(risk_score.get(target))
    rec = classify_recommendation(p_m, p_f, risk_level, readiness, agreement, formal_evaluation)

    warning = None
    if len(scored_weights) < target_comparators:
        warning = f"Target comparator count {target_comparators} not reached; this run scored {len(scored_weights)} comparators."
    if not enough_comparators:
        warning = f"Only {len(scored_weights)} scored comparators entered the main analysis; formal ranking requires at least {min_comp}."
    elif not enough_full_text:
        warning = f"Only {len(full_text_scored_weights)} full_text comparators entered scoring; formal ranking requires at least {min_comp} full_text comparators."
    elif not enough_agreement:
        warning = f"Overall agent agreement {agreement:.2f} is below the minimum formal threshold {min_agreement:.2f}."

    composition = comparator_pool_composition(comparators, scored_weights, pool_weights, config)
    analyses = sensitivity_analyses(scientific, fit, target, scored_weights, comparators, config)
    merit_label = percentile_position_label(p_m)
    fit_label = percentile_position_label(p_f)

    metrics = {
        "report_schema_version": "1.3.1",
        "target_paper_id": target,
        "target_comparators": target_comparators,
        "minimum_comparators": min_comp,
        "minimum_formal_agreement": min_agreement,
        "evidence_level_weight_map": config.get("evidence_level_weight_map", {}),
        "selected_inclusion_tiers": selected_tiers,
        "valid_comparator_count": len(scored_weights),
        "full_text_scored_comparator_count": len(full_text_scored_weights),
        "pool_comparator_count": len(pool_weights),
        "formal_evaluation": formal_evaluation,
        "full_text_gate_passed": enough_full_text,
        "deid_gate_status": deid_status,
        "deid_gate_issues": deid_issues,
        "comparator_weights": pool_weights,
        "scored_comparator_weights": scored_weights,
        "aggregated_dimension_scores": agg,
        "scientific_merit_scores": scientific,
        "journal_fit_scores": fit,
        "risk_scores_higher_is_worse": risk_score,
        "risk_control_scores": risk_control,
        "revision_feasibility_scores": revision,
        "target_scientific_percentile": p_m,
        "target_journal_fit_percentile": p_f,
        "target_scientific_position_label": merit_label,
        "target_journal_fit_position_label": fit_label,
        "target_submission_readiness": readiness,
        "target_publication_risk_level": risk_level,
        "kendalls_w_by_dimension": kendall,
        "dimension_reliability": reliability,
        "overall_agent_agreement": agreement,
        "comparator_pool_composition": composition,
        "sensitivity_analyses": analyses,
        "recommendation": rec,
        "quality_gate_warning": warning,
    }
    (args.out / "bnjbr_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    sci_rank_lines = []
    if scientific and formal_evaluation:
        for paper, score, rank in rank_desc(scientific):
            marker = " <- target" if paper == target else ""
            sci_rank_lines.append(f"- {rank}. {paper}: {score:.2f}{marker}")

    fit_rank_lines = []
    if fit and formal_evaluation:
        for paper, score, rank in rank_desc(fit):
            marker = " <- target" if paper == target else ""
            fit_rank_lines.append(f"- {rank}. {paper}: {score:.2f}{marker}")

    comp_lines = [
        f"- Selected tiers used in this run: {', '.join(selected_tiers)}",
        f"- Eligible pool comparators before score completeness filter: {len(pool_weights)}",
        f"- Scored comparators in main analysis: {len(scored_weights)}",
        f"- Scored full_text comparators: {len(full_text_scored_weights)}",
        f"- Target-journal comparators in scoring set: {composition['target_journal_scored_count']}",
        f"- Direct-topic comparators in scoring set (topic_weight >= {composition['direct_topic_threshold']:.2f}): {composition['direct_topic_scored_count']}",
        f"- Evidence mix in scoring set: {json.dumps(composition['scored_evidence_level_counts'], ensure_ascii=False)}",
    ]

    sensitivity_lines = []
    for item in analyses:
        sensitivity_lines.append(
            "- {name}: evaluable={evaluable}, remaining={remaining_comparators}, full_text={remaining_full_text_comparators}, merit={scientific_percentile}, fit={journal_fit_percentile}".format(
                name=item["name"],
                evaluable=item["evaluable"],
                remaining_comparators=item["remaining_comparators"],
                remaining_full_text_comparators=item["remaining_full_text_comparators"],
                scientific_percentile=format_value(item["scientific_percentile"]),
                journal_fit_percentile=format_value(item["journal_fit_percentile"]),
            )
        )

    report = f"""# BNJBR Aggregated Report

## 1. Quality gate

- Target paper ID: `{target}`
- Target comparators: {target_comparators}
- Minimum comparators for formal evaluation: {min_comp}
- Valid weighted scored comparators: {len(scored_weights)}
- Scored full_text comparators: {len(full_text_scored_weights)}
- Formal evaluation allowed: {formal_evaluation}
- De-identification gate: {deid_status}
- Warning: {warning or 'None'}

## 2. Target coordinates

- Scientific Merit Position: {merit_label}
- Weighted Scientific Merit Percentile: {format_value(p_m)}
- Journal Fit Position: {fit_label}
- Weighted Journal Fit Percentile: {format_value(p_f)}
- Submission Readiness Score: {format_value(readiness)}
- Publication Risk Level: {risk_level}
- Overall Agent Agreement: {format_value(agreement, 2)}

## 3. Recommendation

{rec}

## 4. Comparator pool composition and bias

{chr(10).join(comp_lines)}

## 5. Scientific merit ranking

{chr(10).join(sci_rank_lines) if sci_rank_lines else 'Exploratory mode; formal ranking withheld.'}

## 6. Journal fit ranking

{chr(10).join(fit_rank_lines) if fit_rank_lines else 'Exploratory mode; formal ranking withheld.'}

## 7. Dimension reliability

"""
    if reliability:
        for dim, rel in sorted(reliability.items(), key=lambda kv: kv[0]):
            report += f"- {dim}: Kendall W={kendall.get(dim, 0):.2f}, reliability={rel:.2f}\n"
    else:
        report += "NA\n"

    report += """
## 8. Sensitivity analyses

"""
    report += "\n".join(sensitivity_lines) if sensitivity_lines else "NA\n"
    report += """

## 9. Interpretation note

This report gives a blinded near-journal benchmark position, not a true acceptance probability. Percentile labels should be interpreted relative to the included comparator set and its evidence-level mix. If full_text comparator coverage is below threshold, the run is exploratory even when numeric scores are present.
"""
    (args.out / "bnjbr_report.md").write_text(report, encoding="utf-8")
    print(f"Wrote {args.out / 'bnjbr_report.md'}")
    print(f"Wrote {args.out / 'bnjbr_metrics.json'}")


if __name__ == "__main__":
    main()
