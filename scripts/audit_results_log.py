#!/usr/bin/env python3
"""Deterministic statistical auditor for empirical ML & AI-agent experiment logs (TSV, CSV, or JSON).

Features (zero external dependencies — pure Python 3 stdlib):
- Strict RFC-4180 CSV/TSV/JSON parsing (rejects duplicate headers, extra-comma column shifts, malformed JSON).
- Exact Welch-Satterthwaite degrees of freedom, exact two-sided Student-t p-value (regularized incomplete beta),
  t_crit_05 at actual df, and Holm-Bonferroni adjusted p-values across multiple treatment arms.
- Per-condition survivorship / completion-rate audit on dropped error/timeout/OOM rows (+ optional --fail-value
  intent-to-treat scoring).
- Zero-variance guard (prevents std=0 / broken seeds from silently passing as STRONG_SUPPORT unless --deterministic-eval).
- Negative-control verification (--control-labels): verifies best treatment beats baseline AND negative controls.
- Subgroup/regime heterogeneity audit (--subgroup-col): detects and emits PARTIAL_OR_REGIME_SPECIFIC.
- Minimum effect size (--min-effect), TOST equivalence test (--equivalence-margin for consensus_refutation),
  active guardrail regression check, and cumulative spend + configurable cost-parity tolerance (default 10%).
"""

import argparse
import csv
import io
import json
import math
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

EXCLUDED_ERROR_STATUSES = {"crash", "crashed", "failed", "fail", "error", "timeout", "oom"}
EXCLUDED_DISCARD_STATUSES = {"discard", "discarded", "revert", "reverted", "skip", "skipped"}
STRICTLY_POSITIVE_TOKENS = {"bpb", "ppl", "perplexity"}
NON_NEGATIVE_TOKENS = {"mse", "rmse", "mae"}
DELTA_EXCLUDE_TOKENS = {"delta", "diff", "gain", "change", "margin"}


# --- Pure-stdlib exact Student-t two-sided p-value & critical value ---

