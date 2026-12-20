#!/usr/bin/env python3
"""Deterministic validator for v3.0.0 Spotlight/Oral hypothesis & iteration specs.

Checks:
1. Target track discipline ('main_spotlight_oral' default vs. explicit 'workshop_oral').
2. Spotlight/Oral caliber fields: archetype, 1-sentence SAC significance pitch,
   anti-incrementalism check, and anti-metaphor-salad check.
3. Same-Test Prediction Rule: pairwise comparison over shared test keys with
   directional synonym normalization (up/increase/+, down/decrease/-, flat/null/0).
4. Researcher-stated ground-truth resources ('user_resources'): validates VRAM,
   GPU-hours, disk space (GB), API dollar cap, Stage A budget share, and declared
   available APIs against every hypothesis and experiment resource_estimate.
5. Falsifiable test design ('first_experiment' + 'stage_b_spotlight_plan' for main track).
6. Post-result iteration integrity ('iteration_context'): verifies observed outcome,
   key lesson, and checks new hypotheses do not repeat previously falsified ideas.
7. Black-box vs. white-box access consistency with clause-level negation handling.
"""

import argparse
import json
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
    (r"\bgradient(s)?\b", "gradients"),
    (r"\bbackprop(agation)?\b", "backpropagation"),
    (r"\bweight update(s)?\b", "weight updates"),
    (r"\bmodel weights?\b", "model weights"),
    (r"\bmonte carlo dropout\b", "Monte Carlo dropout"),
    (r"\binternal activations?\b", "internal activations"),
    (r"\bhidden states?\b", "hidden states"),
    (r"\binfluence functions?\b", "influence functions"),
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
    r"\bcombine\b.{0,40}\band\b",
    r"\bslight(ly)?\s+improv",
    r"\bsmall\s+(gain|boost|improvement)\b",
    r"\bincremental\b",
    r"\bminor\s+(tweak|extension|modification)\b",
]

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

NEGATION_PREFIX = re.compile(
    r"\b(no|not|never|without|avoid|avoids|avoiding|forbid|forbids|cannot|can't|doesn't|does not|do not|don't)\b",
    re.I,
)


def _text(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, (list, dict)):
        return json.dumps(val, ensure_ascii=False)
    return str(val).strip()


