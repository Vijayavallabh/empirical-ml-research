#!/usr/bin/env python3
"""Deterministic auditor for empirical ML experiment logs (TSV, CSV, or JSON).

Supports Karpathy-style results.tsv (commit, val_bpb, memory_gb, status, description)
and general multi-seed experiment tables (condition, seed, metric, guardrail).

Checks:
- Strict header/file parsing (UTF-8 BOM, blank lines, whitespace, malformed JSON).
- Excludes crashed and discarded runs from winning candidates (unless --include-discarded).
- Exact baseline matching (or is_baseline column / opt-in --baseline-regex) so treatments
  like "baseline + warmup" never contaminate baseline statistics.
- Multi-seed uncertainty via Standard Error of the Difference (SE_diff = sqrt(s1^2/n1 + s2^2/n2))
  and approximate Welch t-statistic.
- Active guardrail regression detection when --guardrail-col and --guardrail-direction are set.
"""

import argparse
import csv
import json
import math
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

EXCLUDED_ERROR_STATUSES = {"crash", "crashed", "failed", "fail", "error", "timeout", "oom"}
EXCLUDED_DISCARD_STATUSES = {"discard", "discarded", "revert", "reverted", "skip", "skipped"}
POSITIVE_ONLY_METRIC_HINTS = ("bpb", "loss", "ppl", "perplexity", "nll", "rmse", "mse")


