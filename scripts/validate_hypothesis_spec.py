#!/usr/bin/env python3
"""Deterministic validator for anti-drift Spotlight/Oral hypothesis & iteration specs.

Checks:
1. Target track discipline ('main_spotlight_oral' default vs. explicit 'workshop_oral' requiring
   'workshop_justification') + strict enums for grounding_mode, experiment_stage, and model_access.
2. Spotlight/Oral caliber, Cross-Domain Synthesis & Hindsight-Obviousness checks:
   - archetype, 1-sentence SAC significance pitch, concise hallway_pitch, optional structured or
     substantive cross_domain_bridge (distinguishing bisociation from same-subfield mashups).
   - Multi-basin & cross-domain diversity checks on Turn-3 ideation portfolios.
   - Qualifier-stacking / patchwork / hyper-niche smell detector + anti-metaphor-salad check.
   - Mandatory anti_niche_audit (including why_natural_in_hindsight) on test specs.
3. Same-Test Prediction Rule: strict {up, down, flat} normalization, duplicate/empty-key rejection,
   pairwise comparison over shared keys, and >=2 shared tests on test specs.
4. Researcher-stated ground-truth resources ('user_resources'): validates types/non-negativity,
   VRAM, GPU-hours, timeline_days wall-clock feasibility, disk space, API dollar cap, Stage A budget
   share (respecting experiment_stage), declared APIs, and cumulative Stage A + Stage B spend (without
   double-counting when experiment_stage == 'stage_b').
5. Mandatory Literature Review, Turn-5 Scoop-Check, Fresh-Subagent Devil's Advocate & Disjoint Split
   audits ('lit_review_audit', 'devils_advocate_audit', 'evaluation_split_id').
6. Hard Anti-Tunneling checks in 'iteration_context' (Rounds >= 2):
   - Slug-normalized + fuzzy overlap checks against abandoned_basins, parent_basin, and
     falsified_hypotheses (across hypothesis names, hallway_pitch, and one_sentence_hypothesis).
   - Supports consecutive_non_confirmed_same_basin_rounds (resetting on Stage-A wins) and restricts
     consensus_refutation_pivot strictly to parent_basin (never re-entering older abandoned_basins).
7. Black-box vs. white-box access consistency with accurate local negation handling.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

VALID_TRACKS = {"main_spotlight_oral", "workshop_oral"}
VALID_GROUNDING_MODES = {"full_text", "abstract_only"}
VALID_EXPERIMENT_STAGES = {"stage_a", "stage_b"}
BLACK_BOX_ACCESS = {"black-box", "black_box", "blackbox", "api", "api-only", "api_only", "closed"}
WHITE_BOX_ACCESS = {"white-box", "white_box", "whitebox", "open-weights", "open_weights", "open", "hybrid"}
VALID_MODEL_ACCESS = BLACK_BOX_ACCESS | WHITE_BOX_ACCESS

VALID_ARCHETYPES = {
    "consensus_refutation",
    "minimal_mechanism",
    "scaling_or_structural_law",
    "evaluation_expose",
    "cross_paradigm_unification",
    "agentic_systems_principle",
}

VALID_ASSUMPTION_KINDS = {
    "invariant",
    "verified",
    "untested_linchpin",
    "fragile_convention",
}

VALID_ITERATION_OUTCOMES = {
    "strong_support",
    "partial_or_regime_specific",
    "null_or_negative",
    "inconclusive_low_power",
    "guardrail_or_cost_regression",
}

EMPTY_SENTINELS = {"none", "n/a", "na", "null", "nil", "-", "--", "unknown"}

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

# Pure AI-hype metaphors (avoiding literal scientific terms like resonance/diffraction/fractal)
METAPHOR_SMELL_PATTERNS = [
    r"\bconstellation\b",
    r"\bholographic\b",
    r"\bmirage\b",
    r"\bfog injection\b",
]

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
}
QUALIFIER_SUFFIX_RE = re.compile(
    r"\b([a-z0-9]+)[\s-](aware|guided|gated|driven|conditioned|isolated|enhanced|regularized|informed|modulated)\b",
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
    r"\b(no|not|never|without|avoid|avoids|avoiding|forbid|forbids|cannot|can't|doesn't|does not|do not|don't|free\s+of)\b",
    re.I,
)
ACTION_BREAK_WORDS = re.compile(
    r"\b(use|uses|using|extract|extracts|extracting|compute|computes|computing|train|trains|training|access|accesses|accessing|probe|probes|probing|require|requires|estimate|estimates|apply|applies)\b",
    re.I,
)
NEGATION_BRIDGE_WORDS = {
    "directly", "ever", "really", "explicitly", "actually", "internally",
    "need", "needs", "needing", "require", "requires", "requiring", "any", "to", "or", "and",
}
SUBJECT_BREAK_WORDS = {
    "we", "i", "it", "they", "this", "that", "model", "models", "method", "agent", "agents", "system",
}

STOPWORDS = {
    "a", "an", "the", "of", "for", "on", "in", "to", "with", "by", "and", "or",
    "is", "are", "via", "using", "across", "only", "that", "from", "into",
}


def _text(val: Any) -> str:
    """Extract clean prose text; rejects raw booleans/numbers so numeric values cannot pass prose fields."""
    if val is None or isinstance(val, (bool, int, float)):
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
    return ""


def _num(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return None
    if not isinstance(val, (int, float)):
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
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _check_placeholders(field_label: str, text: str, errors: List[str]) -> None:
    if not text:
        return
    for pat in PLACEHOLDER_PATTERNS:
        if re.search(pat, text, re.I):
            errors.append(f"{field_label} contains placeholder token matching {pat}.")


def _find_qualifier_compounds(text: str) -> Set[str]:
    found: Set[str] = set()
    for m in QUALIFIER_SUFFIX_RE.finditer(text or ""):
        prefix = m.group(1).lower()
        if prefix in QUALIFIER_PREFIX_EXCLUDE:
            continue
        found.add(m.group(0).lower())
    return found


def _find_non_negated_matches(text: str, patterns: List[Tuple[str, str]]) -> List[str]:
    clauses = re.split(r"[.;:!?,\n]+|\b(?:but|however|whereas|while)\b", text, flags=re.I)
    hits: List[str] = []
    for pat, label in patterns:
        regex = re.compile(pat, re.I)
        found_positive = False
        for clause in clauses:
            for match in regex.finditer(clause):
                prefix = clause[: match.start()]
                words = re.findall(r"[a-z0-9'-]+", prefix.lower())
                local_window = " ".join(words[-8:])
                neg_m = list(NEGATION_WORDS.finditer(local_window))
                if neg_m:
                    after_tokens = re.findall(r"[a-z0-9'-]+", local_window[neg_m[-1].end():])
                    has_subject_break = any(t in SUBJECT_BREAK_WORDS for t in after_tokens)
                    if not has_subject_break:
                        # Action verb stays negated if directly after negation, bridge words, or coordinated via 'or'/'and'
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


def _validate_user_resources(user_resources: Any, errors: List[str]) -> Optional[Dict[str, Any]]:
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
    timeline_days = _num(user_resources.get("timeline_days"))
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
        elif avail_vram is None:
            warnings.append(f"Unspecified VRAM limit ({label}): requires {min_vram} GB VRAM, but user_resources.max_vram_gb is unset.")
        elif min_vram > avail_vram:
            errors.append(
                f"Compute feasibility violation ({label}): requires {min_vram} GB VRAM, exceeding stated max_vram_gb={avail_vram}."
            )

    if gpu_hrs is not None and gpu_hrs > 0:
        if gpu_count is not None and gpu_count <= 0:
            errors.append(
                f"Compute feasibility violation ({label}): requires {gpu_hrs} GPU-hours, but user_resources has gpu_count=0."
            )
        else:
            if gpu_hrs_budget is None:
                warnings.append(f"Unspecified GPU-hours budget ({label}): requires {gpu_hrs} GPU-hours, but user_resources.gpu_hours_budget is unset.")
            elif gpu_hrs > gpu_hrs_budget:
                errors.append(
                    f"Compute budget violation ({label}): requires {gpu_hrs} GPU-hours, exceeding stated gpu_hours_budget={gpu_hrs_budget}."
                )
            elif is_stage_a and gpu_hrs_budget > 0 and gpu_hrs > 0.25 * gpu_hrs_budget:
                warnings.append(
                    f"Oversized Stage A kill test ({label}): uses {gpu_hrs}/{gpu_hrs_budget} GPU-hours (>25% of budget); shrink Stage A to <=10-15%."
                )
            if gpu_count is not None and gpu_count > 0 and timeline_days is not None and timeline_days > 0:
                max_wall_gpu_hrs = gpu_count * timeline_days * 24.0
                if gpu_hrs > max_wall_gpu_hrs:
                    errors.append(
                        f"Timeline infeasibility ({label}): {gpu_hrs} GPU-hours exceeds physical wall-clock capacity ({gpu_count} GPU(s) x {timeline_days} days x 24h = {max_wall_gpu_hrs:.1f} GPU-hours)."
                    )

    if disk_gb is not None and disk_gb > 0:
        if disk_budget_gb is None:
            warnings.append(f"Unspecified disk budget ({label}): estimates {disk_gb} GB, but user_resources.disk_budget_gb is unset.")
        elif disk_gb > disk_budget_gb:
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


def _check_falsified_overlap(
    field_label: str,
    text: str,
    falsified_names: Set[str],
    falsified_token_sets: List[Tuple[str, Set[str]]],
    errors: List[str],
) -> None:
    if not text:
        return
    nk = _norm_key(text)
    if nk in falsified_names:
        errors.append(
            f"{field_label}: repeats previously falsified hypothesis '{text}' from iteration_context.falsified_hypotheses."
        )
        return
    toks = _content_tokens(text)
    for old_name, old_toks in falsified_token_sets:
        jacc = _jaccard(toks, old_toks)
        if (len(toks) >= 3 and jacc >= 0.65) or (len(toks) >= 2 and jacc >= 0.75):
            errors.append(
                f"{field_label}: '{text}' closely repeats falsified hypothesis '{old_name}' (high token overlap={jacc:.2f}); pivot substantially."
            )
            return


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

    if has_experiment and not has_hypotheses:
        errors.append("Test spec with 'first_experiment' must also include 'hypotheses' (with competing/mundane baselines and Same-Test Prediction Matrix).")

    # 0. Track discipline & interest_areas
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

    if track == "workshop_oral":
        wj = _text(spec.get("workshop_justification"))
        if not wj:
            errors.append(
                "target_track='workshop_oral' requires non-empty 'workshop_justification' (confirming an explicit workshop target; never silently downgrade a main-track goal)."
            )
        else:
            _check_placeholders("workshop_justification", wj, errors)

    if "interest_areas" in spec and spec["interest_areas"] is not None:
        ia = spec["interest_areas"]
        if not isinstance(ia, list) or not ia or any(not isinstance(x, str) or not x.strip() for x in ia):
            errors.append("'interest_areas' must be a non-empty list of strings.")
        else:
            for x in ia:
                _check_placeholders("interest_areas", x, errors)
    elif has_experiment:
        warnings.append("'interest_areas' is missing; declare researcher interest areas to anchor orthogonal basin derivation.")

    # 0b. Researcher-stated ground-truth resources
    user_resources = _validate_user_resources(spec.get("user_resources"), errors)
    if has_experiment and user_resources is None:
        warnings.append("'user_resources' is missing on test spec; declare ground-truth compute/disk/API caps to verify feasibility.")

    # 0c. Optional iteration context (Rounds >= 2) & Anti-Tunneling
    falsified_names: Set[str] = set()
    falsified_token_sets: List[Tuple[str, Set[str]]] = []
    abandoned_basins: Set[str] = set()
    abandoned_basin_tokens: List[Tuple[str, Set[str]]] = []
    parent_basin = ""
    parent_basin_tokens: Set[str] = set()
    iter_outcome = ""
    tunneling_brake_active = False
    refutation_pivot_allowed = False
    used_splits: Set[str] = set()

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

            if "parent_hypothesis" in iter_ctx and iter_ctx["parent_hypothesis"] is not None:
                ph = _text(iter_ctx.get("parent_hypothesis"))
                if not ph:
                    errors.append("iteration_context.parent_hypothesis must be a non-empty string.")
                else:
                    _check_placeholders("iteration_context.parent_hypothesis", ph, errors)

            f_list = iter_ctx.get("falsified_hypotheses", [])
            if not isinstance(f_list, list) or any(not isinstance(x, str) or not x.strip() for x in f_list):
                errors.append("iteration_context.falsified_hypotheses must be a list of non-empty strings.")
            else:
                for x in f_list:
                    falsified_names.add(_norm_key(x))
                    falsified_token_sets.append((x.strip(), _content_tokens(x)))

            ab_list = iter_ctx.get("abandoned_basins", [])
            if not isinstance(ab_list, list) or any(not isinstance(x, str) or not x.strip() for x in ab_list):
                errors.append("iteration_context.abandoned_basins must be a list of non-empty retired basin strings.")
            else:
                for x in ab_list:
                    slug = _norm_slug(x)
                    if slug:
                        abandoned_basins.add(slug)
                        abandoned_basin_tokens.append((x.strip(), _content_tokens(x.replace("_", " ").replace("-", " "))))

            raw_pb = iter_ctx.get("parent_basin")
            if raw_pb is not None and not isinstance(raw_pb, str):
                errors.append(f"iteration_context.parent_basin must be a string, got {type(raw_pb).__name__}.")
                parent_basin = ""
            else:
                parent_basin = _norm_slug(raw_pb or "")
                parent_basin_tokens = _content_tokens((raw_pb or "").replace("_", " ").replace("-", " "))

            # Support both new explicit name and legacy consecutive_same_basin_rounds
            if "consecutive_non_confirmed_same_basin_rounds" in iter_ctx:
                consec = iter_ctx.get("consecutive_non_confirmed_same_basin_rounds")
                consec_field = "consecutive_non_confirmed_same_basin_rounds"
            else:
                consec = iter_ctx.get("consecutive_same_basin_rounds")
                consec_field = "consecutive_same_basin_rounds"

            refutation_pivot_allowed = (
                iter_ctx.get("consensus_refutation_pivot") is True and iter_outcome == "null_or_negative"
            )

            if rnd is not None and rnd >= 2 and not parent_basin:
                errors.append("iteration_context.parent_basin is required for round >= 2.")
            if rnd is not None and rnd >= 3 and consec is None:
                errors.append(f"iteration_context.{consec_field} is required for round >= 3 to enforce the anti-tunneling brake.")

            if consec is not None:
                if type(consec) is not int or consec < 0:
                    errors.append(f"iteration_context.{consec_field}={consec!r}; expected non-negative integer.")
                else:
                    if rnd is not None and consec > rnd - 1:
                        errors.append(
                            f"iteration_context.{consec_field}={consec} exceeds previous rounds completed ({rnd - 1})."
                        )
                    if consec >= 2 and iter_outcome != "strong_support":
                        tunneling_brake_active = True
                        if not parent_basin:
                            errors.append(
                                f"Local-minimum tunneling violation: {consec_field} >= 2 without strong_support; "
                                "declare parent_basin, retire it in abandoned_basins, and jump to an orthogonal basin."
                            )
                        elif not refutation_pivot_allowed and parent_basin not in abandoned_basins:
                            errors.append(
                                f"Local-minimum tunneling violation: {consec_field}={consec} without strong_support requires retiring parent_basin '{parent_basin}' into abandoned_basins (or setting consensus_refutation_pivot=true on a clean null)."
                            )

            raw_used_splits = iter_ctx.get("used_splits", [])
            if raw_used_splits is not None:
                if not isinstance(raw_used_splits, list) or any(not isinstance(s, str) or not s.strip() for s in raw_used_splits):
                    errors.append("iteration_context.used_splits must be a list of non-empty split ID strings.")
                else:
                    used_splits.update(_norm_slug(s) for s in raw_used_splits)

    # 1. Validate hypotheses, Anti-Niche / Basin Diversity, Cross-Domain Synthesis, and Same-Test Prediction Matrix
    non_mundane_basins: List[str] = []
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
            non_mundane_count = 0
            cross_domain_count = 0

            for idx, h in enumerate(hypotheses, start=1):
                if not isinstance(h, dict):
                    errors.append(f"hypotheses[{idx - 1}]: expected JSON object, got {type(h).__name__}.")
                    continue
                hid = _text(h.get("id")) or f"H{idx}"
                name = _text(h.get("name"))
                mech = _text(h.get("mechanism"))
                preds = h.get("predictions")

                raw_mundane = h.get("is_mundane_baseline")
                if raw_mundane is not None and not isinstance(raw_mundane, bool):
                    errors.append(f"{hid}.is_mundane_baseline must be a boolean (true/false), got {raw_mundane!r}.")
                is_mundane = raw_mundane is True

                _check_placeholders(f"{hid}.name", name, errors)
                _check_placeholders(f"{hid}.mechanism", mech, errors)

                if is_mundane:
                    has_mundane = True
                else:
                    non_mundane_count += 1
                    if not name:
                        errors.append(f"{hid}: missing non-empty 'name' on non-mundane hypothesis.")
                if not mech:
                    errors.append(f"{hid}: missing mechanistic explanation ('mechanism').")

                if not is_mundane and name:
                    _check_falsified_overlap(hid, name, falsified_names, falsified_token_sets, errors)

                if not is_mundane:
                    arch = _text(h.get("archetype")).lower()
                    if not arch:
                        warnings.append(f"{hid}: missing 'archetype' (choose from {sorted(VALID_ARCHETYPES)}).")
                    elif arch not in VALID_ARCHETYPES:
                        warnings.append(f"{hid}: unrecognized archetype '{arch}'; expected one of {sorted(VALID_ARCHETYPES)}.")

                    raw_basin = h.get("basin")
                    if raw_basin is not None and not isinstance(raw_basin, str):
                        errors.append(f"{hid}.basin must be a string, got {type(raw_basin).__name__}.")
                        basin = ""
                    else:
                        basin = _norm_slug(raw_basin or "")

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
                        # Restrict consensus_refutation_pivot strictly to parent_basin (never re-entering OTHER abandoned_basins!)
                        pivot_on_parent_ok = (
                            refutation_pivot_allowed
                            and basin == parent_basin
                            and arch in ("consensus_refutation", "evaluation_expose")
                        )
                        if basin in abandoned_basins and not pivot_on_parent_ok:
                            errors.append(
                                f"{hid}: re-entered abandoned local-minimum basin '{basin}' (listed in iteration_context.abandoned_basins)."
                            )
                        if tunneling_brake_active and parent_basin and basin == parent_basin and not pivot_on_parent_ok:
                            errors.append(
                                f"{hid}: local-minimum tunneling violation — stayed in '{parent_basin}' after >=2 consecutive non-confirmed rounds; jump to an orthogonal basin."
                            )
                        # Fuzzy basin-rename detection against abandoned_basins
                        b_toks = _content_tokens((raw_basin or "").replace("_", " ").replace("-", " "))
                        if len(b_toks) >= 2 and not pivot_on_parent_ok:
                            for ab_raw, ab_toks in abandoned_basin_tokens:
                                if _norm_slug(ab_raw) != basin and _jaccard(b_toks, ab_toks) >= 0.7:
                                    warnings.append(
                                        f"{hid}: basin '{basin}' closely resembles abandoned basin '{ab_raw}'; verify this is a genuinely distinct causal lever."
                                    )
                                    break

                    # Cross-domain structural synthesis bridge validation
                    has_substantive_bridge = False
                    if "cross_domain_bridge" in h and h["cross_domain_bridge"] is not None:
                        raw_bridge = h["cross_domain_bridge"]
                        if isinstance(raw_bridge, str):
                            b_str = raw_bridge.strip()
                            if not b_str or b_str.lower() in EMPTY_SENTINELS:
                                errors.append(f"{hid}.cross_domain_bridge must be a substantive donor-field bridge description (not empty or '{b_str}').")
                            else:
                                _check_placeholders(f"{hid}.cross_domain_bridge", b_str, errors)
                                if len(b_str.split()) >= 4:
                                    has_substantive_bridge = True
                                else:
                                    warnings.append(f"{hid}.cross_domain_bridge is too terse ('{b_str}'); name the donor field, imported invariant, and simplified bottleneck.")
                        elif isinstance(raw_bridge, dict):
                            req_b = ("donor_field", "imported_invariant", "deleted_complexity")
                            missing_b = [k for k in req_b if not _text(raw_bridge.get(k)) or _text(raw_bridge.get(k)).lower() in EMPTY_SENTINELS]
                            if missing_b:
                                errors.append(f"{hid}.cross_domain_bridge object missing substantive field(s): {missing_b}.")
                            else:
                                for k in req_b:
                                    _check_placeholders(f"{hid}.cross_domain_bridge.{k}", _text(raw_bridge.get(k)), errors)
                                has_substantive_bridge = True
                        else:
                            errors.append(f"{hid}.cross_domain_bridge must be a descriptive string or object {{donor_field, imported_invariant, deleted_complexity}}, got {type(raw_bridge).__name__}.")

                    if has_substantive_bridge or arch == "cross_paradigm_unification":
                        cross_domain_count += 1

                    # First-principles title distillation check
                    raw_dt = h.get("distilled_title")
                    dt = _text(raw_dt)
                    if not dt:
                        if has_experiment:
                            errors.append(
                                f"{hid}: missing 'distilled_title' (distill the core mechanism from first principles into a simple, clear <=12-word Spotlight/Oral title)."
                            )
                        else:
                            warnings.append(
                                f"{hid}: missing 'distilled_title' (<=12 plain words stripped to the first-principles core)."
                            )
                    else:
                        _check_placeholders(f"{hid}.distilled_title", dt, errors)
                        _check_falsified_overlap(f"{hid}.distilled_title", dt, falsified_names, falsified_token_sets, errors)
                        if len(dt.split()) > 15:
                            warnings.append(
                                f"{hid}: distilled_title has {len(dt.split())} words (>15); strip qualifiers from first principles into a simpler, clearer <=12-word Spotlight/Oral title."
                            )
                        dt_quals = _find_qualifier_compounds(dt)
                        if len(dt_quals) >= 2:
                            warnings.append(
                                f"{hid}: distilled_title contains stacked qualifiers ({sorted(dt_quals)}); simplify into a cleaner first-principles title."
                            )
                        for pat in METAPHOR_SMELL_PATTERNS:
                            if re.search(pat, dt, re.I):
                                warnings.append(
                                    f"{hid}: distilled_title '{dt}' matches metaphor-heavy pattern ({pat}); use crisp plain language."
                                )

                    # First-principles atomic assumption decomposition check
                    raw_fpa = h.get("first_principles_assumptions")
                    if raw_fpa is None:
                        if has_experiment:
                            errors.append(
                                f"{hid}: missing 'first_principles_assumptions' (>=2 structured atomic assumptions with kind and if_false to expose the load-bearing Spotlight/Oral gap)."
                            )
                        else:
                            warnings.append(
                                f"{hid}: missing 'first_principles_assumptions' (>=2 atomic assumptions with kind in {sorted(VALID_ASSUMPTION_KINDS)})."
                            )
                    elif not isinstance(raw_fpa, list):
                        errors.append(f"{hid}.first_principles_assumptions must be a list of atomic assumption objects.")
                    else:
                        if len(raw_fpa) < 2:
                            msg = f"{hid}.first_principles_assumptions has only {len(raw_fpa)} item(s); break the hypothesis down into >=2 atomic assumptions."
                            if has_experiment:
                                errors.append(msg)
                            else:
                                warnings.append(msg)
                        valid_kinds_seen: List[str] = []
                        for a_idx, a_item in enumerate(raw_fpa, start=1):
                            if not isinstance(a_item, dict):
                                errors.append(
                                    f"{hid}.first_principles_assumptions[{a_idx - 1}] must be an object {{assumption, kind, if_false}}."
                                )
                                continue
                            a_text = _text(a_item.get("assumption"))
                            a_kind = _text(a_item.get("kind")).lower()
                            a_if = _text(a_item.get("if_false"))
                            if not a_text:
                                errors.append(f"{hid}.first_principles_assumptions[{a_idx - 1}].assumption is missing or empty.")
                            else:
                                _check_placeholders(f"{hid}.first_principles_assumptions[{a_idx - 1}].assumption", a_text, errors)
                            if a_kind not in VALID_ASSUMPTION_KINDS:
                                errors.append(
                                    f"{hid}.first_principles_assumptions[{a_idx - 1}].kind='{a_kind}' invalid; expected one of {sorted(VALID_ASSUMPTION_KINDS)}."
                                )
                            else:
                                valid_kinds_seen.append(a_kind)
                            if not a_if:
                                errors.append(f"{hid}.first_principles_assumptions[{a_idx - 1}].if_false is missing or empty.")
                            else:
                                _check_placeholders(f"{hid}.first_principles_assumptions[{a_idx - 1}].if_false", a_if, errors)
                        if len(valid_kinds_seen) >= 2 and not any(k in ("untested_linchpin", "fragile_convention") for k in valid_kinds_seen):
                            warnings.append(
                                f"{hid}.first_principles_assumptions marks every assumption as invariant/verified; identify the explicit 'untested_linchpin' or 'fragile_convention' whose test exposes a Spotlight/Oral gap."
                            )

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
                        is_refuting_pitch = bool(re.search(r"\b(?:refut\w*|falsif\w*|disprov\w*|fails?\s+to|overturn\w*)\b", pitch, re.I))
                        is_cross_domain_synthesis = (
                            arch == "cross_paradigm_unification"
                            or has_substantive_bridge
                            or bool(re.search(r"\b(?:unif\w*|cross[\s-]?(?:domain|paradigm|field)|seemingly\s+unrelated|bridg\w*|isomorph\w*)\b", pitch, re.I))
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
                    if hallway:
                        _check_falsified_overlap(f"{hid}.hallway_pitch", hallway, falsified_names, falsified_token_sets, errors)
                    if not hallway:
                        warnings.append(
                            f"{hid}: missing 'hallway_pitch' (<=20 plain words for the 3-second human sniff test)."
                        )
                    elif len(hallway.split()) > 25:
                        warnings.append(
                            f"{hid}: hallway_pitch has {len(hallway.split())} words (>25); tighten to a crisp <=20-word claim for the 3-second human sniff test."
                        )

                    # Qualifier-stacking & hyper-niche patchwork smell detector
                    name_quals = _find_qualifier_compounds(name)
                    both_quals = _find_qualifier_compounds(f"{name} {pitch}")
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
                        ks = _norm_key(k)
                        if not ks:
                            errors.append(f"{hid}: predictions contains an empty test key.")
                            continue
                        if ks in norm_preds:
                            errors.append(f"{hid}: predictions contains duplicate/case-colliding test key '{k}'.")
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

            # Multi-basin & cross-domain diversity checks for Turn-3 ideation portfolios (before locking first_experiment)
            if not has_experiment and non_mundane_count >= 3:
                if len(non_mundane_basins) >= 2 and len(set(non_mundane_basins)) < 2:
                    warnings.append(
                        f"Local-minimum / basin-collapse risk: all {len(non_mundane_basins)} tagged non-mundane candidates sit in a single basin "
                        f"('{non_mundane_basins[0]}'). Diverge across >=2 orthogonal interest-area basins before converging."
                    )
                if cross_domain_count == 0:
                    warnings.append(
                        "Variation lock-in risk: Turn-3 portfolio has 0 cross-domain synthesis candidates (cross_domain_bridge or cross_paradigm_unification); include >=1-2 candidates bringing together seemingly unrelated ideas."
                    )

            if valid_hyps and not has_mundane:
                if has_experiment:
                    errors.append(
                        "Test spec missing mundane/confounder baseline: mark at least one competing hypothesis with is_mundane_baseline=true."
                    )
                else:
                    warnings.append(
                        "No hypothesis marked is_mundane_baseline=true; include a simpler/confounder explanation."
                    )

            if len(valid_hyps) >= 2:
                if has_experiment and len(all_test_keys) < 2:
                    errors.append(
                        "Same-Test Prediction Matrix has fewer than 2 shared test keys; add >=2 shared tests (including a control/ablation) to prevent a 1-cell tautology."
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

    # 2. Validate Stage A / Stage B ('first_experiment') test design + anti_niche_audit + disjoint split
    stage_a_est: Optional[Dict[str, Optional[float]]] = None
    stage_b_est: Optional[Dict[str, Optional[float]]] = None
    exp_stage = "stage_a"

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

            one_sent = _text(exp.get("one_sentence_hypothesis"))
            if one_sent:
                _check_falsified_overlap("first_experiment.one_sentence_hypothesis", one_sent, falsified_names, falsified_token_sets, errors)

            # Disjoint split hygiene check
            eval_split = _norm_slug(exp.get("evaluation_split_id") or "")
            raw_prev_splits = exp.get("previously_used_splits", [])
            if raw_prev_splits is not None:
                if not isinstance(raw_prev_splits, list) or any(not isinstance(s, str) or not s.strip() for s in raw_prev_splits):
                    errors.append("first_experiment.previously_used_splits must be a list of non-empty split ID strings.")
                else:
                    used_splits.update(_norm_slug(s) for s in raw_prev_splits)
            if eval_split and eval_split in used_splits:
                errors.append(
                    f"Split-snooping violation: first_experiment.evaluation_split_id='{eval_split}' overlaps previously used split(s) {sorted(used_splits)}; evaluate on a disjoint split."
                )

            # Anti-niche & hindsight-obviousness audit (Main Track AND Workshop Orals)
            anti_niche = exp.get("anti_niche_audit")
            if anti_niche is None:
                errors.append(
                    f"first_experiment.anti_niche_audit is required for {track} (add who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, why_not_narrow_patch)."
                )
            elif not isinstance(anti_niche, dict):
                errors.append("first_experiment.anti_niche_audit must be a JSON object.")
            else:
                for afield in ("who_cares_outside_subniche", "why_not_obvious_to_human", "why_natural_in_hindsight", "why_not_narrow_patch"):
                    aval = _text(anti_niche.get(afield))
                    if not aval:
                        errors.append(f"first_experiment.anti_niche_audit.{afield} is missing or empty.")
                    else:
                        _check_placeholders(f"first_experiment.anti_niche_audit.{afield}", aval, errors)

            raw_det = exp.get("deterministic_eval")
            if raw_det is not None and not isinstance(raw_det, bool):
                errors.append(f"first_experiment.deterministic_eval must be a boolean, got {raw_det!r}.")
            deterministic_eval = raw_det is True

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

            raw_stage = exp.get("experiment_stage")
            if raw_stage is None:
                exp_stage = "stage_a"
            else:
                exp_stage = _text(raw_stage).lower()
                if exp_stage not in VALID_EXPERIMENT_STAGES:
                    errors.append(
                        f"first_experiment.experiment_stage='{raw_stage}' invalid; expected 'stage_a' or 'stage_b'."
                    )
                    exp_stage = "stage_a"

            is_stage_a = exp_stage != "stage_b"
            if "resource_estimate" not in exp and isinstance(user_resources, dict):
                warnings.append(
                    "first_experiment.resource_estimate missing while user_resources was supplied; add min_vram_gb, gpu_hours, disk_gb, api_cost_usd, and required_apis."
                )
            stage_a_est = _check_resource_estimate(
                "first_experiment", exp.get("resource_estimate"), user_resources, errors, warnings, is_stage_a=is_stage_a
            )

    # 2b. Validate Stage B plan + cumulative budget check (avoiding double-count when already in stage_b)
    stage_b = spec.get("stage_b_spotlight_plan")
    if stage_b is not None:
        if not isinstance(stage_b, dict):
            errors.append("'stage_b_spotlight_plan' must be a JSON object.")
        else:
            if has_experiment and exp_stage == "stage_b":
                warnings.append(
                    "first_experiment.experiment_stage='stage_b' already represents Stage B execution; omit stale 'stage_b_spotlight_plan' to avoid confusion."
                )
            for bf in ("generalization_axes", "key_ablations", "failure_boundary_test"):
                bval = _text(stage_b.get(bf))
                if not bval:
                    warnings.append(f"stage_b_spotlight_plan.{bf} is empty; define it before full-scale testing.")
                else:
                    _check_placeholders(f"stage_b_spotlight_plan.{bf}", bval, errors)
            if "resource_estimate" not in stage_b and isinstance(user_resources, dict):
                warnings.append(
                    "stage_b_spotlight_plan.resource_estimate missing while user_resources was supplied; include Stage B costs to verify cumulative budget."
                )
            stage_b_est = _check_resource_estimate(
                "stage_b_spotlight_plan", stage_b.get("resource_estimate"), user_resources, errors, warnings
            )
    elif has_experiment and track == "main_spotlight_oral" and exp_stage != "stage_b":
        warnings.append(
            "main_spotlight_oral spec is missing 'stage_b_spotlight_plan' (generalization axes, ablations, and failure boundary unlocked if Stage A passes)."
        )

    # Cumulative Stage A + Stage B budget check ONLY when first_experiment is Stage A
    if exp_stage == "stage_a" and stage_a_est and stage_b_est and isinstance(user_resources, dict):
        api_budget = _num(user_resources.get("api_budget_usd"))
        gpu_hrs_budget = _num(user_resources.get("gpu_hours_budget"))
        disk_budget_gb = _num(user_resources.get("disk_budget_gb"))
        gpu_count_raw = user_resources.get("gpu_count")
        gpu_count = gpu_count_raw if type(gpu_count_raw) is int else None
        timeline_days = _num(user_resources.get("timeline_days"))

        a_api, b_api = stage_a_est.get("api_cost_usd"), stage_b_est.get("api_cost_usd")
        if api_budget is not None and a_api is not None and b_api is not None and (a_api + b_api) > api_budget:
            errors.append(
                f"Cumulative API budget violation: Stage A (${a_api:.2f}) + Stage B (${b_api:.2f}) = ${a_api + b_api:.2f} exceeds stated api_budget_usd=${api_budget:.2f}."
            )

        a_gpu, b_gpu = stage_a_est.get("gpu_hours"), stage_b_est.get("gpu_hours")
        if a_gpu is not None and b_gpu is not None:
            tot_gpu = a_gpu + b_gpu
            if gpu_hrs_budget is not None and tot_gpu > gpu_hrs_budget:
                errors.append(
                    f"Cumulative GPU-hours violation: Stage A ({a_gpu}) + Stage B ({b_gpu}) = {tot_gpu} exceeds stated gpu_hours_budget={gpu_hrs_budget}."
                )
            if gpu_count is not None and gpu_count > 0 and timeline_days is not None and timeline_days > 0:
                max_wall = gpu_count * timeline_days * 24.0
                if tot_gpu > max_wall:
                    errors.append(
                        f"Cumulative timeline infeasibility: Stage A ({a_gpu}) + Stage B ({b_gpu}) = {tot_gpu} GPU-hours exceeds physical capacity ({max_wall:.1f} GPU-hours)."
                    )

        a_disk, b_disk = stage_a_est.get("disk_gb"), stage_b_est.get("disk_gb")
        if disk_budget_gb is not None and a_disk is not None and b_disk is not None and (a_disk + b_disk) > disk_budget_gb:
            warnings.append(
                f"Cumulative disk usage note: Stage A ({a_disk} GB) + Stage B ({b_disk} GB) = {a_disk + b_disk} GB exceeds disk_budget_gb={disk_budget_gb} GB unless Stage A artifacts are cleaned first."
            )

    # 3. Black-box vs. white-box access consistency (strict enum validation)
    raw_access = spec.get("model_access")
    access = ""
    if raw_access is not None:
        access = _text(raw_access).lower()
        if access not in VALID_MODEL_ACCESS:
            errors.append(
                f"Invalid model_access='{raw_access}'; expected one of {sorted(VALID_MODEL_ACCESS)}."
            )
    gc_val = user_resources.get("gpu_count") if isinstance(user_resources, dict) else None
    inferred_blackbox = (
        not access
        and isinstance(user_resources, dict)
        and type(gc_val) is int
        and gc_val == 0
        and isinstance(user_resources.get("available_apis"), list)
        and len(user_resources.get("available_apis")) > 0
    )
    if access in BLACK_BOX_ACCESS or inferred_blackbox:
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
        has_positive_open_weights = bool(
            _find_non_negated_matches(corpus, [(r"\bopen[\s-]?weights?\b", "open-weights")])
        )
        if soft_hits and not has_positive_open_weights:
            warnings.append(
                f"Potential black-box API limit: model_access='{access_label}' mentions {soft_hits}."
            )

    # 4. Grounding & multi-axis literature review audit
    raw_gm = spec.get("grounding_mode")
    gm = ""
    if raw_gm is not None:
        gm = _text(raw_gm).lower()
        if gm not in VALID_GROUNDING_MODES:
            errors.append(
                f"Invalid grounding_mode='{raw_gm}'; expected 'full_text' or 'abstract_only'."
            )
            gm = ""
    if gm == "abstract_only":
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

        if gm == "full_text" and type(ft_n) is int and ft_n == 0:
            errors.append("Contradiction: grounding_mode='full_text' but lit_review_audit.full_text_papers_read == 0.")
        elif gm == "abstract_only" and type(ft_n) is int and ft_n > 0:
            warnings.append(f"Inconsistent grounding_mode='abstract_only' while lit_review_audit.full_text_papers_read={ft_n}.")

        clean_basins_slugs: Set[str] = set()
        if basins_cov is not None:
            if not isinstance(basins_cov, list) or any(not isinstance(b, str) or not b.strip() for b in basins_cov):
                errors.append("lit_review_audit.basins_covered must be a list of non-empty basin strings.")
            else:
                clean_basins_slugs = {_norm_slug(b) for b in basins_cov if _norm_slug(b)}

        min_wide = 25 if track == "main_spotlight_oral" else 12
        min_ft = 8 if track == "main_spotlight_oral" else 4
        min_basins = 3 if track == "main_spotlight_oral" else 2
        min_crit = 2 if track == "main_spotlight_oral" else 1

        if wide_n is None or (type(wide_n) is int and wide_n < min_wide):
            warnings.append(
                f"Shallow wide literature scan for {track} (wide_scan_papers={wide_n!r}); target >= {min_wide} unique papers."
            )
        if ft_n is None or (type(ft_n) is int and ft_n < min_ft):
            warnings.append(
                f"Thin full-text reading for {track} (full_text_papers_read={ft_n!r}); inspect >= {min_ft} full texts before committing."
            )
        if len(clean_basins_slugs) < min_basins:
            warnings.append(
                f"Narrow literature basins_covered={sorted(clean_basins_slugs)}; cover >= {min_basins} orthogonal interest-area basins."
            )
        if crit_n is None or (type(crit_n) is int and crit_n < min_crit):
            warnings.append(
                f"Echo-chamber risk (critical_negative_papers={crit_n!r}); include >= {min_crit} critical/negative/critique papers."
            )

        if has_experiment and clean_basins_slugs:
            for hb in non_mundane_basins:
                if hb not in clean_basins_slugs:
                    warnings.append(
                        f"Uncovered hypothesis basin '{hb}' is not listed in lit_review_audit.basins_covered ({sorted(clean_basins_slugs)}); run Step 3.5 / basin_jump lit harvest and update lit_review_audit."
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
                for q in (sc_queries or []):
                    _check_placeholders("lit_review_audit.scoop_check_queries", q, errors)
                uniq_q = {_norm_key(q) for q in (sc_queries or []) if isinstance(q, str) and q.strip()}
                if len(uniq_q) < 2:
                    warnings.append(
                        "lit_review_audit.scoop_check_queries has fewer than 2 distinct queries; include both direct mechanism queries and adjacent-subfield synonym queries."
                    )

            cp_searched = lit_audit.get("concept_primitives_searched")
            if cp_searched is None:
                if track == "main_spotlight_oral":
                    warnings.append(
                        "lit_review_audit.concept_primitives_searched missing: decompose paper searches into first-principles concept primitives (not just surface method keywords) to escape variation echo chambers and catch cross-field scoops."
                    )
            elif not isinstance(cp_searched, list) or any(not isinstance(c, str) or not c.strip() for c in cp_searched):
                errors.append("lit_review_audit.concept_primitives_searched must be a list of non-empty concept-primitive strings.")
            else:
                for c in cp_searched:
                    _check_placeholders("lit_review_audit.concept_primitives_searched", c, errors)
                uniq_cp = {_norm_key(c) for c in cp_searched if c.strip()}
                if len(uniq_cp) < 2:
                    warnings.append(
                        "lit_review_audit.concept_primitives_searched has fewer than 2 distinct concept primitives; decompose queries into domain-neutral first-principles mechanisms and assumptions."
                    )

    # 5. Fresh-subagent Devil's Advocate audit (mandatory on ALL test specs: main AND workshop)
    da_audit = spec.get("devils_advocate_audit")
    if da_audit is None:
        if has_experiment:
            errors.append(
                f"devils_advocate_audit is required on {track} test specs: spawn a brand-new ml-devils-advocate subagent (never in-thread or reused) and record fresh_subagent_used=true, strongest_kill_argument, and how_addressed."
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
        description="Validate an anti-drift Spotlight/Oral empirical ML hypothesis, user_resources, lit_review_audit, devils_advocate_audit, and iteration spec JSON."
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
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: failed to read/parse {path}: {exc}", file=sys.stderr)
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