def _num(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _normalize_direction(raw: Any) -> str:
    s = re.sub(r"\s+", " ", str(raw).strip().lower())
    return DIRECTION_MAP.get(s, s)


def _find_non_negated_matches(text: str, patterns: List[Tuple[str, str]]) -> List[str]:
    clauses = re.split(r"[.;:!?,\n]+|\b(?:but|however|whereas|while)\b", text, flags=re.I)
    hits: List[str] = []
    for pat, label in patterns:
        regex = re.compile(pat, re.I)
        for clause in clauses:
            match = regex.search(clause)
            if not match:
                continue
            prefix = clause[: match.start()]
            if NEGATION_PREFIX.search(prefix):
                continue
            if label not in hits:
                hits.append(label)
            break
    return hits


def _check_resource_estimate(
    label: str,
    est: Any,
    user_resources: Optional[Dict[str, Any]],
    errors: List[str],
    warnings: List[str],
    is_stage_a: bool = False,
) -> None:
    if est is None:
        return
    if not isinstance(est, dict):
        errors.append(f"{label}.resource_estimate must be a JSON object.")
        return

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
            errors.append(f"{label}.resource_estimate.{fname} must be a non-negative number.")

    if req_apis is not None and not isinstance(req_apis, list):
        errors.append(f"{label}.resource_estimate.required_apis must be a list of API names.")
        req_apis = []

    if not isinstance(user_resources, dict):
        return

    gpu_count_raw = user_resources.get("gpu_count")
    gpu_count = int(gpu_count_raw) if type(gpu_count_raw) is int else None
    avail_vram = _num(user_resources.get("max_vram_gb"))
    gpu_hrs_budget = _num(user_resources.get("gpu_hours_budget"))
    disk_budget_gb = _num(user_resources.get("disk_budget_gb"))
    api_budget = _num(user_resources.get("api_budget_usd"))
    avail_apis_raw = user_resources.get("available_apis")
    avail_apis: Optional[Set[str]] = (
        {str(a).strip().upper() for a in avail_apis_raw if str(a).strip()}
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

    if req_apis and avail_apis is not None:
        missing = [str(a).strip().upper() for a in req_apis if str(a).strip().upper() not in avail_apis]
        if missing:
            errors.append(
                f"Missing API key(s) ({label}): requires {missing}, not listed in user_resources.available_apis."
            )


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
    user_resources = spec.get("user_resources")
    if user_resources is not None and not isinstance(user_resources, dict):
        errors.append("'user_resources' must be a JSON object containing researcher-stated resource limits.")
        user_resources = None

    # 0c. Optional iteration context (Rounds >= 2 from ml-result-iteration)
    falsified_names: Set[str] = set()
    iter_ctx = spec.get("iteration_context")
    if iter_ctx is not None:
        if not isinstance(iter_ctx, dict):
            errors.append("'iteration_context' must be a JSON object.")
        else:
            rnd = iter_ctx.get("round")
            if type(rnd) is not int or rnd < 2:
                errors.append(f"iteration_context.round={rnd!r}; expected integer >= 2 for post-result iterations.")
            outcome = _text(iter_ctx.get("observed_outcome")).lower()
            if outcome not in VALID_ITERATION_OUTCOMES:
                errors.append(
                    f"iteration_context.observed_outcome='{outcome}' invalid; expected one of {sorted(VALID_ITERATION_OUTCOMES)}."
                )
            if not _text(iter_ctx.get("key_lesson")):
                errors.append("iteration_context.key_lesson is missing or empty; state what the previous round proved or ruled out.")
            f_list = iter_ctx.get("falsified_hypotheses", [])
            if not isinstance(f_list, list):
                errors.append("iteration_context.falsified_hypotheses must be a list of strings.")
            else:
                falsified_names = {re.sub(r"\s+", " ", str(x).strip().lower()) for x in f_list if str(x).strip()}

    # 1. Validate hypotheses, Spotlight/Oral caliber, and Same-Test Prediction Matrix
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

            for idx, h in enumerate(hypotheses, start=1):
                if not isinstance(h, dict):
                    errors.append(f"hypotheses[{idx - 1}]: expected JSON object, got {type(h).__name__}.")
                    continue
                hid = _text(h.get("id")) or f"H{idx}"
                name = _text(h.get("name"))
                mech = _text(h.get("mechanism"))
                preds = h.get("predictions")
                is_mundane = h.get("is_mundane_baseline") is True

                if is_mundane:
                    has_mundane = True
                if not mech:
                    errors.append(f"{hid}: missing mechanistic explanation ('mechanism').")

                if not is_mundane and name:
                    norm_name = re.sub(r"\s+", " ", name.lower())
                    if norm_name in falsified_names:
                        errors.append(
                            f"{hid}: repeats previously falsified hypothesis '{name}' from iteration_context.falsified_hypotheses."
                        )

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

                    pitch = _text(h.get("sac_significance_pitch"))
                    if not pitch:
                        if track == "main_spotlight_oral":
                            errors.append(
                                f"{hid}: missing 'sac_significance_pitch' required for main_spotlight_oral caliber (1-sentence pitch of why an SAC would champion this beyond a narrow sub-niche)."
                            )
                        else:
                            warnings.append(
                                f"{hid}: missing 'sac_significance_pitch' explaining why this deserves a Workshop Oral."
                            )
                    else:
                        for ipat in INCREMENTAL_PITCH_PATTERNS:
                            if re.search(ipat, pitch, re.I):
                                warnings.append(
                                    f"{hid}: sac_significance_pitch sounds incremental/poster-ceiling ({ipat}); elevate framing or pivot archetype."
                                )
                                break

                if not isinstance(preds, dict) or not preds:
                    errors.append(
                        f"{hid}: missing 'predictions' dict mapping shared test names to directional outcomes."
                    )
                else:
                    norm_preds = {
                        str(k).strip().lower(): _normalize_direction(v)
                        for k, v in preds.items()
                        if str(k).strip()
                    }
                    if not norm_preds:
                        errors.append(f"{hid}: 'predictions' has no non-empty test keys.")
                    else:
                        all_test_keys.update(norm_preds.keys())
                        valid_hyps.append((hid, h, norm_preds))

                for pat in METAPHOR_SMELL_PATTERNS:
                    if re.search(pat, name, re.I):
                        warnings.append(
                            f"{hid}: title '{name}' matches metaphor-heavy pattern ({pat}); verify it is not surface-only hype."
                        )

                _check_resource_estimate(hid, h.get("resource_estimate"), user_resources, errors, warnings)

            if valid_hyps and not has_mundane:
                warnings.append(
                    "No hypothesis marked is_mundane_baseline=true; include a simpler/confounder explanation."
                )

            if len(valid_hyps) >= 2:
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

    # 2. Validate Stage A ('first_experiment') test design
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
                    for pat in PLACEHOLDER_PATTERNS:
                        if re.search(pat, val, re.I):
                            errors.append(
                                f"first_experiment.{field} contains placeholder token matching {pat}."
                            )

            deterministic_eval = exp.get("deterministic_eval") is True
            seeds = exp.get("num_seeds")
            is_valid_int = type(seeds) is int and seeds >= 1
            if not is_valid_int:
                warnings.append(
                    f"first_experiment.num_seeds={seeds!r}; specify a positive integer seed count."
                )
            elif seeds < 3 and not deterministic_eval:
                warnings.append(
                    f"first_experiment.num_seeds={seeds}; recommend >= 3 seeds (or set deterministic_eval=true with bootstrap CI)."
                )

            falsif = _text(exp.get("falsification_criterion"))
            if falsif and not re.search(
                r"\d|%|<|>|<=|>=|±|\+/-|p\s*<|drop|worse|no gain|fail(s)? to", falsif, re.I
            ):
                warnings.append(
                    "first_experiment.falsification_criterion lacks a concrete numerical or directional threshold."
                )

            if "resource_estimate" not in exp and isinstance(user_resources, dict):
                warnings.append(
                    "first_experiment.resource_estimate missing while user_resources was supplied; add min_vram_gb, gpu_hours, disk_gb, api_cost_usd, and required_apis."
                )
            _check_resource_estimate(
                "first_experiment", exp.get("resource_estimate"), user_resources, errors, warnings, is_stage_a=True
            )

        # 2b. Stage B Spotlight/Oral escalation plan for main_spotlight_oral
        stage_b = spec.get("stage_b_spotlight_plan")
        if track == "main_spotlight_oral":
            if not isinstance(stage_b, dict):
                warnings.append(
                    "main_spotlight_oral spec is missing 'stage_b_spotlight_plan' (generalization axes, ablations, and failure boundary unlocked if Stage A passes)."
                )
            else:
                for bf in ("generalization_axes", "key_ablations", "failure_boundary_test"):
                    if not _text(stage_b.get(bf)):
                        warnings.append(f"stage_b_spotlight_plan.{bf} is empty; define it before full-scale testing.")
                _check_resource_estimate(
                    "stage_b_spotlight_plan", stage_b.get("resource_estimate"), user_resources, errors, warnings
                )
        elif isinstance(stage_b, dict):
            _check_resource_estimate(
                "stage_b_spotlight_plan", stage_b.get("resource_estimate"), user_resources, errors, warnings
            )

    # 3. Black-box vs. white-box access consistency
    access = _text(spec.get("model_access")).lower()
    inferred_blackbox = (
        not access
        and isinstance(user_resources, dict)
        and user_resources.get("gpu_count") == 0
        and isinstance(user_resources.get("available_apis"), list)
        and len(user_resources.get("available_apis")) > 0
    )
    if access in ("black-box", "black_box", "api", "api-only", "closed") or inferred_blackbox:
        access_label = access or "inferred:gpu_count=0+APIs"
        scoped_chunks: List[str] = []
        if has_hypotheses and isinstance(spec["hypotheses"], list):
            for h in spec["hypotheses"]:
                if isinstance(h, dict):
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
        corpus = "\n".join(c for c in scoped_chunks if c)

        hard_hits = _find_non_negated_matches(corpus, WHITE_BOX_HARD_PATTERNS)
        if hard_hits:
            errors.append(
                f"Model-access contradiction: model_access='{access_label}' (black-box) but hypothesis/test "
                f"references white-box operations: {hard_hits}."
            )
        soft_hits = _find_non_negated_matches(corpus, WHITE_BOX_SOFT_PATTERNS)
        if soft_hits and not re.search(r"\bopen[\s-]?(source|weight|weights)\b", corpus, re.I):
            warnings.append(
                f"Potential black-box API limit: model_access='{access_label}' mentions {soft_hits}."
            )

    # 4. Grounding check
    if _text(spec.get("grounding_mode")).lower() == "abstract_only":
        warnings.append(
            "grounding_mode='abstract_only': inspect full-text experiment tables/limitations of top papers before committing."
        )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a Spotlight/Oral empirical ML hypothesis, user_resources, and iteration spec JSON."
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