def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_bt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    bt = math.exp(log_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_sided_p(t_abs: float, df: float) -> float:
    t_abs = abs(t_abs)
    if t_abs == 0.0:
        return 1.0
    if df > 1e5:
        return math.erfc(t_abs / math.sqrt(2.0))
    x = df / (df + t_abs * t_abs)
    return min(max(_betainc(0.5 * df, 0.5, x), 0.0), 1.0)


def student_t_crit_two_sided(df: float, alpha: float = 0.05) -> float:
    if df > 1e5:
        return 1.959964
    lo, hi = 0.0, 2.0
    while student_t_two_sided_p(hi, df) > alpha and hi < 1e6:
        hi *= 2.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if student_t_two_sided_p(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def welch_test(vals_base: List[float], vals_treat: List[float], direction: str) -> Dict[str, Optional[float]]:
    n1, n2 = len(vals_base), len(vals_treat)
    m1, m2 = statistics.mean(vals_base), statistics.mean(vals_treat)
    delta = (m1 - m2) if direction == "lower" else (m2 - m1)
    rel_pct = (delta / abs(m1) * 100.0) if m1 != 0 else None
    if n1 < 2 or n2 < 2:
        return {
            "delta": delta,
            "rel_pct": rel_pct,
            "se_diff": None,
            "welch_t": None,
            "welch_df": None,
            "t_crit_05": None,
            "p_value": None,
        }
    s1, s2 = statistics.stdev(vals_base), statistics.stdev(vals_treat)
    v1, v2 = (s1 ** 2) / n1, (s2 ** 2) / n2
    se = math.sqrt(v1 + v2)
    if se == 0.0:
        return {
            "delta": delta,
            "rel_pct": rel_pct,
            "se_diff": 0.0,
            "welch_t": None,
            "welch_df": float(n1 + n2 - 2),
            "t_crit_05": student_t_crit_two_sided(float(n1 + n2 - 2), 0.05),
            "p_value": None,
        }
    t_val = delta / se
    denom = (v1 ** 2) / (n1 - 1) + (v2 ** 2) / (n2 - 1)
    df = ((v1 + v2) ** 2) / denom if denom > 0 else float(n1 + n2 - 2)
    p_val = student_t_two_sided_p(abs(t_val), df)
    t_crit = student_t_crit_two_sided(df, 0.05)
    return {
        "delta": delta,
        "rel_pct": rel_pct,
        "se_diff": se,
        "welch_t": t_val,
        "welch_df": df,
        "t_crit_05": t_crit,
        "p_value": p_val,
    }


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
    stream = io.StringIO(text, newline="")
    reader = csv.DictReader(stream, delimiter=delimiter, restkey="__extra__", restval=None)
    if not reader.fieldnames:
        return []
    stripped_headers = [h.strip() if h is not None else "" for h in reader.fieldnames]
    seen_h: Set[str] = set()
    for h in stripped_headers:
        if not h:
            raise ValueError("CSV/TSV header contains an empty column name.")
        if h in seen_h:
            raise ValueError(f"Duplicate column name in header: '{h}'.")
        seen_h.add(h)

    clean_rows: List[Dict[str, Any]] = []
    for row_num, row in enumerate(reader, start=2):
        if "__extra__" in row and row["__extra__"]:
            raise ValueError(
                f"Malformed CSV/TSV row {row_num}: extra unquoted delimiter(s) detected ({row['__extra__']!r})."
            )
        cleaned = {
            (k.strip() if k is not None else ""): (v.strip() if isinstance(v, str) else v)
            for k, v in row.items()
            if k != "__extra__"
        }
        if any(v not in (None, "") for v in cleaned.values()):
            clean_rows.append(cleaned)
    return clean_rows


def to_float(val: Any) -> Optional[float]:
    if val is None or val == "" or isinstance(val, bool):
        return None
    try:
        f = float(val)
        return None if not math.isfinite(f) else f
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
    group_col_explicit: bool = False,
    status_col: str = "status",
    baseline_label: str = "baseline",
    baseline_regex: Optional[str] = None,
    control_labels: Optional[List[str]] = None,
    subgroup_col: Optional[str] = None,
    guardrail_col: Optional[str] = None,
    guardrail_direction: Optional[str] = None,
    guardrail_max_regression_pct: float = 0.0,
    cost_col: Optional[str] = None,
    cost_budget: Optional[float] = None,
    cost_parity_tol: float = 0.10,
    min_effect: Optional[float] = None,
    equivalence_margin: Optional[float] = None,
    fail_value: Optional[float] = None,
    deterministic_eval: bool = False,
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
        "welch_df": None,
        "t_crit_05": None,
        "p_value": None,
        "p_adj_holm": None,
        "tost_equivalent": None,
        "total_cost": None,
        "cost_means": {},
        "subgroup_summary": {},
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
    if subgroup_col and subgroup_col not in cols:
        errors.append(f"Subgroup column '{subgroup_col}' not found. Available columns: {cols}")

    if group_col in cols:
        active_group_col: Optional[str] = group_col
    else:
        if group_col_explicit:
            warnings.append(f"Explicit --group-col '{group_col}' not found in columns {cols}; falling back.")
        active_group_col = "description" if "description" in cols else None

    base_pattern = None
    if baseline_regex:
        try:
            base_pattern = re.compile(baseline_regex, re.I)
        except re.error as exc:
            empty_resp["errors"] = [f"Invalid --baseline-regex '{baseline_regex}': {exc}"]
            return empty_resp

    has_is_baseline_col = "is_baseline" in cols and any(_is_truthy(r.get("is_baseline")) for r in rows)
    control_set = {c.strip().lower() for c in (control_labels or []) if c.strip()}

    # Tokenize metric name to avoid substring false positives like latency_msec -> mse
    metric_tokens = set(re.findall(r"[a-z0-9]+", metric_col.lower()))
    is_delta_metric = bool(metric_tokens & DELTA_EXCLUDE_TOKENS)
    strictly_positive_metric = bool(metric_tokens & STRICTLY_POSITIVE_TOKENS) and not is_delta_metric
    non_negative_metric = bool(metric_tokens & NON_NEGATIVE_TOKENS) and not is_delta_metric

    status_counts: Dict[str, int] = defaultdict(int)
    cond_total_runs: Dict[str, int] = defaultdict(int)
    cond_error_runs: Dict[str, int] = defaultdict(int)
    cond_discard_runs: Dict[str, int] = defaultdict(int)

    grouped: Dict[str, List[float]] = defaultdict(list)
    subgroup_grouped: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    guardrail_grouped: Dict[str, List[float]] = defaultdict(list)
    cost_grouped: Dict[str, List[float]] = defaultdict(list)

    baseline_labels_seen: Set[str] = set()
    non_baseline_labels_seen: Set[str] = set()
    baseline_vals: List[float] = []
    baseline_guardrail_vals: List[float] = []
    baseline_cost_vals: List[float] = []
    total_cost_acc: float = 0.0
    cost_entries_seen = 0

    for idx, row in enumerate(rows, start=1):
        status = str(row.get(status_col, "ok")).strip().lower() if status_col in row and row.get(status_col) not in (None, "") else "ok"
        status_counts[status] += 1

        label = str(row.get(active_group_col, f"run_{idx}")).strip() if active_group_col else f"run_{idx}"
        if not label:
            label = f"run_{idx}"
        cond_total_runs[label] += 1

        # Cumulative spend includes ALL rows (crashed/discarded too)
        cv: Optional[float] = None
        if cost_col and cost_col in cols:
            cv = to_float(row.get(cost_col))
            if cv is not None:
                if cv < 0:
                    errors.append(f"Row {idx}: negative cost value {cv} in '{cost_col}'.")
                else:
                    total_cost_acc += cv
                    cost_entries_seen += 1

        if base_pattern is not None:
            is_base = bool(base_pattern.search(label))
        elif has_is_baseline_col:
            is_base = _is_truthy(row.get("is_baseline"))
        else:
            is_base = label.lower() == baseline_label.lower()

        is_err_status = status in EXCLUDED_ERROR_STATUSES
        is_disc_status = status in EXCLUDED_DISCARD_STATUSES

        if is_err_status:
            cond_error_runs[label] += 1
            if fail_value is None:
                continue
            val: Optional[float] = float(fail_value)
        elif is_disc_status:
            cond_discard_runs[label] += 1
            if not include_discarded:
                continue
            val = to_float(row.get(metric_col))
        else:
            val = to_float(row.get(metric_col))
            if val is None:
                errors.append(f"Row {idx}: non-numeric or NaN value for '{metric_col}' on active row (status='{status}').")
                continue
            if strictly_positive_metric and val <= 0.0:
                errors.append(
                    f"Row {idx}: status='{status}' has {metric_col}={val} (likely unlogged crash sentinel for strictly positive metric)."
                )
                continue
            if non_negative_metric and val < 0.0:
                errors.append(f"Row {idx}: status='{status}' has negative {metric_col}={val}.")
                continue

        if val is None:
            continue

        grouped[label].append(val)
        if subgroup_col and subgroup_col in cols:
            sg = str(row.get(subgroup_col) or "unspecified").strip() or "unspecified"
            subgroup_grouped[sg][label].append(val)

        if is_base:
            baseline_vals.append(val)
            baseline_labels_seen.add(label)
        else:
            non_baseline_labels_seen.add(label)

        if guardrail_col and guardrail_col in cols:
            gv = to_float(row.get(guardrail_col))
            if gv is None:
                warnings.append(f"Row {idx}: missing or non-numeric guardrail '{guardrail_col}' for '{label}'.")
            else:
                guardrail_grouped[label].append(gv)
                if is_base:
                    baseline_guardrail_vals.append(gv)

        if cost_col and cost_col in cols:
            if cv is None:
                warnings.append(f"Row {idx}: missing or non-numeric cost '{cost_col}' on active row for '{label}'.")
            elif cv >= 0:
                cost_grouped[label].append(cv)
                if is_base:
                    baseline_cost_vals.append(cv)

    mixed_base = sorted(baseline_labels_seen & non_baseline_labels_seen)
    for mb in mixed_base:
        errors.append(
            f"Inconsistent baseline labeling for condition '{mb}': appears with both baseline and non-baseline rows."
        )

    if not baseline_vals:
        errors.append(
            f"No baseline row matching '{baseline_label}' found (exact label match, or set is_baseline=true / --baseline-regex). "
            "Include baseline runs in the log for fair comparison."
        )
    elif len(baseline_labels_seen) > 1:
        warnings.append(
            f"Multiple conditions matched as baseline ({sorted(baseline_labels_seen)}) and were pooled; verify baseline isn't diluted."
        )

    total_cost: Optional[float] = round(total_cost_acc, 6) if cost_entries_seen > 0 else None
    if cost_budget is not None and total_cost is not None and total_cost > cost_budget:
        errors.append(
            f"Budget overrun on '{cost_col}': cumulative spend {total_cost:.4f} (including crashed/discarded runs) exceeds budget {cost_budget:.4f}."
        )

    base_mean_raw = statistics.mean(baseline_vals) if baseline_vals else None
    base_n = len(baseline_vals)
    base_err_rate = (
        sum(cond_error_runs[b] for b in baseline_labels_seen) / max(1, sum(cond_total_runs[b] for b in baseline_labels_seen))
        if baseline_labels_seen else 0.0
    )
    g_base_mean = statistics.mean(baseline_guardrail_vals) if baseline_guardrail_vals else None
    c_base_mean = statistics.mean(baseline_cost_vals) if baseline_cost_vals else None

    raw_means: Dict[str, float] = {}
    summary: Dict[str, Dict[str, Any]] = {}
    treatment_pvals: List[Tuple[str, float]] = []

    for label, vals in grouped.items():
        mean_v = statistics.mean(vals)
        raw_means[label] = mean_v
        std_v = statistics.stdev(vals) if len(vals) >= 2 else None
        is_base_cond = label in baseline_labels_seen
        is_ctrl_cond = (not is_base_cond) and (label.lower() in control_set)
        tot_r = cond_total_runs[label]
        err_r = cond_error_runs[label]
        disc_r = cond_discard_runs[label]
        comp_rate = round((tot_r - err_r) / tot_r, 4) if tot_r > 0 else 1.0

        wt: Dict[str, Optional[float]] = {
            "delta": None, "rel_pct": None, "se_diff": None,
            "welch_t": None, "welch_df": None, "t_crit_05": None, "p_value": None,
        }
        if not is_base_cond and baseline_vals:
            wt = welch_test(baseline_vals, vals, direction)
            if not is_ctrl_cond and wt["p_value"] is not None:
                treatment_pvals.append((label, wt["p_value"]))

        # Per-condition guardrail & cost-parity checks
        cond_g_reg = False
        if not is_base_cond and guardrail_col and guardrail_direction and g_base_mean is not None and label in guardrail_grouped:
            g_c = statistics.mean(guardrail_grouped[label])
            g_diff = (g_c - g_base_mean) if guardrail_direction == "lower" else (g_base_mean - g_c)
            if g_diff > 0:
                if g_base_mean == 0:
                    cond_g_reg = True
                elif (g_diff / abs(g_base_mean) * 100.0) > guardrail_max_regression_pct:
                    cond_g_reg = True

        cond_c_viol = False
        if not is_base_cond and cost_col and c_base_mean is not None and label in cost_grouped:
            c_c = statistics.mean(cost_grouped[label])
            if (c_base_mean == 0 and c_c > 0) or (c_base_mean > 0 and c_c > c_base_mean * (1.0 + cost_parity_tol)):
                cond_c_viol = True

        summary[label] = {
            "n": len(vals),
            "total_runs": tot_r,
            "error_runs": err_r,
            "discard_runs": disc_r,
            "completion_rate": comp_rate,
            "mean": round(mean_v, 6),
            "std": round(std_v, 6) if std_v is not None else None,
            "is_baseline": is_base_cond,
            "is_control": is_ctrl_cond,
            "delta_vs_baseline": round(wt["delta"], 6) if wt["delta"] is not None else None,
            "rel_pct": round(wt["rel_pct"], 3) if wt["rel_pct"] is not None else None,
            "se_diff": round(wt["se_diff"], 6) if wt["se_diff"] is not None else None,
            "welch_t": round(wt["welch_t"], 3) if wt["welch_t"] is not None else None,
            "welch_df": round(wt["welch_df"], 2) if wt["welch_df"] is not None else None,
            "t_crit_05": round(wt["t_crit_05"], 3) if wt["t_crit_05"] is not None else None,
            "p_value": round(wt["p_value"], 6) if wt["p_value"] is not None else None,
            "p_adj_holm": None,
            "guardrail_regressed": cond_g_reg,
            "cost_parity_violated": cond_c_viol,
        }
        if len(vals) < 3 and not deterministic_eval:
            warnings.append(
                f"Condition '{label}' has only n={len(vals)} active run(s); verify across >= 3 seeds before drawing strong conclusions."
            )

    # Holm-Bonferroni adjustment across all non-control treatment arms
    if treatment_pvals:
        m = len(treatment_pvals)
        sorted_p = sorted(treatment_pvals, key=lambda x: x[1])
        running_max = 0.0
        for rank, (lbl, pv) in enumerate(sorted_p):
            adj = min(1.0, pv * (m - rank))
            running_max = max(running_max, adj)
            summary[lbl]["p_adj_holm"] = round(running_max, 6)

    non_control_treatments = [k for k in summary if not summary[k]["is_baseline"] and not summary[k]["is_control"]]
    control_keys = [k for k in summary if summary[k]["is_control"]]
    compare_keys = non_control_treatments if non_control_treatments else [k for k in summary if not summary[k]["is_baseline"]]
    if not compare_keys:
        compare_keys = list(summary.keys())

    best_label: Optional[str] = None
    best_mean: Optional[float] = None
    if compare_keys:
        best_label = min(compare_keys, key=lambda k: raw_means[k]) if direction == "lower" else max(compare_keys, key=lambda k: raw_means[k])
        best_mean = summary[best_label]["mean"]

    se_diff = summary[best_label]["se_diff"] if best_label else None
    welch_t = summary[best_label]["welch_t"] if best_label else None
    welch_df = summary[best_label]["welch_df"] if best_label else None
    t_crit_05 = summary[best_label]["t_crit_05"] if best_label else None
    p_value = summary[best_label]["p_value"] if best_label else None
    p_adj_holm = summary[best_label]["p_adj_holm"] if best_label else None
    tost_equivalent: Optional[bool] = None

    guardrail_regressed = False
    cost_parity_violated = False
    survivorship_risk = False
    control_failed = False
    zero_var_warning = False
    low_power_or_noise = False
    delta: Optional[float] = None

    if baseline_vals and best_label is not None and not summary[best_label]["is_baseline"]:
        best_vals = grouped[best_label]
        best_n = len(best_vals)
        best_mean_raw = raw_means[best_label]
        delta = (base_mean_raw - best_mean_raw) if direction == "lower" else (best_mean_raw - base_mean_raw)
        rel_pct = summary[best_label]["rel_pct"]

        # Survivorship check on best_label
        best_err_rate = cond_error_runs[best_label] / max(1, cond_total_runs[best_label])
        if fail_value is None and cond_error_runs[best_label] > 0 and (best_err_rate > base_err_rate + 0.05 or best_err_rate > 0.05):
            survivorship_risk = True
            warnings.append(
                f"Survivorship bias risk on '{best_label}': {cond_error_runs[best_label]}/{cond_total_runs[best_label]} "
                f"({best_err_rate * 100:.1f}%) runs crashed/timed out vs. baseline {base_err_rate * 100:.1f}% "
                "and were dropped from the mean; re-audit with --fail-value for intent-to-treat scoring."
            )

        # TOST equivalence test when --equivalence-margin is supplied
        if equivalence_margin is not None and equivalence_margin > 0 and se_diff is not None and se_diff > 0 and welch_df is not None:
            t_upper = (equivalence_margin - delta) / se_diff
            t_lower = (delta + equivalence_margin) / se_diff
            p_u = 0.5 * student_t_two_sided_p(t_upper, welch_df) if t_upper > 0 else 1.0 - 0.5 * student_t_two_sided_p(t_upper, welch_df)
            p_l = 0.5 * student_t_two_sided_p(t_lower, welch_df) if t_lower > 0 else 1.0 - 0.5 * student_t_two_sided_p(t_lower, welch_df)
            tost_equivalent = (max(p_u, p_l) < 0.05)

        if delta <= 0:
            warnings.append(
                f"No active treatment improved over baseline ({base_mean_raw:.6f}); best treatment "
                f"'{best_label}' achieved {best_mean_raw:.6f} — treat as NULL/NEGATIVE result."
            )
        else:
            if min_effect is not None and delta < min_effect:
                low_power_or_noise = True
                warnings.append(
                    f"Best treatment '{best_label}' gain ({delta:.6f}) is below pre-registered --min-effect {min_effect:.6f}."
                )

            if base_n >= 2 and best_n >= 2:
                if se_diff == 0.0:
                    if not deterministic_eval:
                        zero_var_warning = True
                        low_power_or_noise = True
                        warnings.append(
                            f"Zero variance (std=0) in both baseline and '{best_label}' across runs; "
                            "verify random seeds actually vary (or pass --deterministic-eval with paired/bootstrap CIs)."
                        )
                elif p_value is not None and p_value >= 0.05:
                    low_power_or_noise = True
                    warnings.append(
                        f"Best treatment '{best_label}' improves by {delta:.6f}"
                        + (f" ({rel_pct:.2f}%)" if rel_pct is not None else "")
                        + f", but Welch t={welch_t:.2f} (df={welch_df:.2f}, t_crit={t_crit_05:.2f}, p={p_value:.4f} >= 0.05) — high noise-overfitting risk."
                    )
                elif len(non_control_treatments) >= 2 and p_adj_holm is not None and p_adj_holm >= 0.05:
                    low_power_or_noise = True
                    warnings.append(
                        f"Multiple-comparisons risk across {len(non_control_treatments)} treatment arms: '{best_label}' "
                        f"raw p={p_value:.4f}, but Holm-Bonferroni adjusted p={p_adj_holm:.4f} >= 0.05."
                    )
            elif not deterministic_eval:
                low_power_or_noise = True
                warnings.append(
                    f"Cannot compute two-sample Welch test for '{best_label}' (baseline n={base_n}, treatment n={best_n}); "
                    "rerun both across >= 3 seeds."
                )

            if (base_n < 3 or best_n < 3) and not deterministic_eval:
                low_power_or_noise = True

            if rel_pct is not None and rel_pct < 0.5:
                warnings.append(
                    f"Best treatment '{best_label}' gain is small ({rel_pct:.2f}% relative); "
                    "apply simplicity criterion before keeping added complexity."
                )

        # Negative-control check (Popperian falsification check)
        for ck in control_keys:
            ctrl_vals = grouped[ck]
            # Check if control itself beats baseline significantly
            c_vs_b = welch_test(baseline_vals, ctrl_vals, direction)
            if c_vs_b["delta"] is not None and c_vs_b["delta"] > 0 and c_vs_b["p_value"] is not None and c_vs_b["p_value"] < 0.05:
                warnings.append(
                    f"Negative control '{ck}' significantly beat baseline (delta={c_vs_b['delta']:.6f}, p={c_vs_b['p_value']:.4f}); check for confounders."
                )
            # Check if best_label beats negative control
            b_vs_c = welch_test(ctrl_vals, best_vals, direction)
            if b_vs_c["delta"] is not None and (
                b_vs_c["delta"] <= 0 or (b_vs_c["p_value"] is not None and b_vs_c["p_value"] >= 0.05)
            ):
                control_failed = True
                p_str = f"p={b_vs_c['p_value']:.4f}" if b_vs_c["p_value"] is not None else "n<2"
                warnings.append(
                    f"Negative-control failure: '{best_label}' did not significantly beat control '{ck}' "
                    f"(delta={b_vs_c['delta']:.6f}, {p_str}) — Popperian control falsifies mechanism claim."
                )

        # Guardrail regression on best_label
        if summary[best_label]["guardrail_regressed"]:
            guardrail_regressed = True
            g_best = statistics.mean(guardrail_grouped[best_label])
            g_diff = (g_best - g_base_mean) if guardrail_direction == "lower" else (g_base_mean - g_best)
            if g_base_mean == 0:
                warnings.append(
                    f"Guardrail regression on '{guardrail_col}': '{best_label}' degraded from baseline 0.0 by +{g_diff:.6f}."
                )
            else:
                g_pct = g_diff / abs(g_base_mean) * 100.0
                warnings.append(
                    f"Guardrail regression on '{guardrail_col}': '{best_label}' degraded from baseline "
                    f"{g_base_mean:.6f} to {g_best:.6f} ({g_pct:.2f}% worse; tolerance {guardrail_max_regression_pct:.2f}%)."
                )

        # Spend parity on best_label
        if summary[best_label]["cost_parity_violated"]:
            cost_parity_violated = True
            c_best = statistics.mean(cost_grouped[best_label])
            if c_base_mean == 0:
                warnings.append(
                    f"Unmatched spend parity on '{cost_col}': '{best_label}' averages {c_best:.4f} vs. zero-cost baseline (0.0)."
                )
            else:
                ratio = c_best / c_base_mean
                warnings.append(
                    f"Unmatched spend parity on '{cost_col}': '{best_label}' averages {c_best:.4f} vs. baseline {c_base_mean:.4f} "
                    f"({ratio:.2f}x; tolerance <= {1.0 + cost_parity_tol:.2f}x)."
                )
    elif baseline_vals and not non_control_treatments and not control_keys:
        warnings.append("Only baseline rows were active; no treatment condition to compare.")

    # Subgroup / regime heterogeneity analysis (--subgroup-col)
    subgroup_summary: Dict[str, Dict[str, Any]] = {}
    partial_regime_split = False
    if subgroup_col and subgroup_col in cols and best_label and not summary[best_label]["is_baseline"]:
        sig_wins = 0
        losses_or_nulls = 0
        for sg, sg_map in sorted(subgroup_grouped.items()):
            sg_base = [v for b in baseline_labels_seen for v in sg_map.get(b, [])]
            sg_best = sg_map.get(best_label, [])
            if sg_base and sg_best:
                wt_sg = welch_test(sg_base, sg_best, direction)
                sg_sig_win = bool(
                    wt_sg["delta"] is not None and wt_sg["delta"] > 0 and (
                        (wt_sg["p_value"] is not None and wt_sg["p_value"] < 0.05)
                        or (deterministic_eval and wt_sg["se_diff"] == 0.0)
                    )
                )
                if sg_sig_win:
                    sig_wins += 1
                elif wt_sg["delta"] is not None and (wt_sg["delta"] <= 0 or (wt_sg["p_value"] is not None and wt_sg["p_value"] >= 0.05)):
                    losses_or_nulls += 1
                subgroup_summary[sg] = {
                    "baseline_mean": round(statistics.mean(sg_base), 6),
                    "best_mean": round(statistics.mean(sg_best), 6),
                    "delta": round(wt_sg["delta"], 6) if wt_sg["delta"] is not None else None,
                    "p_value": round(wt_sg["p_value"], 6) if wt_sg["p_value"] is not None else None,
                    "significant_win": sg_sig_win,
                }
        if sig_wins >= 1 and losses_or_nulls >= 1:
            partial_regime_split = True

    # Branch routing (prioritize errors -> null/control failure -> low power/survivorship -> subgroup split -> guardrail/cost -> strong support)
    if errors:
        branch = "BLOCKED_AUDIT_ERRORS"
    elif delta is None:
        branch = "HOLD_NO_TREATMENT"
    elif delta <= 0 or control_failed:
        branch = "NULL_OR_NEGATIVE"
    elif partial_regime_split:
        branch = "PARTIAL_OR_REGIME_SPECIFIC"
    elif low_power_or_noise or survivorship_risk or zero_var_warning:
        branch = "INCONCLUSIVE_LOW_POWER"
    elif guardrail_regressed or cost_parity_violated:
        branch = "GUARDRAIL_OR_COST_REGRESSION"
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
        "welch_df": welch_df,
        "t_crit_05": t_crit_05,
        "p_value": p_value,
        "p_adj_holm": p_adj_holm,
        "tost_equivalent": tost_equivalent,
        "total_cost": total_cost,
        "cost_means": {k: round(statistics.mean(v), 6) for k, v in cost_grouped.items() if v},
        "subgroup_summary": subgroup_summary,
        "iteration_branch": branch,
        "summary": summary,
        "guardrail_means": {
            k: round(statistics.mean(v), 6) for k, v in guardrail_grouped.items() if v
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Statistical auditor for empirical ML & AI-agent experiment logs.")
    parser.add_argument("--input", required=True, help="Path to results.tsv, results.csv, or results.json.")
    parser.add_argument("--metric", required=True, help="Primary metric column name (e.g. val_bpb, pass_at_1).")
    parser.add_argument("--direction", choices=["lower", "higher"], required=True, help="Whether lower or higher metric is better.")
    parser.add_argument("--group-col", default=None, help="Grouping column name (default: 'condition', falls back to 'description').")
    parser.add_argument("--status-col", default="status", help="Status column name (default: status).")
    parser.add_argument("--baseline-label", default="baseline", help="Exact case-insensitive baseline label.")
    parser.add_argument("--baseline-regex", default=None, help="Optional regex for matching baseline labels.")
    parser.add_argument("--control-labels", default="", help="Optional comma-separated negative-control condition labels.")
    parser.add_argument("--subgroup-col", default=None, help="Optional subgroup/regime column to detect PARTIAL_OR_REGIME_SPECIFIC splits.")
    parser.add_argument("--guardrail-col", default=None, help="Optional guardrail metric column name.")
    parser.add_argument("--guardrail-direction", choices=["lower", "higher"], default=None, help="Better direction for guardrail metric.")
    parser.add_argument("--guardrail-max-regression", type=float, default=0.0, help="Allowed guardrail regression percent before warning.")
    parser.add_argument("--cost-col", default=None, help="Optional compute/API cost column (e.g. api_cost_usd, gpu_hours, tokens).")
    parser.add_argument("--cost-budget", type=float, default=None, help="Optional total cumulative spend cap for --cost-col.")
    parser.add_argument("--cost-parity-tol", type=float, default=0.10, help="Allowed treatment-over-baseline spend fraction (default: 0.10 = 10%%).")
    parser.add_argument("--min-effect", type=float, default=None, help="Optional pre-registered minimum absolute effect size for STRONG_SUPPORT.")
    parser.add_argument("--equivalence-margin", type=float, default=None, help="Optional TOST equivalence margin (+/-) for consensus_refutation nulls.")
    parser.add_argument("--fail-value", type=float, default=None, help="Optional intent-to-treat score assigned to crash/timeout rows (e.g. 0.0).")
    parser.add_argument("--deterministic-eval", action="store_true", help="Acknowledge deterministic evaluation (suppresses std=0/n<3 seed warnings).")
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

    ctrl_list = [c.strip() for c in args.control_labels.split(",") if c.strip()]
    report = audit_rows(
        rows,
        metric_col=args.metric,
        direction=args.direction,
        group_col=args.group_col if args.group_col is not None else "condition",
        group_col_explicit=args.group_col is not None,
        status_col=args.status_col,
        baseline_label=args.baseline_label,
        baseline_regex=args.baseline_regex,
        control_labels=ctrl_list,
        subgroup_col=args.subgroup_col,
        guardrail_col=args.guardrail_col,
        guardrail_direction=args.guardrail_direction,
        guardrail_max_regression_pct=args.guardrail_max_regression,
        cost_col=args.cost_col,
        cost_budget=args.cost_budget,
        cost_parity_tol=args.cost_parity_tol,
        min_effect=args.min_effect,
        equivalence_margin=args.equivalence_margin,
        fail_value=args.fail_value,
        deterministic_eval=args.deterministic_eval,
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
            holm_s = f", p_holm={report['p_adj_holm']}" if report["p_adj_holm"] is not None else ""
            print(f"Best Welch t={report['welch_t']} (df={report['welch_df']}, t_crit={report['t_crit_05']}, p={report['p_value']}{holm_s}, SE_diff={report['se_diff']})")
        if report["tost_equivalent"] is not None:
            print(f"TOST Equivalence (+/- {args.equivalence_margin}): {report['tost_equivalent']}")
        if report["total_cost"] is not None:
            print(f"Total Spend ({args.cost_col}): {report['total_cost']} | Means: {report['cost_means']}")
        print("Active Conditions:")
        for cond, stats in report["summary"].items():
            std_s = f" +/- {stats['std']}" if stats["std"] is not None else " (single run)"
            if stats["is_baseline"]:
                extra = " [baseline]"
            else:
                tag = " [control]" if stats["is_control"] else ""
                rel_s = f", {stats['rel_pct']:+.2f}%" if stats["rel_pct"] is not None else ""
                p_s = f", p={stats['p_value']}" if stats["p_value"] is not None else ""
                extra = f"{tag} (delta={stats['delta_vs_baseline']:+.4f}{rel_s}{p_s})" if stats["delta_vs_baseline"] is not None else tag
            comp_s = f" [comp={stats['completion_rate'] * 100:.0f}%]" if stats["error_runs"] > 0 else ""
            print(f"  - {cond}: {stats['mean']}{std_s} [n={stats['n']}]{comp_s}{extra}")
        if report["subgroup_summary"]:
            print(f"Subgroups ({args.subgroup_col}): {report['subgroup_summary']}")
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
