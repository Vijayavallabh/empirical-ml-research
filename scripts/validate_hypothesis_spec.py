#!/usr/bin/env python3
"""Lean, scientific validator (v6.1.0) for empirical ML & AI-agent hypothesis specs.

Pure Python 3 stdlib (zero external dependencies). Enforces:
- Ground-truth user_resources arithmetic (Stage A + Stage B <= limits; zero Stage-B double-count)
- Pre-run exact noncentral-t power & MDE calculation (imported directly from audit_results_log.py)
- 4 native ML experiment templates (paired_benchmark_ab, scaling_extrapolation, pareto_efficiency_tost, mechanistic_intervention)
- Grand Objectives, Taste Anchors, Compute-Moat alignment (compute_moat_rationale) & 5-10% Scale-Transfer Bridge Probe
- Analytical first-principles theory audit (theory_audit from ml-theory-auditor) + Adversarial Mutation Tournament metadata
- Unique SOTA task breakthroughs (sota_task_breakthrough) + 6 core archetypes
- Scientific taste ("anyone could have done it, yet it was hard"): 4-Line Oral Poster Card
- Stage-A proxy_validity_check, black-box vs. white-box hardware contradictions, Same-Test {up, down, flat} matrix
- Fresh web-armed DA Kill-Shot Memos (4 lenses) + explicit Human Decision Gate
- Programmatic --audit-json ledger binding, structured failure_trace_taxonomy (20-30 coded traces),
  anomaly_serendipity_pivot hygiene, cause-typed anti-tunneling brake, disjoint splits, and retired basin/concept guards.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
from audit_results_log import compute_power_mde as _compute_power_mde_core

VALID_TRACKS = {"main_spotlight_oral", "workshop_oral"}
VALID_ENTRY_MODES = {"broad_discovery", "fast_track_hunch", "stage_b_escalation", "post_result_iteration"}
VALID_MODEL_ACCESS = {"black-box", "blackbox", "black_box", "open-weights", "open_weights", "openweights", "hybrid"}
VALID_GROUNDING_MODES = {"full_text", "abstract_only", "user_provided", "day1_probe"}
VALID_EXPERIMENT_STAGES = {"stage_a", "stage_b"}
VALID_EXPERIMENT_TEMPLATES = {
    "paired_benchmark_ab",
    "scaling_extrapolation",
    "pareto_efficiency_tost",
    "mechanistic_intervention",
}
VALID_ARCHETYPES = {
    "sota_task_breakthrough",
    "consensus_refutation",
    "evaluation_expose",
    "minimal_mechanism",
    "scaling_or_structural_law",
    "cross_paradigm_unification",
    "agentic_systems_principle",
}
VALID_ASSUMPTION_KINDS = {
    "invariant",
    "verified",
    "untested_linchpin",
    "fragile_convention",
    "unspoken_axiom",
    "unspoken_era_axiom",  # accepted legacy alias
}
TESTABLE_ASSUMPTION_KINDS = {"untested_linchpin", "fragile_convention", "unspoken_axiom", "unspoken_era_axiom"}
VALID_HUMAN_DECISIONS = {"approved", "revise", "kill"}
VALID_THEORY_VERDICTS = {"analytically_sound", "fixable_flaw", "contradictory_kill"}
VALID_ROOT_CAUSE_TYPES = {"harness_bug", "data_artifact", "baseline_confound", "core_mechanism_failure"}
VALID_ITERATION_OUTCOMES = {
    "strong_support",
    "strong_support_equivalence",
    "partial_or_regime_specific",
    "null_or_negative",
    "inconclusive_low_power",
    "guardrail_or_cost_regression",
}
CONFIRMED_OUTCOMES = {"strong_support", "strong_support_equivalence"}
EMPTY_SENTINELS = {"none", "n/a", "na", "null", "nil", "tba", "-", "--", "unknown"}

PROBE_OR_META_BASIN_PREFIXES = {
    "probe", "lens", "sweep", "seed", "channel",
    "general", "unspecified", "critique", "negative", "synonym", "synonyms", "baseline",
    "bridge", "cross_domain", "cross_domain_bridge", "distant_bridge", "distant_field", "analogy",
}

PAPER_MASHUP_PATTERNS = [
    (
        r"\bcombin(?:e|es|ing)\s+(?:the\s+)?(?:(?:(?:\d+|two|three|four|five|six|several|multiple)\s+)?(?:latest|recent|new)\s+|(?:\d+|two|three|four|five|six|several|multiple)\s+)(?:papers?|methods?|techniques?|approaches?|works?|frameworks?|baselines?)\b",
        "recent-paper recombination",
    ),
    (
        r"\b(?:stitch(?:es|ing)?\s+together|borrow(?:s|ing)?\s+[^.;]{1,35}\bfrom\b[^.;]{1,35}\band\b[^.;]{1,35}\bfrom\b)\b",
        "multi-paper patchwork",
    ),
    (
        r"\bfuture\s+work\s+of\b|\baddress(?:es|ing)?\s+(?:a\s+)?limitations?\s+(?:in|of)\s+(?:recent|latest)\b",
        "reactive future-work gap",
    ),
    (
        r"\b(?:extend(?:s|ing)?|build(?:s|ing)?\s+on)\s+(?:the\s+)?(?:recent|latest)\s+(?:papers?|work|methods?|approaches?)\b",
        "recent-paper extension framing",
    ),
    (
        r"\b(?:fus(?:e|es|ing)|integrat(?:e|es|ing))\s+[^.;]{1,45}\s+(?:and|with)\s+[^.;]{1,45}\s+(?:from|of)\s+(?:recent|latest)\b",
        "method fusion mashup",
    ),
]

REFUTATION_POLARITY_RE = re.compile(
    r"\b(?:fails?\s+to|does\s+not|do\s+not|no\s+better\s+than|no\s+(?:significant\s+)?gain|falsif\w*|refut\w*|disprov\w*|equivalent\s+to|matches|null\s+effect)\b",
    re.I,
)

WHITE_BOX_HARD_PATTERNS = [
    (r"\bgradient(s)?(?!-free\b)\b", "gradients"),
    (r"\bbackprop(agation)?(?!-free\b)\b", "backpropagation"),
    (r"\bweight[\s-]+update(s)?\b", "weight updates"),
    (r"\bmodel[\s-]+weights?(?!-free\b)\b", "model weights"),
    (r"\bmonte[\s-]+carlo[\s-]+dropout\b", "Monte Carlo dropout"),
    (r"\binternal[\s-]+activations?\b|\bactivation[\s-]+patching\b", "internal activations"),
    (r"\bhidden[\s-]+states?\b", "hidden states"),
    (r"\battention[\s-]+weights?\b|\bkv[\s-]?cache\b|\bsteering[\s-]+vectors?\b", "internal weights/states"),
    (r"\binfluence[\s-]+functions?\b", "influence functions"),
    (r"\blora\b|\bqlora\b|\bpeft\b", "parameter-efficient fine-tuning (LoRA/PEFT)"),
    (r"\bcontrastive[\s-]+loss\b|\bloss[\s-]+function\b", "training loss function"),
]

WHITE_BOX_SOFT_PATTERNS = [
    (r"\blogits?\b|\blogprobs?\b", "logits/logprobs (verify API exposes top_logprobs)"),
    (r"\bfine[\s-]?tun(e|ing)\b", "fine-tuning (verify API fine-tuning endpoint or open-weights model)"),
]

METAPHOR_SMELL_PATTERNS = [r"\bconstellation\b", r"\bholographic\b", r"\bfog injection\b"]

INCREMENTAL_PITCH_PATTERNS = [
    r"\bcombin(e|es|ing)\b.{0,40}\band\b",
    r"\bslight(ly)?\s+improv",
    r"\bsmall\s+(gain|boost|improvement)s?\b",
    r"\bincremental\b",
    r"\bminor\s+(tweak|extension|modification)s?\b",
]

NICHE_PATCHWORK_PATTERNS = [
    (r"\bbottom[\s-]?\d+%", "micro-percentile subset framing"),
    (r"\bspecifically\s+(for|on)\b", "overly narrow target qualifier"),
    (r"\bmulti[\s-]?stage\s+adaptive\b|\badaptive\s+multi[\s-]?stage\b", "multi-stage adaptive patchwork"),
    (r"\bhybrid\b.{0,35}\bwith\b.{0,35}\bregulariz", "hybrid patchwork regularization"),
]

QUALIFIER_PREFIX_EXCLUDE = {
    "is", "are", "was", "were", "be", "been", "being", "not", "never",
    "well", "poorly", "highly", "strongly", "weakly", "mostly", "often", "usually",
    "data", "physics", "l1", "l2", "execution", "test", "verifier",
}
QUALIFIER_SUFFIX_RE = re.compile(
    r"\b([a-z0-9]+)[\s-](aware|guided|gated|driven|conditioned|isolated|enhanced|regularized|informed|modulated)\b",
    re.I,
)

PLACEHOLDER_PATTERNS = [r"\bTBD\b", r"\bTODO\b", r"\bFIXME\b", r"\bXXX\b", r"\[INSERT[^\]]*\]", r"\[PLACEHOLDER[^\]]*\]"]

DIRECTION_MAP = {
    "+": "up", "up": "up", "increase": "up", "increases": "up", "higher": "up", "improve": "up", "improves": "up", "positive": "up", "gain": "up",
    "-": "down", "down": "down", "decrease": "down", "decreases": "down", "lower": "down", "degrade": "down", "degrades": "down", "negative": "down", "drop": "down",
    "0": "flat", "flat": "flat", "null": "flat", "none": "flat", "unchanged": "flat", "no change": "flat", "no_change": "flat", "neutral": "flat",
}

NEGATION_WORDS = re.compile(
    r"\b(no|not|never|without|avoid|avoids|avoiding|forbid|forbids|cannot|can't|doesn't|does not|do not|don't|free\s+of|rather\s+than|instead\s+of|unlike)\b(?!-)",
    re.I,
)
ACTION_BREAK_WORDS = re.compile(
    r"\b(use|uses|using|extract|extracts|extracting|compute|computes|computing|train|trains|training|"
    r"access|accesses|accessing|probe|probes|probing|require|requires|requiring|estimate|estimates|estimating|"
    r"apply|applies|applying|patch|patches|patching|update|updates|updating|modify|modifies|modifying|"
    r"steer|steers|steering|inspect|inspects|inspecting)\b",
    re.I,
)
RELATIVE_CLAUSE_NEGATIONS = {"unlike", "rather than", "instead of"}
NEGATION_BRIDGE_WORDS = {
    "directly", "ever", "really", "explicitly", "actually", "internally",
    "need", "needs", "needing", "require", "requires", "requiring", "any", "to", "or", "and",
}
PRONOUN_SUBJECT_BREAK_WORDS = {"we", "i", "it", "they", "this", "that"}
NOUN_SUBJECT_BREAK_WORDS = {"model", "models", "method", "agent", "agents", "system"}
STOPWORDS = {
    "a", "an", "the", "of", "for", "on", "in", "to", "with", "by", "and", "or",
    "is", "are", "via", "using", "across", "only", "that", "from", "into",
}


# --- Pre-Run Exact Noncentral-t Power/MDE (delegates to audit_results_log.py) ---

def compute_power_mde(cfg: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    errs: List[str] = []
    unit = _scalar_str(cfg.get("unit"), "first_experiment.power_analysis.unit", errs).lower()
    if unit not in {"seeds", "paired_items", "paired_binary", "kendall_pairs"}:
        errs.append("first_experiment.power_analysis.unit must be one of ['kendall_pairs', 'paired_binary', 'paired_items', 'seeds'].")
    n = cfg.get("sample_size")
    if type(n) is not int or n < 2:
        errs.append(f"first_experiment.power_analysis.sample_size={n!r}; expected integer >= 2.")
    eff = _num(cfg.get("expected_effect"))
    if eff is None or eff <= 0.0:
        errs.append(f"first_experiment.power_analysis.expected_effect={cfg.get('expected_effect')!r}; expected positive number.")
    sd = _num(cfg.get("expected_sd")) if cfg.get("expected_sd") is not None else None
    if cfg.get("expected_sd") is not None and (sd is None or sd <= 0.0):
        errs.append(f"first_experiment.power_analysis.expected_sd={cfg.get('expected_sd')!r}; expected positive number.")
    elif unit in {"seeds", "paired_items"} and (sd is None or sd <= 0.0):
        errs.append(f"first_experiment.power_analysis.expected_sd (> 0) is required for unit='{unit}'.")
    p0 = _num(cfg.get("baseline_rate")) if cfg.get("baseline_rate") is not None else 0.5
    if p0 is None or not (0.0 < p0 < 1.0):
        errs.append(f"first_experiment.power_analysis.baseline_rate={cfg.get('baseline_rate')!r}; expected number in (0, 1).")
    m_arms = cfg.get("num_treatment_arms", 1)
    if type(m_arms) is not int or m_arms < 1:
        errs.append(f"first_experiment.power_analysis.num_treatment_arms={m_arms!r}; expected positive integer.")
    if errs:
        return None, errs

    assert isinstance(n, int) and eff is not None and p0 is not None and isinstance(m_arms, int)
    try:
        res = _compute_power_mde_core(
            unit=unit,
            sample_size=n,
            expected_effect=eff,
            expected_sd=sd,
            baseline_rate=p0,
            num_treatment_arms=m_arms,
        )
    except ValueError as exc:
        return None, [f"first_experiment.power_analysis: {exc}"]
    return res, []


# --- Helpers ---

def _text(val: Any) -> str:
    if val is None or isinstance(val, (bool, int, float)):
        return ""
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, list):
        parts = [_text(x) for x in val]
        return "; ".join(p for p in parts if p)
    if isinstance(val, dict):
        parts = [_text(v) for v in val.values()]
        return "; ".join(p for p in parts if p)
    return ""


def _num(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool) or not isinstance(val, (int, float)):
        return None
    f = float(val)
    return f if math.isfinite(f) else None


def _norm_key(val: Any) -> str:
    return re.sub(r"\s+", " ", str(val).strip().lower())


def _norm_slug(val: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(val).strip().lower()).strip("_")


def _content_tokens(text: str) -> Set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2 and t not in STOPWORDS}


def _jaccard(a: Set[str], b: Set[str]) -> float:
    return (len(a & b) / len(a | b)) if (a and b) else 0.0


def _overlap_coeff(a: Set[str], b: Set[str]) -> float:
    return (len(a & b) / min(len(a), len(b))) if (a and b) else 0.0


def _scalar_str(val: Any, field_label: str, errors: List[str]) -> str:
    if val is None:
        return ""
    if not isinstance(val, str):
        errors.append(f"{field_label} must be a string, got {type(val).__name__}.")
        return ""
    return val.strip()


def _check_placeholders(field_label: str, text: str, errors: List[str], reject_sentinels: bool = True) -> None:
    if not text:
        return
    if reject_sentinels and (text.strip().lower() in EMPTY_SENTINELS or not re.search(r"[a-z0-9]", text, re.I)):
        errors.append(f"{field_label} uses empty sentinel '{text.strip()}'; provide substantive content.")
        return
    for pat in PLACEHOLDER_PATTERNS:
        if re.search(pat, text, re.I):
            errors.append(f"{field_label} contains placeholder token matching {pat}.")


def _find_qualifier_compounds(text: str) -> Set[str]:
    found: Set[str] = set()
    for m in QUALIFIER_SUFFIX_RE.finditer(text or ""):
        if m.group(1).lower() not in QUALIFIER_PREFIX_EXCLUDE:
            found.add(m.group(0).lower())
    return found


def _find_non_negated_matches(text: str, patterns: List[Tuple[str, str]]) -> List[str]:
    clauses = re.split(
        r"[.;:!?\n]+|\b(?:but|however|whereas|while)\b|,\s*(?=(?:instead|we|our|the\s+(?:method|model|agent|solver|system))\b)",
        text,
        flags=re.I,
    )
    hits: List[str] = []
    for pat, label in patterns:
        regex = re.compile(pat, re.I)
        found_positive = False
        for clause in clauses:
            for match in regex.finditer(clause):
                prefix = clause[: match.start()]
                words = re.findall(r"[a-z0-9'-]+", prefix.lower())
                local_window = " ".join(words[-10:])
                neg_m = list(NEGATION_WORDS.finditer(local_window))
                if neg_m:
                    neg_phrase = re.sub(r"\s+", " ", neg_m[-1].group(0).strip().lower())
                    is_rel_neg = neg_phrase in RELATIVE_CLAUSE_NEGATIONS
                    after_tokens = re.findall(r"[a-z0-9'-]+", local_window[neg_m[-1].end():])
                    has_subject_break = False
                    for idx_t, tok_t in enumerate(after_tokens):
                        if tok_t in PRONOUN_SUBJECT_BREAK_WORDS:
                            if is_rel_neg and tok_t == "that":
                                continue
                            has_subject_break = True
                            break
                        if tok_t in NOUN_SUBJECT_BREAK_WORDS:
                            next_tok = after_tokens[idx_t + 1] if idx_t + 1 < len(after_tokens) else ""
                            if next_tok and ACTION_BREAK_WORDS.fullmatch(next_tok):
                                has_subject_break = True
                                break
                    if not has_subject_break:
                        if is_rel_neg:
                            # Relative-clause negation ("Unlike methods that compute gradients") covers the entire contrast phrase
                            continue
                        unnegated_action = False
                        seen_non_bridge_noun = False
                        for i, tok in enumerate(after_tokens):
                            if ACTION_BREAK_WORDS.fullmatch(tok):
                                prev_tok = after_tokens[i - 1] if i > 0 else ""
                                if seen_non_bridge_noun and prev_tok not in {"or", "and", "to"}:
                                    unnegated_action = True
                                    break
                            elif tok not in NEGATION_BRIDGE_WORDS:
                                seen_non_bridge_noun = True
                        if not unnegated_action:
                            continue
                found_positive = True
                break
            if found_positive:
                break
        if found_positive and label not in hits:
            hits.append(label)
    return hits


def _is_probe_or_meta_basin(raw: str) -> bool:
    s = (raw or "").strip().lower()
    if not s:
        return False
    return _norm_slug(s.split(":", 1)[0]) in PROBE_OR_META_BASIN_PREFIXES or _norm_slug(s) in PROBE_OR_META_BASIN_PREFIXES


def _is_valid_positive_bound(val: Any, field_label: str, errors: List[str]) -> bool:
    if val is None or isinstance(val, (bool, list, dict)):
        errors.append(f"{field_label} must be a positive finite number or non-placeholder string containing a positive bound.")
        return False
    if isinstance(val, (int, float)):
        f = float(val)
        if not math.isfinite(f) or f <= 0.0:
            errors.append(f"{field_label}={val!r} must be a positive finite number.")
            return False
        return True
    if isinstance(val, str):
        s = val.strip()
        if not s:
            errors.append(f"{field_label} cannot be empty.")
            return False
        pre_err = len(errors)
        _check_placeholders(field_label, s, errors)
        if len(errors) > pre_err:
            return False
        nums = re.findall(r"(?<![A-Za-z0-9_.])-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", s)
        parsed_nums: List[float] = []
        for tok in nums:
            try:
                fv = float(tok)
                if math.isfinite(fv):
                    parsed_nums.append(fv)
            except ValueError:
                pass
        if not parsed_nums or not any(fv > 0.0 for fv in parsed_nums) or any(fv < 0.0 for fv in parsed_nums):
            errors.append(f"{field_label}='{s}' must specify a positive numeric bound.")
            return False
        return True
    errors.append(f"{field_label} has unsupported type {type(val).__name__}.")
    return False


def _validate_user_resources(user_resources: Any, errors: List[str], warnings: List[str]) -> Optional[Dict[str, Any]]:
    if user_resources is None:
        return None
    if not isinstance(user_resources, dict):
        errors.append("'user_resources' must be a JSON object containing researcher-stated resource limits.")
        return None
    gc = user_resources.get("gpu_count")
    if gc is not None and (type(gc) is not int or gc < 0):
        errors.append(f"user_resources.gpu_count={gc!r}; expected non-negative integer.")
    for fld in ("max_vram_gb", "gpu_hours_budget", "disk_budget_gb", "api_budget_usd", "timeline_days"):
        if fld in user_resources and user_resources[fld] is not None:
            v = _num(user_resources[fld])
            if v is None or v < 0:
                errors.append(f"user_resources.{fld}={user_resources[fld]!r}; expected non-negative finite number.")
            elif fld == "timeline_days" and v == 0:
                warnings.append("user_resources.timeline_days=0; specify a positive timeline in days.")
    avail = user_resources.get("available_apis")
    if avail is not None:
        if not isinstance(avail, list) or any(not isinstance(a, str) or not a.strip() for a in avail):
            errors.append("user_resources.available_apis must be a list of non-empty API name strings.")
    return user_resources


def _check_resource_estimate(
    label: str,
    est: Any,
    user_resources: Optional[Dict[str, Any]],
    errors: List[str],
    warnings: List[str],
    is_stage_a: bool = False,
) -> Optional[Dict[str, Optional[float]]]:
    if est is None:
        return None
    if not isinstance(est, dict):
        errors.append(f"{label}.resource_estimate must be a JSON object.")
        return None

    parsed: Dict[str, Optional[float]] = {k: None for k in ("min_vram_gb", "gpu_hours", "disk_gb", "api_cost_usd")}
    for k in ("min_vram_gb", "gpu_hours", "disk_gb", "api_cost_usd"):
        if k in est and est[k] is not None:
            v = _num(est[k])
            if v is None or v < 0:
                errors.append(f"{label}.resource_estimate.{k} must be a non-negative finite number, got {est[k]!r}.")
            else:
                parsed[k] = v

    req_apis = est.get("required_apis")
    if req_apis is not None:
        if not isinstance(req_apis, list) or any(not isinstance(a, str) or not a.strip() for a in req_apis):
            errors.append(f"{label}.resource_estimate.required_apis must be a list of non-empty API name strings.")
            req_apis = None

    if not user_resources:
        return parsed

    gpu_count = user_resources.get("gpu_count")
    max_vram = _num(user_resources.get("max_vram_gb"))
    gpu_hours_cap = _num(user_resources.get("gpu_hours_budget"))
    disk_cap = _num(user_resources.get("disk_budget_gb"))
    api_cap = _num(user_resources.get("api_budget_usd"))
    timeline_days = _num(user_resources.get("timeline_days"))
    avail_apis_raw = user_resources.get("available_apis")
    avail_apis = {a.strip().upper() for a in avail_apis_raw} if isinstance(avail_apis_raw, list) else None

    if parsed["min_vram_gb"] is not None and parsed["min_vram_gb"] > 0:
        if gpu_count == 0:
            errors.append(f"Resource violation ({label}): requires {parsed['min_vram_gb']} GB VRAM, but user_resources.gpu_count == 0.")
        elif max_vram is not None and parsed["min_vram_gb"] > max_vram:
            errors.append(f"Resource violation ({label}): min_vram_gb={parsed['min_vram_gb']} exceeds user_resources.max_vram_gb={max_vram}.")
    if parsed["gpu_hours"] is not None and parsed["gpu_hours"] > 0:
        if gpu_count == 0:
            errors.append(f"Resource violation ({label}): requires {parsed['gpu_hours']} GPU-hours, but user_resources.gpu_count == 0.")
        elif gpu_hours_cap is not None and parsed["gpu_hours"] > gpu_hours_cap:
            errors.append(f"Resource violation ({label}): gpu_hours={parsed['gpu_hours']} exceeds user_resources.gpu_hours_budget={gpu_hours_cap}.")
        elif is_stage_a and gpu_hours_cap is not None and gpu_hours_cap > 0 and parsed["gpu_hours"] > 0.25 * gpu_hours_cap:
            warnings.append(f"Stage A pilot GPU-hours ({parsed['gpu_hours']}) exceeds 25% of gpu_hours_budget ({gpu_hours_cap}); keep Stage A <= 10-15%.")
        if isinstance(gpu_count, int) and gpu_count > 0 and timeline_days is not None and timeline_days > 0:
            max_wall = gpu_count * timeline_days * 24.0
            if parsed["gpu_hours"] > max_wall:
                errors.append(
                    f"Timeline infeasibility ({label}): gpu_hours={parsed['gpu_hours']} exceeds wall-clock capacity ({max_wall:.1f} GPU-hours)."
                )
    if parsed["disk_gb"] is not None and disk_cap is not None and parsed["disk_gb"] > disk_cap:
        errors.append(f"Resource violation ({label}): disk_gb={parsed['disk_gb']} exceeds user_resources.disk_budget_gb={disk_cap}.")
    if parsed["api_cost_usd"] is not None:
        if api_cap is not None and parsed["api_cost_usd"] > api_cap:
            errors.append(f"Resource violation ({label}): api_cost_usd=${parsed['api_cost_usd']:.2f} exceeds user_resources.api_budget_usd=${api_cap:.2f}.")
        elif is_stage_a and api_cap is not None and api_cap > 0 and parsed["api_cost_usd"] > 0.25 * api_cap:
            warnings.append(
                f"Stage A pilot API cost (${parsed['api_cost_usd']:.2f}) exceeds 25% of api_budget_usd (${api_cap:.2f}); keep Stage A <= 10-15%."
            )
    if req_apis and avail_apis is not None:
        missing = sorted({a.strip().upper() for a in req_apis} - avail_apis)
        if missing:
            errors.append(f"Missing API credentials ({label}): requires {missing}, not in user_resources.available_apis.")
    return parsed


def _check_falsified_overlap(
    field_label: str,
    claim_text: str,
    falsified_names: Set[str],
    falsified_token_sets: List[Tuple[str, Set[str]]],
    errors: List[str],
    allow_refutation_inversion: bool = False,
) -> None:
    if not claim_text or (not falsified_names and not falsified_token_sets):
        return
    if allow_refutation_inversion and REFUTATION_POLARITY_RE.search(claim_text):
        return
    norm = _norm_key(claim_text)
    if norm in falsified_names:
        errors.append(f"{field_label} repeats previously falsified hypothesis '{claim_text}'.")
        return
    toks = _content_tokens(claim_text)
    if len(toks) < 3:
        return
    for raw_f, f_toks in falsified_token_sets:
        if len(f_toks) >= 3 and (_jaccard(toks, f_toks) >= 0.65 or _overlap_coeff(toks, f_toks) >= 0.80):
            errors.append(f"{field_label} closely repeats previously falsified hypothesis '{raw_f}'.")
            return


def validate_spec(spec: Any, audit_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    power_report: Optional[Dict[str, Any]] = None

    if not isinstance(spec, dict):
        return {"errors": ["Spec root must be a JSON object."], "warnings": [], "power_report": None}

    has_hypotheses = "hypotheses" in spec and spec["hypotheses"] is not None
    has_experiment = "first_experiment" in spec and spec["first_experiment"] is not None
    if not has_hypotheses and not has_experiment:
        errors.append("Spec must contain at least 'hypotheses' (Stage-3 candidates) or 'first_experiment' (Stage-4/Iteration test spec).")
    if has_experiment and not has_hypotheses:
        errors.append("Test spec with 'first_experiment' must also include 'hypotheses' (at least 1 substantive hypothesis + 1 mundane baseline).")

    # Target track
    raw_track = spec.get("target_track")
    if raw_track is None:
        track = "main_spotlight_oral"
        warnings.append("target_track not specified; defaulting to 'main_spotlight_oral'.")
    else:
        track = _scalar_str(raw_track, "target_track", errors).lower()
        if not track:
            errors.append(f"target_track cannot be empty; expected one of {sorted(VALID_TRACKS)}.")
            track = "main_spotlight_oral"
        elif track not in VALID_TRACKS:
            errors.append(f"Invalid target_track='{track}'; expected one of {sorted(VALID_TRACKS)}.")
    if track == "workshop_oral":
        wj = _text(spec.get("workshop_justification"))
        if not wj:
            errors.append("target_track='workshop_oral' requires non-empty 'workshop_justification'.")
        else:
            _check_placeholders("workshop_justification", wj, errors)

    # Entry mode
    raw_em = spec.get("entry_mode")
    entry_mode = "broad_discovery"
    if raw_em is not None:
        entry_mode = _scalar_str(raw_em, "entry_mode", errors).lower()
        if entry_mode not in VALID_ENTRY_MODES:
            errors.append(f"Invalid entry_mode='{entry_mode}'; expected one of {sorted(VALID_ENTRY_MODES)}.")
            entry_mode = "broad_discovery"

    # Model access & grounding mode
    raw_ma = spec.get("model_access")
    model_access = ""
    if raw_ma is not None:
        model_access = _scalar_str(raw_ma, "model_access", errors).lower()
        if not model_access or model_access not in VALID_MODEL_ACCESS:
            errors.append(f"Invalid model_access='{model_access}'; expected one of ['black-box', 'open-weights', 'hybrid'].")
    is_black_box = model_access in {"black-box", "blackbox", "black_box"}

    raw_gm = spec.get("grounding_mode")
    grounding_mode = ""
    if raw_gm is not None:
        grounding_mode = _scalar_str(raw_gm, "grounding_mode", errors).lower()
        if not grounding_mode or grounding_mode not in VALID_GROUNDING_MODES:
            errors.append(f"Invalid grounding_mode='{grounding_mode}'; expected one of {sorted(VALID_GROUNDING_MODES)}.")
        elif grounding_mode == "abstract_only":
            warnings.append("grounding_mode='abstract_only': confirm full-text tables/baselines/splits before launching experiments.")

    # Optional interest_areas & parent_hypothesis validation
    if "interest_areas" in spec and spec["interest_areas"] is not None:
        raw_ia = spec["interest_areas"]
        if not isinstance(raw_ia, list) or not raw_ia or any(not isinstance(x, str) or not x.strip() for x in raw_ia):
            errors.append("'interest_areas' must be a non-empty list of non-empty strings.")
        else:
            for x in raw_ia:
                _check_placeholders("interest_areas", x, errors)
    if "parent_hypothesis" in spec and spec["parent_hypothesis"] is not None:
        ph_s = _scalar_str(spec["parent_hypothesis"], "parent_hypothesis", errors)
        if ph_s:
            _check_placeholders("parent_hypothesis", ph_s, errors)

    user_resources = _validate_user_resources(spec.get("user_resources"), errors, warnings)
    if has_experiment:
        if user_resources is None or not user_resources:
            errors.append("user_resources is required and cannot be empty on test specs (gpu_count, max_vram_gb, gpu_hours_budget, disk_budget_gb, api_budget_usd, timeline_days).")

    # Iteration context (cause-typed anti-tunneling brake + failure_trace_taxonomy)
    iter_ctx = spec.get("iteration_context")
    falsified_names: Set[str] = set()
    falsified_token_sets: List[Tuple[str, Set[str]]] = []
    abandoned_basins: Set[str] = set()
    abandoned_basin_tokens: List[Tuple[str, Set[str]]] = []
    abandoned_concepts: List[Tuple[str, Set[str]]] = []
    falsified_assumptions: List[Tuple[str, Set[str]]] = []
    used_splits: Set[str] = set()
    parent_basin = ""
    tunneling_brake_active = False
    refutation_pivot_allowed = False
    iter_round: Optional[int] = None
    iter_outcome = ""
    burn_pct: Optional[float] = None

    if entry_mode == "post_result_iteration" and iter_ctx is None:
        errors.append("entry_mode='post_result_iteration' requires a non-null 'iteration_context' object.")
    if audit_data is not None and iter_ctx is None:
        errors.append("--audit-json requires a non-null 'iteration_context' object to bind observed_outcome and spend.")

    if iter_ctx is not None:
        if not isinstance(iter_ctx, dict):
            errors.append("'iteration_context' must be a JSON object.")
        else:
            rnd = iter_ctx.get("round")
            if type(rnd) is not int or rnd < 2:
                errors.append(f"iteration_context.round={rnd!r}; expected integer >= 2.")
            else:
                iter_round = rnd
            iter_outcome = _scalar_str(iter_ctx.get("observed_outcome"), "iteration_context.observed_outcome", errors).lower()
            if iter_outcome not in VALID_ITERATION_OUTCOMES:
                errors.append(f"iteration_context.observed_outcome='{iter_outcome}' invalid; expected one of {sorted(VALID_ITERATION_OUTCOMES)}.")
            lesson = _text(iter_ctx.get("key_lesson"))
            if not lesson:
                errors.append("iteration_context.key_lesson is missing or empty.")
            else:
                _check_placeholders("iteration_context.key_lesson", lesson, errors)

            # Grand Objective progress update (or legacy trajectory_update)
            prog_key = "objective_progress_update" if "objective_progress_update" in iter_ctx else ("trajectory_update" if "trajectory_update" in iter_ctx else None)
            if prog_key:
                raw_pu = iter_ctx.get(prog_key)
                if raw_pu is None:
                    errors.append(f"iteration_context.{prog_key} cannot be null.")
                else:
                    pu = _scalar_str(raw_pu, f"iteration_context.{prog_key}", errors)
                    if isinstance(raw_pu, str) and not pu:
                        errors.append(f"iteration_context.{prog_key} cannot be empty.")
                    elif pu:
                        _check_placeholders(f"iteration_context.{prog_key}", pu, errors)
                        if lesson and _norm_key(pu) == _norm_key(lesson):
                            warnings.append(f"iteration_context.{prog_key} verbatim copies key_lesson; explain how progress toward the field's Grand Objective changed.")
            elif has_experiment and iter_round is not None:
                warnings.append("iteration_context.objective_progress_update is missing; note how Round k shifted progress toward the field's Grand Objectives.")

            # Structured qualitative failure-trace taxonomy (20-30 coded failing trajectories)
            bug_share = 0.0
            raw_ftt = iter_ctx.get("failure_trace_taxonomy")
            if raw_ftt is not None:
                if not isinstance(raw_ftt, list) or not raw_ftt:
                    errors.append("iteration_context.failure_trace_taxonomy must be a non-empty list of coded failure category objects.")
                else:
                    total_share = 0.0
                    total_count = 0
                    bug_count = 0
                    bug_share_sum = 0.0
                    valid_rows: List[Tuple[int, int, float]] = []
                    for fi, fitem in enumerate(raw_ftt):
                        if not isinstance(fitem, dict):
                            errors.append(f"iteration_context.failure_trace_taxonomy[{fi}] must be an object.")
                            continue
                        fcat = _text(fitem.get("category"))
                        if not fcat:
                            errors.append(f"iteration_context.failure_trace_taxonomy[{fi}].category is required.")
                        else:
                            _check_placeholders(f"failure_trace_taxonomy[{fi}].category", fcat, errors)
                        fcnt = fitem.get("count")
                        cnt_ok = (type(fcnt) is int and fcnt >= 0)
                        if not cnt_ok:
                            errors.append(f"iteration_context.failure_trace_taxonomy[{fi}].count must be a non-negative integer.")
                        else:
                            total_count += fcnt
                        fsh = _num(fitem.get("share_pct"))
                        sh_ok = (fsh is not None and 0.0 <= fsh <= 100.0)
                        if not sh_ok:
                            errors.append(f"iteration_context.failure_trace_taxonomy[{fi}].share_pct must be in [0, 100].")
                        else:
                            total_share += fsh
                        if cnt_ok and sh_ok:
                            assert fsh is not None
                            valid_rows.append((fi, fcnt, fsh))
                        rct = _scalar_str(fitem.get("root_cause_type"), f"failure_trace_taxonomy[{fi}].root_cause_type", errors).lower()
                        if rct not in VALID_ROOT_CAUSE_TYPES:
                            errors.append(f"failure_trace_taxonomy[{fi}].root_cause_type='{rct}' invalid; expected one of {sorted(VALID_ROOT_CAUSE_TYPES)}.")
                        elif rct in {"harness_bug", "data_artifact"}:
                            if cnt_ok:
                                bug_count += fcnt
                            if sh_ok and fsh is not None:
                                bug_share_sum += fsh
                    if not (95.0 <= total_share <= 105.0):
                        errors.append(f"iteration_context.failure_trace_taxonomy share_pct sums to {total_share:.1f}% (expected 95-105%).")
                    if total_count == 0:
                        errors.append("iteration_context.failure_trace_taxonomy has total count == 0; code actual failing traces (target 20-30).")
                    else:
                        if total_count < 20:
                            warnings.append(f"iteration_context.failure_trace_taxonomy coded only {total_count} traces (<20); target 20-30 failing trajectories.")
                        for fi, fcnt, fsh in valid_rows:
                            expected_sh = 100.0 * float(fcnt) / float(total_count)
                            if abs(fsh - expected_sh) > 2.5:
                                errors.append(
                                    f"iteration_context.failure_trace_taxonomy[{fi}] share_pct={fsh:.1f}% disagrees with count={fcnt}/{total_count} ({expected_sh:.1f}%)."
                                )
                        bug_share = 100.0 * float(bug_count) / float(total_count)
                    if total_count == 0:
                        bug_share = bug_share_sum
                    if bug_share >= 40.0:
                        warnings.append(
                            f"Failure-trace taxonomy shows {bug_share:.1f}% harness_bug/data_artifact failures (>=40%); fix harness/data bugs before inventing a new ML theory."
                        )
            elif iter_outcome and iter_outcome not in CONFIRMED_OUTCOMES:
                warnings.append("iteration_context.failure_trace_taxonomy missing on non-confirmed outcome; code 20-30 failing traces before pivoting.")

            # Lists: falsified_hypotheses, abandoned_basins, abandoned_concept_primitives, falsified_assumptions
            for list_field, dest_mode in (
                ("falsified_hypotheses", "fh"),
                ("abandoned_basins", "ab"),
                ("abandoned_concept_primitives", "acp"),
                ("falsified_assumptions", "fa"),
            ):
                raw_l = iter_ctx.get(list_field, [] if dest_mode in ("fh", "ab") else None)
                if raw_l is None:
                    continue
                if not isinstance(raw_l, list) or any(not isinstance(x, str) or not x.strip() for x in raw_l):
                    errors.append(f"iteration_context.{list_field} must be a list of non-empty strings.")
                    continue
                for x in raw_l:
                    _check_placeholders(f"iteration_context.{list_field}", x, errors)
                    if dest_mode == "fh":
                        falsified_names.add(_norm_key(x))
                        falsified_token_sets.append((x.strip(), _content_tokens(x)))
                    elif dest_mode == "ab":
                        slug = _norm_slug(x)
                        if slug:
                            abandoned_basins.add(slug)
                            abandoned_basin_tokens.append((x.strip(), _content_tokens(x.replace("_", " ").replace("-", " "))))
                    elif dest_mode == "acp":
                        abandoned_concepts.append((x.strip(), _content_tokens(x)))
                    elif dest_mode == "fa":
                        falsified_assumptions.append((x.strip(), _content_tokens(x)))
                if dest_mode == "fh" and iter_outcome == "null_or_negative" and not raw_l:
                    warnings.append("iteration_context.observed_outcome='null_or_negative' but falsified_hypotheses is empty.")

            raw_pb = iter_ctx.get("parent_basin")
            if raw_pb is not None and not isinstance(raw_pb, str):
                errors.append(f"iteration_context.parent_basin must be a string, got {type(raw_pb).__name__}.")
            else:
                if isinstance(raw_pb, str) and raw_pb.strip():
                    _check_placeholders("iteration_context.parent_basin", raw_pb, errors)
                parent_basin = _norm_slug(raw_pb or "")
            if iter_round is not None and not parent_basin:
                errors.append("iteration_context.parent_basin is required for round >= 2.")

            # Cause-typed anti-tunneling brake: strikes on mechanism falsifications OR >=40% budget burn without signal!
            if "consecutive_mechanism_falsifications" in iter_ctx:
                strikes = iter_ctx.get("consecutive_mechanism_falsifications")
                strike_field = "consecutive_mechanism_falsifications"
            elif "consecutive_non_confirmed_same_basin_rounds" in iter_ctx:
                strikes = iter_ctx.get("consecutive_non_confirmed_same_basin_rounds")
                strike_field = "consecutive_non_confirmed_same_basin_rounds"
            else:
                strikes = None
                strike_field = "consecutive_mechanism_falsifications"

            burn_pct = _num(iter_ctx.get("cumulative_budget_burned_pct")) if "cumulative_budget_burned_pct" in iter_ctx else None
            if "cumulative_budget_burned_pct" in iter_ctx:
                if burn_pct is None or burn_pct < 0.0 or burn_pct > 100.0:
                    errors.append(f"iteration_context.cumulative_budget_burned_pct={iter_ctx.get('cumulative_budget_burned_pct')!r}; expected 0..100.")
            elif iter_round is not None and iter_round >= 3:
                errors.append("iteration_context.cumulative_budget_burned_pct is required on round >= 3 to enforce the 40% budget-burn brake.")
            elif iter_round == 2:
                warnings.append("iteration_context.cumulative_budget_burned_pct is missing on round 2; track cumulative budget burn.")

            raw_pivot = iter_ctx.get("consensus_refutation_pivot")
            if raw_pivot is not None and not isinstance(raw_pivot, bool):
                errors.append(f"iteration_context.consensus_refutation_pivot must be boolean, got {raw_pivot!r}.")
            elif raw_pivot is True and iter_outcome != "null_or_negative":
                errors.append(f"iteration_context.consensus_refutation_pivot=true requires observed_outcome='null_or_negative'.")
            if raw_pivot is True and burn_pct is not None and burn_pct >= 60.0:
                errors.append(
                    f"iteration_context.consensus_refutation_pivot=true cannot override critical budget burn ({burn_pct:.1f}% >= 60%); retire '{parent_basin}'."
                )
            refutation_pivot_allowed = (
                raw_pivot is True
                and iter_outcome == "null_or_negative"
                and (type(strikes) is not int or strikes < 3)
                and (burn_pct is None or burn_pct < 60.0)
            )
            if raw_pivot is True and type(strikes) is int and strikes >= 3:
                errors.append(f"iteration_context.consensus_refutation_pivot=true cannot extend past {strikes} mechanism falsifications; retire '{parent_basin}'.")

            if iter_round is not None and iter_round >= 3 and strikes is None:
                errors.append(f"iteration_context.{strike_field} is required on round >= 3 to enforce the cause-typed anti-tunneling brake.")
            if strikes is not None:
                if type(strikes) is not int or strikes < 0:
                    errors.append(f"iteration_context.{strike_field}={strikes!r}; expected non-negative integer.")
                else:
                    if iter_round is not None and strikes > iter_round - 1:
                        errors.append(f"iteration_context.{strike_field}={strikes} exceeds completed rounds ({iter_round - 1}).")
                    if iter_outcome == "null_or_negative" and strikes == 0 and bug_share < 40.0:
                        errors.append(f"iteration_context.{strike_field}=0 contradicts observed_outcome='null_or_negative' (with <40% harness_bug/data_artifact share); increment mechanism falsification strike to >= 1.")

            brake_by_strikes = type(strikes) is int and strikes >= 2 and iter_outcome not in CONFIRMED_OUTCOMES
            brake_by_burn = burn_pct is not None and burn_pct >= 40.0 and iter_outcome not in CONFIRMED_OUTCOMES
            if brake_by_strikes or brake_by_burn:
                tunneling_brake_active = True
                reason = f"{strike_field}={strikes}" if brake_by_strikes else f"cumulative_budget_burned_pct={burn_pct:.1f}% >= 40%"
                if parent_basin and not refutation_pivot_allowed and parent_basin not in abandoned_basins:
                    errors.append(
                        f"Cause-typed anti-tunneling brake ({reason}) without confirmed support requires retiring parent_basin '{parent_basin}' into abandoned_basins (or 1-time consensus_refutation_pivot=true on a clean null)."
                    )

            if "used_splits" in iter_ctx:
                raw_us = iter_ctx.get("used_splits")
                if not isinstance(raw_us, list) or any(not isinstance(s, str) or not s.strip() for s in raw_us):
                    errors.append("iteration_context.used_splits must be a list of non-empty split ID strings.")
                else:
                    for s in raw_us:
                        _check_placeholders("iteration_context.used_splits", s, errors)
                    used_splits.update(_norm_slug(s) for s in raw_us if _norm_slug(s))
                    if iter_round is not None and not raw_us:
                        errors.append("iteration_context.used_splits must list all prior evaluation/discovery splits on round >= 2.")
            elif iter_round is not None:
                errors.append("iteration_context.used_splits is required on round >= 2.")

            # Optional Anomaly-Serendipity Pivot (strictly disjoint replication on a new basin — never noise-spinning!)
            if "anomaly_serendipity_pivot" in iter_ctx and iter_ctx["anomaly_serendipity_pivot"] is not None:
                asp = iter_ctx["anomaly_serendipity_pivot"]
                if not isinstance(asp, dict):
                    errors.append("iteration_context.anomaly_serendipity_pivot must be a JSON object.")
                else:
                    if raw_pivot is True:
                        errors.append("iteration_context cannot set both consensus_refutation_pivot=true and anomaly_serendipity_pivot; choose either an in-basin refutation OR a disjoint anomaly jump.")
                    oop = _text(asp.get("observed_outlier_pattern"))
                    alr = _text(asp.get("artifact_and_leakage_ruled_out"))
                    fdr = _text(asp.get("fresh_disjoint_replication_plan"))
                    for afld, aval in (
                        ("observed_outlier_pattern", oop),
                        ("artifact_and_leakage_ruled_out", alr),
                        ("fresh_disjoint_replication_plan", fdr),
                    ):
                        if not aval:
                            errors.append(f"iteration_context.anomaly_serendipity_pivot.{afld} is missing or empty.")
                        else:
                            _check_placeholders(f"iteration_context.anomaly_serendipity_pivot.{afld}", aval, errors)
                    if oop and len(oop.split()) < 6:
                        warnings.append("iteration_context.anomaly_serendipity_pivot.observed_outlier_pattern is too terse (<6 words); cite concrete outlier traces.")
                    if oop and lesson and _norm_key(oop) == _norm_key(lesson):
                        warnings.append("iteration_context.anomaly_serendipity_pivot.observed_outlier_pattern verbatim copies key_lesson; name the specific surprising outlier pattern.")

    # Programmatic --audit-json ledger binding (blocks self-reported branch/crash/spend drift!)
    if audit_data is not None:
        if not isinstance(audit_data, dict):
            errors.append("--audit-json payload must be a JSON object emitted by audit_results_log.py --json.")
        else:
            aud_errs = audit_data.get("errors")
            aud_branch = str(audit_data.get("iteration_branch") or "").strip().lower()
            if isinstance(aud_errs, list) and aud_errs:
                errors.append(f"Audit-JSON block: prior round audit reported {len(aud_errs)} error(s) ({aud_errs[0]}); fix audit errors before advancing.")
            if aud_branch in ("blocked_audit_errors", "hold_no_treatment"):
                errors.append(f"Audit-JSON block: prior round iteration_branch='{aud_branch}'; resolve blocked/missing treatment runs before Round k+1.")
            elif aud_branch not in VALID_ITERATION_OUTCOMES:
                errors.append(f"Audit-JSON invalid: missing or unrecognized iteration_branch='{aud_branch}'.")
            elif iter_outcome and iter_outcome != aud_branch:
                errors.append(
                    f"Audit-JSON branch mismatch: iteration_context.observed_outcome='{iter_outcome}' contradicts audited iteration_branch='{aud_branch}'."
                )
            if iter_outcome in CONFIRMED_OUTCOMES:
                aud_cr = _num(audit_data.get("crash_rate"))
                if aud_cr is not None and aud_cr > 0.05:
                    errors.append(f"Audit-JSON survivorship violation: crash_rate={aud_cr:.3f} (>5%) cannot be claimed as '{iter_outcome}'.")
                best_c = audit_data.get("best_condition")
                aud_sum = audit_data.get("summary")
                if best_c and isinstance(aud_sum, dict) and isinstance(aud_sum.get(best_c), dict):
                    comp_r = _num(aud_sum[best_c].get("completion_rate"))
                    err_r = aud_sum[best_c].get("error_runs", 0)
                    if comp_r is not None and comp_r < 0.95 and isinstance(err_r, int) and err_r > 0:
                        warnings.append(f"Audit-JSON survivorship notice: best_condition '{best_c}' had completion_rate={comp_r:.2f} ({err_r} failed runs); verify intent-to-treat --fail-value was used.")
            aud_cost = _num(audit_data.get("total_cost"))
            if aud_cost is not None and aud_cost > 0.0 and user_resources and burn_pct is not None:
                ccol = str(audit_data.get("cost_col") or "").lower()
                if any(tok in ccol for tok in ("usd", "dollar", "api_cost")):
                    rem_api = _num(user_resources.get("api_budget_usd"))
                    if rem_api is not None and rem_api >= 0.0:
                        min_burn = 100.0 * aud_cost / (rem_api + aud_cost)
                        if burn_pct + 1.0 < min_burn:
                            errors.append(
                                f"Audit-JSON burn mismatch: cumulative_budget_burned_pct={burn_pct:.1f}% is below lower bound {min_burn:.1f}% implied by audit total_cost=${aud_cost:.2f} and remaining api_budget_usd=${rem_api:.2f}."
                            )
                elif any(tok in ccol for tok in ("gpu_hour", "gpu_hr")):
                    rem_gpu = _num(user_resources.get("gpu_hours_budget"))
                    if rem_gpu is not None and rem_gpu >= 0.0:
                        min_burn = 100.0 * aud_cost / (rem_gpu + aud_cost)
                        if burn_pct + 1.0 < min_burn:
                            errors.append(
                                f"Audit-JSON burn mismatch: cumulative_budget_burned_pct={burn_pct:.1f}% is below lower bound {min_burn:.1f}% implied by audit total_cost={aud_cost:.2f} GPU-h and remaining gpu_hours_budget={rem_gpu:.2f}."
                            )

    # 1. Lean problem_grounding & Grand Objectives (replaces bloated 5-field field_evolution_audit)
    pg = spec.get("problem_grounding")
    if pg is None:
        if has_experiment:
            msg_pg = "problem_grounding is required on test specs (grand_objectives [historical_tried + active_frontier], concrete_unknown_or_failure, closest_prior_attempts_and_limits, simplest_5line_baseline, scaling_sensitivity_risk)."
            if track == "main_spotlight_oral":
                errors.append(msg_pg)
            else:
                warnings.append(msg_pg)
    elif not isinstance(pg, dict):
        errors.append("'problem_grounding' must be a JSON object.")
    else:
        go = pg.get("grand_objectives")
        if not isinstance(go, dict):
            errors.append("problem_grounding.grand_objectives must be an object with 'historical_tried' and 'active_frontier' lists.")
        else:
            for gkey in ("historical_tried", "active_frontier"):
                glist = go.get(gkey)
                if not isinstance(glist, list) or not glist or any(not isinstance(x, str) or not x.strip() for x in glist):
                    errors.append(f"problem_grounding.grand_objectives.{gkey} must be a non-empty list of concrete Grand Objective strings.")
                else:
                    seen_g: Set[str] = set()
                    for gitem in glist:
                        _check_placeholders(f"problem_grounding.grand_objectives.{gkey}", gitem, errors)
                        gk = _norm_key(gitem)
                        if gk in seen_g:
                            warnings.append(f"problem_grounding.grand_objectives.{gkey} contains duplicate entries.")
                        seen_g.add(gk)
                        if len(gitem.split()) < 4:
                            warnings.append(f"problem_grounding.grand_objectives.{gkey} entry is too terse (<4 words); state the glorious objective clearly.")
        for pfld in ("concrete_unknown_or_failure", "closest_prior_attempts_and_limits", "simplest_5line_baseline", "scaling_sensitivity_risk"):
            pval = _text(pg.get(pfld))
            if not pval:
                errors.append(f"problem_grounding.{pfld} is missing or empty.")
            else:
                _check_placeholders(f"problem_grounding.{pfld}", pval, errors)
                if len(pval.split()) < 4:
                    warnings.append(f"problem_grounding.{pfld} is too terse (<4 words).")
        cmr = _text(pg.get("compute_moat_rationale"))
        if not cmr:
            msg_cmr = "problem_grounding.compute_moat_rationale is missing (explain why your exact compute tier has an unfair structural advantage on this problem geometry)."
            if has_experiment and track == "main_spotlight_oral":
                errors.append(msg_cmr)
            elif has_experiment:
                warnings.append(msg_cmr)
        else:
            _check_placeholders("problem_grounding.compute_moat_rationale", cmr, errors)
            if len(cmr.split()) < 4:
                warnings.append("problem_grounding.compute_moat_rationale is too terse (<4 words).")
        if "taste_anchors" in pg and pg["taste_anchors"] is not None:
            raw_ta = pg["taste_anchors"]
            if not isinstance(raw_ta, list) or not raw_ta or any(not isinstance(x, str) or not x.strip() for x in raw_ta):
                errors.append("problem_grounding.taste_anchors must be a non-empty list of admired Oral/Spotlight anchor strings.")
            else:
                for x in raw_ta:
                    _check_placeholders("problem_grounding.taste_anchors", x, errors)
                if has_experiment and entry_mode == "broad_discovery" and track == "main_spotlight_oral" and len(raw_ta) < 2:
                    warnings.append("problem_grounding.taste_anchors has <2 exemplars on broad_discovery; run ml-taste-curator to dissect >=2-3 Spotlight/Oral/high-citation papers.")
        elif has_experiment and entry_mode == "broad_discovery" and track == "main_spotlight_oral":
            warnings.append("problem_grounding.taste_anchors missing on broad_discovery; run ml-taste-curator to extract verified Spotlight/Oral taste anchors.")
        pg_blob = f"{_text(pg.get('concrete_unknown_or_failure'))} {_text(pg.get('closest_prior_attempts_and_limits'))}"
        for mpat, mlabel in PAPER_MASHUP_PATTERNS:
            if re.search(mpat, pg_blob, re.I):
                warnings.append(f"problem_grounding shows {mlabel} smell; ground in Grand Objectives or a concrete empirical failure rather than recombining recent papers.")
                break

    # 2. Hypotheses, Grand Objective links, SOTA breakthroughs, atomic assumptions & Same-Test matrix
    non_mundane_basins: List[str] = []
    non_mundane_archetypes: Set[str] = set()
    all_testable_assumption_ids: Set[str] = set()
    any_hypothesis_has_assumptions = False
    any_pivot_on_parent_ok = False
    if has_hypotheses:
        hypotheses = spec["hypotheses"]
        if not isinstance(hypotheses, list) or not hypotheses:
            errors.append("'hypotheses' must be a non-empty JSON list.")
        else:
            if len(hypotheses) < 2:
                warnings.append("Fewer than 2 competing hypotheses provided; add at least one mundane/simpler alternative.")
            valid_hyps: List[Tuple[str, Dict[str, Any], Dict[str, str]]] = []
            all_test_keys: Set[str] = set()
            seen_hids: Set[str] = set()
            has_mundane = False
            non_mundane_count = 0

            for idx, h in enumerate(hypotheses, start=1):
                if not isinstance(h, dict):
                    errors.append(f"hypotheses[{idx - 1}] must be a JSON object.")
                    continue
                hid = _scalar_str(h.get("id"), f"hypotheses[{idx - 1}].id", errors) if h.get("id") is not None else f"H{idx}"
                hid = hid or f"H{idx}"
                if hid.lower() in seen_hids:
                    errors.append(f"Duplicate hypothesis id '{hid}'.")
                seen_hids.add(hid.lower())

                dt_raw = h.get("distilled_title")
                dt_fb = dt_raw.strip() if isinstance(dt_raw, str) else ""
                explicit_name = _text(h.get("name"))
                name_is_fallback = not explicit_name and bool(dt_fb)
                name = explicit_name or dt_fb
                mech = _text(h.get("mechanism"))
                preds = h.get("predictions")

                raw_m = h.get("is_mundane_baseline")
                if raw_m is not None and not isinstance(raw_m, bool):
                    errors.append(f"{hid}.is_mundane_baseline must be boolean.")
                is_mundane = raw_m is True
                if is_mundane:
                    has_mundane = True
                else:
                    non_mundane_count += 1

                if not name:
                    errors.append(f"{hid}: missing 'name' or 'distilled_title'.")
                else:
                    _check_placeholders(f"{hid}.name", name, errors)
                if not mech:
                    errors.append(f"{hid}: missing 'mechanism'.")
                else:
                    _check_placeholders(f"{hid}.mechanism", mech, errors)
                    if is_black_box:
                        wb = _find_non_negated_matches(mech, WHITE_BOX_HARD_PATTERNS)
                        if wb:
                            errors.append(f"Model-access contradiction ({hid}.mechanism): black-box model references white-box ops: {wb}.")

                if not is_mundane:
                    raw_basin = h.get("basin")
                    if raw_basin is not None and not isinstance(raw_basin, str):
                        errors.append(f"{hid}.basin must be a string.")
                        basin = ""
                    else:
                        if isinstance(raw_basin, str) and raw_basin.strip():
                            _check_placeholders(f"{hid}.basin", raw_basin, errors)
                        basin = _norm_slug(raw_basin or "")
                    if not basin:
                        if has_experiment:
                            errors.append(f"{hid}: missing 'basin' slug.")
                    else:
                        if _is_probe_or_meta_basin(raw_basin or ""):
                            errors.append(f"{hid}.basin='{raw_basin}' is a Stage-1 probe/meta-axis; use a causal basin slug.")
                        else:
                            non_mundane_basins.append(basin)

                    raw_arch = h.get("archetype")
                    arch = _scalar_str(raw_arch, f"{hid}.archetype", errors).lower() if raw_arch is not None else ""
                    if not arch:
                        if has_experiment:
                            errors.append(f"{hid}: missing 'archetype' (one of {sorted(VALID_ARCHETYPES)}).")
                    elif arch not in VALID_ARCHETYPES:
                        errors.append(f"{hid}: invalid archetype '{arch}'; expected one of {sorted(VALID_ARCHETYPES)}.")
                    else:
                        non_mundane_archetypes.add(arch)

                    pivot_on_parent_ok = bool(
                        refutation_pivot_allowed and parent_basin and basin == parent_basin and arch in {"consensus_refutation", "evaluation_expose"}
                    )
                    if pivot_on_parent_ok:
                        any_pivot_on_parent_ok = True

                    if basin and basin in abandoned_basins and not pivot_on_parent_ok:
                        errors.append(f"Anti-tunneling violation: {hid} re-entered abandoned basin '{basin}'.")
                    elif basin and abandoned_basin_tokens and not pivot_on_parent_ok:
                        b_toks = _content_tokens((raw_basin or "").replace("_", " ").replace("-", " "))
                        for ab_raw, ab_toks in abandoned_basin_tokens:
                            if b_toks and ab_toks and (_jaccard(b_toks, ab_toks) >= 0.5 or _overlap_coeff(b_toks, ab_toks) >= 0.8):
                                warnings.append(f"Potential basin-rename tunneling: {hid}.basin='{basin}' resembles abandoned basin '{ab_raw}'.")
                                break
                    if tunneling_brake_active and parent_basin and basin == parent_basin and not pivot_on_parent_ok:
                        errors.append(
                            f"Cause-typed anti-tunneling violation: {hid} stays in parent_basin '{parent_basin}' after brake triggered; jump to a new basin (or use 1-time consensus_refutation_pivot=true on a clean null)."
                        )

                    _check_falsified_overlap(f"{hid}.name", name, falsified_names, falsified_token_sets, errors, allow_refutation_inversion=pivot_on_parent_ok)

                    # Concept primitive anti-tunneling
                    raw_cp = h.get("concept_primitive")
                    if raw_cp is not None:
                        cp = _scalar_str(raw_cp, f"{hid}.concept_primitive", errors)
                        if not cp:
                            errors.append(f"{hid}.concept_primitive cannot be empty.")
                        else:
                            _check_placeholders(f"{hid}.concept_primitive", cp, errors)
                            if abandoned_concepts and not pivot_on_parent_ok:
                                cp_toks = _content_tokens(cp)
                                for ac_raw, ac_toks in abandoned_concepts:
                                    if _norm_key(cp) == _norm_key(ac_raw) or (len(cp_toks) >= 2 and _jaccard(cp_toks, ac_toks) >= 0.65):
                                        errors.append(f"Anti-tunneling violation: {hid}.concept_primitive re-enters abandoned primitive '{ac_raw}'.")
                                        break

                    # Grand Objective link (mandatory on test specs, warn on Stage-3 candidates)
                    gol = _text(h.get("grand_objective_link"))
                    if not gol:
                        msg_gol = f"{hid}: missing 'grand_objective_link' stating which historical or active Grand Objective this advances."
                        if has_experiment:
                            errors.append(msg_gol)
                        else:
                            warnings.append(msg_gol)
                    else:
                        _check_placeholders(f"{hid}.grand_objective_link", gol, errors)
                        if len(gol.split()) < 4:
                            warnings.append(f"{hid}.grand_objective_link is too terse (<4 words).")

                    # Optional cross_domain_bridge (zero mandatory quota; strict check when supplied)
                    has_substantive_bridge = False
                    if "cross_domain_bridge" in h and h["cross_domain_bridge"] is not None:
                        br = h["cross_domain_bridge"]
                        if isinstance(br, dict):
                            missing_bf = [f for f in ("donor_field", "imported_invariant", "deleted_complexity", "donor_implied_prediction") if not _text(br.get(f))]
                            if missing_bf:
                                errors.append(f"{hid}.cross_domain_bridge missing required field(s): {missing_bf}.")
                            else:
                                for f in ("donor_field", "imported_invariant", "deleted_complexity", "donor_implied_prediction"):
                                    _check_placeholders(f"{hid}.cross_domain_bridge.{f}", _text(br.get(f)), errors)
                                has_substantive_bridge = True
                        elif isinstance(br, str) and br.strip():
                            _check_placeholders(f"{hid}.cross_domain_bridge", br.strip(), errors)
                            if br.strip().lower() not in EMPTY_SENTINELS:
                                has_substantive_bridge = True
                        else:
                            errors.append(f"{hid}.cross_domain_bridge must be a structured object or non-empty string.")

                    # Distilled title <= 8-10 plain words (Oral simplicity bar)
                    dt = _scalar_str(dt_raw, f"{hid}.distilled_title", errors) if dt_raw is not None else ""
                    if not dt:
                        if has_experiment:
                            errors.append(f"{hid}: missing 'distilled_title' (target <=8 plain words, max <=10).")
                        else:
                            warnings.append(f"{hid}: missing 'distilled_title' (target <=8 plain words, max <=10).")
                    else:
                        _check_placeholders(f"{hid}.distilled_title", dt, errors)
                        _check_falsified_overlap(f"{hid}.distilled_title", dt, falsified_names, falsified_token_sets, errors, allow_refutation_inversion=pivot_on_parent_ok)
                        if len(dt.split()) < 2:
                            warnings.append(f"{hid}: distilled_title has <2 words; write a concrete plain-language Oral title (3-8 words).")
                        elif len(dt.split()) > 10:
                            warnings.append(f"{hid}: distilled_title has {len(dt.split())} words (>10); strip to a memorable <=8-word Spotlight/Oral title.")
                        if len(_find_qualifier_compounds(dt)) >= 2:
                            warnings.append(f"{hid}: distilled_title contains stacked qualifiers; simplify.")
                        for pat in METAPHOR_SMELL_PATTERNS:
                            if re.search(pat, dt, re.I):
                                warnings.append(f"{hid}: distilled_title matches metaphor-heavy pattern ({pat}).")

                    # Scientific Taste & "Simple to Explain ('Anyone Could Have Done It'), Yet Hard" fields
                    wb_exp = _text(h.get("whiteboard_explanation"))
                    hard_why = _text(h.get("why_hard_despite_simplicity"))
                    kfig = _text(h.get("killer_figure_sketch"))
                    for tfld, tval, tmsg in (
                        ("whiteboard_explanation", wb_exp, "30-second plain-language whiteboard explanation (<=3 sentences, <=65 words)"),
                        ("why_hard_despite_simplicity", hard_why, "concrete conceptual/diagnostic/stabilization barrier explaining why the simple idea is hard rather than trivial"),
                        ("killer_figure_sketch", kfig, "single unforgettable plot/table proving the hypothesis at a glance"),
                    ):
                        if not tval:
                            msg_t = f"{hid}: missing '{tfld}' ({tmsg})."
                            if has_experiment and track == "main_spotlight_oral":
                                errors.append(msg_t)
                            else:
                                warnings.append(msg_t)
                        else:
                            _check_placeholders(f"{hid}.{tfld}", tval, errors)
                            if is_black_box:
                                wb_t = _find_non_negated_matches(tval, WHITE_BOX_HARD_PATTERNS)
                                if wb_t:
                                    errors.append(f"Model-access contradiction ({hid}.{tfld}): black-box model references white-box ops: {wb_t}.")
                            if len(tval.split()) < 6:
                                warnings.append(f"{hid}.{tfld} is too terse (<6 words); make the taste & simplicity bar concrete.")
                    if wb_exp:
                        _check_falsified_overlap(f"{hid}.whiteboard_explanation", wb_exp, falsified_names, falsified_token_sets, errors, allow_refutation_inversion=pivot_on_parent_ok)
                        if len(wb_exp.split()) > 65:
                            warnings.append(
                                f"{hid}.whiteboard_explanation has {len(wb_exp.split())} words (>65); strip complexity until a peer from another subfield gets it in 30 seconds."
                            )
                        wb_sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", wb_exp.strip()) if s.strip()]
                        if len(wb_sents) > 3:
                            warnings.append(
                                f"{hid}.whiteboard_explanation has {len(wb_sents)} sentences (>3); tighten to <=3 plain sentences."
                            )
                    if wb_exp and hard_why and _norm_key(wb_exp) == _norm_key(hard_why):
                        warnings.append(
                            f"{hid}.why_hard_despite_simplicity verbatim copies whiteboard_explanation; name the specific hidden barrier that made the simple idea hard."
                        )

                    # Atomic first_principles_assumptions (2-5 items)
                    raw_fpa = h.get("first_principles_assumptions")
                    if raw_fpa is None:
                        if has_experiment:
                            errors.append(f"{hid}: missing 'first_principles_assumptions' (>=2 atomic assumptions).")
                        else:
                            warnings.append(f"{hid}: missing 'first_principles_assumptions' (>=2 atomic assumptions).")
                    elif not isinstance(raw_fpa, list):
                        errors.append(f"{hid}.first_principles_assumptions must be a list.")
                    else:
                        any_hypothesis_has_assumptions = True
                        if len(raw_fpa) < 2:
                            (errors if has_experiment else warnings).append(f"{hid}.first_principles_assumptions has only {len(raw_fpa)} item(s); provide >=2.")
                        valid_kinds: List[str] = []
                        seen_aids: Set[str] = set()
                        seen_atxts: Set[str] = set()
                        for ai, a_item in enumerate(raw_fpa, start=1):
                            if not isinstance(a_item, dict):
                                errors.append(f"{hid}.first_principles_assumptions[{ai - 1}] must be an object.")
                                continue
                            aid = _scalar_str(a_item.get("id"), f"{hid}.first_principles_assumptions[{ai - 1}].id", errors) if a_item.get("id") is not None else ""
                            if not aid:
                                if has_experiment:
                                    errors.append(f"{hid}.first_principles_assumptions[{ai - 1}].id is missing.")
                                aid = f"A{ai}"
                            else:
                                _check_placeholders(f"{hid}.first_principles_assumptions[{ai - 1}].id", aid, errors)
                                if aid.lower() in seen_aids:
                                    errors.append(f"{hid}.first_principles_assumptions duplicates id '{aid}'.")
                            seen_aids.add(aid.lower())
                            atxt = _text(a_item.get("assumption"))
                            akind = _scalar_str(a_item.get("kind"), f"{hid}.first_principles_assumptions[{ai - 1}].kind", errors).lower() if a_item.get("kind") is not None else ""
                            aif = _text(a_item.get("if_false"))
                            if not atxt:
                                errors.append(f"{hid}.first_principles_assumptions[{ai - 1}].assumption is empty.")
                            else:
                                _check_placeholders(f"{hid}.first_principles_assumptions[{ai - 1}].assumption", atxt, errors)
                                if is_black_box:
                                    wb_a = _find_non_negated_matches(atxt, WHITE_BOX_HARD_PATTERNS)
                                    if wb_a:
                                        errors.append(f"Model-access contradiction ({hid}.first_principles_assumptions[{ai - 1}]): black-box model references white-box ops: {wb_a}.")
                                if _norm_key(atxt) in seen_atxts:
                                    errors.append(f"{hid}.first_principles_assumptions[{ai - 1}] duplicates an earlier assumption.")
                                seen_atxts.add(_norm_key(atxt))
                            if akind not in VALID_ASSUMPTION_KINDS:
                                errors.append(f"{hid}.first_principles_assumptions[{ai - 1}].kind='{akind}' invalid; expected one of {sorted(VALID_ASSUMPTION_KINDS)}.")
                            else:
                                valid_kinds.append(akind)
                                if akind in TESTABLE_ASSUMPTION_KINDS and aid:
                                    all_testable_assumption_ids.add(aid.lower())
                                if atxt and falsified_assumptions and not pivot_on_parent_ok:
                                    atoks = _content_tokens(atxt)
                                    for fa_raw, fa_toks in falsified_assumptions:
                                        jacc = _jaccard(atoks, fa_toks)
                                        if _norm_key(atxt) == _norm_key(fa_raw) or (len(atoks) >= 3 and jacc >= 0.65) or (len(atoks) >= 2 and jacc >= 0.75):
                                            errors.append(f"{hid}.first_principles_assumptions[{ai - 1}] re-uses previously falsified assumption '{fa_raw}' as '{akind}'.")
                                            break
                            if not aif:
                                errors.append(f"{hid}.first_principles_assumptions[{ai - 1}].if_false is empty.")
                            else:
                                _check_placeholders(f"{hid}.first_principles_assumptions[{ai - 1}].if_false", aif, errors)
                                if is_black_box:
                                    wb_if = _find_non_negated_matches(aif, WHITE_BOX_HARD_PATTERNS)
                                    if wb_if:
                                        errors.append(f"Model-access contradiction ({hid}.first_principles_assumptions[{ai - 1}].if_false): black-box model references white-box ops: {wb_if}.")
                        if len(valid_kinds) >= 2 and not any(k in TESTABLE_ASSUMPTION_KINDS for k in valid_kinds):
                            (errors if has_experiment else warnings).append(
                                f"{hid}.first_principles_assumptions marks every assumption as invariant/verified; identify >=1 testable linchpin, fragile convention, or unspoken axiom."
                            )

                    # Optional legacy pitches (sac_significance_pitch deprecated in v5.2.0 in favor of whiteboard_explanation)
                    pitch = _text(h.get("sac_significance_pitch"))
                    hallway = _text(h.get("hallway_pitch"))
                    _check_placeholders(f"{hid}.sac_significance_pitch", pitch, errors)
                    _check_placeholders(f"{hid}.hallway_pitch", hallway, errors)
                    if hallway:
                        _check_falsified_overlap(f"{hid}.hallway_pitch", hallway, falsified_names, falsified_token_sets, errors, allow_refutation_inversion=pivot_on_parent_ok)
                        if len(hallway.split()) > 25:
                            warnings.append(f"{hid}: hallway_pitch has {len(hallway.split())} words (>25); tighten to <=20 words.")
                    if pitch:
                        is_refuting = bool(re.search(r"\b(?:refut\w*|falsif\w*|disprov\w*|fails?\s+to|overturn\w*)\b", pitch, re.I))
                        is_unif = arch == "cross_paradigm_unification" or has_substantive_bridge or bool(re.search(r"\b(?:unif\w*|cross[\s-]?(?:domain|paradigm|field)|bridg\w*|isomorph\w*)\b", pitch, re.I))
                        for ipat in INCREMENTAL_PITCH_PATTERNS:
                            if is_refuting or (ipat.startswith(r"\bcombin") and is_unif):
                                continue
                            if re.search(ipat, pitch, re.I):
                                warnings.append(f"{hid}: sac_significance_pitch sounds incremental ({ipat}); sharpen core claim.")
                                break
                    is_ref_all = bool(re.search(r"\b(?:refut\w*|falsif\w*|disprov\w*|fails?\s+to|overturn\w*)\b", f"{pitch} {hallway} {wb_exp}", re.I))
                    if not is_ref_all:
                        if len(_find_qualifier_compounds("" if name_is_fallback else name)) >= 2:
                            warnings.append(f"{hid}: qualifier-stacking niche-drift smell; simplify to a clean core mechanism.")
                        for npat, nlbl in NICHE_PATCHWORK_PATTERNS:
                            if re.search(npat, f"{name} {pitch} {wb_exp}", re.I):
                                warnings.append(f"{hid}: niche/patchwork local-minimum smell ({nlbl}).")
                                break
                        for mpat, mlbl in PAPER_MASHUP_PATTERNS:
                            if re.search(mpat, f"{name} {hallway} {pitch} {wb_exp} {mech}", re.I):
                                warnings.append(f"{hid}: recent-paper mashup smell ({mlbl}).")
                                break

                # Directional Same-Test predictions
                if not isinstance(preds, dict) or not preds:
                    errors.append(f"{hid}: missing 'predictions' dict mapping shared tests to up/down/flat.")
                else:
                    norm_preds: Dict[str, str] = {}
                    for k, v in preds.items():
                        ks = _norm_key(k)
                        if not ks or ks in norm_preds:
                            errors.append(f"{hid}: empty or duplicate prediction key '{k}'.")
                            continue
                        if not isinstance(v, str) or not v.strip() or DIRECTION_MAP.get(_norm_key(v)) is None:
                            errors.append(f"{hid}: invalid direction '{v}' for '{ks}'; use up/down/flat.")
                            continue
                        norm_preds[ks] = DIRECTION_MAP[_norm_key(v)]
                    if norm_preds:
                        all_test_keys.update(norm_preds.keys())
                        valid_hyps.append((hid, h, norm_preds))

                if "resource_estimate" in h and h["resource_estimate"] is None:
                    errors.append(f"{hid}.resource_estimate must be an object (not null).")
                else:
                    _check_resource_estimate(hid, h.get("resource_estimate"), user_resources, errors, warnings)

            if non_mundane_count < 1:
                errors.append("Spec has 0 non-mundane hypotheses; include at least one substantive hypothesis.")
            if refutation_pivot_allowed and tunneling_brake_active and parent_basin and not any_pivot_on_parent_ok and parent_basin not in abandoned_basins:
                errors.append(
                    f"iteration_context.consensus_refutation_pivot=true skipped retiring '{parent_basin}', but no hypothesis pivots inside '{parent_basin}'; retire '{parent_basin}' and set consensus_refutation_pivot=false."
                )

            multi_basin_ideation = (not has_experiment) and (len(set(non_mundane_basins)) >= 2)
            if not has_experiment and len(non_mundane_basins) >= 2 and len(set(non_mundane_basins)) < 2:
                warnings.append(f"Basin-collapse risk: all non-mundane Stage-3 candidates sit in '{non_mundane_basins[0]}'; explore >=2 orthogonal basins.")
            if valid_hyps and not has_mundane:
                (errors if has_experiment else warnings).append("Missing mundane baseline: mark >=1 competing hypothesis with is_mundane_baseline=true.")

            if len(valid_hyps) >= 2:
                if has_experiment and len(all_test_keys) < 2:
                    errors.append("Same-Test Prediction Matrix needs >=2 shared test keys to avoid a 1-cell tautology.")
                for i in range(len(valid_hyps)):
                    hid_i, h_i, preds_i = valid_hyps[i]
                    mi = h_i.get("is_mundane_baseline") is True
                    bi = _norm_slug(h_i.get("basin") or "") if isinstance(h_i.get("basin"), str) else ""
                    for j in range(i + 1, len(valid_hyps)):
                        hid_j, h_j, preds_j = valid_hyps[j]
                        mj = h_j.get("is_mundane_baseline") is True
                        bj = _norm_slug(h_j.get("basin") or "") if isinstance(h_j.get("basin"), str) else ""
                        if multi_basin_ideation and ((mi and mj) or (not mi and not mj and bi and bj and bi != bj)):
                            continue
                        common = sorted(set(preds_i.keys()) & set(preds_j.keys()))
                        if not common:
                            errors.append(f"Same-Test failure: {hid_i} and {hid_j} share no common test keys.")
                            continue
                        if len(common) < 2 and (has_experiment or (not mi and not mj)):
                            errors.append(f"Same-Test weakness: {hid_i} and {hid_j} share only {len(common)} test key(s) ({common}); require >=2.")
                        if all(preds_i[k] == preds_j[k] for k in common):
                            errors.append(f"Same-Test failure: {hid_i} and {hid_j} predict identical outcomes across {common}.")

    # 3. Validate first_experiment (4 templates, Power/MDE, proxy_validity_check, split hygiene, hardware)
    stage_a_est: Optional[Dict[str, Optional[float]]] = None
    exp_stage = "stage_a"
    if has_experiment:
        exp = spec["first_experiment"]
        if not isinstance(exp, dict):
            errors.append("'first_experiment' must be a JSON object.")
        else:
            raw_es = exp.get("experiment_stage")
            if raw_es is not None:
                exp_stage = _scalar_str(raw_es, "first_experiment.experiment_stage", errors).lower()
                if exp_stage not in VALID_EXPERIMENT_STAGES:
                    errors.append(f"first_experiment.experiment_stage='{exp_stage}' invalid; expected stage_a | stage_b.")
                    exp_stage = "stage_a"
            if entry_mode == "stage_b_escalation" and exp_stage != "stage_b":
                errors.append("entry_mode='stage_b_escalation' requires first_experiment.experiment_stage='stage_b'.")

            raw_tmpl = exp.get("experiment_template")
            tmpl = "paired_benchmark_ab"
            if raw_tmpl is not None:
                tmpl = _scalar_str(raw_tmpl, "first_experiment.experiment_template", errors).lower()
                if tmpl not in VALID_EXPERIMENT_TEMPLATES:
                    errors.append(f"first_experiment.experiment_template='{tmpl}' invalid; expected one of {sorted(VALID_EXPERIMENT_TEMPLATES)}.")
                    tmpl = "paired_benchmark_ab"

            base_req = [
                "one_sentence_hypothesis", "conditions", "strongest_baseline", "baseline_compute_parity",
                "primary_metric", "falsification_criterion", "null_result_rules_out",
                "null_result_does_not_rule_out", "bug_vs_null_diagnostic",
            ]
            if tmpl == "paired_benchmark_ab":
                base_req.extend(["key_control", "popperian_implication_check"])
            for rf in base_req:
                val = _text(exp.get(rf))
                if not val:
                    errors.append(f"first_experiment.{rf} is missing or empty.")
                else:
                    _check_placeholders(f"first_experiment.{rf}", val, errors)
            for opt_f in ("pilot_kill_test", "guardrail_metric"):
                if opt_f in exp and exp[opt_f] is not None:
                    ov = _text(exp.get(opt_f))
                    if not ov:
                        errors.append(f"first_experiment.{opt_f} cannot be empty when supplied.")
                    else:
                        _check_placeholders(f"first_experiment.{opt_f}", ov, errors)

            # Template-specific scientific requirements (strict type & placeholder validation)
            if tmpl == "scaling_extrapolation":
                sp = exp.get("scale_points")
                if type(sp) is int:
                    if sp < 4:
                        errors.append(f"scaling_extrapolation requires first_experiment.scale_points >= 4 (got {sp}).")
                elif isinstance(sp, list):
                    valid_sp_keys: Set[str] = set()
                    bad_sp = False
                    for si, sv in enumerate(sp):
                        if isinstance(sv, bool) or sv is None or isinstance(sv, (dict, list)):
                            errors.append(f"first_experiment.scale_points[{si}]={sv!r} must be a positive number or non-empty scale string.")
                            bad_sp = True
                        elif isinstance(sv, (int, float)):
                            fv = float(sv)
                            if not math.isfinite(fv) or fv <= 0.0:
                                errors.append(f"first_experiment.scale_points[{si}]={sv!r} must be a positive finite number.")
                                bad_sp = True
                            else:
                                valid_sp_keys.add(f"num:{fv:.12g}")
                        elif isinstance(sv, str):
                            ss = sv.strip()
                            if not ss:
                                errors.append(f"first_experiment.scale_points[{si}] cannot be empty.")
                                bad_sp = True
                            else:
                                pre_e = len(errors)
                                _check_placeholders(f"first_experiment.scale_points[{si}]", ss, errors)
                                if len(errors) == pre_e:
                                    valid_sp_keys.add(f"str:{_norm_key(ss)}")
                                else:
                                    bad_sp = True
                        else:
                            errors.append(f"first_experiment.scale_points[{si}] has invalid type {type(sv).__name__}.")
                            bad_sp = True
                    if not bad_sp and len(valid_sp_keys) < 4:
                        errors.append(f"scaling_extrapolation requires >=4 distinct valid scale_points; found {len(valid_sp_keys)}.")
                else:
                    errors.append("scaling_extrapolation requires first_experiment.scale_points >= 4 (integer or list of >=4 distinct scales).")

                et = exp.get("extrapolation_target")
                if et is None or isinstance(et, (bool, list, dict)):
                    errors.append("scaling_extrapolation requires first_experiment.extrapolation_target (positive number or concrete scale string).")
                elif isinstance(et, (int, float)):
                    if not math.isfinite(float(et)) or float(et) <= 0.0:
                        errors.append(f"first_experiment.extrapolation_target={et!r} must be a positive finite number.")
                elif isinstance(et, str):
                    if not et.strip():
                        errors.append("scaling_extrapolation requires non-empty first_experiment.extrapolation_target.")
                    else:
                        _check_placeholders("first_experiment.extrapolation_target", et, errors)
                _is_valid_positive_bound(exp.get("extrapolation_error_bound"), "first_experiment.extrapolation_error_bound", errors)
            elif tmpl == "pareto_efficiency_tost":
                for pf in ("efficiency_metric", "quality_guardrail_metric"):
                    pv = _text(exp.get(pf))
                    if not pv:
                        errors.append(f"pareto_efficiency_tost requires first_experiment.{pf}.")
                    else:
                        _check_placeholders(f"first_experiment.{pf}", pv, errors)
                _is_valid_positive_bound(exp.get("non_inferiority_margin"), "first_experiment.non_inferiority_margin", errors)
            elif tmpl == "mechanistic_intervention":
                for mf in ("causal_intervention", "negative_control_intervention", "dose_response_prediction"):
                    mv = _text(exp.get(mf))
                    if not mv:
                        errors.append(f"mechanistic_intervention requires first_experiment.{mf}.")
                    else:
                        _check_placeholders(f"first_experiment.{mf}", mv, errors)

            # Stage-A proxy validity check
            if exp_stage == "stage_a":
                pvc = _text(exp.get("proxy_validity_check"))
                if not pvc:
                    msg_pvc = "first_experiment.proxy_validity_check is required on stage_a specs (justify why proxy scale/model avoids false negatives or mini-model quirks)."
                    if track == "main_spotlight_oral":
                        errors.append(msg_pvc)
                    else:
                        warnings.append(msg_pvc)
                else:
                    _check_placeholders("first_experiment.proxy_validity_check", pvc, errors)

            # Pre-run Power & MDE check + strict boolean deterministic_eval
            raw_pa = exp.get("power_analysis")
            num_seeds = exp.get("num_seeds")
            raw_det = exp.get("deterministic_eval", False)
            if raw_det is not None and not isinstance(raw_det, bool):
                errors.append(f"first_experiment.deterministic_eval={raw_det!r} must be a boolean (true/false).")
                det_eval = False
            else:
                det_eval = raw_det is True
            if raw_pa is not None:
                if not isinstance(raw_pa, dict):
                    errors.append("first_experiment.power_analysis must be a JSON object.")
                else:
                    prep, perrs = compute_power_mde(raw_pa)
                    errors.extend(perrs)
                    if prep is not None:
                        power_report = prep
                        min_n_txt = str(prep["min_n_for_80_power"]) if prep["min_n_for_80_power"] is not None else ">100000"
                        if prep["unit"] == "seeds" and type(num_seeds) is int and num_seeds != prep["sample_size"]:
                            errors.append(
                                f"Inconsistent seed count: first_experiment.num_seeds={num_seeds} disagrees with power_analysis.sample_size={prep['sample_size']} (unit='seeds')."
                            )
                        if prep["estimated_power"] < 0.70:
                            warnings.append(
                                f"Severely underpowered pre-run design ({prep['unit']}, n={prep['sample_size']}, m={prep['num_treatment_arms']}): "
                                f"estimated power={prep['estimated_power'] * 100:.1f}% (<70%) and MDE(80%)={prep['mde_80']} > expected_effect={prep['expected_effect']}; "
                                f"increase sample_size to >= {min_n_txt} or switch to paired item-level design."
                            )
                        elif prep["estimated_power"] < 0.80:
                            warnings.append(
                                f"Marginally underpowered pre-run design ({prep['unit']}, n={prep['sample_size']}, m={prep['num_treatment_arms']}): "
                                f"estimated power={prep['estimated_power'] * 100:.1f}% (<80%) and MDE(80%)={prep['mde_80']} > expected_effect={prep['expected_effect']}; "
                                f"increase sample_size to >= {min_n_txt} to reach 80% power."
                            )
            elif tmpl == "paired_benchmark_ab":
                if not det_eval and (num_seeds is None or (isinstance(num_seeds, int) and num_seeds <= 3)):
                    warnings.append(
                        "No first_experiment.power_analysis provided on small-seed stochastic run (n<=3); under Holm m>=2, n=3 needs t>=3.5-6.2 and often has <30% power—add power_analysis or use paired items (--item-col)."
                    )

            # target_assumption_ids binding
            raw_taids = exp.get("target_assumption_ids")
            if raw_taids is not None:
                if not isinstance(raw_taids, list) or not raw_taids or any(not isinstance(x, str) or not x.strip() for x in raw_taids):
                    errors.append("first_experiment.target_assumption_ids must be a non-empty list of assumption ID strings.")
                else:
                    norm_ta = [x.strip().lower() for x in raw_taids]
                    if len(set(norm_ta)) < len(norm_ta):
                        warnings.append("first_experiment.target_assumption_ids contains duplicates.")
                    if any_hypothesis_has_assumptions:
                        unmatched = [x for x in raw_taids if x.strip().lower() not in all_testable_assumption_ids]
                        if unmatched:
                            errors.append(f"first_experiment.target_assumption_ids {unmatched} do not match any testable assumption ID.")
            elif any_hypothesis_has_assumptions:
                errors.append("first_experiment.target_assumption_ids is required to bind the test to specific untested assumptions.")

            # Disjoint split hygiene
            if "previously_used_splits" in exp:
                raw_prev = exp.get("previously_used_splits")
                if not isinstance(raw_prev, list) or any(not isinstance(s, str) or not s.strip() for s in raw_prev):
                    errors.append("first_experiment.previously_used_splits must be a list of non-empty strings.")
                else:
                    for s in raw_prev:
                        _check_placeholders("first_experiment.previously_used_splits", s, errors)
                    used_splits.update(_norm_slug(s) for s in raw_prev if _norm_slug(s))
            raw_esid = exp.get("evaluation_split_id")
            if raw_esid is None:
                errors.append("first_experiment.evaluation_split_id is required to enforce disjoint split hygiene.")
            else:
                esid_s = _scalar_str(raw_esid, "first_experiment.evaluation_split_id", errors)
                _check_placeholders("first_experiment.evaluation_split_id", esid_s, errors)
                esid_slug = _norm_slug(esid_s)
                if not esid_slug:
                    errors.append("first_experiment.evaluation_split_id contains no alphanumeric identifier.")
                elif esid_slug in used_splits:
                    errors.append(f"Split-snooping violation: evaluation_split_id='{esid_s}' was already used.")

            if "num_seeds" in exp and num_seeds is not None:
                if type(num_seeds) is not int or num_seeds < 1:
                    errors.append(f"first_experiment.num_seeds={num_seeds!r}; expected positive integer.")
                elif num_seeds < 3 and not det_eval and tmpl == "paired_benchmark_ab":
                    warnings.append(f"first_experiment.num_seeds={num_seeds} (<3) without deterministic_eval=true.")

            # Black-box check across ALL experiment fields (including mechanistic, Pareto, and falsification fields)
            exp_blob = " ".join(
                _text(exp.get(f))
                for f in (
                    "one_sentence_hypothesis", "conditions", "strongest_baseline", "baseline_compute_parity",
                    "key_control", "primary_metric", "falsification_criterion", "efficiency_metric",
                    "quality_guardrail_metric", "causal_intervention", "negative_control_intervention",
                    "dose_response_prediction", "proxy_validity_check", "bug_vs_null_diagnostic",
                )
            )
            if is_black_box:
                wb = _find_non_negated_matches(exp_blob, WHITE_BOX_HARD_PATTERNS)
                if wb:
                    errors.append(f"Model-access contradiction (first_experiment): black-box model references white-box ops: {wb}.")
                soft = _find_non_negated_matches(exp_blob, WHITE_BOX_SOFT_PATTERNS)
                if soft:
                    warnings.append(f"Black-box API caveat: spec mentions {soft}.")

            _check_falsified_overlap(
                "first_experiment.one_sentence_hypothesis",
                _text(exp.get("one_sentence_hypothesis")),
                falsified_names, falsified_token_sets, errors,
                allow_refutation_inversion=any_pivot_on_parent_ok,
            )

            if "resource_estimate" in exp:
                if exp["resource_estimate"] is None:
                    errors.append("first_experiment.resource_estimate must be a JSON object (not null).")
                else:
                    stage_a_est = _check_resource_estimate(
                        "first_experiment", exp.get("resource_estimate"), user_resources, errors, warnings, is_stage_a=(exp_stage == "stage_a")
                    )
            elif user_resources:
                warnings.append("first_experiment.resource_estimate is missing; estimate VRAM, GPU-hours, disk, and API cost to verify budget feasibility.")

    # 4. Stage B spotlight plan & cumulative Stage A + Stage B budget check (zero double-counting!)
    stage_b_plan = spec.get("stage_b_spotlight_plan")
    stage_b_est: Optional[Dict[str, Optional[float]]] = None
    if stage_b_plan is not None:
        if not isinstance(stage_b_plan, dict):
            errors.append("'stage_b_spotlight_plan' must be a JSON object.")
        else:
            if exp_stage == "stage_b":
                warnings.append("first_experiment.experiment_stage='stage_b' already runs Stage B; omit stale 'stage_b_spotlight_plan'.")
            for bf in ("generalization_axes", "key_ablations", "failure_boundary_test"):
                bv = _text(stage_b_plan.get(bf))
                if not bv:
                    errors.append(f"stage_b_spotlight_plan.{bf} is missing or empty.")
                else:
                    _check_placeholders(f"stage_b_spotlight_plan.{bf}", bv, errors)
                    if is_black_box:
                        wb_b = _find_non_negated_matches(bv, WHITE_BOX_HARD_PATTERNS)
                        if wb_b:
                            errors.append(f"Model-access contradiction (stage_b_spotlight_plan.{bf}): black-box model references white-box ops: {wb_b}.")
            stb = _text(stage_b_plan.get("scale_transfer_bridge"))
            if not stb:
                msg_stb = "stage_b_spotlight_plan.scale_transfer_bridge is missing (specify a 5-10% intermediate-scale transfer probe and kill threshold before full Stage-B spend)."
                if exp_stage == "stage_a" and track == "main_spotlight_oral":
                    errors.append(msg_stb)
                elif exp_stage == "stage_a":
                    warnings.append(msg_stb)
            else:
                _check_placeholders("stage_b_spotlight_plan.scale_transfer_bridge", stb, errors)
                if len(stb.split()) < 6:
                    warnings.append("stage_b_spotlight_plan.scale_transfer_bridge is too terse (<6 words); include budget share and kill criterion.")
                if is_black_box:
                    wb_s = _find_non_negated_matches(stb, WHITE_BOX_HARD_PATTERNS)
                    if wb_s:
                        errors.append(f"Model-access contradiction (stage_b_spotlight_plan.scale_transfer_bridge): black-box model references white-box ops: {wb_s}.")
            if "resource_estimate" in stage_b_plan and stage_b_plan["resource_estimate"] is None:
                errors.append("stage_b_spotlight_plan.resource_estimate must be a JSON object (not null).")
            else:
                stage_b_est = _check_resource_estimate("stage_b_spotlight_plan", stage_b_plan.get("resource_estimate"), user_resources, errors, warnings)
    elif track == "main_spotlight_oral" and has_experiment and exp_stage == "stage_a":
        warnings.append("main_spotlight_oral Stage-A spec missing 'stage_b_spotlight_plan'.")

    # SOTA task breakthroughs must declare causal control or ablation so gains aren't unattributed tuning
    if has_experiment and "sota_task_breakthrough" in non_mundane_archetypes and isinstance(spec.get("first_experiment"), dict):
        exp_obj = spec["first_experiment"]
        has_causal_ctrl = bool(
            _text(exp_obj.get("key_control"))
            or _text(exp_obj.get("negative_control_intervention"))
            or (isinstance(stage_b_plan, dict) and _text(stage_b_plan.get("key_ablations")))
        )
        if not has_causal_ctrl:
            errors.append(
                "sota_task_breakthrough test spec requires a causal control or ablation (first_experiment.key_control, negative_control_intervention, or stage_b_spotlight_plan.key_ablations)."
            )

    if user_resources and stage_a_est and stage_b_est and exp_stage != "stage_b":
        api_cap = _num(user_resources.get("api_budget_usd"))
        gpu_cap = _num(user_resources.get("gpu_hours_budget"))
        disk_cap = _num(user_resources.get("disk_budget_gb"))
        timeline_days = _num(user_resources.get("timeline_days"))
        gpu_count = user_resources.get("gpu_count")
        tot_api = (stage_a_est["api_cost_usd"] or 0.0) + (stage_b_est["api_cost_usd"] or 0.0)
        tot_gpu = (stage_a_est["gpu_hours"] or 0.0) + (stage_b_est["gpu_hours"] or 0.0)
        tot_disk = (stage_a_est["disk_gb"] or 0.0) + (stage_b_est["disk_gb"] or 0.0)
        if api_cap is not None and tot_api > api_cap:
            errors.append(f"Cumulative API budget violation: Stage A + Stage B = ${tot_api:.2f} > user_resources.api_budget_usd=${api_cap:.2f}.")
        if gpu_cap is not None and tot_gpu > gpu_cap:
            errors.append(f"Cumulative GPU-hour violation: Stage A + Stage B = {tot_gpu:.1f}h > user_resources.gpu_hours_budget={gpu_cap:.1f}h.")
        if isinstance(gpu_count, int) and gpu_count > 0 and timeline_days is not None and timeline_days > 0 and tot_gpu > gpu_count * timeline_days * 24.0:
            errors.append(f"Cumulative timeline infeasibility: Stage A + Stage B = {tot_gpu:.1f} GPU-hours exceeds {gpu_count * timeline_days * 24.0:.1f} wall-clock hours.")
        if disk_cap is not None and tot_disk > disk_cap:
            warnings.append(f"Cumulative disk usage ({tot_disk:.1f} GB) exceeds disk_budget_gb ({disk_cap:.1f} GB); clean checkpoints between stages.")

    # 5. Lean lit_review_audit (calibrated to entry_mode — zero fake 40-paper quota on fast_track!)
    lit = spec.get("lit_review_audit")
    if lit is None:
        if has_experiment:
            errors.append("lit_review_audit is required on test specs (sources_reviewed, scoop_check_done, scoop_and_dead_end_queries).")
    elif not isinstance(lit, dict):
        errors.append("'lit_review_audit' must be a JSON object.")
    else:
        total_src = lit.get("sources_reviewed") if "sources_reviewed" in lit else lit.get("wide_scan_papers")
        ft = lit.get("full_text_papers_read")
        gl = lit.get("grey_lit_sources_checked")
        bc = lit.get("basins_covered")
        if has_experiment and total_src is None:
            errors.append("lit_review_audit.sources_reviewed is required on test specs.")
        elif total_src is not None and (type(total_src) is not int or total_src < 0):
            errors.append(f"lit_review_audit.sources_reviewed={total_src!r}; expected non-negative integer.")
        if ft is not None and (type(ft) is not int or ft < 0):
            errors.append(f"lit_review_audit.full_text_papers_read={ft!r}; expected non-negative integer.")
        if gl is not None and (type(gl) is not int or gl < 0):
            errors.append(f"lit_review_audit.grey_lit_sources_checked={gl!r}; expected non-negative integer.")
        if bc is not None:
            if type(bc) is int:
                if bc < 0:
                    errors.append(f"lit_review_audit.basins_covered={bc!r}; expected non-negative integer or list of basin slugs.")
                elif has_experiment and entry_mode == "broad_discovery" and bc < 2:
                    warnings.append(f"lit_review_audit.basins_covered={bc} (<2) on broad_discovery; explore >=2 orthogonal basins.")
            elif isinstance(bc, list):
                if any(not isinstance(x, str) or not x.strip() for x in bc):
                    errors.append("lit_review_audit.basins_covered list entries must be non-empty basin strings.")
                else:
                    for x in bc:
                        _check_placeholders("lit_review_audit.basins_covered", x, errors)
                    if has_experiment and entry_mode == "broad_discovery" and len({_norm_slug(x) for x in bc if _norm_slug(x)}) < 2:
                        warnings.append(f"lit_review_audit.basins_covered has <2 distinct basins on broad_discovery; explore >=2 orthogonal basins.")
            else:
                errors.append(f"lit_review_audit.basins_covered={bc!r}; expected non-negative integer or list of basin strings.")
        if type(total_src) is int and type(ft) is int and ft > total_src:
            errors.append(f"lit_review_audit.full_text_papers_read ({ft}) exceeds sources_reviewed ({total_src}).")
        if type(total_src) is int and type(gl) is int and gl > total_src:
            errors.append(f"lit_review_audit.grey_lit_sources_checked ({gl}) exceeds sources_reviewed ({total_src}).")
        if grounding_mode == "full_text" and (ft is None or ft == 0):
            errors.append("Grounding contradiction: grounding_mode='full_text' requires full_text_papers_read > 0.")
        if has_experiment and entry_mode == "broad_discovery" and track == "main_spotlight_oral" and type(total_src) is int and total_src < 15:
            warnings.append(f"Thin broad_discovery review ({total_src} sources); target 15-40+ multi-era papers + grey-lit.")
        if has_experiment and lit.get("scoop_check_done") is not True:
            errors.append("lit_review_audit.scoop_check_done must be true before locking a test spec.")
        sq = lit.get("scoop_and_dead_end_queries") if "scoop_and_dead_end_queries" in lit else lit.get("scoop_check_queries")
        if has_experiment and (not isinstance(sq, list) or not sq or any(not isinstance(q, str) or not q.strip() for q in sq)):
            errors.append("lit_review_audit.scoop_and_dead_end_queries must be a non-empty list of executed scoop + historical dead-end queries.")
        elif isinstance(sq, list):
            for q in sq:
                if isinstance(q, str):
                    _check_placeholders("lit_review_audit.scoop_and_dead_end_queries", q, errors)

    # 6. Fresh Devil's Advocate Kill-Shot Audit (up to 4 orthogonal single-axis DAs)
    da = spec.get("devils_advocate_audit")
    da_how_addressed = ""
    if da is None:
        if has_experiment:
            errors.append("devils_advocate_audit is required on test specs (fresh single-axis DA Kill-Shot Memos).")
    elif not isinstance(da, dict):
        errors.append("'devils_advocate_audit' must be a JSON object.")
    else:
        if da.get("fresh_subagent_used") is not True:
            errors.append("devils_advocate_audit.fresh_subagent_used must be true (never self-play or reuse DAs).")
        if "panel_size" in da and da["panel_size"] is not None:
            ps = da["panel_size"]
            if type(ps) is not int or ps < 1:
                errors.append(f"devils_advocate_audit.panel_size={ps!r}; expected integer >= 1.")
        ska, ha = _text(da.get("strongest_kill_argument")), _text(da.get("how_addressed"))
        da_how_addressed = ha
        for lbl, val in (("strongest_kill_argument", ska), ("how_addressed", ha)):
            if not val:
                errors.append(f"devils_advocate_audit.{lbl} is missing or empty.")
            else:
                _check_placeholders(f"devils_advocate_audit.{lbl}", val, errors)
        if ska and ha and _norm_key(ska) == _norm_key(ha):
            errors.append("devils_advocate_audit.how_addressed verbatim copies strongest_kill_argument.")
        if "round" in da and da["round"] is not None:
            da_rnd = da["round"]
            if type(da_rnd) is not int or da_rnd < 1:
                errors.append(f"devils_advocate_audit.round={da_rnd!r}; expected integer >= 1.")
            elif iter_round is not None and da_rnd != iter_round:
                errors.append(f"devils_advocate_audit.round={da_rnd} does not match iteration_context.round={iter_round}.")
        elif iter_round is not None and iter_round >= 2:
            warnings.append(f"devils_advocate_audit.round is missing on round {iter_round}; set round={iter_round} to confirm a fresh DA ran this round.")

    # 6b. Analytical First-Principles Theory Audit (ml-theory-auditor: 2-variable toy-model / dimensional / variance check)
    ta = spec.get("theory_audit")
    if ta is None:
        if has_experiment:
            msg_ta = "theory_audit is required on main_spotlight_oral test specs (fresh ml-theory-auditor 2-variable toy-model, dimensional, and identifiability check)."
            if track == "main_spotlight_oral":
                errors.append(msg_ta)
            else:
                warnings.append(msg_ta)
    elif not isinstance(ta, dict):
        errors.append("'theory_audit' must be a JSON object.")
    else:
        if ta.get("fresh_subagent_used") is not True:
            errors.append("theory_audit.fresh_subagent_used must be true (spawn a fresh ml-theory-auditor subagent).")
        tv = _scalar_str(ta.get("verdict"), "theory_audit.verdict", errors).lower()
        if tv not in VALID_THEORY_VERDICTS:
            errors.append(f"theory_audit.verdict='{tv}' invalid; expected one of {sorted(VALID_THEORY_VERDICTS)}.")
        elif has_experiment and tv != "analytically_sound":
            errors.append(f"theory_audit.verdict='{tv}' blocks execution; resolve mathematical flaw or kill before spending compute.")
        tmc = _text(ta.get("toy_model_check"))
        rab = _text(ta.get("residual_assumption_or_boundary"))
        for tfld, tval, min_w in (("toy_model_check", tmc, 6), ("residual_assumption_or_boundary", rab, 4)):
            if not tval:
                errors.append(f"theory_audit.{tfld} is missing or empty.")
            else:
                _check_placeholders(f"theory_audit.{tfld}", tval, errors)
                if len(tval.split()) < min_w:
                    warnings.append(f"theory_audit.{tfld} is too terse (<{min_w} words); state the analytical derivation or failure boundary clearly.")
                if is_black_box:
                    wb_ta = _find_non_negated_matches(tval, WHITE_BOX_HARD_PATTERNS)
                    if wb_ta:
                        errors.append(f"Model-access contradiction (theory_audit.{tfld}): black-box model references white-box ops: {wb_ta}.")
        if tmc and rab and _norm_key(tmc) == _norm_key(rab):
            warnings.append("theory_audit.residual_assumption_or_boundary verbatim copies toy_model_check.")

    # 6c. Optional Adversarial Mutation Tournament & Taboo-List Metadata
    tourn = spec.get("tournament_audit")
    if tourn is not None:
        if not isinstance(tourn, dict):
            errors.append("'tournament_audit' must be a JSON object.")
        else:
            tlu = tourn.get("taboo_list_used")
            if tlu is not None and not isinstance(tlu, bool):
                errors.append(f"tournament_audit.taboo_list_used={tlu!r}; expected boolean.")
            fe = tourn.get("finalists_evaluated")
            if fe is not None and (type(fe) is not int or fe < 1):
                errors.append(f"tournament_audit.finalists_evaluated={fe!r}; expected integer >= 1.")
            mr = tourn.get("mutation_rounds")
            if mr is not None and (type(mr) is not int or mr < 0):
                errors.append(f"tournament_audit.mutation_rounds={mr!r}; expected non-negative integer.")
            efs = _text(tourn.get("eliminated_finalists_summary"))
            if isinstance(fe, int) and fe >= 2 and not efs:
                errors.append("tournament_audit.eliminated_finalists_summary is required when finalists_evaluated >= 2.")
            elif efs:
                _check_placeholders("tournament_audit.eliminated_finalists_summary", efs, errors)
    elif has_experiment and entry_mode == "broad_discovery" and track == "main_spotlight_oral":
        warnings.append("tournament_audit missing on broad_discovery main_spotlight_oral spec; run Wave-1.5 Taboo-List orthogonalization + 2-3 finalist Adversarial Mutation Tournament.")

    # 6d. Optional Scientific Taste Curation Metadata (ml-taste-curator)
    tca = spec.get("taste_calibration_audit")
    if tca is not None:
        if not isinstance(tca, dict):
            errors.append("'taste_calibration_audit' must be a JSON object.")
        else:
            if tca.get("fresh_subagent_used") is not True:
                errors.append("taste_calibration_audit.fresh_subagent_used must be true (spawn ml-taste-curator).")
            ea = tca.get("exemplars_analyzed")
            if type(ea) is not int or ea < 2:
                errors.append(f"taste_calibration_audit.exemplars_analyzed={ea!r}; expected integer >= 2 dissected Spotlight/Oral/high-citation papers.")
            atf = tca.get("anti_taste_foils_checked")
            if atf is not None and not isinstance(atf, bool):
                errors.append(f"taste_calibration_audit.anti_taste_foils_checked={atf!r}; expected boolean.")
            ktp = _text(tca.get("key_taste_pattern"))
            if not ktp:
                errors.append("taste_calibration_audit.key_taste_pattern is missing or empty.")
            else:
                _check_placeholders("taste_calibration_audit.key_taste_pattern", ktp, errors)
                if len(ktp.split()) < 5:
                    warnings.append("taste_calibration_audit.key_taste_pattern is too terse (<5 words); frame why the dissected Spotlight/Oral papers won.")

    # 7. Explicit Human Decision Gate (replaces correlated-replica LLM SAC veto!)
    hdg = spec.get("human_decision_gate")
    if "sac_review_audit" in spec:
        warnings.append("Legacy 'sac_review_audit' detected: v5.0.0+ replaced the correlated-replica LLM SAC veto with 'human_decision_gate'.")
    if hdg is None:
        if has_experiment:
            errors.append("human_decision_gate is required on test specs (decision='approved', da_kill_shots_addressed, taste_and_risk_rationale).")
    elif not isinstance(hdg, dict):
        errors.append("'human_decision_gate' must be a JSON object.")
    else:
        dec = _scalar_str(hdg.get("decision"), "human_decision_gate.decision", errors).lower()
        if dec not in VALID_HUMAN_DECISIONS:
            errors.append(f"human_decision_gate.decision='{dec}' invalid; expected approved | revise | kill.")
        elif has_experiment and dec != "approved":
            errors.append(f"human_decision_gate.decision='{dec}' does not approve execution; resolve revisions or kill cleanly.")
        h_da = _text(hdg.get("da_kill_shots_addressed"))
        h_tr = _text(hdg.get("taste_and_risk_rationale"))
        for hfld, hval in (("da_kill_shots_addressed", h_da), ("taste_and_risk_rationale", h_tr)):
            if not hval:
                errors.append(f"human_decision_gate.{hfld} is missing or empty.")
            else:
                _check_placeholders(f"human_decision_gate.{hfld}", hval, errors)
                if len(hval.split()) < 4:
                    warnings.append(f"human_decision_gate.{hfld} is too terse (<4 words); record substantive human sign-off.")
        if h_da and h_tr and _norm_key(h_da) == _norm_key(h_tr):
            warnings.append("human_decision_gate.taste_and_risk_rationale verbatim copies da_kill_shots_addressed.")
        if h_da and da_how_addressed and _norm_key(h_da) == _norm_key(da_how_addressed):
            warnings.append("human_decision_gate.da_kill_shots_addressed verbatim copies devils_advocate_audit.how_addressed; record the human's own check.")

    return {"errors": errors, "warnings": warnings, "power_report": power_report}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate empirical ML & AI-agent hypothesis specs (v6.1.0).")
    parser.add_argument("--input", required=True, help="Path to spec.json, candidates.json, or next_round_spec.json.")
    parser.add_argument("--audit-json", default=None, help="Optional raw JSON output from audit_results_log.py --json to programmatically bind observed_outcome, crash rate, and spend burn floor.")
    parser.add_argument("--json", action="store_true", help="Output validation report as JSON.")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2
    try:
        spec = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: invalid JSON in {path}: {exc}", file=sys.stderr)
        return 2

    audit_data: Optional[Dict[str, Any]] = None
    if args.audit_json:
        ap = Path(args.audit_json)
        if not ap.exists():
            print(f"ERROR: --audit-json file not found: {ap}", file=sys.stderr)
            return 2
        try:
            audit_data = json.loads(ap.read_text(encoding="utf-8-sig"))
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: invalid JSON in --audit-json {ap}: {exc}", file=sys.stderr)
            return 2

    res = validate_spec(spec, audit_data=audit_data)
    if args.json:
        print(json.dumps({"file": str(path), **res}, indent=2))
    else:
        print(f"Validated: {path}")
        if res["power_report"]:
            pr = res["power_report"]
            print(f"Power/MDE: unit={pr['unit']}, n={pr['sample_size']}, m={pr['num_treatment_arms']}, power={pr['estimated_power']*100:.1f}%, MDE(80%)={pr['mde_80']}, target={pr['expected_effect']}")
        print(f"Errors: {len(res['errors'])} | Warnings: {len(res['warnings'])}")
        for e in res["errors"]:
            print(f"  [ERROR] {e}")
        for w in res["warnings"]:
            print(f"  [WARN]  {w}")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
