#!/usr/bin/env python3
"""Deterministic validator for empirical ML hypothesis and Turn 6 experiment specs (JSON).

Checks:
1. Non-empty top-level structure (must provide 'hypotheses' and/or 'first_experiment').
2. Same-Test Prediction Rule:
   - All hypotheses must evaluate a shared set of test keys.
   - Directional synonyms (up/increase/+, down/decrease/-, flat/null/0) are normalized
     before checking for identical prediction vectors.
3. Turn 6 pre-registration completeness (matched baseline, guardrail, Popperian
   implication check, numerical falsification criterion, null-result plan, no placeholders).
4. Black-box vs. white-box access consistency scoped to method/experiment fields
   with clause-level negation handling.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

# White-box operations incompatible with closed/black-box API-only access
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

# Soft warning patterns under black-box access (may be feasible if API exposes logprobs or open model is specified)
WHITE_BOX_SOFT_PATTERNS = [
    (r"\blogits?\b|\blogprobs?\b", "logits/logprobs (verify API exposes top_logprobs)"),
    (r"\bfine[\s-]?tun(e|ing)\b", "fine-tuning (verify API fine-tuning endpoint or open-weights model)"),
]

# Pure metaphor-salad terms (excludes legitimate ML subfields such as neuro-symbolic or quantum ML)
METAPHOR_SMELL_PATTERNS = [
    r"\bconstellation\b",
    r"\bholographic\b",
    r"\bmirage\b",
    r"\bfog injection\b",
    r"\bdiffraction\b",
    r"\bfractal\b",
    r"\bresonance\b",
]

# Explicit placeholder markers (does NOT flag legitimate ellipses like "1, 2, ..., L")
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


def _normalize_direction(raw: Any) -> str:
    s = re.sub(r"\s+", " ", str(raw).strip().lower())
    return DIRECTION_MAP.get(s, s)


def _find_non_negated_matches(text: str, patterns: List[Tuple[str, str]]) -> List[str]:
    """Split text into clauses on punctuation/conjunctions so negation only scopes locally."""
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

    # 1. Validate hypotheses and Same-Test Prediction Matrix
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

                if h.get("is_mundane_baseline") is True:
                    has_mundane = True
                if not mech:
                    errors.append(f"{hid}: missing mechanistic explanation ('mechanism').")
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
                            f"{hid}: title '{name}' matches metaphor-heavy pattern ({pat}); verify it is not surface-only novelty."
                        )

            if valid_hyps and not has_mundane:
                warnings.append(
                    "No hypothesis marked is_mundane_baseline=true; include a simpler/confounder explanation."
                )

            # Check shared test-key coverage & pairwise Same-Test Prediction Rule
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

    # 2. Validate Turn 6 first_experiment pre-registration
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

            if exp.get("eval_harness_readonly") is not True:
                warnings.append(
                    "first_experiment.eval_harness_readonly is not true; lock evaluation scripts as read-only before coding."
                )

            falsif = _text(exp.get("falsification_criterion"))
            if falsif and not re.search(
                r"\d|%|<|>|<=|>=|±|\+/-|p\s*<|drop|worse|no gain|fail(s)? to", falsif, re.I
            ):
                warnings.append(
                    "first_experiment.falsification_criterion lacks a concrete numerical or directional threshold."
                )

    # 3. Black-box vs. white-box access consistency (scoped to execution/intervention fields only)
    access = _text(spec.get("model_access")).lower()
    if access in ("black-box", "black_box", "api", "api-only", "closed"):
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
                f"Model-access contradiction: model_access='{access}' (black-box) but method/experiment "
                f"references white-box operations: {hard_hits}."
            )
        soft_hits = _find_non_negated_matches(corpus, WHITE_BOX_SOFT_PATTERNS)
        if soft_hits and not re.search(r"\bopen[\s-]?(source|weight|weights)\b", corpus, re.I):
            warnings.append(
                f"Potential black-box API limit: model_access='{access}' mentions {soft_hits}."
            )

    # 4. Grounding check
    if _text(spec.get("grounding_mode")).lower() == "abstract_only":
        warnings.append(
            "grounding_mode='abstract_only': inspect full-text experiment tables/limitations of top seed papers before committing."
        )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an empirical ML hypothesis and Turn 6 experiment spec JSON."
    )
    parser.add_argument("--input", required=True, help="Path to hypothesis/experiment spec JSON file.")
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
