#!/usr/bin/env python3
"""Deterministic validator for anti-drift Spotlight/Oral hypothesis & iteration specs.

Checks:
1. Target track discipline ('main_spotlight_oral' default vs. explicit 'workshop_oral').
2. Spotlight/Oral caliber & Anti-Niche Drift checks:
   - archetype, 1-sentence SAC significance pitch, concise hallway_pitch.
   - Multi-basin diversity check (flags basin collapse when >=3 ideation candidates share 1 basin).
   - Qualifier-stacking / patchwork / hyper-niche smell detector + anti-metaphor-salad check.
   - Mandatory anti_niche_audit on main_spotlight_oral test specs.
3. Same-Test Prediction Rule: strict {up, down, flat} normalization (rejects null/unrecognized
   strings), pairwise comparison over shared keys, and >=2 shared tests on main-track specs.
4. Researcher-stated ground-truth resources ('user_resources'): validates types/non-negativity,
   VRAM, GPU-hours, disk space, API dollar cap, Stage A budget share (respecting experiment_stage),
   declared available APIs, and CUMULATIVE Stage A + Stage B spend against total budget.
5. Mandatory Literature Review, Turn-5 Scoop-Check & Fresh-Subagent Devil's Advocate audit:
   - Errors if lit_review_audit is missing or scoop_check_done != true on any test spec; catches
     impossible counts (full_text > wide_scan) and duplicate/non-string queries.
   - Validates devils_advocate_audit (errors if fresh_subagent_used != true or kill-argument fields
     are missing; warns if omitted on main_spotlight_oral test specs).
6. Hard Anti-Tunneling checks in 'iteration_context' (Rounds >= 2):
   - Exact + fuzzy Jaccard check against falsified_hypotheses.
   - Blocks re-entering abandoned_basins or staying in parent_basin past 2 non-confirmed rounds
     (unless explicit consensus_refutation_pivot=true on a clean null with refutation archetype).
   - Blocks omitting basin/parent_basin/consecutive_same_basin_rounds to bypass the brake.
7. Black-box vs. white-box access consistency with tight local negation window and -free exclusion.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

VALID_TRACKS = {"main_spotlight_oral", "workshop_oral"}

VALID_ARCHETYPES = {
    "consensus_refutation",
    "minimal_mechanism",
    "scaling_or_structural_law",
    "evaluation_expose",
    "cross_paradigm_unification",
    "agentic_systems_principle",
}

VALID_ITERATION_OUTCOMES = {
    "strong_support",
    "partial_or_regime_specific",
    "null_or_negative",
    "inconclusive_low_power",
    "guardrail_or_cost_regression",
}

WHITE_BOX_HARD_PATTERNS = [
    (r"\bgradient(s)?(?!-free\b)\b", "gradients"),
    (r"\bbackprop(agation)?(?!-free\b)\b", "backpropagation"),
    (r"\bweight update(s)?\b", "weight updates"),
    (r"\bmodel weights?(?!-free\b)\b", "model weights"),
    (r"\bmonte carlo dropout\b", "Monte Carlo dropout"),
    (r"\binternal activations?\b|\bactivation patching\b", "internal activations"),
    (r"\bhidden states?\b", "hidden states"),
    (r"\battention weights?\b|\bkv[\s-]?cache\b|\bsteering vectors?\b", "internal weights/states"),
    (r"\binfluence functions?\b", "influence functions"),
    (r"\blora\b|\bqlora\b|\bpeft\b", "parameter-efficient fine-tuning (LoRA/PEFT)"),
    (r"\bcontrastive loss\b|\bloss function\b", "training loss function"),
]

WHITE_BOX_SOFT_PATTERNS = [
    (r"\blogits?\b|\blogprobs?\b", "logits/logprobs (verify API exposes top_logprobs)"),
    (r"\bfine[\s-]?tun(e|ing)\b", "fine-tuning (verify API fine-tuning endpoint or open-weights model)"),
]

METAPHOR_SMELL_PATTERNS = [
    r"\bconstellation\b",
    r"\bholographic\b",
    r"\bmirage\b",
    r"\bfog injection\b",
    r"\bdiffraction\b",
    r"\bfractal\b",
    r"\bresonance\b",
]

INCREMENTAL_PITCH_PATTERNS = [
    r"\bcombin(e|es|ing)\b.{0,40}\band\b",
    r"\bslight(ly)?\s+improv",
    r"\bsmall\s+(gain|boost|improvement)\b",
    r"\bincremental\b",
    r"\bminor\s+(tweak|extension|modification)\b",
]

NICHE_PATCHWORK_PATTERNS = [
    (r"\bbottom[\s-]?\d+%", "micro-percentile subset framing"),
    (r"\bspecifically\s+(for|on)\b", "overly narrow target qualifier"),
    (r"\bmulti[\s-]?stage\s+adaptive\b|\badaptive\s+multi[\s-]?stage\b", "multi-stage adaptive patchwork"),
    (r"\bhybrid\b.{0,35}\bwith\b.{0,35}\bregulariz", "hybrid patchwork regularization"),
]

QUALIFIER_SUFFIX_RE = re.compile(
    r"\b[a-z]+[\s-](?:aware|guided|gated|driven|conditioned|isolated|enhanced|regularized|informed|modulated)\b",
    re.I,
)

PLACEHOLDER_PATTERNS = [
    r"\bTBD\b",
    r"\bTODO\b",
    r"\bFIXME\b",
    r"\bXXX\b",
    r"\[INSERT[^\]]*\]",
    r"\[PLACEHOLDER[^\]]*\]",
]

DIRECTION_MAP = {
    "+": "up",
    "up": "up",
    "increase": "up",
    "increases": "up",
    "higher": "up",
    "improve": "up",
    "improves": "up",
    "positive": "up",
    "gain": "up",
    "-": "down",
    "down": "down",
    "decrease": "down",
    "decreases": "down",
    "lower": "down",
    "degrade": "down",
    "degrades": "down",
    "negative": "down",
    "drop": "down",
    "0": "flat",
    "flat": "flat",
    "null": "flat",
    "none": "flat",
    "unchanged": "flat",
    "no change": "flat",
    "no_change": "flat",
    "neutral": "flat",
}

NEGATION_WORDS = re.compile(
    r"\b(no|not|never|without|avoid|avoids|avoiding|forbid|forbids|cannot|can't|doesn't|does not|do not|don't|free)\b",
    re.I,
)
ACTION_BREAK_WORDS = re.compile(
    r"\b(use|uses|using|extract|extracts|extracting|compute|computes|computing|train|trains|training|access|accesses|accessing|probe|probes|probing|require|requires|estimate|estimates|apply|applies)\b",
    re.I,
)

STOPWORDS = {"a", "an", "the", "of", "for", "on", "in", "to", "with", "by", "and", "or", "is", "are", "via", "using", "across"}


def _text(val: Any) -> str:
    if val is None or isinstance(val, bool):
        return ""
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, list):
        parts = [_text(x) for x in val]
        parts = [p for p in parts if p]
        return "; ".join(parts)
    if isinstance(val, dict):
        parts = [_text(v) for v in val.values()]
        parts = [p for p in parts if p]
        return "; ".join(parts)
    return str(val).strip()


def _num(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return None
    if not isinstance(val, (int, float)):
        return None
    f = float(val)
    return f if math.isfinite(f) else None


def _norm_key(val: Any) -> str:
    return re.sub(r"\s+", " ", str(val).strip().lower())


def _content_tokens(text: str) -> Set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2 and t not in STOPWORDS}


def _jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _check_placeholders(field_label: str, text: str, errors: List[str]) -> None:
    if not text:
        return
    for pat in PLACEHOLDER_PATTERNS:
        if re.search(pat, text, re.I):
            errors.append(f"{field_label} contains placeholder token matching {pat}.")


NEGATION_ADVERBS = {"directly", "ever", "really", "explicitly", "actually", "internally"}
SUBJECT_BREAK_WORDS = {"we", "i", "it", "they", "this", "that", "model", "models", "method", "agent", "agents", "system"}


def _find_non_negated_matches(text: str, patterns: List[Tuple[str, str]]) -> List[str]:
    clauses = re.split(r"[.;:!?,\n]+|\b(?:but|however|whereas|while)\b", text, flags=re.I)
    hits: List[str] = []
    for pat, label in patterns:
        regex = re.compile(pat, re.I)
        found_positive = False
        for clause in clauses:
            for match in regex.finditer(clause):
                prefix = clause[: match.start()]
                words = re.findall(r"[a-z']+", prefix.lower())
                local_window = " ".join(words[-6:])
                neg_m = list(NEGATION_WORDS.finditer(local_window))
                if neg_m:
                    after_tokens = re.findall(r"[a-z']+", local_window[neg_m[-1].end():])
                    has_subject_break = any(t in SUBJECT_BREAK_WORDS for t in after_tokens)
                    action_indices = [i for i, t in enumerate(after_tokens) if ACTION_BREAK_WORDS.fullmatch(t)]
                    # Action verb governed directly by negation appears at idx 0 (or idx 1 after an adverb)
                    action_after_noun = any(
                        idx > (1 if (after_tokens and after_tokens[0] in NEGATION_ADVERBS) else 0)
                        for idx in action_indices
                    )
                    if not has_subject_break and not action_after_noun:
                        continue
                found_positive = True
                break
            if found_positive:
                break
        if found_positive and label not in hits:
            hits.append(label)
    return hits


def _validate_user_resources(user_resources: Any, errors: List[str]) -> Optional[Dict[str, Any]]:
    if user_resources is None:
        return None
    if not isinstance(user_resources, dict):
        errors.append("'user_resources' must be a JSON object containing researcher-stated resource limits.")
        return None

    gc = user_resources.get("gpu_count")
    if gc is not None and (type(gc) is not int or gc < 0):
        errors.append(f"user_resources.gpu_count={gc!r}; expected non-negative integer.")
    for fld in ("max_vram_gb", "gpu_hours_budget", "disk_budget_gb", "api_budget_usd"):
        if fld in user_resources and user_resources[fld] is not None:
            v = _num(user_resources[fld])
            if v is None or v < 0:
                errors.append(f"user_resources.{fld}={user_resources[fld]!r}; expected non-negative finite number.")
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

    min_vram = _num(est.get("min_vram_gb"))
    gpu_hrs = _num(est.get("gpu_hours"))
    disk_gb = _num(est.get("disk_gb"))
    api_usd = _num(est.get("api_cost_usd"))
    req_apis = est.get("required_apis", [])

    for fname, fval in [
        ("min_vram_gb", min_vram),
        ("gpu_hours", gpu_hrs),
        ("disk_gb", disk_gb),
        ("api_cost_usd", api_usd),
    ]:
        if est.get(fname) is not None and (fval is None or fval < 0):
            errors.append(f"{label}.resource_estimate.{fname} must be a non-negative finite number.")

    clean_req_apis: List[str] = []
    if req_apis is not None:
        if not isinstance(req_apis, list):
            errors.append(f"{label}.resource_estimate.required_apis must be a list of API names.")
        else:
            for item in req_apis:
                if not isinstance(item, str) or not item.strip():
                    errors.append(f"{label}.resource_estimate.required_apis contains non-string or empty entry ({item!r}).")
                else:
                    clean_req_apis.append(item.strip().upper())

    parsed = {"min_vram_gb": min_vram, "gpu_hours": gpu_hrs, "disk_gb": disk_gb, "api_cost_usd": api_usd}
    if not isinstance(user_resources, dict):
        return parsed

    gpu_count_raw = user_resources.get("gpu_count")
    gpu_count = gpu_count_raw if type(gpu_count_raw) is int else None
    avail_vram = _num(user_resources.get("max_vram_gb"))
    gpu_hrs_budget = _num(user_resources.get("gpu_hours_budget"))
    disk_budget_gb = _num(user_resources.get("disk_budget_gb"))
    api_budget = _num(user_resources.get("api_budget_usd"))
    avail_apis_raw = user_resources.get("available_apis")
    avail_apis: Optional[Set[str]] = (
        {a.strip().upper() for a in avail_apis_raw if isinstance(a, str) and a.strip()}
        if isinstance(avail_apis_raw, list)
        else None
    )

    if min_vram is not None and min_vram > 0:
        if gpu_count is not None and gpu_count <= 0:
            errors.append(
                f"Compute feasibility violation ({label}): requires {min_vram} GB VRAM, but user_resources has gpu_count=0."
            )
        elif avail_vram is not None and min_vram > avail_vram:
            errors.append(
                f"Compute feasibility violation ({label}): requires {min_vram} GB VRAM, exceeding stated max_vram_gb={avail_vram}."
            )

    if gpu_hrs is not None and gpu_hrs > 0:
        if gpu_count is not None and gpu_count <= 0:
            errors.append(
                f"Compute feasibility violation ({label}): requires {gpu_hrs} GPU-hours, but user_resources has gpu_count=0."
            )
        elif gpu_hrs_budget is not None:
            if gpu_hrs > gpu_hrs_budget:
                errors.append(
                    f"Compute budget violation ({label}): requires {gpu_hrs} GPU-hours, exceeding stated gpu_hours_budget={gpu_hrs_budget}."
                )
            elif is_stage_a and gpu_hrs_budget > 0 and gpu_hrs > 0.25 * gpu_hrs_budget:
                warnings.append(
                    f"Oversized Stage A kill test ({label}): uses {gpu_hrs}/{gpu_hrs_budget} GPU-hours (>25% of budget); shrink Stage A to <=10-15%."
                )

    if disk_gb is not None and disk_budget_gb is not None and disk_gb > disk_budget_gb:
        errors.append(
            f"Disk space violation ({label}): estimated {disk_gb} GB exceeds stated disk_budget_gb={disk_budget_gb} GB."
        )

    if api_usd is not None and api_usd > 0:
        if api_budget is None:
            warnings.append(
                f"Unspecified API budget ({label}): spec estimates ${api_usd:.2f}, but user_resources.api_budget_usd is unset."
            )
        elif api_usd > api_budget:
            errors.append(
                f"API budget violation ({label}): estimated ${api_usd:.2f} exceeds stated api_budget_usd=${api_budget:.2f}."
            )
        elif is_stage_a and api_budget > 0 and api_usd > 0.25 * api_budget:
            warnings.append(
                f"Oversized Stage A API spend ({label}): uses ${api_usd:.2f}/${api_budget:.2f} (>25% of API budget); shrink Stage A kill test."
            )

    if clean_req_apis:
        if avail_apis is None:
            warnings.append(
                f"Unverified API keys ({label}): requires {clean_req_apis}, but user_resources.available_apis is unset."
            )
        else:
            missing = [a for a in clean_req_apis if a not in avail_apis]
            if missing:
                errors.append(
                    f"Missing API key(s) ({label}): requires {missing}, not listed in user_resources.available_apis."
                )

    return parsed


def validate_spec(spec: Any) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    if not isinstance(spec, dict):
        return ["Top-level spec must be a JSON object."], []

    has_hypotheses = "hypotheses" in spec and spec["hypotheses"] is not None
    has_experiment = "first_experiment" in spec and spec["first_experiment"] is not None
    if not has_hypotheses and not has_experiment:
        errors.append("Spec is empty: provide 'hypotheses' (Turn 3/4) and/or 'first_experiment' (Turn 6).")
        return errors, warnings

    # 0. Track discipline
    raw_track = spec.get("target_track")
    if raw_track is None:
        track = "main_spotlight_oral"
        warnings.append(
            "target_track not specified; defaulting to 'main_spotlight_oral' (set explicitly to 'main_spotlight_oral' or 'workshop_oral')."
        )
    else:
        track = _text(raw_track).lower()
        if track not in VALID_TRACKS:
            errors.append(
                f"Invalid target_track='{raw_track}': must be 'main_spotlight_oral' (default) or 'workshop_oral' (strictly for workshop submissions)."
            )
            track = "main_spotlight_oral"

    if track == "workshop_oral" and not _text(spec.get("workshop_justification")):
        warnings.append(
            "target_track='workshop_oral' without 'workshop_justification': confirm this targets a workshop submission (never silently downgrade a main-track goal)."
        )

    # 0b. Researcher-stated ground-truth resources
    user_resources = _validate_user_resources(spec.get("user_resources"), errors)

    # 0c. Optional iteration context (Rounds >= 2) & Anti-Tunneling
    falsified_names: Set[str] = set()
    falsified_token_sets: List[Tuple[str, Set[str]]] = []
    abandoned_basins: Set[str] = set()
    parent_basin = ""
    iter_outcome = ""
    tunneling_brake_active = False
    refutation_pivot_allowed = False

    iter_ctx = spec.get("iteration_context")
    if iter_ctx is not None:
        if not isinstance(iter_ctx, dict):
            errors.append("'iteration_context' must be a JSON object.")
        else:
            rnd = iter_ctx.get("round")
            if type(rnd) is not int or rnd < 2:
                errors.append(f"iteration_context.round={rnd!r}; expected integer >= 2 for post-result iterations.")
                rnd = None
            iter_outcome = _text(iter_ctx.get("observed_outcome")).lower()
            if iter_outcome not in VALID_ITERATION_OUTCOMES:
                errors.append(
                    f"iteration_context.observed_outcome='{iter_outcome}' invalid; expected one of {sorted(VALID_ITERATION_OUTCOMES)}."
                )
            lesson = _text(iter_ctx.get("key_lesson"))
            if not lesson:
                errors.append("iteration_context.key_lesson is missing or empty; state what the previous round proved or ruled out.")
            else:
                _check_placeholders("iteration_context.key_lesson", lesson, errors)

            f_list = iter_ctx.get("falsified_hypotheses", [])
            if not isinstance(f_list, list):
                errors.append("iteration_context.falsified_hypotheses must be a list of strings.")
            else:
                for x in f_list:
                    if isinstance(x, str) and x.strip():
                        falsified_names.add(_norm_key(x))
                        falsified_token_sets.append((x.strip(), _content_tokens(x)))

            ab_list = iter_ctx.get("abandoned_basins", [])
            if not isinstance(ab_list, list):
                errors.append("iteration_context.abandoned_basins must be a list of retired basin names.")
            else:
                abandoned_basins = {_norm_key(x) for x in ab_list if isinstance(x, str) and x.strip()}

            parent_basin = _norm_key(iter_ctx.get("parent_basin") or "")
            consec = iter_ctx.get("consecutive_same_basin_rounds")
            refutation_pivot_allowed = (
                iter_ctx.get("consensus_refutation_pivot") is True and iter_outcome == "null_or_negative"
            )

            if rnd is not None and rnd >= 3:
                if consec is None:
                    errors.append("iteration_context.consecutive_same_basin_rounds is required for round >= 3 to enforce the anti-tunneling brake.")
                if not parent_basin:
                    errors.append("iteration_context.parent_basin is required for round >= 3.")

            if consec is not None:
                if type(consec) is not int or consec < 0:
                    errors.append(f"iteration_context.consecutive_same_basin_rounds={consec!r}; expected non-negative integer.")
                else:
                    if rnd is not None and consec > rnd - 1:
                        errors.append(
                            f"iteration_context.consecutive_same_basin_rounds={consec} exceeds previous rounds completed ({rnd - 1})."
                        )
                    if consec >= 2 and iter_outcome != "strong_support":
                        tunneling_brake_active = True
                        if not parent_basin:
                            errors.append(
                                "Local-minimum tunneling violation: consecutive_same_basin_rounds >= 2 without strong_support; "
                                "declare parent_basin, retire it in abandoned_basins, and jump to an orthogonal basin."
                            )
                        elif not refutation_pivot_allowed and parent_basin not in abandoned_basins:
                            errors.append(
                                f"Local-minimum tunneling violation: consecutive_same_basin_rounds={consec} without strong_support requires retiring parent_basin '{parent_basin}' into abandoned_basins (or setting consensus_refutation_pivot=true on a clean null)."
                            )

    # 1. Validate hypotheses, Anti-Niche / Basin Diversity, and Same-Test Prediction Matrix
    if has_hypotheses:
        hypotheses = spec["hypotheses"]
        if not isinstance(hypotheses, list) or len(hypotheses) == 0:
            errors.append("'hypotheses' must be a non-empty JSON list of hypothesis objects.")
        else:
            if len(hypotheses) < 2:
                warnings.append(
                    "Fewer than 2 competing hypotheses provided; add at least one mundane/simpler alternative."
                )

            valid_hyps: List[Tuple[str, Dict[str, Any], Dict[str, str]]] = []
            all_test_keys: Set[str] = set()
            has_mundane = False
            non_mundane_basins: List[str] = []

            for idx, h in enumerate(hypotheses, start=1):
                if not isinstance(h, dict):
                    errors.append(f"hypotheses[{idx - 1}]: expected JSON object, got {type(h).__name__}.")
                    continue
                hid = _text(h.get("id")) or f"H{idx}"
                name = _text(h.get("name"))
                mech = _text(h.get("mechanism"))
                preds = h.get("predictions")
                is_mundane = h.get("is_mundane_baseline") is True

                _check_placeholders(f"{hid}.name", name, errors)
                _check_placeholders(f"{hid}.mechanism", mech, errors)

                if is_mundane:
                    has_mundane = True
                if not mech:
                    errors.append(f"{hid}: missing mechanistic explanation ('mechanism').")

                if not is_mundane and name:
                    nk = _norm_key(name)
                    if nk in falsified_names:
                        errors.append(
                            f"{hid}: repeats previously falsified hypothesis '{name}' from iteration_context.falsified_hypotheses."
                        )
                    else:
                        toks = _content_tokens(name)
                        for old_name, old_toks in falsified_token_sets:
                            if len(toks) >= 3 and _jaccard(toks, old_toks) >= 0.65:
                                errors.append(
                                    f"{hid}: '{name}' closely repeats falsified hypothesis '{old_name}' (high token overlap); pivot substantially."
                                )
                                break

                if not is_mundane:
                    arch = _text(h.get("archetype")).lower()
                    if not arch:
                        warnings.append(
                            f"{hid}: missing 'archetype' (choose from {sorted(VALID_ARCHETYPES)})."
                        )
                    elif arch not in VALID_ARCHETYPES:
                        warnings.append(
                            f"{hid}: unrecognized archetype '{arch}'; expected one of {sorted(VALID_ARCHETYPES)}."
                        )

                    basin = _norm_key(h.get("basin") or "")
                    if not basin:
                        if tunneling_brake_active or abandoned_basins:
                            errors.append(
                                f"{hid}: missing 'basin' is forbidden while anti-tunneling or abandoned_basins is active."
                            )
                        else:
                            warnings.append(
                                f"{hid}: missing 'basin' tag (assign a concise orthogonal basin label derived specifically from interest_areas, e.g., 'reward_and_verifier_design', 'agent_harness_and_eval_validity', 'sim_to_real_transfer', or 'oracle_and_surrogate_shift')."
                            )
                    else:
                        non_mundane_basins.append(basin)
                        pivot_ok = refutation_pivot_allowed and arch in ("consensus_refutation", "evaluation_expose")
                        if basin in abandoned_basins and not pivot_ok:
                            errors.append(
                                f"{hid}: re-entered abandoned local-minimum basin '{basin}' (listed in iteration_context.abandoned_basins)."
                            )
                        if tunneling_brake_active and parent_basin and basin == parent_basin and not pivot_ok:
                            errors.append(
                                f"{hid}: local-minimum tunneling violation — stayed in '{parent_basin}' after >=2 consecutive non-confirmed rounds; jump to an orthogonal basin."
                            )

                    bridge = _text(h.get("cross_domain_bridge"))
                    if bridge:
                        _check_placeholders(f"{hid}.cross_domain_bridge", bridge, errors)

                    pitch = _text(h.get("sac_significance_pitch"))
                    _check_placeholders(f"{hid}.sac_significance_pitch", pitch, errors)
                    if not pitch:
                        if track == "main_spotlight_oral":
                            errors.append(
                                f"{hid}: missing 'sac_significance_pitch' required for main_spotlight_oral caliber."
                            )
                        else:
                            warnings.append(
                                f"{hid}: missing 'sac_significance_pitch' explaining why this deserves a Workshop Oral."
                            )
                    else:
                        is_refuting_pitch = bool(re.search(r"\b(refut|falsif|disprov|fails?\s+to|overturn)\b", pitch, re.I))
                        is_cross_domain_synthesis = (
                            arch == "cross_paradigm_unification"
                            or bool(bridge)
                            or bool(re.search(r"\b(unif|cross[\s-]?(?:domain|paradigm|field)|seemingly\s+unrelated|bridg|isomorph)\b", pitch, re.I))
                        )
                        for ipat in INCREMENTAL_PITCH_PATTERNS:
                            if ipat.startswith(r"\bcombin") and (is_refuting_pitch or is_cross_domain_synthesis):
                                continue
                            if re.search(ipat, pitch, re.I):
                                warnings.append(
                                    f"{hid}: sac_significance_pitch sounds incremental/poster-ceiling ({ipat}); elevate framing or pivot to cross-domain synthesis."
                                )
                                break

                    hallway = _text(h.get("hallway_pitch"))
                    _check_placeholders(f"{hid}.hallway_pitch", hallway, errors)
                    if not hallway and track == "main_spotlight_oral":
                        warnings.append(
                            f"{hid}: missing 'hallway_pitch' (<=20 plain words for the 3-second human sniff test)."
                        )
                    elif hallway and len(hallway.split()) > 25:
                        warnings.append(
                            f"{hid}: hallway_pitch has {len(hallway.split())} words (>25); tighten to a crisp <=20-word claim for the 3-second human sniff test."
                        )

                    # Qualifier-stacking & hyper-niche patchwork smell detector
                    name_quals = {q.lower() for q in QUALIFIER_SUFFIX_RE.findall(name)}
                    both_quals = {q.lower() for q in QUALIFIER_SUFFIX_RE.findall(f"{name} {pitch}")}
                    if len(name_quals) >= 2 or len(both_quals) >= 3:
                        warnings.append(
                            f"{hid}: qualifier-stacking niche-drift smell ({sorted(both_quals)}); simplify to a clean macro question."
                        )
                    for npat, nlabel in NICHE_PATCHWORK_PATTERNS:
                        if re.search(npat, f"{name} {pitch}", re.I):
                            warnings.append(
                                f"{hid}: niche/patchwork local-minimum smell ({nlabel}); check whether a human researcher would dismiss this as overly niche."
                            )
                            break

                if not isinstance(preds, dict) or not preds:
                    errors.append(
                        f"{hid}: missing 'predictions' dict mapping shared test names to directional outcomes."
                    )
                else:
                    norm_preds: Dict[str, str] = {}
                    for k, v in preds.items():
                        ks = str(k).strip().lower()
                        if not ks:
                            continue
                        if v is None or isinstance(v, bool) or not isinstance(v, str) or not v.strip():
                            errors.append(f"{hid}: prediction for '{ks}' must be a non-empty directional string (up/down/flat), got {v!r}.")
                            continue
                        nv = DIRECTION_MAP.get(_norm_key(v))
                        if nv is None:
                            errors.append(
                                f"{hid}: unrecognized direction '{v}' for test '{ks}'; use standard directional values (up/down/flat or synonyms)."
                            )
                            continue
                        norm_preds[ks] = nv
                    if not norm_preds:
                        errors.append(f"{hid}: 'predictions' has no valid directional entries.")
                    else:
                        all_test_keys.update(norm_preds.keys())
                        valid_hyps.append((hid, h, norm_preds))

                for pat in METAPHOR_SMELL_PATTERNS:
                    if re.search(pat, name, re.I):
                        warnings.append(
                            f"{hid}: title '{name}' matches metaphor-heavy pattern ({pat}); verify it is not surface-only hype."
                        )

                _check_resource_estimate(hid, h.get("resource_estimate"), user_resources, errors, warnings)

            # Multi-basin diversity check for ideation portfolio batches (before locking first_experiment)
            if not has_experiment and len(non_mundane_basins) >= 3 and len(set(non_mundane_basins)) < 2:
                warnings.append(
                    f"Local-minimum / basin-collapse risk: all {len(non_mundane_basins)} non-mundane candidates sit in a single basin "
                    f"('{non_mundane_basins[0]}'). Diverge across >=2 orthogonal macro basins before converging."
                )

            if valid_hyps and not has_mundane:
                warnings.append(
                    "No hypothesis marked is_mundane_baseline=true; include a simpler/confounder explanation."
                )

            if len(valid_hyps) >= 2:
                if has_experiment and track == "main_spotlight_oral" and len(all_test_keys) < 2:
                    warnings.append(
                        "Same-Test Prediction Matrix has only 1 shared test key; add >=2 shared tests (including a control/ablation) to prevent a 1-cell tautology."
                    )
                for hid, _, norm_preds in valid_hyps:
                    missing = sorted(all_test_keys - set(norm_preds.keys()))
                    if missing:
                        warnings.append(
                            f"{hid}: missing predictions for shared test(s) {missing}; fill all cells of the matrix."
                        )

                for i in range(len(valid_hyps)):
                    hid_i, _, preds_i = valid_hyps[i]
                    for j in range(i + 1, len(valid_hyps)):
                        hid_j, _, preds_j = valid_hyps[j]
                        shared = sorted(set(preds_i.keys()) & set(preds_j.keys()))
                        if not shared:
                            errors.append(
                                f"Same-Test Prediction Rule violation: {hid_i} and {hid_j} share no common test keys "
                                f"({sorted(preds_i.keys())} vs. {sorted(preds_j.keys())}). Evaluate all hypotheses on the same tests."
                            )
                        elif all(preds_i[k] == preds_j[k] for k in shared):
                            sig = {k: preds_i[k] for k in shared}
                            errors.append(
                                f"Same-Test Prediction Rule violation: {hid_i} and {hid_j} predict identical outcomes "
                                f"on shared tests ({sig}). Merge as variants or add a discriminating test."
                            )

    # 2. Validate Stage A ('first_experiment') test design + anti_niche_audit + Stage B
    stage_a_est: Optional[Dict[str, Optional[float]]] = None
    stage_b_est: Optional[Dict[str, Optional[float]]] = None

    if has_experiment:
        exp = spec["first_experiment"]
        if not isinstance(exp, dict):
            errors.append("'first_experiment' must be a JSON object.")
        else:
            required_fields = [
                "one_sentence_hypothesis",
                "conditions",
                "strongest_baseline",
                "baseline_compute_parity",
                "primary_metric",
                "guardrail_metric",
                "key_control",
                "popperian_implication_check",
                "pilot_kill_test",
                "falsification_criterion",
                "null_result_rules_out",
                "null_result_does_not_rule_out",
                "bug_vs_null_diagnostic",
            ]
            for field in required_fields:
                val = _text(exp.get(field))
                if not val:
                    errors.append(f"first_experiment.{field} is missing or empty.")
                else:
                    _check_placeholders(f"first_experiment.{field}", val, errors)

            # Anti-niche & hindsight-obviousness audit (Main Track AND Workshop Orals)
            anti_niche = exp.get("anti_niche_audit")
            if anti_niche is None:
                if track == "main_spotlight_oral":
                    errors.append(
                        "first_experiment.anti_niche_audit is required for main_spotlight_oral (add who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, why_not_narrow_patch)."
                    )
                else:
                    warnings.append(
                        "first_experiment.anti_niche_audit missing on workshop_oral: add who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, and why_not_narrow_patch."
                    )
            elif not isinstance(anti_niche, dict):
                errors.append("first_experiment.anti_niche_audit must be a JSON object.")
            else:
                for afield in ("who_cares_outside_subniche", "why_not_obvious_to_human", "why_not_narrow_patch"):
                    aval = _text(anti_niche.get(afield))
                    if not aval:
                        errors.append(f"first_experiment.anti_niche_audit.{afield} is missing or empty.")
                    else:
                        _check_placeholders(f"first_experiment.anti_niche_audit.{afield}", aval, errors)
                if "why_natural_in_hindsight" not in anti_niche:
                    warnings.append(
                        "first_experiment.anti_niche_audit.why_natural_in_hindsight missing: explain why the core idea feels natural and inevitable once shown rather than a contrived Rube Goldberg trick (hallmark of Main and Workshop Orals)."
                    )
                else:
                    hval = _text(anti_niche.get("why_natural_in_hindsight"))
                    if not hval:
                        errors.append("first_experiment.anti_niche_audit.why_natural_in_hindsight is empty.")
                    else:
                        _check_placeholders("first_experiment.anti_niche_audit.why_natural_in_hindsight", hval, errors)

            deterministic_eval = exp.get("deterministic_eval") is True
            seeds = exp.get("num_seeds")
            is_valid_int = type(seeds) is int and seeds >= 1
            if not is_valid_int:
                warnings.append(
                    f"first_experiment.num_seeds={seeds!r}; specify a positive integer seed count."
                )
            elif seeds < 3 and not deterministic_eval:
                warnings.append(
                    f"first_experiment.num_seeds={seeds}; recommend >= 3 seeds (or set deterministic_eval=true with paired/bootstrap CI)."
                )

            falsif = _text(exp.get("falsification_criterion"))
            if falsif and not re.search(
                r"\d|%|<|>|<=|>=|±|\+/-|p\s*<|drop|worse|no gain|fail(s)? to", falsif, re.I
            ):
                warnings.append(
                    "first_experiment.falsification_criterion lacks a concrete numerical or directional threshold."
                )

            exp_stage = _text(exp.get("experiment_stage") or "stage_a").lower()
            is_stage_a = exp_stage != "stage_b"
            if "resource_estimate" not in exp and isinstance(user_resources, dict):
                warnings.append(
                    "first_experiment.resource_estimate missing while user_resources was supplied; add min_vram_gb, gpu_hours, disk_gb, api_cost_usd, and required_apis."
                )
            stage_a_est = _check_resource_estimate(
                "first_experiment", exp.get("resource_estimate"), user_resources, errors, warnings, is_stage_a=is_stage_a
            )

    # 2b. Validate Stage B plan (even if first_experiment is omitted) + cumulative budget check
    stage_b = spec.get("stage_b_spotlight_plan")
    if stage_b is not None:
        if not isinstance(stage_b, dict):
            errors.append("'stage_b_spotlight_plan' must be a JSON object.")
        else:
            for bf in ("generalization_axes", "key_ablations", "failure_boundary_test"):
                bval = _text(stage_b.get(bf))
                if not bval:
                    warnings.append(f"stage_b_spotlight_plan.{bf} is empty; define it before full-scale testing.")
                else:
                    _check_placeholders(f"stage_b_spotlight_plan.{bf}", bval, errors)
            stage_b_est = _check_resource_estimate(
                "stage_b_spotlight_plan", stage_b.get("resource_estimate"), user_resources, errors, warnings
            )
    elif has_experiment and track == "main_spotlight_oral":
        exp_stage = _text(spec["first_experiment"].get("experiment_stage") or "stage_a").lower() if isinstance(spec["first_experiment"], dict) else "stage_a"
        if exp_stage != "stage_b":
            warnings.append(
                "main_spotlight_oral spec is missing 'stage_b_spotlight_plan' (generalization axes, ablations, and failure boundary unlocked if Stage A passes)."
            )

    # Cumulative Stage A + Stage B budget check against user_resources
    if stage_a_est and stage_b_est and isinstance(user_resources, dict):
        api_budget = _num(user_resources.get("api_budget_usd"))
        gpu_hrs_budget = _num(user_resources.get("gpu_hours_budget"))
        disk_budget_gb = _num(user_resources.get("disk_budget_gb"))

        a_api, b_api = stage_a_est.get("api_cost_usd"), stage_b_est.get("api_cost_usd")
        if api_budget is not None and a_api is not None and b_api is not None and (a_api + b_api) > api_budget:
            errors.append(
                f"Cumulative API budget violation: Stage A (${a_api:.2f}) + Stage B (${b_api:.2f}) = ${a_api + b_api:.2f} exceeds stated api_budget_usd=${api_budget:.2f}."
            )

        a_gpu, b_gpu = stage_a_est.get("gpu_hours"), stage_b_est.get("gpu_hours")
        if gpu_hrs_budget is not None and a_gpu is not None and b_gpu is not None and (a_gpu + b_gpu) > gpu_hrs_budget:
            errors.append(
                f"Cumulative GPU-hours violation: Stage A ({a_gpu}) + Stage B ({b_gpu}) = {a_gpu + b_gpu} exceeds stated gpu_hours_budget={gpu_hrs_budget}."
            )

        a_disk, b_disk = stage_a_est.get("disk_gb"), stage_b_est.get("disk_gb")
        if disk_budget_gb is not None and a_disk is not None and b_disk is not None and (a_disk + b_disk) > disk_budget_gb:
            warnings.append(
                f"Cumulative disk usage note: Stage A ({a_disk} GB) + Stage B ({b_disk} GB) = {a_disk + b_disk} GB exceeds disk_budget_gb={disk_budget_gb} GB unless Stage A artifacts are cleaned first."
            )

    # 3. Black-box vs. white-box access consistency
    access = _text(spec.get("model_access")).lower()
    gc_val = user_resources.get("gpu_count") if isinstance(user_resources, dict) else None
    inferred_blackbox = (
        not access
        and isinstance(user_resources, dict)
        and type(gc_val) is int
        and gc_val == 0
        and isinstance(user_resources.get("available_apis"), list)
        and len(user_resources.get("available_apis")) > 0
    )
    if access in ("black-box", "black_box", "api", "api-only", "closed") or inferred_blackbox:
        access_label = access or "inferred:gpu_count=0+APIs"
        scoped_chunks: List[str] = []
        if has_hypotheses and isinstance(spec["hypotheses"], list):
            for h in spec["hypotheses"]:
                if isinstance(h, dict):
                    scoped_chunks.append(_text(h.get("name")))
                    scoped_chunks.append(_text(h.get("mechanism")))
        if has_experiment and isinstance(spec["first_experiment"], dict):
            exp = spec["first_experiment"]
            for f in (
                "one_sentence_hypothesis",
                "conditions",
                "strongest_baseline",
                "key_control",
                "pilot_kill_test",
            ):
                scoped_chunks.append(_text(exp.get(f)))
        if isinstance(stage_b, dict):
            for bf in ("generalization_axes", "key_ablations", "failure_boundary_test"):
                scoped_chunks.append(_text(stage_b.get(bf)))
        corpus = "\n".join(c for c in scoped_chunks if c)

        hard_hits = _find_non_negated_matches(corpus, WHITE_BOX_HARD_PATTERNS)
        if hard_hits:
            errors.append(
                f"Model-access contradiction: model_access='{access_label}' (black-box) but hypothesis/test "
                f"references white-box operations: {hard_hits}."
            )
        soft_hits = _find_non_negated_matches(corpus, WHITE_BOX_SOFT_PATTERNS)
        if soft_hits and not re.search(r"\bopen[\s-]?weights?\b", corpus, re.I):
            warnings.append(
                f"Potential black-box API limit: model_access='{access_label}' mentions {soft_hits}."
            )

    # 4. Grounding & multi-axis literature review audit
    if _text(spec.get("grounding_mode")).lower() == "abstract_only":
        warnings.append(
            "grounding_mode='abstract_only': inspect full-text experiment tables/limitations of top papers before committing."
        )

    lit_audit = spec.get("lit_review_audit")
    if lit_audit is None:
        if has_experiment:
            errors.append(
                "lit_review_audit is required on test specs (Turn-5 adversarial scoop_check_done=true is mandatory before running experiments)."
            )
    elif not isinstance(lit_audit, dict):
        errors.append("'lit_review_audit' must be a JSON object.")
    else:
        wide_n = lit_audit.get("wide_scan_papers")
        ft_n = lit_audit.get("full_text_papers_read")
        crit_n = lit_audit.get("critical_negative_papers")
        basins_cov = lit_audit.get("basins_covered")

        for fname, fval in [
            ("wide_scan_papers", wide_n),
            ("full_text_papers_read", ft_n),
            ("critical_negative_papers", crit_n),
        ]:
            if fval is not None and (type(fval) is not int or fval < 0):
                errors.append(f"lit_review_audit.{fname}={fval!r}; expected non-negative integer.")

        if type(wide_n) is int and type(ft_n) is int and ft_n > wide_n:
            errors.append(f"lit_review_audit impossible counts: full_text_papers_read ({ft_n}) > wide_scan_papers ({wide_n}).")
        if type(wide_n) is int and type(crit_n) is int and crit_n > wide_n:
            errors.append(f"lit_review_audit impossible counts: critical_negative_papers ({crit_n}) > wide_scan_papers ({wide_n}).")

        clean_basins: List[str] = []
        if basins_cov is not None:
            if not isinstance(basins_cov, list) or any(not isinstance(b, str) or not b.strip() for b in basins_cov):
                errors.append("lit_review_audit.basins_covered must be a list of non-empty basin strings.")
            else:
                clean_basins = list({b.strip().lower() for b in basins_cov})

        if track == "main_spotlight_oral":
            if wide_n is None or (type(wide_n) is int and wide_n < 25):
                warnings.append(
                    f"Shallow wide literature scan (wide_scan_papers={wide_n!r}); recommend scanning 40-80 unique papers across >=3 basins."
                )
            if ft_n is None or (type(ft_n) is int and ft_n < 8):
                warnings.append(
                    f"Thin full-text reading (full_text_papers_read={ft_n!r}); inspect >=10-15 full texts (Methods, Tables, Limitations, Appendices) before committing."
                )
            if len(clean_basins) < 3:
                warnings.append(
                    f"Narrow literature basins_covered={clean_basins}; cover >=3 orthogonal macro basins to prevent local-minimum anchoring."
                )
            if crit_n is None or (type(crit_n) is int and crit_n < 2):
                warnings.append(
                    f"Echo-chamber risk (critical_negative_papers={crit_n!r}); include >=3-5 negative-result, critique, or benchmark-expose papers."
                )

        if has_experiment:
            if lit_audit.get("scoop_check_done") is not True:
                errors.append(
                    "Adversarial Turn-5 scoop-check not completed (lit_review_audit.scoop_check_done != true): run targeted direct + adjacent-field synonym prior-work search before burning compute/API budget."
                )
            sc_queries = lit_audit.get("scoop_check_queries")
            if sc_queries is not None and (not isinstance(sc_queries, list) or any(not isinstance(q, str) or not q.strip() for q in sc_queries)):
                errors.append("lit_review_audit.scoop_check_queries must be a list of non-empty query strings.")
            elif lit_audit.get("scoop_check_done") is True:
                uniq_q = {q.strip().lower() for q in (sc_queries or []) if isinstance(q, str) and q.strip()}
                if len(uniq_q) < 2:
                    warnings.append(
                        "lit_review_audit.scoop_check_queries has fewer than 2 distinct queries; include both direct mechanism queries and adjacent-subfield synonym queries."
                    )

    # 5. Fresh-subagent Devil's Advocate audit
    da_audit = spec.get("devils_advocate_audit")
    if da_audit is None:
        if has_experiment and track == "main_spotlight_oral":
            warnings.append(
                "devils_advocate_audit missing on main_spotlight_oral test spec: spawn a brand-new ml-devils-advocate subagent (never in-thread or reused) to prosecute hidden assumptions, mundane confounders, and scoop blind spots before running."
            )
    elif not isinstance(da_audit, dict):
        errors.append("'devils_advocate_audit' must be a JSON object.")
    else:
        if da_audit.get("fresh_subagent_used") is not True:
            errors.append(
                "devils_advocate_audit.fresh_subagent_used must be true: run Devil's Advocate in a brand-new isolated subagent, never in the main thread or a reused subagent."
            )
        for dfld in ("strongest_kill_argument", "how_addressed"):
            dval = _text(da_audit.get(dfld))
            if not dval:
                errors.append(f"devils_advocate_audit.{dfld} is missing or empty.")
            else:
                _check_placeholders(f"devils_advocate_audit.{dfld}", dval, errors)

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an anti-drift Spotlight/Oral empirical ML hypothesis, user_resources, lit_review_audit, and iteration spec JSON."
    )
    parser.add_argument("--input", required=True, help="Path to hypothesis/iteration spec JSON file.")
    parser.add_argument("--json", action="store_true", help="Emit validation report as JSON.")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    try:
        spec = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON in {path}: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate_spec(spec)
    if args.json:
        print(json.dumps({"file": str(path), "errors": errors, "warnings": warnings}, indent=2))
    else:
        print(f"Validated: {path}")
        print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
        for e in errors:
            print(f"  [ERROR] {e}")
        for w in warnings:
            print(f"  [WARN]  {w}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
