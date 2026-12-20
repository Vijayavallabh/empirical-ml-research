#!/usr/bin/env python3
"""Deterministic auditor for empirical ML experiment logs (TSV, CSV, or JSON).

Supports Karpathy-style results.tsv (commit, val_bpb, memory_gb, status, description)
and general multi-seed experiment tables (condition, seed, metric, guardrail).
Checks:
- Baseline row presence and kept/discarded/crash breakdown.
- Multi-seed sample sizes, mean +/- std, and whether best condition beats baseline
  beyond 1 std (guards against RE-Bench-style single-seed noise overfitting).
- Potential metric anomalies (NaN, 0.0 on kept rows, missing guardrail regressions).
"""

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_rows(path: Path) -> List[Dict[str, Any]]:
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8")
    if suffix == ".json":
        data = json.loads(text)
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and "runs" in data and isinstance(data["runs"], list):
            return data["runs"]
        raise ValueError("JSON input must be a list of run objects or {'runs': [...]}.")
    delimiter = "\t" if suffix == ".tsv" else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    return list(reader)


def to_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        f = float(val)
        return None if math.isnan(f) or math.isinf(f) else f
    except (TypeError, ValueError):
        return None


def audit_rows(
    rows: List[Dict[str, Any]],
    metric_col: str,
    direction: str,
    group_col: str = "condition",
    status_col: str = "status",
    baseline_label: str = "baseline",
    guardrail_col: Optional[str] = None,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    if not rows:
        return {"errors": ["Log file contains zero data rows."], "warnings": [], "summary": {}}

    cols = list(rows[0].keys())
    if metric_col not in cols:
        return {
            "errors": [f"Metric column '{metric_col}' not found. Available columns: {cols}"],
            "warnings": [],
            "summary": {},
        }

    # Detect grouping column (fallback to description for results.tsv)
    active_group_col = group_col if group_col in cols else ("description" if "description" in cols else None)
    status_counts: Dict[str, int] = defaultdict(int)
    grouped: Dict[str, List[float]] = defaultdict(list)
    guardrail_grouped: Dict[str, List[float]] = defaultdict(list)
    baseline_vals: List[float] = []

    for idx, row in enumerate(rows, start=1):
        status = str(row.get(status_col, "ok")).strip().lower() if status_col in row else "ok"
        status_counts[status] += 1
        val = to_float(row.get(metric_col))

        if status in ("crash", "failed", "error"):
            continue
        if val is None:
            errors.append(f"Row {idx}: non-numeric or NaN value for '{metric_col}' on non-crash row.")
            continue
        if status == "keep" and val == 0.0 and "bpb" in metric_col.lower():
            errors.append(f"Row {idx}: status='keep' with {metric_col}=0.0 (likely unlogged crash sentinel).")
            continue

        label = str(row.get(active_group_col, f"run_{idx}")).strip() if active_group_col else f"run_{idx}"
        grouped[label].append(val)
        if baseline_label.lower() in label.lower():
            baseline_vals.append(val)

        if guardrail_col and guardrail_col in row:
            gv = to_float(row.get(guardrail_col))
            if gv is not None:
                guardrail_grouped[label].append(gv)

    if not baseline_vals:
        errors.append(
            f"No baseline row matching '{baseline_label}' found; always run and log the unmodified baseline first."
        )

    summary: Dict[str, Dict[str, Any]] = {}
    for label, vals in grouped.items():
        mean_v = statistics.mean(vals)
        std_v = statistics.stdev(vals) if len(vals) >= 2 else None
        summary[label] = {
            "n": len(vals),
            "mean": round(mean_v, 6),
            "std": round(std_v, 6) if std_v is not None else None,
        }
        if len(vals) < 3:
            warnings.append(
                f"Condition '{label}' has only n={len(vals)} run(s); rerun >= 3 seeds before claiming a robust gain."
            )

    # Identify best condition and compare against baseline
    best_label = None
    best_mean = None
    if summary:
        if direction == "lower":
            best_label = min(summary, key=lambda k: summary[k]["mean"])
        else:
            best_label = max(summary, key=lambda k: summary[k]["mean"])
        best_mean = summary[best_label]["mean"]

    if baseline_vals and best_label is not None:
        base_mean = statistics.mean(baseline_vals)
        base_std = statistics.stdev(baseline_vals) if len(baseline_vals) >= 2 else 0.0
        best_std = summary[best_label]["std"] or 0.0
        delta = (base_mean - best_mean) if direction == "lower" else (best_mean - base_mean)
        rel_pct = (delta / abs(base_mean) * 100.0) if base_mean != 0 else 0.0
        combined_std = math.sqrt(base_std ** 2 + best_std ** 2)

        if delta <= 0:
            warnings.append(
                f"No condition improved over baseline ({base_mean:.6f}); treat as NULL/NEGATIVE result."
            )
        else:
            if combined_std > 0 and delta < combined_std:
                warnings.append(
                    f"Best condition '{best_label}' improves by {delta:.6f} ({rel_pct:.2f}%), "
                    f"which is smaller than combined seed std ({combined_std:.6f}) — high noise-overfitting risk."
                )
            elif rel_pct < 0.5:
                warnings.append(
                    f"Best condition '{best_label}' gain is small ({rel_pct:.2f}% relative); "
                    f"apply simplicity criterion before keeping added complexity."
                )

    return {
        "errors": errors,
        "warnings": warnings,
        "status_counts": dict(status_counts),
        "best_condition": best_label,
        "best_mean": best_mean,
        "baseline_mean": round(statistics.mean(baseline_vals), 6) if baseline_vals else None,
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
    parser.add_argument("--baseline-label", default="baseline", help="Substring identifying baseline rows.")
    parser.add_argument("--guardrail-col", default=None, help="Optional guardrail metric column name.")
    parser.add_argument("--json", action="store_true", help="Output full report as JSON.")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    rows = load_rows(path)
    report = audit_rows(
        rows,
        metric_col=args.metric,
        direction=args.direction,
        group_col=args.group_col,
        status_col=args.status_col,
        baseline_label=args.baseline_label,
        guardrail_col=args.guardrail_col,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Audit Report: {path} (metric={args.metric}, {args.direction} is better)")
        print(f"Statuses: {report['status_counts']}")
        print(f"Baseline mean: {report['baseline_mean']} | Best: {report['best_condition']} ({report['best_mean']})")
        print("Conditions:")
        for cond, stats in report["summary"].items():
            std_s = f" +/- {stats['std']}" if stats["std"] is not None else " (single run)"
            print(f"  - {cond}: {stats['mean']}{std_s} [n={stats['n']}]")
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
