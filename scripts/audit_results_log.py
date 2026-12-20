#!/usr/bin/env python3
"""Deterministic auditor for empirical ML & AI-agent experiment logs (TSV, CSV, or JSON).

Built to feed `ml-result-iteration` with statistically sound per-condition evidence:
- Strict parsing (UTF-8 BOM, blank lines, header whitespace, heterogeneous/malformed JSON).
- Excludes crashed and discarded runs from active comparisons (unless --include-discarded).
- Exact baseline matching (or authoritative is_baseline column / opt-in --baseline-regex).
- Computes delta vs. baseline, relative %, two-sample SE_diff, and Welch t for EVERY active
  treatment condition so post-result iteration can learn from partial wins and failed controls.
- Active guardrail regression detection (--guardrail-col, --guardrail-direction, --guardrail-max-regression).
- Compute / API cost tracking (--cost-col, --cost-budget): sums total spend across ALL rows
  (including crashed/discarded runs) and checks baseline-vs-treatment spend parity.
- Emits an explicit `iteration_branch` classification for next-round hypothesis generation.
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
    cost_col: Optional[str] = None,
    cost_budget: Optional[float] = None,
    include_discarded: bool = False,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    empty_resp = {
        "errors": [],
        "warnings": [],
        "status_counts": {},
        "best_condition": None,
        "best_mean": None,
        "baseline_mean": None,
        "se_diff": None,
        "welch_t": None,
        "total_cost": None,
        "cost_means": {},
        "iteration_branch": "BLOCKED_AUDIT_ERRORS",
        "summary": {},
        "guardrail_means": {},
    }

    if not rows:
        empty_resp["errors"] = ["Log file contains zero data rows."]
        return empty_resp

    cols = list(dict.fromkeys(k for r in rows for k in r.keys()))
    if metric_col not in cols:
        empty_resp["errors"] = [f"Metric column '{metric_col}' not found. Available columns: {cols}"]
        return empty_resp

    if guardrail_col and guardrail_col not in cols:
        errors.append(f"Guardrail column '{guardrail_col}' not found. Available columns: {cols}")
    if guardrail_col and not guardrail_direction:
        warnings.append(
            f"--guardrail-col '{guardrail_col}' provided without --guardrail-direction (lower|higher); regression check skipped."
        )
    if cost_col and cost_col not in cols:
        errors.append(f"Cost column '{cost_col}' not found. Available columns: {cols}")

    active_group_col = group_col if group_col in cols else ("description" if "description" in cols else None)
    has_is_baseline_col = "is_baseline" in cols
    base_pattern = re.compile(baseline_regex, re.I) if baseline_regex else None

    status_counts: Dict[str, int] = defaultdict(int)
    grouped: Dict[str, List[float]] = defaultdict(list)
    guardrail_grouped: Dict[str, List[float]] = defaultdict(list)
    cost_grouped: Dict[str, List[float]] = defaultdict(list)
    baseline_labels_seen: set = set()
    baseline_vals: List[float] = []
    baseline_guardrail_vals: List[float] = []
    baseline_cost_vals: List[float] = []
    total_cost_acc: float = 0.0
    cost_entries_seen = 0

    metric_l = metric_col.lower()
    positive_metric = any(tok in metric_l for tok in POSITIVE_ONLY_METRIC_HINTS) and not any(
        ex in metric_l for ex in ("delta", "diff", "gain", "change")
    )

    for idx, row in enumerate(rows, start=1):
        status = str(row.get(status_col, "ok")).strip().lower() if status_col in row and row.get(status_col) not in (None, "") else "ok"
        status_counts[status] += 1

        cv: Optional[float] = None
        if cost_col and cost_col in cols:
            cv = to_float(row.get(cost_col))
            if cv is not None:
                if cv < 0:
                    errors.append(f"Row {idx}: negative cost value {cv} in '{cost_col}'.")
                else:
                    total_cost_acc += cv
                    cost_entries_seen += 1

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

        if cost_col and cost_col in cols and cv is not None and cv >= 0:
            cost_grouped[label].append(cv)
            if is_base:
                baseline_cost_vals.append(cv)

    if not baseline_vals:
        errors.append(
            f"No baseline row matching '{baseline_label}' found (exact label match, or set is_baseline=true / --baseline-regex). "
            "Include baseline runs in the log for fair comparison."
        )

    total_cost: Optional[float] = round(total_cost_acc, 6) if cost_entries_seen > 0 else None
    if cost_budget is not None and total_cost is not None and total_cost > cost_budget:
        errors.append(
            f"Budget overrun on '{cost_col}': cumulative spend {total_cost:.4f} (including crashed/discarded runs) exceeds budget {cost_budget:.4f}."
        )

    base_mean_raw = statistics.mean(baseline_vals) if baseline_vals else None
    base_std_raw = statistics.stdev(baseline_vals) if len(baseline_vals) >= 2 else None
    base_n = len(baseline_vals)

    summary: Dict[str, Dict[str, Any]] = {}
    for label, vals in grouped.items():
        mean_v = statistics.mean(vals)
        std_v = statistics.stdev(vals) if len(vals) >= 2 else None
        is_base_cond = label in baseline_labels_seen
        cond_delta: Optional[float] = None
        cond_rel: Optional[float] = None
        cond_se: Optional[float] = None
        cond_t: Optional[float] = None

        if not is_base_cond and base_mean_raw is not None:
            cond_delta = (base_mean_raw - mean_v) if direction == "lower" else (mean_v - base_mean_raw)
            cond_rel = (cond_delta / abs(base_mean_raw) * 100.0) if base_mean_raw != 0 else 0.0
            if base_std_raw is not None and std_v is not None:
                cond_se = math.sqrt((base_std_raw ** 2) / base_n + (std_v ** 2) / len(vals))
                if cond_se > 0:
                    cond_t = cond_delta / cond_se

        summary[label] = {
            "n": len(vals),
            "mean": round(mean_v, 6),
            "std": round(std_v, 6) if std_v is not None else None,
            "is_baseline": is_base_cond,
            "delta_vs_baseline": round(cond_delta, 6) if cond_delta is not None else None,
            "rel_pct": round(cond_rel, 3) if cond_rel is not None else None,
            "se_diff": round(cond_se, 6) if cond_se is not None else None,
            "welch_t": round(cond_t, 3) if cond_t is not None else None,
        }
        if len(vals) < 3:
            warnings.append(
                f"Condition '{label}' has only n={len(vals)} active run(s); verify across >= 3 seeds before drawing strong conclusions."
            )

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
    guardrail_regressed = False
    cost_parity_violated = False
    delta: Optional[float] = None

    if baseline_vals and best_label is not None:
        if not treatment_keys:
            warnings.append("Only baseline rows were active; no treatment condition to compare.")
        else:
            best_vals = grouped[best_label]
            best_n = len(best_vals)
            best_mean_raw = statistics.mean(best_vals)
            delta = (base_mean_raw - best_mean_raw) if direction == "lower" else (best_mean_raw - base_mean_raw)
            rel_pct = (delta / abs(base_mean_raw) * 100.0) if base_mean_raw != 0 else 0.0
            se_diff = summary[best_label]["se_diff"]
            welch_t = summary[best_label]["welch_t"]

            if delta <= 0:
                warnings.append(
                    f"No active treatment improved over baseline ({base_mean_raw:.6f}); best treatment "
                    f"'{best_label}' achieved {best_mean_raw:.6f} — treat as NULL/NEGATIVE result."
                )
            else:
                if base_n >= 2 and best_n >= 2:
                    if welch_t is not None and welch_t < 1.96:
                        warnings.append(
                            f"Best treatment '{best_label}' improves by {delta:.6f} ({rel_pct:.2f}%), "
                            f"but Welch t={welch_t:.2f} (SE_diff={se_diff:.6f}) is below ~1.96 — high noise-overfitting risk."
                        )
                else:
                    warnings.append(
                        f"Cannot compute two-sample SE_diff for '{best_label}' (baseline n={base_n}, treatment n={best_n}); "
                        "rerun both baseline and treatment across >= 3 seeds."
                    )

                if rel_pct < 0.5:
                    warnings.append(
                        f"Best treatment '{best_label}' gain is small ({rel_pct:.2f}% relative); "
                        "apply simplicity criterion before keeping added complexity."
                    )

            if guardrail_col and guardrail_direction and baseline_guardrail_vals and best_label in guardrail_grouped:
                g_base = statistics.mean(baseline_guardrail_vals)
                g_best = statistics.mean(guardrail_grouped[best_label])
                g_reg = (g_best - g_base) if guardrail_direction == "lower" else (g_base - g_best)
                g_reg_pct = (g_reg / abs(g_base) * 100.0) if g_base != 0 else (100.0 if g_reg > 0 else 0.0)
                if g_reg > 0 and g_reg_pct > guardrail_max_regression_pct:
                    guardrail_regressed = True
                    warnings.append(
                        f"Guardrail regression on '{guardrail_col}': '{best_label}' degraded from baseline "
                        f"{g_base:.6f} to {g_best:.6f} ({g_reg_pct:.2f}% worse; tolerance {guardrail_max_regression_pct:.2f}%)."
                    )

            if cost_col and baseline_cost_vals and best_label in cost_grouped:
                c_base = statistics.mean(baseline_cost_vals)
                c_best = statistics.mean(cost_grouped[best_label])
                if c_base > 0 and c_best > c_base * 1.2:
                    cost_parity_violated = True
                    ratio = c_best / c_base
                    warnings.append(
                        f"Unmatched spend parity on '{cost_col}': '{best_label}' averages {c_best:.4f} vs. baseline {c_base:.4f} ({ratio:.2f}x); "
                        "verify baseline at matched compute/API budget."
                    )

    if errors:
        branch = "BLOCKED_AUDIT_ERRORS"
    elif not treatment_keys or delta is None:
        branch = "HOLD_NO_TREATMENT"
    elif delta <= 0:
        branch = "NULL_OR_NEGATIVE"
    elif guardrail_regressed or cost_parity_violated:
        branch = "GUARDRAIL_OR_COST_REGRESSION"
    elif base_n < 3 or len(grouped[best_label]) < 3 or (welch_t is not None and welch_t < 1.96):
        branch = "INCONCLUSIVE_LOW_POWER"
    else:
        branch = "STRONG_SUPPORT"

    return {
        "errors": errors,
        "warnings": warnings,
        "status_counts": dict(status_counts),
        "best_condition": best_label,
        "best_mean": best_mean,
        "baseline_mean": round(base_mean_raw, 6) if base_mean_raw is not None else None,
        "se_diff": se_diff,
        "welch_t": welch_t,
        "total_cost": total_cost,
        "cost_means": {k: round(statistics.mean(v), 6) for k, v in cost_grouped.items() if v},
        "iteration_branch": branch,
        "summary": summary,
        "guardrail_means": {
            k: round(statistics.mean(v), 6) for k, v in guardrail_grouped.items() if v
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit ML & AI-agent experiment results TSV/CSV/JSON logs for post-result iteration.")
    parser.add_argument("--input", required=True, help="Path to results.tsv, results.csv, or results.json.")
    parser.add_argument("--metric", required=True, help="Primary metric column name (e.g. val_bpb, accuracy).")
    parser.add_argument("--direction", choices=["lower", "higher"], required=True, help="Whether lower or higher metric is better.")
    parser.add_argument("--group-col", default="condition", help="Grouping column name (falls back to 'description').")
    parser.add_argument("--status-col", default="status", help="Status column name (default: status).")
    parser.add_argument("--baseline-label", default="baseline", help="Exact case-insensitive baseline label.")
    parser.add_argument("--baseline-regex", default=None, help="Optional regex for matching baseline labels.")
    parser.add_argument("--guardrail-col", default=None, help="Optional guardrail metric column name.")
    parser.add_argument("--guardrail-direction", choices=["lower", "higher"], default=None, help="Better direction for guardrail metric.")
    parser.add_argument("--guardrail-max-regression", type=float, default=0.0, help="Allowed guardrail regression percent before warning.")
    parser.add_argument("--cost-col", default=None, help="Optional compute/API cost column (e.g. api_cost_usd, gpu_hours, tokens).")
    parser.add_argument("--cost-budget", type=float, default=None, help="Optional total cumulative spend cap for --cost-col.")
    parser.add_argument("--include-discarded", action="store_true", help="Include status='discard' rows in active comparisons.")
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
        cost_col=args.cost_col,
        cost_budget=args.cost_budget,
        include_discarded=args.include_discarded,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Results Audit: {path} (metric={args.metric}, {args.direction} is better)")
        print(f"Iteration Branch: {report['iteration_branch']}")
        print(f"Statuses: {report['status_counts']}")
        print(f"Baseline mean: {report['baseline_mean']} | Best: {report['best_condition']} ({report['best_mean']})")
        if report["welch_t"] is not None:
            print(f"Best Welch t: {report['welch_t']} (SE_diff={report['se_diff']})")
        if report["total_cost"] is not None:
            print(f"Total Spend ({args.cost_col}): {report['total_cost']} | Means: {report['cost_means']}")
        print("Active Conditions:")
        for cond, stats in report["summary"].items():
            std_s = f" +/- {stats['std']}" if stats["std"] is not None else " (single run)"
            if stats["is_baseline"]:
                extra = " [baseline]"
            else:
                t_s = f", t={stats['welch_t']}" if stats["welch_t"] is not None else ""
                extra = f" (delta={stats['delta_vs_baseline']:+.4f}, {stats['rel_pct']:+.2f}%{t_s})" if stats["delta_vs_baseline"] is not None else ""
            print(f"  - {cond}: {stats['mean']}{std_s} [n={stats['n']}]{extra}")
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
