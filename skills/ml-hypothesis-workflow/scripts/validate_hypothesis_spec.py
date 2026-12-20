#!/usr/bin/env python3
"""Deterministic validator for empirical ML hypothesis and first-experiment specs.

Checks a JSON spec against core empirical rigor rules:
1. Same-Test Prediction Rule (flags hypotheses with identical prediction vectors).
2. Turn 6 pre-registration completeness (baseline parity, guardrail metric,
   Popperian implication check, falsification criterion, null-result plan).
3. Black-box vs. white-box access contradictions.
4. Placeholder / vague metric / buzzword-title smell checks.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

WHITE_BOX_PATTERNS = [
    r"\bgradient(s)?\b",
    r"\bbackprop(agation)?\b",
    r"\bloss function\b",
    r"\bfine[\s-]?tun(e|ing)\b",
    r"\bmonte carlo dropout\b",
    r"\bmodel weights?\b",
    r"\binternal activations?\b",
    r"\binfluence functions?\b",
    r"\bhidden states?\b",
    r"\blogits?\b",
]

BUZZWORD_PATTERNS = [
    r"\bconstellation\b",
    r"\bholographic\b",
    r"\bfractal\b",
    r"\bmirage\b",
    r"\bquantum\b",
    r"\bresonance\b",
    r"\bfog injection\b",
    r"\bdiffraction\b",
    r"\bneuro[\s-]?symbolic\b",
]

PLACEHOLDER_PATTERNS = [
    r"\bTBD\b",
    r"\bTODO\b",
    r"\[INSERT",
    r"\[PLACEHOLDER",
    r"\.\.\.",
]


def _text(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, (list, dict)):
        return json.dumps(val, ensure_ascii=False)
    return str(val).strip()


def validate_spec(spec: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    # 1. Check hypotheses and Same-Test Prediction Matrix
    hypotheses = spec.get("hypotheses", [])
    if hypotheses:
        if len(hypotheses) < 2:
            warnings.append(
                "Fewer than 2 competing hypotheses provided; add at least one mundane/simpler alternative."
            )
        has_mundane = any(h.get("is_mundane_baseline") for h in hypotheses)
        if not has_mundane:
            warnings.append(
                "No hypothesis marked is_mundane_baseline=true; include a simpler/confounder explanation."
            )

        sig_map: Dict[Tuple[Tuple[str, str], ...], List[str]] = {}
        for idx, h in enumerate(hypotheses, start=1):
            hid = h.get("id") or f"H{idx}"
            name = _text(h.get("name"))
            mech = _text(h.get("mechanism"))
            preds = h.get("predictions", {})

            if not mech:
                errors.append(f"{hid}: missing mechanistic explanation ('mechanism').")
            if not isinstance(preds, dict) or not preds:
                errors.append(
                    f"{hid}: missing 'predictions' dict mapping shared test names to directional outcomes."
                )
            else:
                norm_sig = tuple(
                    sorted((str(k).strip().lower(), str(v).strip().lower()) for k, v in preds.items())
                )
                sig_map.setdefault(norm_sig, []).append(hid)

            for pat in BUZZWORD_PATTERNS:
                if re.search(pat, name, re.I):
                    warnings.append(
                        f"{hid}: title '{name}' matches metaphor/buzzword pattern ({pat}); verify it is not surface-only novelty."
                    )

        for sig, hids in sig_map.items():
            if len(hids) > 1:
                errors.append(
                    f"Same-Test Prediction Rule violation: {', '.join(hids)} predict identical outcomes "
                    f"({dict(sig)}). Merge as variants or add a discriminating test."
                )

    # 2. Check Turn 6 experiment pre-registration
    exp = spec.get("first_experiment")
    if exp is not None:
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
                for p in PLACEHOLDER_PATTERNS:
                    if re.search(p, val, re.I):
                        errors.append(f"first_experiment.{field} contains placeholder text matching {p}.")

        seeds = exp.get("num_seeds")
        if not isinstance(seeds, int) or seeds < 3:
            warnings.append(
                f"first_experiment.num_seeds={seeds!r}; recommend >= 3 seeds to guard against noisy-run overfitting (RE-Bench)."
            )

        if exp.get("eval_harness_readonly") is not True:
            warnings.append(
                "first_experiment.eval_harness_readonly is not true; lock evaluation scripts as read-only before coding."
            )

        falsif = _text(exp.get("falsification_criterion"))
        if falsif and not re.search(r"\d|%|<|>|<=|>=|±|\+/-|p\s*<|drop|worse|no gain", falsif, re.I):
            warnings.append(
                "first_experiment.falsification_criterion lacks a concrete numerical or directional threshold."
            )

    # 3. Black-box vs. white-box access consistency check
    access = _text(spec.get("model_access")).lower()
    if access in ("black-box", "black_box", "api", "api-only", "closed"):
        corpus = _text(spec.get("hypotheses")) + "\n" + _text(spec.get("first_experiment"))
        # Ignore explicit negations like "no gradient access"
        cleaned = re.sub(r"\b(no|without|avoid|cannot access|not require)\s+[\w\s-]{0,30}", "", corpus, flags=re.I)
        hits = [pat for pat in WHITE_BOX_PATTERNS if re.search(pat, cleaned, re.I)]
        if hits:
            errors.append(
                f"Model-access contradiction: model_access='{access}' (black-box) but spec references "
                f"white-box operations matching {hits}."
            )

    # 4. Grounding check
    if spec.get("grounding_mode") == "abstract_only":
        warnings.append(
            "grounding_mode='abstract_only': inspect full-text experiment tables/limitations of top seed papers before committing."
        )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an empirical ML hypothesis and Turn 6 experiment spec JSON."
    )
    parser.add_argument("--input", required=True, help="Path to hypothesis/experiment spec JSON file.")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON in {path}: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate_spec(spec)
    print(f"Validated: {path}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