def load_rows(path: Path) -> List[Dict[str, Any]]:
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8-sig")
    if suffix == ".json":
        data = json.loads(text)
        if isinstance(data, list):
            raw_rows = data
        elif isinstance(data, dict) and isinstance(data.get("runs"), list):
            raw_rows = data["runs"]
        else:
            raise ValueError("JSON input must be a list of run objects or {'runs': [...]}.")
        rows: List[Dict[str, Any]] = []
        for idx, item in enumerate(raw_rows, start=1):
            if not isinstance(item, dict):
                raise ValueError(f"JSON row {idx} is not an object (got {type(item).__name__}).")
            rows.append({str(k).strip(): v for k, v in item.items()})
        return rows

    delimiter = "\t" if suffix == ".tsv" else ","
    non_empty_lines = [ln for ln in text.splitlines() if ln.strip()]
    if not non_empty_lines:
        return []
    reader = csv.DictReader(non_empty_lines, delimiter=delimiter)
    if not reader.fieldnames:
        return []
    clean_rows: List[Dict[str, Any]] = []
    for row in reader:
        cleaned = {(k.strip() if k is not None else ""): (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
        if any(v not in (None, "") for v in cleaned.values()):
            clean_rows.append(cleaned)
    return clean_rows


def to_float(val: Any) -> Optional[float]:
    if val is None or val == "" or isinstance(val, bool):
        return None
    try:
        f = float(val)
        return None if math.isnan(f) or math.isinf(f) else f
    except (TypeError, ValueError):
        return None


def _is_truthy(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("true", "1", "yes", "y")


def audit_rows(
    rows: List[Dict[str, Any]],
    metric_col: str,
    direction: str,
    group_col: str = "condition",
    status_col: str = "status",
    baseline_label: str = "baseline",
    baseline_regex: Optional[str] = None,
    guardrail_col: Optional[str] = None,
    guardrail_direction: Optional[str] = None,
    guardrail_max_regression_pct: float = 0.0,
    include_discarded: bool = False,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    if not rows:
        return {
            "errors": ["Log file contains zero data rows."],
            "warnings": [],
            "status_counts": {},
            "best_condition": None,
            "best_mean": None,
            "baseline_mean": None,
            "summary": {},
            "guardrail_means": {},
        }

    cols = list(dict.fromkeys(k for r in rows for k in r.keys()))
    if metric_col not in cols:
        return {
            "errors": [f"Metric column '{metric_col}' not found. Available columns: {cols}"],
            "warnings": [],
            "status_counts": {},
            "best_condition": None,
            "best_mean": None,
            "baseline_mean": None,
            "summary": {},
            "guardrail_means": {},
        }

    if guardrail_col and guardrail_col not in cols:
        errors.append(
            f"Guardrail column '{guardrail_col}' not found. Available columns: {cols}"
        )
    if guardrail_col and not guardrail_direction:
        warnings.append(
            f"--guardrail-col '{guardrail_col}' provided without --guardrail-direction (lower|higher); regression check skipped."
        )

    active_group_col = group_col if group_col in cols else ("description" if "description" in cols else None)
    has_is_baseline_col = "is_baseline" in cols
    base_pattern = re.compile(baseline_regex, re.I) if baseline_regex else None

    status_counts: Dict[str, int] = defaultdict(int)
    grouped: Dict[str, List[float]] = defaultdict(list)
    guardrail_grouped: Dict[str, List[float]] = defaultdict(list)
    baseline_labels_seen: set = set()
    baseline_vals: List[float] = []
    baseline_guardrail_vals: List[float] = []

    metric_l = metric_col.lower()
    positive_metric = any(tok in metric_l for tok in POSITIVE_ONLY_METRIC_HINTS) and not any(
        ex in metric_l for ex in ("delta", "diff", "gain", "change")
    )

    for idx, row in enumerate(rows, start=1):
        status = str(row.get(status_col, "ok")).strip().lower() if status_col in row and row.get(status_col) not in (None, "") else "ok"
        status_counts[status] += 1

        if status in EXCLUDED_ERROR_STATUSES:
            continue
        if not include_discarded and status in EXCLUDED_DISCARD_STATUSES:
            continue

        val = to_float(row.get(metric_col))
        if val is None:
            errors.append(f"Row {idx}: non-numeric or NaN value for '{metric_col}' on active row (status='{status}').")
            continue
        if positive_metric and val <= 0.0:
            errors.append(
                f"Row {idx}: status='{status}' has {metric_col}={val} (likely unlogged crash sentinel for strictly positive metric)."
            )
            continue

        label = str(row.get(active_group_col, f"run_{idx}")).strip() if active_group_col else f"run_{idx}"
        if not label:
            label = f"run_{idx}"
        grouped[label].append(val)

        if has_is_baseline_col:
            is_base = _is_truthy(row.get("is_baseline"))
        elif base_pattern is not None:
            is_base = bool(base_pattern.search(label))
        else:
            is_base = label.lower() == baseline_label.lower()

        if is_base:
            baseline_vals.append(val)
            baseline_labels_seen.add(label)

        if guardrail_col and guardrail_col in cols:
            gv = to_float(row.get(guardrail_col))
            if gv is None:
                warnings.append(f"Row {idx}: missing or non-numeric guardrail '{guardrail_col}' for '{label}'.")
            else:
                guardrail_grouped[label].append(gv)
                if is_base:
                    baseline_guardrail_vals.append(gv)

    if not baseline_vals:
        errors.append(
            f"No baseline row matching '{baseline_label}' found (exact label match, or set is_baseline=true / --baseline-regex). "
            "Always run and log the unmodified baseline first."
        )

    summary: Dict[str, Dict[str, Any]] = {}
    for label, vals in grouped.items():
        mean_v = statistics.mean(vals)
        std_v = statistics.stdev(vals) if len(vals) >= 2 else None
        summary[label] = {
            "n": len(vals),
            "mean": round(mean_v, 6),
            "std": round(std_v, 6) if std_v is not None else None,
            "is_baseline": label in baseline_labels_seen,
        }
        if len(vals) < 3:
            warnings.append(
                f"Condition '{label}' has only n={len(vals)} active run(s); rerun >= 3 seeds before claiming a robust gain."
            )

    # Identify best non-baseline treatment condition (or overall best if only baseline exists)
    treatment_keys = [k for k in summary if k not in baseline_labels_seen]
    compare_keys = treatment_keys if treatment_keys else list(summary.keys())
    best_label: Optional[str] = None
    best_mean: Optional[float] = None
    if compare_keys:
        if direction == "lower":
            best_label = min(compare_keys, key=lambda k: summary[k]["mean"])
        else:
            best_label = max(compare_keys, key=lambda k: summary[k]["mean"])
        best_mean = summary[best_label]["mean"]

    welch_t: Optional[float] = None
    se_diff: Optional[float] = None

    if baseline_vals and best_label is not None:
        if not treatment_keys:
            warnings.append("Only baseline rows were active; no treatment condition to compare.")
        else:
            base_mean = statistics.mean(baseline_vals)
            base_n = len(baseline_vals)
            best_vals = grouped[best_label]
            best_n = len(best_vals)
            best_mean_raw = statistics.mean(best_vals)
            delta = (base_mean - best_mean_raw) if direction == "lower" else (best_mean_raw - base_mean)
            rel_pct = (delta / abs(base_mean) * 100.0) if base_mean != 0 else 0.0

            if delta <= 0:
                warnings.append(
                    f"No active treatment improved over baseline ({base_mean:.6f}); best treatment "
                    f"'{best_label}' achieved {best_mean:.6f} — treat as NULL/NEGATIVE result."
                )
            else:
                if base_n >= 2 and best_n >= 2:
                    s_base = statistics.stdev(baseline_vals)
                    s_best = statistics.stdev(best_vals)
                    se_diff = math.sqrt((s_base ** 2) / base_n + (s_best ** 2) / best_n)
                    if se_diff > 0:
                        welch_t = delta / se_diff
                        if welch_t < 1.96:
                            warnings.append(
                                f"Best treatment '{best_label}' improves by {delta:.6f} ({rel_pct:.2f}%), "
                                f"but Welch t={welch_t:.2f} (SE_diff={se_diff:.6f}) is below ~1.96 — high noise-overfitting risk."
                            )
                elif base_n < 2 or best_n < 2:
                    warnings.append(
                        f"Cannot compute two-sample SE_diff for '{best_label}' (baseline n={base_n}, treatment n={best_n}); "
                        "rerun both baseline and treatment across >= 3 seeds."
                    )

                if rel_pct < 0.5:
                    warnings.append(
                        f"Best treatment '{best_label}' gain is small ({rel_pct:.2f}% relative); "
                        "apply simplicity criterion before keeping added complexity."
                    )

            # Guardrail regression check
            if guardrail_col and guardrail_direction and baseline_guardrail_vals and best_label in guardrail_grouped:
                g_base = statistics.mean(baseline_guardrail_vals)
                g_best = statistics.mean(guardrail_grouped[best_label])
                g_reg = (g_best - g_base) if guardrail_direction == "lower" else (g_base - g_best)
                g_reg_pct = (g_reg / abs(g_base) * 100.0) if g_base != 0 else (100.0 if g_reg > 0 else 0.0)
                if g_reg > 0 and g_reg_pct > guardrail_max_regression_pct:
                    warnings.append(
                        f"Guardrail regression on '{guardrail_col}': '{best_label}' degraded from baseline "
                        f"{g_base:.6f} to {g_best:.6f} ({g_reg_pct:.2f}% worse; tolerance {guardrail_max_regression_pct:.2f}%)."
                    )

    return {
        "errors": errors,
        "warnings": warnings,
        "status_counts": dict(status_counts),
        "best_condition": best_label,
        "best_mean": best_mean,
        "baseline_mean": round(statistics.mean(baseline_vals), 6) if baseline_vals else None,
        "se_diff": round(se_diff, 6) if se_diff is not None else None,
        "welch_t": round(welch_t, 3) if welch_t is not None else None,
        "summary": summary,
        "guardrail_means": {
            k: round(statistics.mean(v), 6) for k, v in guardrail_grouped.items() if v
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit ML experiment results TSV/CSV/JSON logs.")
    parser.add_argument("--input", required=True, help="Path to results.tsv, results.csv, or results.json.")
    parser.add_argument("--metric", required=True, help="Primary metric column name (e.g. val_bpb, accuracy).")
    parser.add_argument("--direction", choices=["lower", "higher"], required=True, help="Whether lower or higher metric is better.")
    parser.add_argument("--group-col", default="condition", help="Grouping column name (falls back to 'description').")
    parser.add_argument("--status-col", default="status", help="Status column name (default: status).")
    parser.add_argument("--baseline-label", default="baseline", help="Exact case-insensitive baseline label.")
    parser.add_argument("--baseline-regex", default=None, help="Optional regex for matching baseline labels.")
    parser.add_argument("--guardrail-col", default=None, help="Optional guardrail metric column name.")
    parser.add_argument("--guardrail-direction", choices=["lower", "higher"], default=None, help="Better direction for guardrail metric.")
    parser.add_argument("--guardrail-max-regression", type=float, default=0.0, help="Allowed guardrail regression percent before warning (default: 0.0).")
    parser.add_argument("--include-discarded", action="store_true", help="Include status='discard' rows in candidate comparison.")
    parser.add_argument("--json", action="store_true", help="Output full report as JSON.")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    try:
        rows = load_rows(path)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: failed to parse {path}: {exc}", file=sys.stderr)
        return 2

    report = audit_rows(
        rows,
        metric_col=args.metric,
        direction=args.direction,
        group_col=args.group_col,
        status_col=args.status_col,
        baseline_label=args.baseline_label,
        baseline_regex=args.baseline_regex,
        guardrail_col=args.guardrail_col,
        guardrail_direction=args.guardrail_direction,
        guardrail_max_regression_pct=args.guardrail_max_regression,
        include_discarded=args.include_discarded,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Audit Report: {path} (metric={args.metric}, {args.direction} is better)")
        print(f"Statuses: {report['status_counts']}")
        print(f"Baseline mean: {report['baseline_mean']} | Best: {report['best_condition']} ({report['best_mean']})")
        if report["welch_t"] is not None:
            print(f"Welch t: {report['welch_t']} (SE_diff={report['se_diff']})")
        print("Active Conditions:")
        for cond, stats in report["summary"].items():
            std_s = f" +/- {stats['std']}" if stats["std"] is not None else " (single run)"
            tag = " [baseline]" if stats["is_baseline"] else ""
            print(f"  - {cond}{tag}: {stats['mean']}{std_s} [n={stats['n']}]")
        if report["guardrail_means"]:
            print(f"Guardrail means ({args.guardrail_col}): {report['guardrail_means']}")
        print(f"Errors: {len(report['errors'])} | Warnings: {len(report['warnings'])}")
        for e in report["errors"]:
            print(f"  [ERROR] {e}")
        for w in report["warnings"]:
            print(f"  [WARN]  {w}")

    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
