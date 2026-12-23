#!/usr/bin/env python3
"""Deterministic statistical auditor for empirical ML & AI-agent experiment logs (TSV, CSV, or JSON).

Features (zero external dependencies — pure Python 3 stdlib):
- Strict RFC-4180 CSV/TSV/JSON parsing (rejects duplicate headers, extra-comma shifts, truncated rows, malformed JSON).
- Exact Welch-Satterthwaite degrees of freedom (overflow-safe), exact two-sided Student-t p-value
  (regularized incomplete beta), t_crit_05 at actual df, and Holm-Bonferroni adjusted p-values across
  ALL attempted treatment arms (including n=1, std=0, and 100%-crashed arms).
- All branching, zero-variance, and TOST decisions use raw unrounded floats (display rounding only on output).
- Per-condition survivorship / completion-rate audit on both baseline and treatment (+ optional --fail-value
  intent-to-treat scoring without polluting guardrail metrics with crash sentinels).
- Zero-variance guard (blocks std=0 / broken seeds unless --deterministic-eval).
- Negative-control verification (--control-labels): validates all control labels exist, blocks underpowered
  n<2 / std=0 control bypasses, and ensures best treatment beats both baseline and negative controls.
- Subgroup/regime heterogeneity audit (--subgroup-col) with Holm-Bonferroni correction across subgroups
  and strict survivorship/zero-variance precedence.
- Minimum effect size (--min-effect), TOST equivalence test (--equivalence-margin + --expected-outcome
  equivalence -> STRONG_SUPPORT_EQUIVALENCE), active guardrail check, and cumulative + crash-inclusive
  spend-parity tolerance (default 10%).
"""

import argparse
import csv
import io
import json
import math
import random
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
DELTA_EXCLUDE_TOKENS = {"delta", "diff", "gain", "change", "margin", "log", "neg", "rel", "norm", "z"}

_MISSING_CELL = object()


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
    if not math.isfinite(t_abs) or not math.isfinite(df) or df <= 0.0:
        return 1.0
    t_abs = abs(t_abs)
    if t_abs == 0.0:
        return 1.0
    if df > 1e5:
        return math.erfc(t_abs / math.sqrt(2.0))
    x = df / (df + t_abs * t_abs)
    return min(max(_betainc(0.5 * df, 0.5, x), 0.0), 1.0)


def student_t_crit_two_sided(df: float, alpha: float = 0.05) -> float:
    if not math.isfinite(df) or df <= 0.0 or not (0.0 < alpha < 1.0):
        return float("nan")
    lo, hi = 0.0, 2.0
    while student_t_two_sided_p(hi, df) > alpha and hi < 1e12:
        hi *= 2.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if student_t_two_sided_p(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def noncentral_t_two_sided_power(t_crit: float, df: float, ncp: float, steps: int = 120) -> float:
    """Exact pure-stdlib two-sided noncentral-t power P(|T(df, ncp)| >= t_crit).

    Integrates P(|Z + ncp| >= t_crit * u) against the density of U = sqrt(chi2(df) / df)
    via composite Simpson quadrature (smooth & bounded at u=0 for all df >= 1).
    """
    if not (math.isfinite(t_crit) and math.isfinite(df) and math.isfinite(ncp)) or df <= 0.0:
        return 0.0
    if t_crit <= 0.0:
        return 1.0
    d = abs(ncp)
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    if df > 500.0:
        p = 0.5 * math.erfc((t_crit - d) * inv_sqrt2) + 0.5 * math.erfc((t_crit + d) * inv_sqrt2)
        return min(max(p, 0.0), 1.0)
    if d == 0.0:
        return student_t_two_sided_p(t_crit, df)

    half_df = 0.5 * df
    log_c = math.log(2.0) + half_df * math.log(half_df) - math.lgamma(half_df)
    sigma_u = 1.0 / math.sqrt(2.0 * df)
    u_lo = max(0.0, 1.0 - 8.0 * sigma_u)
    u_hi = 1.0 + 10.0 * sigma_u
    n_steps = steps if steps % 2 == 0 else steps + 1
    h = (u_hi - u_lo) / float(n_steps)
    sqrt_2_over_pi = math.sqrt(2.0 / math.pi)

    def _integrand(u: float) -> float:
        if u <= 0.0:
            if abs(df - 1.0) < 1e-12:
                pdf = sqrt_2_over_pi
            else:
                return 0.0
        else:
            lp = log_c + (df - 1.0) * math.log(u) - half_df * u * u
            if lp < -740.0:
                return 0.0
            pdf = math.exp(lp)
        g = 0.5 * math.erfc((t_crit * u - d) * inv_sqrt2) + 0.5 * math.erfc((t_crit * u + d) * inv_sqrt2)
        return pdf * g

    acc = _integrand(u_lo) + _integrand(u_hi)
    for k in range(1, n_steps):
        u = u_lo + k * h
        acc += (4.0 if (k % 2 == 1) else 2.0) * _integrand(u)
    return min(max(acc * h / 3.0, 0.0), 1.0)


def noncentral_t_required_ncp(t_crit: float, df: float, target_power: float = 0.80) -> float:
    """Exact noncentrality parameter achieving two-sided noncentral-t power == target_power."""
    if not (math.isfinite(t_crit) and math.isfinite(df) and 0.0 < target_power < 1.0) or df <= 0.0:
        return float("nan")
    if noncentral_t_two_sided_power(t_crit, df, 0.0) >= target_power:
        return 0.0
    lo, hi = 0.0, max(1.0, t_crit + 2.0)
    while noncentral_t_two_sided_power(t_crit, df, hi) < target_power and hi < 1e8:
        lo = hi
        hi *= 2.0
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        if noncentral_t_two_sided_power(t_crit, df, mid) < target_power:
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
    scale = max(s1, s2)
    if scale == 0.0:
        return {
            "delta": delta,
            "rel_pct": rel_pct,
            "se_diff": 0.0,
            "welch_t": None,
            "welch_df": float(n1 + n2 - 2),
            "t_crit_05": student_t_crit_two_sided(float(n1 + n2 - 2), 0.05),
            "p_value": None,
        }
    # Overflow-safe scaling before squaring
    u1, u2 = s1 / scale, s2 / scale
    v1_s, v2_s = (u1 * u1) / n1, (u2 * u2) / n2
    se = scale * math.sqrt(v1_s + v2_s)
    t_val = delta / se
    denom_s = (v1_s * v1_s) / (n1 - 1) + (v2_s * v2_s) / (n2 - 1)
    df = ((v1_s + v2_s) ** 2) / denom_s if denom_s > 0 else float(n1 + n2 - 2)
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
            cleaned_row: Dict[str, Any] = {}
            for k, v in item.items():
                sk = str(k).strip()
                if sk in cleaned_row:
                    raise ValueError(f"JSON row {idx} contains colliding keys after stripping whitespace: '{sk}'.")
                cleaned_row[sk] = v
            rows.append(cleaned_row)
        return rows

    delimiter = "\t" if suffix == ".tsv" else ","
    stream = io.StringIO(text, newline="")
    reader = csv.DictReader(stream, delimiter=delimiter, restkey="__extra__", restval=_MISSING_CELL)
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
        # Skip completely empty trailing lines, but error on partially truncated rows
        non_missing = [v for k, v in row.items() if k != "__extra__" and v is not _MISSING_CELL]
        if not any(v not in (None, "") for v in non_missing):
            continue
        missing_cols = [k.strip() for k, v in row.items() if k != "__extra__" and v is _MISSING_CELL and k is not None]
        if missing_cols:
            raise ValueError(
                f"Malformed CSV/TSV row {row_num}: truncated row missing column(s) {missing_cols}."
            )
        cleaned = {
            (k.strip() if k is not None else ""): (v.strip() if isinstance(v, str) else v)
            for k, v in row.items()
            if k != "__extra__"
        }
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


def _fmt_float(v: Optional[float], digits: int = 6) -> Optional[float]:
    if v is None:
        return None
    if v != 0.0 and abs(v) < 10.0 ** (-digits):
        return float(f"{v:.6g}")
    return round(v, digits)


def _paired_bootstrap_ci(
    base_items: Dict[str, List[float]],
    treat_items: Dict[str, List[float]],
    direction: str,
    n_resamples: int = 2000,
    alpha: float = 0.05,
) -> Optional[Tuple[float, float, int]]:
    shared_ids = sorted(set(base_items.keys()) & set(treat_items.keys()))
    if len(shared_ids) < 2:
        return None
    diffs: List[float] = []
    for iid in shared_ids:
        mb = statistics.mean(base_items[iid])
        mt = statistics.mean(treat_items[iid])
        diffs.append((mb - mt) if direction == "lower" else (mt - mb))
    n = len(diffs)
    eff_resamples = max(n_resamples, int(round(100.0 / max(alpha, 1e-4))))
    rng = random.Random(42)
    boot_means: List[float] = []
    for _ in range(eff_resamples):
        s = 0.0
        for _ in range(n):
            s += diffs[rng.randrange(n)]
        boot_means.append(s / n)
    boot_means.sort()
    half_a = max(1e-6, min(0.49, alpha / 2.0))
    lo_idx = max(0, int(half_a * eff_resamples))
    hi_idx = min(eff_resamples - 1, int((1.0 - half_a) * eff_resamples))
    return boot_means[lo_idx], boot_means[hi_idx], n


def audit_rows(
    rows: List[Dict[str, Any]],
    metric_col: str,
    direction: str,
    group_col: str = "condition",
    group_col_explicit: bool = False,
    status_col: str = "status",
    status_col_explicit: bool = False,
    baseline_label: str = "baseline",
    baseline_label_explicit: bool = False,
    baseline_regex: Optional[str] = None,
    control_labels: Optional[List[str]] = None,
    target_arm: Optional[str] = None,
    subgroup_col: Optional[str] = None,
    item_col: Optional[str] = None,
    guardrail_col: Optional[str] = None,
    guardrail_direction: Optional[str] = None,
    guardrail_max_regression_pct: float = 0.0,
    cost_col: Optional[str] = None,
    cost_budget: Optional[float] = None,
    cost_parity_tol: float = 0.10,
    min_effect: Optional[float] = None,
    equivalence_margin: Optional[float] = None,
    expected_outcome: str = "superiority",
    fail_value: Optional[float] = None,
    deterministic_eval: bool = False,
    paired_ci_lower: Optional[float] = None,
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
        "paired_ci_95": None,
        "paired_ci_alpha": None,
        "total_cost": None,
        "cost_col": cost_col,
        "template": "paired_benchmark_ab",
        "cost_means": {},
        "subgroup_summary": {},
        "iteration_branch": "BLOCKED_AUDIT_ERRORS",
        "summary": {},
        "guardrail_means": {},
    }

    # Validate numeric configuration arguments
    for flag_name, flag_val, allow_zero, allow_neg in [
        ("--guardrail-max-regression", guardrail_max_regression_pct, True, False),
        ("--cost-budget", cost_budget, True, False),
        ("--cost-parity-tol", cost_parity_tol, True, False),
        ("--min-effect", min_effect, False, False),
        ("--equivalence-margin", equivalence_margin, False, False),
        ("--fail-value", fail_value, True, True),
        ("--paired-ci-lower", paired_ci_lower, True, True),
    ]:
        if flag_val is not None:
            if not math.isfinite(flag_val):
                empty_resp["errors"] = [f"Invalid {flag_name}={flag_val!r}: must be a finite number."]
                return empty_resp
            if not allow_neg and flag_val < 0:
                empty_resp["errors"] = [f"Invalid {flag_name}={flag_val!r}: must be non-negative."]
                return empty_resp
            if not allow_zero and flag_val == 0:
                empty_resp["errors"] = [f"Invalid {flag_name}={flag_val!r}: must be strictly positive."]
                return empty_resp

    if expected_outcome in ("equivalence", "non_superiority") and equivalence_margin is None:
        empty_resp["errors"] = [f"--expected-outcome {expected_outcome} requires --equivalence-margin > 0."]
        return empty_resp

    if not rows:
        empty_resp["errors"] = ["Log file contains zero data rows."]
        return empty_resp

    cols = list(dict.fromkeys(k for r in rows for k in r.keys()))
    if metric_col not in cols:
        empty_resp["errors"] = [f"Metric column '{metric_col}' not found. Available columns: {cols}"]
        return empty_resp

    if status_col_explicit and status_col not in cols:
        errors.append(f"Explicit --status-col '{status_col}' not found. Available columns: {cols}")
    if guardrail_col and guardrail_col not in cols:
        errors.append(f"Guardrail column '{guardrail_col}' not found. Available columns: {cols}")
    if guardrail_col and not guardrail_direction:
        warnings.append(
            f"--guardrail-col '{guardrail_col}' provided without --guardrail-direction (lower|higher); regression check skipped."
        )
    if guardrail_direction and not guardrail_col:
        warnings.append("--guardrail-direction provided without --guardrail-col; guardrail check skipped.")
    if cost_col and cost_col not in cols:
        errors.append(f"Cost column '{cost_col}' not found. Available columns: {cols}")
    if cost_budget is not None and not cost_col:
        warnings.append("--cost-budget provided without --cost-col; budget check cannot run.")
    if subgroup_col and subgroup_col not in cols:
        errors.append(f"Subgroup column '{subgroup_col}' not found. Available columns: {cols}")
    if item_col and item_col not in cols:
        errors.append(f"Item column '{item_col}' not found. Available columns: {cols}")

    if group_col in cols:
        active_group_col: Optional[str] = group_col
    else:
        if group_col_explicit:
            errors.append(f"Explicit --group-col '{group_col}' not found in log columns {cols}.")
            active_group_col = None
        else:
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

    metric_tokens = set(re.findall(r"[a-z0-9]+", metric_col.lower()))
    is_delta_metric = bool(metric_tokens & DELTA_EXCLUDE_TOKENS)
    strictly_positive_metric = bool(metric_tokens & STRICTLY_POSITIVE_TOKENS) and not is_delta_metric
    non_negative_metric = bool(metric_tokens & NON_NEGATIVE_TOKENS) and not is_delta_metric

    status_counts: Dict[str, int] = defaultdict(int)
    cond_total_runs: Dict[str, int] = defaultdict(int)
    cond_error_runs: Dict[str, int] = defaultdict(int)
    cond_discard_runs: Dict[str, int] = defaultdict(int)
    cond_all_costs: Dict[str, List[float]] = defaultdict(list)

    grouped: Dict[str, List[float]] = defaultdict(list)
    subgroup_grouped: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    subgroup_total_runs: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    subgroup_error_runs: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    subgroup_base_items: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    subgroup_treat_items: Dict[str, Dict[str, Dict[str, List[float]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    item_grouped: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    guardrail_grouped: Dict[str, List[float]] = defaultdict(list)
    cost_grouped: Dict[str, List[float]] = defaultdict(list)
    cond_missing_err_cost: Dict[str, int] = defaultdict(int)
    cond_missing_disc_cost: Dict[str, int] = defaultdict(int)
    non_error_active_runs: Dict[str, int] = defaultdict(int)
    seed_col_name: Optional[str] = "seed" if "seed" in cols else None
    cond_seed_vals: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))

    baseline_labels_seen: Set[str] = set()
    non_baseline_labels_seen: Set[str] = set()
    all_baseline_declared: Set[str] = set()
    all_non_baseline_declared: Set[str] = set()
    baseline_vals: List[float] = []
    baseline_guardrail_vals: List[float] = []
    baseline_active_cost_vals: List[float] = []
    baseline_all_cost_vals: List[float] = []
    baseline_items: Dict[str, List[float]] = defaultdict(list)
    total_cost_acc: float = 0.0
    cost_entries_seen = 0

    for idx, row in enumerate(rows, start=1):
        raw_status = row.get(status_col) if status_col in row else None
        raw_s_str = str(raw_status).strip().lower() if raw_status is not None else ""
        status = raw_s_str or "ok"
        status_counts[status] += 1

        raw_lbl = row.get(active_group_col) if active_group_col else None
        label = str(raw_lbl).strip() if raw_lbl not in (None, "") else f"run_{idx}"
        if not label:
            label = f"run_{idx}"
        cond_total_runs[label] += 1

        sg_val: Optional[str] = None
        if subgroup_col and subgroup_col in cols:
            raw_sg = row.get(subgroup_col)
            sg_val = (str(raw_sg).strip() if raw_sg not in (None, "") else "") or "unspecified"
            subgroup_total_runs[sg_val][label] += 1

        # Determine baseline membership (explicit --baseline-regex or --baseline-label beats is_baseline col)
        if base_pattern is not None:
            is_base = bool(base_pattern.search(label))
        elif baseline_label_explicit:
            is_base = label.lower() == baseline_label.lower()
        elif has_is_baseline_col:
            is_base = _is_truthy(row.get("is_baseline"))
        else:
            is_base = label.lower() == baseline_label.lower()

        if is_base:
            all_baseline_declared.add(label)
        else:
            all_non_baseline_declared.add(label)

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
                    cond_all_costs[label].append(cv)
                    if is_base:
                        baseline_all_cost_vals.append(cv)

        is_err_status = status in EXCLUDED_ERROR_STATUSES
        is_disc_status = status in EXCLUDED_DISCARD_STATUSES

        if is_err_status:
            cond_error_runs[label] += 1
            if sg_val is not None:
                subgroup_error_runs[sg_val][label] += 1
            if cost_col and cost_col in cols and cv is None:
                cond_missing_err_cost[label] += 1
                warnings.append(f"Row {idx}: missing or non-numeric cost '{cost_col}' on crashed/failed row for '{label}'.")
            if fail_value is None:
                continue
            val: Optional[float] = float(fail_value)
        elif is_disc_status:
            cond_discard_runs[label] += 1
            if cost_col and cost_col in cols and cv is None:
                cond_missing_disc_cost[label] += 1
                warnings.append(f"Row {idx}: missing or non-numeric cost '{cost_col}' on discarded row for '{label}'.")
            if not include_discarded:
                continue
            val = to_float(row.get(metric_col))
            if val is None:
                errors.append(f"Row {idx}: non-numeric or NaN value for '{metric_col}' on included discarded row.")
                continue
            if strictly_positive_metric and val <= 0.0:
                errors.append(f"Row {idx}: included discarded row has {metric_col}={val} (strictly positive metric).")
                continue
            if non_negative_metric and val < 0.0:
                errors.append(f"Row {idx}: included discarded row has negative {metric_col}={val}.")
                continue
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
        if seed_col_name is not None:
            raw_sd_val = row.get(seed_col_name)
            sd_lbl = str(raw_sd_val).strip() if raw_sd_val not in (None, "") else ""
            if sd_lbl:
                cond_seed_vals[label][sd_lbl].append(val)
        if not is_err_status:
            non_error_active_runs[label] += 1
        if sg_val is not None:
            subgroup_grouped[sg_val][label].append(val)
        if item_col and item_col in cols:
            raw_iid = row.get(item_col)
            iid = str(raw_iid).strip() if raw_iid not in (None, "") else ""
            if iid:
                item_grouped[label][iid].append(val)
                if is_base:
                    baseline_items[iid].append(val)
                    if sg_val is not None:
                        subgroup_base_items[sg_val][iid].append(val)
                elif sg_val is not None:
                    subgroup_treat_items[sg_val][label][iid].append(val)

        if is_base:
            baseline_vals.append(val)
            baseline_labels_seen.add(label)
        else:
            non_baseline_labels_seen.add(label)

        # Do NOT average crash-row sentinel guardrails into guardrail_grouped when --fail-value is active
        if guardrail_col and guardrail_col in cols and not is_err_status:
            gv = to_float(row.get(guardrail_col))
            if gv is None:
                warnings.append(f"Row {idx}: missing or non-numeric guardrail '{guardrail_col}' for '{label}'.")
            else:
                guardrail_grouped[label].append(gv)
                if is_base:
                    baseline_guardrail_vals.append(gv)

        # Do NOT let $0 crash rows dilute active-run cost when --fail-value is active
        if cost_col and cost_col in cols and not is_err_status:
            if cv is None:
                warnings.append(f"Row {idx}: missing or non-numeric cost '{cost_col}' on active row for '{label}'.")
            elif cv >= 0:
                cost_grouped[label].append(cv)
                if is_base:
                    baseline_active_cost_vals.append(cv)

    mixed_base = sorted(all_baseline_declared & all_non_baseline_declared)
    for mb in mixed_base:
        errors.append(
            f"Inconsistent baseline labeling for condition '{mb}': appears with both baseline and non-baseline rows."
        )

    if not baseline_vals:
        errors.append(
            f"No baseline row matching '{baseline_label}' found (exact label match, or set is_baseline=true / --baseline-regex). "
            "Include baseline runs in the log for fair comparison."
        )
    elif len({b.lower() for b in baseline_labels_seen}) > 1:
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
    base_std_raw = statistics.stdev(baseline_vals) if base_n >= 2 else None
    if fail_value is not None and base_mean_raw is not None:
        if (direction == "lower" and fail_value < base_mean_raw) or (direction == "higher" and fail_value > base_mean_raw):
            errors.append(
                f"Invalid --fail-value={fail_value} for direction='{direction}': strictly better than baseline mean ({base_mean_raw:.6f}), which would reward crashed runs as wins."
            )

    base_err_rate = (
        sum(cond_error_runs[b] for b in all_baseline_declared) / max(1, sum(cond_total_runs[b] for b in all_baseline_declared))
        if all_baseline_declared else 0.0
    )
    base_non_err_active = sum(non_error_active_runs[b] for b in all_baseline_declared)
    g_base_mean = statistics.mean(baseline_guardrail_vals) if baseline_guardrail_vals else None
    g_base_incomplete = bool(
        guardrail_col and guardrail_col in cols and guardrail_direction
        and (g_base_mean is None or (base_non_err_active > 0 and len(baseline_guardrail_vals) < base_non_err_active))
    )
    base_missing_nonactive_cost = sum(cond_missing_err_cost[b] + cond_missing_disc_cost[b] for b in all_baseline_declared)
    c_base_active = statistics.mean(baseline_active_cost_vals) if baseline_active_cost_vals else None
    c_base_incomplete = bool(
        cost_col and cost_col in cols
        and (
            c_base_active is None
            or base_missing_nonactive_cost > 0
            or (base_non_err_active > 0 and len(baseline_active_cost_vals) < base_non_err_active)
        )
    )
    c_base_amort = (sum(baseline_all_cost_vals) / max(1, base_non_err_active)) if (baseline_all_cost_vals and base_non_err_active > 0) else None

    # Pseudoreplication guard: when --item-col has repeated items per arm on stochastic runs, aggregate per seed before Welch
    welch_grouped: Dict[str, List[float]] = {k: list(v) for k, v in grouped.items()}
    welch_baseline_vals: List[float] = list(baseline_vals)
    if item_col and item_col in cols and not deterministic_eval:
        has_dup_items = any(
            any(len(vs) > 1 for vs in im.values())
            for im in item_grouped.values()
        )
        if has_dup_items:
            if seed_col_name is not None and any(len(cond_seed_vals.get(k, {})) >= 2 for k in grouped):
                warnings.append(
                    f"Repeated items detected under --item-col '{item_col}' on stochastic runs; aggregating item means per '{seed_col_name}' before Welch tests to prevent item x seed pseudoreplication."
                )
                for lbl in list(welch_grouped.keys()):
                    smap = cond_seed_vals.get(lbl, {})
                    if len(smap) >= 2:
                        welch_grouped[lbl] = [statistics.mean(vs) for _, vs in sorted(smap.items())]
                base_seed_agg: Dict[str, List[float]] = defaultdict(list)
                for b in all_baseline_declared:
                    for sk, vs in cond_seed_vals.get(b, {}).items():
                        base_seed_agg[f"{b}::{sk}"].extend(vs)
                if len(base_seed_agg) >= 2:
                    welch_baseline_vals = [statistics.mean(vs) for _, vs in sorted(base_seed_agg.items())]
            else:
                warnings.append(
                    f"Potential pseudoreplication: --item-col '{item_col}' has repeated items per condition without a 'seed' column on stochastic runs; add a 'seed' column or aggregate per seed."
                )

    raw_means: Dict[str, float] = {}
    raw_wt: Dict[str, Dict[str, Optional[float]]] = {}
    raw_holm: Dict[str, float] = {}
    summary: Dict[str, Dict[str, Any]] = {}
    treatment_pvals: List[Tuple[str, float]] = []

    # Include ALL attempted conditions (even 100%-crashed arms with n=0) so Holm m and completion_rate stay honest
    all_conditions = list(dict.fromkeys(list(grouped.keys()) + list(cond_total_runs.keys())))
    attempted_non_control_treatments = [
        lbl for lbl in all_conditions
        if (lbl not in all_baseline_declared) and (lbl.lower() not in control_set)
    ]

    for label in all_conditions:
        vals = grouped.get(label, [])
        tot_r = cond_total_runs[label]
        err_r = cond_error_runs[label]
        disc_r = cond_discard_runs[label]
        comp_rate = round((tot_r - err_r) / tot_r, 4) if tot_r > 0 else 1.0
        is_base_cond = label in all_baseline_declared
        is_ctrl_cond = (not is_base_cond) and (label.lower() in control_set)

        if not vals:
            summary[label] = {
                "n": 0,
                "total_runs": tot_r,
                "error_runs": err_r,
                "discard_runs": disc_r,
                "completion_rate": comp_rate,
                "mean": None,
                "std": None,
                "is_baseline": is_base_cond,
                "is_control": is_ctrl_cond,
                "delta_vs_baseline": None,
                "rel_pct": None,
                "se_diff": None,
                "welch_t": None,
                "welch_df": None,
                "t_crit_05": None,
                "p_value": None,
                "p_adj_holm": None,
                "guardrail_regressed": False,
                "cost_parity_violated": False,
            }
            continue

        mean_v = statistics.mean(vals)
        raw_means[label] = mean_v
        std_v = statistics.stdev(vals) if len(vals) >= 2 else None

        wt: Dict[str, Optional[float]] = {
            "delta": None, "rel_pct": None, "se_diff": None,
            "welch_t": None, "welch_df": None, "t_crit_05": None, "p_value": None,
        }
        if not is_base_cond and baseline_vals:
            wt = welch_test(welch_baseline_vals, welch_grouped.get(label, vals), direction)
            raw_wt[label] = wt
            if not is_ctrl_cond and wt["p_value"] is not None:
                treatment_pvals.append((label, wt["p_value"]))

        # Per-condition guardrail check (including coverage check on baseline AND non-error active runs)
        cond_g_reg = False
        if not is_base_cond and guardrail_col and guardrail_col in cols and guardrail_direction:
            g_vals = guardrail_grouped.get(label, [])
            if g_base_incomplete or (non_error_active_runs[label] > 0 and len(g_vals) < non_error_active_runs[label]):
                cond_g_reg = True
            elif g_vals and g_base_mean is not None:
                g_c = statistics.mean(g_vals)
                g_diff = (g_c - g_base_mean) if guardrail_direction == "lower" else (g_base_mean - g_c)
                if g_diff > 0:
                    if g_base_mean == 0:
                        cond_g_reg = True
                    elif (g_diff / abs(g_base_mean) * 100.0) > guardrail_max_regression_pct:
                        cond_g_reg = True

        # Spend parity checks BOTH non-error active mean AND total cost amortized per completed run (prevents $0-crash dilution!)
        cond_c_viol = False
        if not is_base_cond and cost_col and cost_col in cols:
            active_costs = cost_grouped.get(label, [])
            all_costs = cond_all_costs.get(label, [])
            completed_n = non_error_active_runs[label]
            if (
                c_base_incomplete
                or cond_missing_err_cost[label] > 0
                or cond_missing_disc_cost[label] > 0
                or (completed_n > 0 and len(active_costs) < completed_n)
                or (completed_n == 0 and sum(all_costs) > 0)
            ):
                cond_c_viol = True
            elif active_costs and c_base_active is not None:
                c_act = statistics.mean(active_costs)
                c_amo = sum(all_costs) / max(1, completed_n)
                if (c_base_active == 0 and c_act > 0) or (c_base_active > 0 and c_act > c_base_active * (1.0 + cost_parity_tol)):
                    cond_c_viol = True
                if c_base_amort is not None:
                    if (c_base_amort == 0 and c_amo > 0) or (c_base_amort > 0 and c_amo > c_base_amort * (1.0 + cost_parity_tol)):
                        cond_c_viol = True

        summary[label] = {
            "n": len(vals),
            "total_runs": tot_r,
            "error_runs": err_r,
            "discard_runs": disc_r,
            "completion_rate": comp_rate,
            "mean": _fmt_float(mean_v, 6),
            "std": _fmt_float(std_v, 6) if std_v is not None else None,
            "is_baseline": is_base_cond,
            "is_control": is_ctrl_cond,
            "delta_vs_baseline": _fmt_float(wt["delta"], 6) if wt["delta"] is not None else None,
            "rel_pct": round(wt["rel_pct"], 3) if wt["rel_pct"] is not None else None,
            "se_diff": _fmt_float(wt["se_diff"], 6) if wt["se_diff"] is not None else None,
            "welch_t": round(wt["welch_t"], 3) if wt["welch_t"] is not None else None,
            "welch_df": round(wt["welch_df"], 2) if wt["welch_df"] is not None else None,
            "t_crit_05": round(wt["t_crit_05"], 3) if wt["t_crit_05"] is not None else None,
            "p_value": _fmt_float(wt["p_value"], 6) if wt["p_value"] is not None else None,
            "p_adj_holm": None,
            "guardrail_regressed": cond_g_reg,
            "cost_parity_violated": cond_c_viol,
        }
        if len(vals) < 3 and not deterministic_eval:
            warnings.append(
                f"Condition '{label}' has only n={len(vals)} active run(s); verify across >= 3 seeds before drawing strong conclusions."
            )
        elif len(vals) >= 3 and std_v == 0.0 and not deterministic_eval and not is_base_cond:
            warnings.append(
                f"Condition '{label}' has zero variance (std=0) across n={len(vals)} runs; verify random seeds actually vary."
            )

    # Verify all user-specified --control-labels exist with active rows
    matched_control_lower = {k.lower() for k in summary if summary[k]["is_control"] and summary[k]["n"] > 0}
    for req_ctrl in sorted(control_set):
        if req_ctrl not in matched_control_lower:
            errors.append(
                f"Specified --control-labels entry '{req_ctrl}' had zero active runs in the log (typo or 100% crashed); Popperian control cannot be verified."
            )

    # Holm-Bonferroni adjustment using m = total attempted non-control treatment arms (prevents winner's-curse bypass)
    m_treatments = len(attempted_non_control_treatments)
    if treatment_pvals:
        sorted_p = sorted(treatment_pvals, key=lambda x: x[1])
        running_max = 0.0
        for rank, (lbl, pv) in enumerate(sorted_p):
            adj = min(1.0, pv * max(1, m_treatments - rank))
            running_max = max(running_max, adj)
            raw_holm[lbl] = running_max
            summary[lbl]["p_adj_holm"] = _fmt_float(running_max, 6)

    active_treatments = [k for k in summary if not summary[k]["is_baseline"] and not summary[k]["is_control"] and summary[k]["n"] > 0]
    control_keys = [k for k in summary if summary[k]["is_control"] and summary[k]["n"] > 0]

    best_label: Optional[str] = None
    best_mean: Optional[float] = None
    if target_arm is not None:
        t_raw = target_arm.strip()
        exact_match = [k for k in summary if k == t_raw]
        t_match = exact_match if exact_match else [k for k in summary if k.lower() == t_raw.lower()]
        if not t_match:
            errors.append(f"Specified --target-arm '{target_arm}' not found in conditions {sorted(summary.keys())}.")
        elif len(t_match) > 1:
            errors.append(f"Ambiguous --target-arm '{target_arm}' matches multiple conditions {sorted(t_match)}; use exact case.")
        elif summary[t_match[0]]["is_baseline"] or summary[t_match[0]]["is_control"]:
            errors.append(f"Specified --target-arm '{target_arm}' is a baseline or control condition, not a treatment arm.")
        else:
            best_label = t_match[0]
            best_mean = summary[best_label]["mean"]
    elif active_treatments:
        if expected_outcome == "equivalence" and base_mean_raw is not None:
            # For two-sided equivalence without --target-arm, audit worst-case deviation so collapsed arms aren't hidden
            best_label = max(active_treatments, key=lambda k: abs(raw_means[k] - base_mean_raw))
        else:
            best_label = min(active_treatments, key=lambda k: raw_means[k]) if direction == "lower" else max(active_treatments, key=lambda k: raw_means[k])
        best_mean = summary[best_label]["mean"]

    best_wt = raw_wt.get(best_label, {}) if best_label else {}
    raw_se_diff = best_wt.get("se_diff")
    raw_welch_t = best_wt.get("welch_t")
    raw_welch_df = best_wt.get("welch_df")
    raw_t_crit_05 = best_wt.get("t_crit_05")
    raw_p_value = best_wt.get("p_value")
    raw_p_adj_holm = raw_holm.get(best_label) if best_label else None
    tost_equivalent: Optional[bool] = None
    equivalence_falsified = False
    paired_ci_95: Optional[List[float]] = None
    paired_ci_alpha: Optional[float] = None

    guardrail_regressed = False
    cost_parity_violated = False
    survivorship_risk = False
    control_failed = False
    zero_var_warning = False
    low_power_or_noise = False
    delta: Optional[float] = None

    if baseline_vals and base_non_err_active == 0 and sum(cond_error_runs[b] for b in all_baseline_declared) > 0:
        survivorship_risk = True
        warnings.append(
            "100% crash rate on baseline: all baseline runs failed; cannot certify support from crash-imputed baseline values alone."
        )
    elif baseline_vals and fail_value is None and base_err_rate > 0.05:
        survivorship_risk = True
        warnings.append(
            f"Baseline survivorship bias risk: {base_err_rate * 100:.1f}% of baseline runs crashed/timed out and were dropped; re-audit with --fail-value."
        )
    if base_n >= 3 and base_std_raw == 0.0 and not deterministic_eval:
        warnings.append(f"Baseline has zero variance (std=0) across n={base_n} runs; verify random seeds actually vary.")

    if baseline_vals and best_label is not None and summary[best_label]["n"] > 0 and not summary[best_label]["is_baseline"]:
        best_vals = grouped[best_label]
        best_n = len(best_vals)
        best_mean_raw = raw_means[best_label]
        delta = (base_mean_raw - best_mean_raw) if direction == "lower" else (best_mean_raw - base_mean_raw)
        rel_pct_raw = best_wt.get("rel_pct")

        # Paired item-level bootstrap CI when --item-col is supplied (always Bonferroni-adjusted across m_treatments >= 2)
        effective_ci_lower = paired_ci_lower
        effective_ci_upper: Optional[float] = None
        paired_n_items = 0
        boot_alpha = (0.05 / max(1, m_treatments)) if m_treatments >= 2 else 0.05
        if item_col and item_col in cols and baseline_items and item_grouped.get(best_label):
            max_arm_items = max(len(baseline_items), len(item_grouped[best_label]))
            boot = _paired_bootstrap_ci(baseline_items, item_grouped[best_label], direction, alpha=boot_alpha)
            if boot is not None:
                b_lo, b_hi, b_n = boot
                paired_n_items = b_n
                if max_arm_items > 0 and b_n < 0.9 * max_arm_items:
                    warnings.append(
                        f"Unpaired item mismatch on '{item_col}': only {b_n}/{max_arm_items} items overlap between baseline and '{best_label}'."
                    )
                if b_n < 5:
                    low_power_or_noise = True
                    warnings.append(
                        f"--item-col '{item_col}' has only {b_n} shared paired items (<5) for '{best_label}'; too few items to certify a bootstrap CI."
                    )
                else:
                    paired_ci_95 = [_fmt_float(b_lo, 6), _fmt_float(b_hi, 6)]
                    paired_ci_alpha = round(boot_alpha, 6)
                    effective_ci_lower = b_lo
                    effective_ci_upper = b_hi
                    if b_n < 20:
                        warnings.append(
                            f"Small paired item count (N={b_n} < 20) for '{best_label}'; interpret paired bootstrap CI cautiously."
                        )
            else:
                low_power_or_noise = True
                warnings.append(f"--item-col '{item_col}' has <2 paired items shared between baseline and '{best_label}'.")

        # Survivorship check on best_label (and hard block on 100%-crashed arms even with --fail-value)
        best_err_rate = cond_error_runs[best_label] / max(1, cond_total_runs[best_label])
        if summary[best_label]["completion_rate"] == 0.0 and cond_error_runs[best_label] > 0:
            survivorship_risk = True
            warnings.append(
                f"100% crash rate on '{best_label}' ({cond_error_runs[best_label]}/{cond_total_runs[best_label]} failed); cannot certify support from crash-imputed values alone."
            )
        elif fail_value is None and cond_error_runs[best_label] > 0 and (best_err_rate > base_err_rate + 0.05 or best_err_rate > 0.05):
            survivorship_risk = True
            warnings.append(
                f"Survivorship bias risk on '{best_label}': {cond_error_runs[best_label]}/{cond_total_runs[best_label]} "
                f"({best_err_rate * 100:.1f}%) runs crashed/timed out vs. baseline {base_err_rate * 100:.1f}% "
                "and were dropped from the mean; re-audit with --fail-value for intent-to-treat scoring."
            )
            # Check if another non-crashed treatment arm exists and surface it
            other_clean = [
                k for k in active_treatments
                if k != best_label and cond_error_runs[k] == 0 and len(grouped[k]) >= 3
            ]
            if other_clean:
                warnings.append(
                    f"Note: top-mean arm '{best_label}' had survivorship risk; clean arm(s) {other_clean} can be audited directly via --target-arm."
                )

        # Zero-variance check applies regardless of delta sign
        if raw_se_diff == 0.0 and not deterministic_eval:
            zero_var_warning = True
            low_power_or_noise = True
            if expected_outcome in ("equivalence", "non_superiority") and delta == 0.0:
                warnings.append(
                    f"Zero variance (std=0) with delta=0.0 in both baseline and '{best_label}'; "
                    "if evaluation is deterministic/lossless, pass --deterministic-eval / --quality-deterministic (or --item-col)."
                )
            else:
                warnings.append(
                    f"Zero variance (std=0) in both baseline and '{best_label}' across runs; "
                    "verify random seeds actually vary (or pass --deterministic-eval with --item-col or --paired-ci-lower)."
                )

        # TOST equivalence / non-superiority test (Bonferroni-adjusted across m_treatments; supports lossless deterministic equality)
        if equivalence_margin is not None and equivalence_margin > 0:
            tost_alpha = 0.05 / max(1, m_treatments)
            if deterministic_eval:
                if effective_ci_lower is not None and effective_ci_upper is not None:
                    if expected_outcome == "non_superiority":
                        tost_equivalent = (effective_ci_upper < equivalence_margin)
                        equivalence_falsified = (effective_ci_lower > equivalence_margin)
                    else:
                        tost_equivalent = (effective_ci_lower > -equivalence_margin and effective_ci_upper < equivalence_margin)
                        equivalence_falsified = (effective_ci_lower > equivalence_margin or effective_ci_upper < -equivalence_margin)
                elif raw_se_diff == 0.0 and base_n >= 3 and best_n >= 3:
                    if delta == 0.0:
                        tost_equivalent = True
                    elif expected_outcome == "non_superiority" and delta > equivalence_margin:
                        tost_equivalent = False
                        equivalence_falsified = True
                    elif expected_outcome == "equivalence" and abs(delta) > equivalence_margin:
                        tost_equivalent = False
                        equivalence_falsified = True
                    else:
                        tost_equivalent = False
                        warnings.append(
                            f"--deterministic-eval with non-zero shift (delta={delta:.6f}) for {expected_outcome} requires --item-col (>=5 shared items) to bound item-level variance."
                        )
                else:
                    tost_equivalent = False
                    warnings.append(
                        f"--deterministic-eval with --expected-outcome {expected_outcome} requires --item-col (>=5 shared items) or exact delta=0.0 lossless equality across >=3 runs."
                    )
            elif raw_se_diff is not None and raw_se_diff > 0 and raw_welch_df is not None:
                t_upper = (equivalence_margin - delta) / raw_se_diff
                t_lower = (delta + equivalence_margin) / raw_se_diff
                p_u = 0.5 * student_t_two_sided_p(t_upper, raw_welch_df) if t_upper > 0 else 1.0 - 0.5 * student_t_two_sided_p(t_upper, raw_welch_df)
                p_l = 0.5 * student_t_two_sided_p(t_lower, raw_welch_df) if t_lower > 0 else 1.0 - 0.5 * student_t_two_sided_p(t_lower, raw_welch_df)
                if expected_outcome == "non_superiority":
                    tost_equivalent = (p_u < tost_alpha)
                    if delta > equivalence_margin:
                        t_sup = (delta - equivalence_margin) / raw_se_diff
                        p_sup = 0.5 * student_t_two_sided_p(t_sup, raw_welch_df) if t_sup > 0 else 1.0
                        if p_sup < tost_alpha:
                            equivalence_falsified = True
                else:
                    tost_equivalent = (max(p_u, p_l) < tost_alpha)
                    if abs(delta) > equivalence_margin:
                        t_out = (abs(delta) - equivalence_margin) / raw_se_diff
                        p_out = 0.5 * student_t_two_sided_p(t_out, raw_welch_df) if t_out > 0 else 1.0
                        if p_out < tost_alpha:
                            equivalence_falsified = True
            else:
                tost_equivalent = False

        if expected_outcome in ("equivalence", "non_superiority"):
            if (base_n < 3 or best_n < 3) and not deterministic_eval:
                low_power_or_noise = True
            if equivalence_falsified:
                warnings.append(
                    f"{expected_outcome.capitalize()} decisively falsified for '{best_label}': delta={delta:.6f} lies significantly outside margin +/-{equivalence_margin}."
                )
            elif not tost_equivalent:
                low_power_or_noise = True
                warnings.append(
                    f"{expected_outcome.capitalize()} not established within margin {equivalence_margin} for '{best_label}' (delta={delta:.6f}, tost_equivalent={tost_equivalent})."
                )
        elif delta <= 0:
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

            if deterministic_eval:
                if effective_ci_lower is None:
                    low_power_or_noise = True
                    warnings.append(
                        f"--deterministic-eval requires paired item-level uncertainty (--item-col or --paired-ci-lower > 0) before certifying STRONG_SUPPORT for '{best_label}'."
                    )
                elif effective_ci_lower <= 0.0:
                    low_power_or_noise = True
                    warnings.append(
                        f"Deterministic paired 95% CI lower bound ({effective_ci_lower:.6f}) <= 0 for '{best_label}'; gain is not statistically separated from zero."
                    )
            elif base_n >= 2 and best_n >= 2:
                if raw_se_diff == 0.0:
                    pass  # already flagged above
                elif raw_p_value is not None and raw_p_value >= 0.05:
                    low_power_or_noise = True
                    warnings.append(
                        f"Best treatment '{best_label}' improves by {delta:.6f}"
                        + (f" ({rel_pct_raw:.2f}%)" if rel_pct_raw is not None else "")
                        + f", but Welch t={raw_welch_t:.2f} (df={raw_welch_df:.2f}, t_crit={raw_t_crit_05:.2f}, p={raw_p_value:.4f} >= 0.05) — high noise-overfitting risk."
                    )
                elif m_treatments >= 2 and raw_p_adj_holm is not None and raw_p_adj_holm >= 0.05:
                    low_power_or_noise = True
                    warnings.append(
                        f"Multiple-comparisons risk across {m_treatments} attempted treatment arms: '{best_label}' "
                        f"raw p={raw_p_value:.4f}, but Holm-Bonferroni adjusted p={raw_p_adj_holm:.4f} >= 0.05."
                    )
            else:
                low_power_or_noise = True
                warnings.append(
                    f"Cannot compute two-sample Welch test for '{best_label}' (baseline n={base_n}, treatment n={best_n}); "
                    "rerun both across >= 3 seeds."
                )

            if (base_n < 3 or best_n < 3) and not deterministic_eval:
                low_power_or_noise = True

            # Enforce item-level paired CI even on stochastic runs whenever --item-col was supplied
            if not deterministic_eval and item_col and item_col in cols:
                if effective_ci_lower is None or effective_ci_lower <= 0.0:
                    low_power_or_noise = True
                    warnings.append(
                        f"Paired item-level bootstrap CI for '{best_label}' ({paired_ci_95}) does not exclude 0; seed-level Welch significance alone may reflect fixed-item sampling noise."
                    )

            if rel_pct_raw is not None and rel_pct_raw < 0.5:
                warnings.append(
                    f"Best treatment '{best_label}' gain is small ({rel_pct_raw:.2f}% relative); "
                    "apply simplicity criterion before keeping added complexity."
                )

        # Negative-control check (Popperian falsification check)
        for ck in control_keys:
            ctrl_vals = grouped[ck]
            ctrl_err_rate = cond_error_runs[ck] / max(1, cond_total_runs[ck])
            if non_error_active_runs[ck] == 0 and cond_error_runs[ck] > 0:
                survivorship_risk = True
                warnings.append(
                    f"100% crash rate on negative control '{ck}' ({cond_error_runs[ck]}/{cond_total_runs[ck]} failed); cannot verify Popperian control from crash-imputed values alone."
                )
            elif fail_value is None and cond_error_runs[ck] > 0 and ctrl_err_rate > 0.05:
                survivorship_risk = True
                warnings.append(
                    f"Negative-control survivorship risk on '{ck}': {cond_error_runs[ck]}/{cond_total_runs[ck]} ({ctrl_err_rate * 100:.1f}%) runs crashed; re-audit with --fail-value."
                )
            c_vs_b = welch_test(baseline_vals, ctrl_vals, direction)
            if c_vs_b["delta"] is not None and c_vs_b["delta"] > 0 and c_vs_b["p_value"] is not None and c_vs_b["p_value"] < 0.05:
                warnings.append(
                    f"Negative control '{ck}' significantly beat baseline (delta={c_vs_b['delta']:.6f}, p={c_vs_b['p_value']:.4f}); check for confounders."
                )
            # Superiority control gate applies only when expected_outcome == 'superiority'
            if expected_outcome == "superiority":
                if deterministic_eval:
                    if item_col and item_col in cols and item_grouped.get(ck) and item_grouped.get(best_label):
                        c_boot = _paired_bootstrap_ci(item_grouped[ck], item_grouped[best_label], direction, alpha=boot_alpha)
                        if c_boot is None or c_boot[2] < 5:
                            low_power_or_noise = True
                            warnings.append(
                                f"Negative-control paired comparison underpowered for '{best_label}' vs '{ck}' (<5 shared items)."
                            )
                        elif c_boot[1] <= 0.0:
                            control_failed = True
                            warnings.append(
                                f"Negative-control failure: '{best_label}' paired CI vs control '{ck}' ([{c_boot[0]:.6f}, {c_boot[1]:.6f}]) <= 0 — Popperian control falsifies mechanism claim."
                            )
                        elif c_boot[0] <= 0.0:
                            control_failed = True
                            warnings.append(
                                f"Negative-control failure: '{best_label}' did not significantly beat control '{ck}' (paired CI=[{c_boot[0]:.6f}, {c_boot[1]:.6f}] crosses 0)."
                            )
                    else:
                        b_vs_c = welch_test(ctrl_vals, best_vals, direction)
                        if b_vs_c["delta"] is not None and b_vs_c["delta"] <= 0:
                            control_failed = True
                            warnings.append(
                                f"Negative-control failure: '{best_label}' did not beat control '{ck}' (delta={b_vs_c['delta']:.6f})."
                            )
                        else:
                            low_power_or_noise = True
                            warnings.append(
                                f"--deterministic-eval with negative control '{ck}' requires --item-col to certify paired significance against control."
                            )
                else:
                    underpowered_ctrl = len(ctrl_vals) < 3 or len(best_vals) < 3
                    if underpowered_ctrl:
                        low_power_or_noise = True
                    b_vs_c = welch_test(ctrl_vals, best_vals, direction)
                    if b_vs_c["delta"] is not None:
                        if b_vs_c["delta"] <= 0:
                            control_failed = True
                            p_str = f"p={b_vs_c['p_value']:.4f}" if b_vs_c["p_value"] is not None else "n<2/std=0"
                            warnings.append(
                                f"Negative-control failure: '{best_label}' did not beat control '{ck}' "
                                f"(delta={b_vs_c['delta']:.6f}, {p_str}) — Popperian control falsifies mechanism claim."
                            )
                        elif b_vs_c["p_value"] is not None and b_vs_c["p_value"] >= 0.05:
                            if underpowered_ctrl:
                                warnings.append(
                                    f"Negative-control comparison underpowered for '{best_label}' vs '{ck}' (delta={b_vs_c['delta']:.6f}, p={b_vs_c['p_value']:.4f}, control n={len(ctrl_vals)}); rerun control across >= 3 seeds."
                                )
                            else:
                                control_failed = True
                                warnings.append(
                                    f"Negative-control failure: '{best_label}' did not significantly beat control '{ck}' "
                                    f"(delta={b_vs_c['delta']:.6f}, p={b_vs_c['p_value']:.4f}) — Popperian control falsifies mechanism claim."
                                )
                        elif b_vs_c["p_value"] is None:
                            low_power_or_noise = True
                            warnings.append(
                                f"Negative-control comparison underpowered/zero-variance for '{best_label}' vs '{ck}' (control n={len(ctrl_vals)}); rerun control across >= 3 seeds."
                            )

        # Guardrail regression & missing-guardrail check on best_label (including baseline coverage!)
        if guardrail_col and guardrail_col in cols and guardrail_direction:
            g_best_vals = guardrail_grouped.get(best_label, [])
            if g_base_incomplete or not g_best_vals or (non_error_active_runs[best_label] > 0 and len(g_best_vals) < non_error_active_runs[best_label]):
                guardrail_regressed = True
                warnings.append(
                    f"Incomplete/missing guardrail data on '{guardrail_col}': cannot verify guardrail parity for '{best_label}' vs baseline."
                )
            elif summary[best_label]["guardrail_regressed"]:
                guardrail_regressed = True
                g_best = statistics.mean(g_best_vals)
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

        # Spend parity & missing-cost check on best_label (active mean AND amortized spend per completed run)
        if cost_col and cost_col in cols:
            act_c = cost_grouped.get(best_label, [])
            all_c = cond_all_costs.get(best_label, [])
            comp_n = non_error_active_runs[best_label]
            if (
                c_base_incomplete
                or cond_missing_err_cost[best_label] > 0
                or cond_missing_disc_cost[best_label] > 0
                or (comp_n > 0 and len(act_c) < comp_n)
                or (comp_n == 0 and sum(all_c) > 0)
            ):
                cost_parity_violated = True
                warnings.append(
                    f"Incomplete/missing cost data on '{cost_col}': cannot verify spend parity for '{best_label}' vs baseline."
                )
            elif summary[best_label]["cost_parity_violated"] and act_c and c_base_active is not None:
                cost_parity_violated = True
                c_best_act = statistics.mean(act_c)
                c_best_amo = sum(all_c) / max(1, comp_n)
                act_ratio = (c_best_act / c_base_active) if c_base_active > 0 else (float("inf") if c_best_act > 0 else 1.0)
                amo_ref = c_base_amort if c_base_amort is not None else c_base_active
                amo_ratio = (c_best_amo / amo_ref) if amo_ref > 0 else (float("inf") if c_best_amo > 0 else 1.0)
                if amo_ratio > act_ratio:
                    c_rep, c_ref, ratio = c_best_amo, amo_ref, amo_ratio
                else:
                    c_rep, c_ref, ratio = c_best_act, c_base_active, act_ratio
                if c_ref == 0:
                    warnings.append(
                        f"Unmatched spend parity on '{cost_col}': '{best_label}' spends {c_rep:.4f}/completed-run vs. zero-cost baseline (0.0)."
                    )
                else:
                    warnings.append(
                        f"Unmatched spend parity on '{cost_col}': '{best_label}' spends {c_rep:.4f}/completed-run (active={c_best_act:.4f}, amortized={c_best_amo:.4f}) "
                        f"vs. baseline {c_ref:.4f} ({ratio:.2f}x; tolerance <= {1.0 + cost_parity_tol:.2f}x)."
                    )
    elif baseline_vals:
        if best_label is not None and cond_error_runs[best_label] > 0:
            survivorship_risk = True
            warnings.append(
                f"Targeted arm '{best_label}' had 100% crash/timeout rate ({cond_error_runs[best_label]}/{cond_total_runs[best_label]} failed); re-audit with --fail-value or diagnose failure."
            )
        elif best_label is not None and cond_discard_runs[best_label] > 0 and not include_discarded:
            warnings.append(
                f"Targeted arm '{best_label}' has 0 active runs because all {cond_discard_runs[best_label]} run(s) had discarded status; pass --include-discarded to audit them."
            )
        else:
            crashed_treats = [k for k in attempted_non_control_treatments if cond_error_runs[k] > 0]
            if crashed_treats and not active_treatments:
                survivorship_risk = True
                warnings.append(
                    f"All attempted treatment run(s) crashed/timed out ({crashed_treats}); re-audit with --fail-value or diagnose failure before claiming results."
                )
            elif not active_treatments:
                warnings.append("No active non-control treatment condition found to compare against baseline.")

    # Subgroup / regime heterogeneity analysis (--subgroup-col) with m_treatments * k_sg Holm-Bonferroni & per-subgroup survivorship
    subgroup_summary: Dict[str, Dict[str, Any]] = {}
    sg_sig_wins = 0
    sg_negative_count = 0
    sg_non_sig_pos_count = 0
    if subgroup_col and subgroup_col in cols and best_label and summary[best_label]["n"] > 0 and not summary[best_label]["is_baseline"]:
        all_sgs = sorted(
            sg for sg in set(subgroup_grouped.keys()) | set(subgroup_total_runs.keys())
            if (any(subgroup_total_runs[sg].get(b, 0) > 0 for b in all_baseline_declared) or any(subgroup_grouped[sg].get(b) for b in baseline_labels_seen))
            and (subgroup_total_runs[sg].get(best_label, 0) > 0 or bool(subgroup_grouped[sg].get(best_label)))
        )
        sg_raw: List[Tuple[str, List[float], List[float], Dict[str, Optional[float]], bool]] = []
        sg_pvals: List[Tuple[str, float]] = []
        for sg in all_sgs:
            sg_base = [v for b in baseline_labels_seen for v in subgroup_grouped[sg].get(b, [])]
            sg_best = subgroup_grouped[sg].get(best_label, [])
            sg_tot_b = sum(subgroup_total_runs[sg].get(b, 0) for b in all_baseline_declared)
            sg_err_b = sum(subgroup_error_runs[sg].get(b, 0) for b in all_baseline_declared)
            sg_tot_t = subgroup_total_runs[sg].get(best_label, 0)
            sg_err_t = subgroup_error_runs[sg].get(best_label, 0)
            sg_surv = (
                fail_value is None
                and ((sg_tot_t > 0 and sg_err_t / sg_tot_t > 0.05) or (sg_tot_b > 0 and sg_err_b / sg_tot_b > 0.05))
            )
            if sg_base and sg_best:
                wt_sg = welch_test(sg_base, sg_best, direction)
                sg_raw.append((sg, sg_base, sg_best, wt_sg, sg_surv))
                if wt_sg["p_value"] is not None:
                    sg_pvals.append((sg, wt_sg["p_value"]))
            else:
                subgroup_summary[sg] = {
                    "baseline_mean": _fmt_float(statistics.mean(sg_base), 6) if sg_base else None,
                    "best_mean": _fmt_float(statistics.mean(sg_best), 6) if sg_best else None,
                    "delta": None,
                    "p_value": None,
                    "p_adj_holm": None,
                    "significant_win": False,
                    "survivorship_risk": sg_surv,
                }
                if sg_surv:
                    sg_negative_count += 1

        sg_holm: Dict[str, float] = {}
        k_sg = max(1, len(all_sgs))
        m_sg_family = max(1, max(1, m_treatments) * k_sg)
        if sg_pvals:
            sorted_sg = sorted(sg_pvals, key=lambda x: x[1])
            rmax = 0.0
            for rank, (sg_name, pv) in enumerate(sorted_sg):
                adj = min(1.0, pv * max(1, m_sg_family - rank))
                rmax = max(rmax, adj)
                sg_holm[sg_name] = rmax

        sg_equiv_holm: Dict[str, float] = {}
        if (
            expected_outcome in ("equivalence", "non_superiority")
            and equivalence_margin is not None
            and equivalence_margin > 0
            and not deterministic_eval
        ):
            sg_equiv_pouts: List[Tuple[str, float]] = []
            for sg_name, sg_base, sg_best, wt_sg, sg_surv in sg_raw:
                if sg_surv or len(sg_base) < 3 or len(sg_best) < 3:
                    continue
                d_sg = wt_sg.get("delta")
                se_sg = wt_sg.get("se_diff")
                df_sg = wt_sg.get("welch_df")
                if d_sg is None or se_sg is None or se_sg <= 0.0 or df_sg is None:
                    continue
                if expected_outcome == "non_superiority" and d_sg > equivalence_margin:
                    t_out = (d_sg - equivalence_margin) / se_sg
                    sg_equiv_pouts.append((sg_name, 0.5 * student_t_two_sided_p(t_out, df_sg)))
                elif expected_outcome == "equivalence" and abs(d_sg) > equivalence_margin:
                    t_out = (abs(d_sg) - equivalence_margin) / se_sg
                    sg_equiv_pouts.append((sg_name, 0.5 * student_t_two_sided_p(t_out, df_sg)))
            if sg_equiv_pouts:
                sorted_eq = sorted(sg_equiv_pouts, key=lambda x: x[1])
                rmax_eq = 0.0
                for rank, (sg_name, pv_out) in enumerate(sorted_eq):
                    adj_out = min(1.0, pv_out * max(1, m_sg_family - rank))
                    rmax_eq = max(rmax_eq, adj_out)
                    sg_equiv_holm[sg_name] = rmax_eq

        sg_equiv_violations = 0
        for sg, sg_base, sg_best, wt_sg, sg_surv in sg_raw:
            sg_p_adj = sg_holm.get(sg)
            enough_n = deterministic_eval or (len(sg_base) >= 3 and len(sg_best) >= 3)
            # Use pre-filtered subgroup item buckets (honoring status/--fail-value/'unspecified') and never let unpaired Welch override deterministic paired bootstrap
            sg_det_sig = False
            sg_boot = None
            if deterministic_eval and item_col and item_col in cols:
                sg_b_items = subgroup_base_items.get(sg, {})
                sg_t_items = subgroup_treat_items.get(sg, {}).get(best_label, {})
                sg_boot = _paired_bootstrap_ci(sg_b_items, sg_t_items, direction, alpha=0.05 / max(1, m_sg_family))
                sg_det_sig = bool(sg_boot is not None and sg_boot[2] >= 5 and sg_boot[0] > 0.0)
            sg_sig_win = bool(
                not sg_surv
                and enough_n
                and wt_sg["delta"] is not None
                and wt_sg["delta"] > 0
                and (min_effect is None or wt_sg["delta"] >= min_effect)
                and (sg_det_sig if deterministic_eval else (sg_p_adj is not None and sg_p_adj < 0.05))
            )
            if (
                expected_outcome in ("equivalence", "non_superiority")
                and equivalence_margin is not None
                and equivalence_margin > 0
                and not sg_surv
                and enough_n
                and wt_sg["delta"] is not None
            ):
                if deterministic_eval and sg_boot is not None and sg_boot[2] >= 5:
                    if expected_outcome == "non_superiority":
                        if sg_boot[0] > equivalence_margin:
                            sg_equiv_violations += 1
                    elif sg_boot[0] > equivalence_margin or sg_boot[1] < -equivalence_margin:
                        sg_equiv_violations += 1
                elif deterministic_eval and wt_sg.get("se_diff") == 0.0 and len(sg_base) >= 3 and len(sg_best) >= 3:
                    if expected_outcome == "non_superiority" and wt_sg["delta"] > equivalence_margin:
                        sg_equiv_violations += 1
                    elif expected_outcome == "equivalence" and abs(wt_sg["delta"]) > equivalence_margin:
                        sg_equiv_violations += 1
                elif not deterministic_eval and sg_equiv_holm.get(sg, 1.0) < 0.05:
                    sg_equiv_violations += 1
            if sg_surv and wt_sg["delta"] is not None and wt_sg["delta"] > 0:
                survivorship_risk = True
                warnings.append(
                    f"Subgroup '{sg}' survivorship bias risk on '{best_label}': >5% crash rate dropped from subgroup mean; re-audit with --fail-value."
                )
            if sg_sig_win:
                sg_sig_wins += 1
            elif wt_sg["delta"] is not None:
                if wt_sg["delta"] <= 0:
                    sg_negative_count += 1
                else:
                    sg_non_sig_pos_count += 1
            subgroup_summary[sg] = {
                "baseline_mean": _fmt_float(statistics.mean(sg_base), 6),
                "best_mean": _fmt_float(statistics.mean(sg_best), 6),
                "delta": _fmt_float(wt_sg["delta"], 6) if wt_sg["delta"] is not None else None,
                "p_value": _fmt_float(wt_sg["p_value"], 6) if wt_sg["p_value"] is not None else None,
                "p_adj_holm": _fmt_float(sg_p_adj, 6) if sg_p_adj is not None else None,
                "significant_win": sg_sig_win,
                "survivorship_risk": sg_surv,
            }
    else:
        sg_equiv_violations = 0

    # Branch routing: errors -> no treatment -> survivorship/zero-var -> control fail -> equivalence/non-sup -> guardrail/cost -> global vs regime split
    if errors:
        branch = "BLOCKED_AUDIT_ERRORS"
    elif delta is None:
        branch = "INCONCLUSIVE_LOW_POWER" if survivorship_risk else "HOLD_NO_TREATMENT"
    elif survivorship_risk or zero_var_warning:
        branch = "INCONCLUSIVE_LOW_POWER"
    elif control_failed:
        branch = "NULL_OR_NEGATIVE"
    elif expected_outcome in ("equivalence", "non_superiority"):
        if equivalence_falsified:
            branch = "NULL_OR_NEGATIVE"
        elif guardrail_regressed or cost_parity_violated:
            branch = "GUARDRAIL_OR_COST_REGRESSION"
        elif sg_equiv_violations >= 1:
            warnings.append(
                f"Subgroup heterogeneity violates {expected_outcome}: {sg_equiv_violations} subgroup(s) significantly exceed margin +/-{equivalence_margin}."
            )
            branch = "PARTIAL_OR_REGIME_SPECIFIC"
        elif low_power_or_noise or not tost_equivalent:
            branch = "INCONCLUSIVE_LOW_POWER"
        else:
            branch = "STRONG_SUPPORT_EQUIVALENCE"
    elif guardrail_regressed or cost_parity_violated:
        branch = "GUARDRAIL_OR_COST_REGRESSION"
    elif delta > 0 and not low_power_or_noise:
        # Global test passed: ONLY downgrade to PARTIAL_OR_REGIME_SPECIFIC on genuine sign flip/null (delta <= 0), not Gelman & Stern noise
        if sg_sig_wins >= 1 and sg_negative_count >= 1:
            branch = "PARTIAL_OR_REGIME_SPECIFIC"
        else:
            branch = "STRONG_SUPPORT"
    elif sg_sig_wins >= 1 and (sg_negative_count + sg_non_sig_pos_count) >= 1:
        branch = "PARTIAL_OR_REGIME_SPECIFIC"
    elif delta <= 0:
        branch = "NULL_OR_NEGATIVE"
    else:
        branch = "INCONCLUSIVE_LOW_POWER"

    return {
        "errors": errors,
        "warnings": warnings,
        "status_counts": dict(status_counts),
        "best_condition": best_label,
        "best_mean": best_mean,
        "baseline_mean": _fmt_float(base_mean_raw, 6) if base_mean_raw is not None else None,
        "se_diff": _fmt_float(raw_se_diff, 6) if raw_se_diff is not None else None,
        "welch_t": round(raw_welch_t, 3) if raw_welch_t is not None else None,
        "welch_df": round(raw_welch_df, 2) if raw_welch_df is not None else None,
        "t_crit_05": round(raw_t_crit_05, 3) if raw_t_crit_05 is not None else None,
        "p_value": _fmt_float(raw_p_value, 6) if raw_p_value is not None else None,
        "p_adj_holm": _fmt_float(raw_p_adj_holm, 6) if raw_p_adj_holm is not None else None,
        "tost_equivalent": tost_equivalent,
        "paired_ci_95": paired_ci_95,
        "paired_ci_alpha": paired_ci_alpha,
        "total_cost": total_cost,
        "cost_col": cost_col,
        "template": "paired_benchmark_ab",
        "cost_means": {k: _fmt_float(statistics.mean(v), 6) for k, v in cost_grouped.items() if v},
        "subgroup_summary": subgroup_summary,
        "iteration_branch": branch,
        "summary": summary,
        "guardrail_means": {
            k: _fmt_float(statistics.mean(v), 6) for k, v in guardrail_grouped.items() if v
        },
    }


def student_t_cdf(t_val: float, df: float) -> float:
    if not math.isfinite(t_val) or not math.isfinite(df) or df <= 0.0:
        return 0.5
    p_two = student_t_two_sided_p(abs(t_val), df)
    return (1.0 - 0.5 * p_two) if t_val >= 0.0 else (0.5 * p_two)


def compute_power_mde(
    unit: str,
    sample_size: int,
    expected_effect: float,
    expected_sd: Optional[float] = None,
    baseline_rate: float = 0.5,
    num_treatment_arms: int = 1,
    alpha: float = 0.05,
    target_power: float = 0.80,
) -> Dict[str, Any]:
    """Pure-stdlib exact noncentral-t power and bisected Minimum Detectable Effect (MDE) estimator."""
    u = (unit or "").strip().lower()
    if u not in {"seeds", "paired_items", "paired_binary", "kendall_pairs"}:
        raise ValueError(f"Unsupported power unit '{unit}'; expected seeds | paired_items | paired_binary | kendall_pairs.")
    if type(sample_size) is not int or sample_size < 2:
        raise ValueError(f"sample_size={sample_size} must be an integer >= 2.")
    if not isinstance(expected_effect, (int, float)) or isinstance(expected_effect, bool) or not math.isfinite(expected_effect) or expected_effect <= 0.0:
        raise ValueError(f"expected_effect={expected_effect} must be a finite number > 0.")
    if type(num_treatment_arms) is not int or num_treatment_arms < 1:
        raise ValueError(f"num_treatment_arms={num_treatment_arms} must be an integer >= 1.")
    if not isinstance(alpha, (int, float)) or isinstance(alpha, bool) or not math.isfinite(alpha) or not (0.0 < alpha < 1.0):
        raise ValueError(f"alpha={alpha} must be a finite number in (0, 1).")
    if not isinstance(target_power, (int, float)) or isinstance(target_power, bool) or not math.isfinite(target_power) or not (0.0 < target_power < 1.0):
        raise ValueError(f"target_power={target_power} must be a finite number in (0, 1).")
    if not isinstance(baseline_rate, (int, float)) or isinstance(baseline_rate, bool) or not math.isfinite(baseline_rate) or not (0.0 < baseline_rate < 1.0):
        raise ValueError(f"baseline_rate={baseline_rate} must be a finite number in (0, 1).")

    if u == "paired_binary":
        if expected_effect >= 1.0:
            raise ValueError(f"expected_effect={expected_effect} for paired_binary must be strictly in (0, 1).")
        if expected_sd is not None:
            if isinstance(expected_sd, bool) or not math.isfinite(expected_sd) or expected_sd <= 0.0 or expected_sd > 1.0:
                raise ValueError(f"expected_sd={expected_sd} for paired_binary must be in (0, 1].")
        else:
            cands = [p for p in (baseline_rate + expected_effect, baseline_rate - expected_effect) if 0.0 <= p <= 1.0]
            if not cands:
                raise ValueError(
                    f"expected_effect={expected_effect} is unreachable from baseline_rate={baseline_rate} (both p0 +/- eff fall outside [0, 1])."
                )
    elif u == "kendall_pairs":
        if expected_effect > 2.0:
            raise ValueError(f"expected_effect={expected_effect} for kendall_pairs (delta Kendall tau) must be in (0, 2].")
    else:
        if expected_sd is None or isinstance(expected_sd, bool) or not math.isfinite(expected_sd) or expected_sd <= 0.0:
            raise ValueError(f"expected_sd (> 0) is required for unit='{u}'.")

    eff_alpha = alpha / float(num_treatment_arms)

    def _se_df(n: int) -> Tuple[float, float]:
        if u == "seeds":
            assert expected_sd is not None
            return expected_sd * math.sqrt(2.0 / float(n)), float(max(1, 2 * (n - 1)))
        if u == "paired_items":
            assert expected_sd is not None
            return expected_sd / math.sqrt(float(n)), float(max(1, n - 1))
        if u == "paired_binary":
            if expected_sd is not None:
                sd_b = expected_sd
            else:
                p0 = float(baseline_rate)
                cands = [p for p in (p0 + expected_effect, p0 - expected_effect) if 0.0 <= p <= 1.0]
                # Conservative paired binary variance under non-negative correlation >= Fréchet lower bound eff*(1-eff)
                var_b = max(
                    expected_effect * (1.0 - expected_effect),
                    p0 * (1.0 - p0) + max(p * (1.0 - p) for p in cands),
                )
                sd_b = math.sqrt(min(1.0, var_b))
            return sd_b / math.sqrt(float(n)), float(max(1, n - 1))
        # Asymptotic two-sample independent delta Kendall tau null variance: 2 * 2(2N+5)/(9N(N-1)) = 4(2N+5)/(9N(N-1))
        var_k = (4.0 * (2.0 * n + 5.0)) / (9.0 * n * max(1.0, float(n - 1)))
        return math.sqrt(var_k), 1e6

    def _power_at(n: int) -> Tuple[float, float, float, float]:
        s_n, d_n = _se_df(n)
        tc_n = student_t_crit_two_sided(d_n, eff_alpha)
        ncp_n = expected_effect / s_n if s_n > 0 else float("inf")
        pw_n = noncentral_t_two_sided_power(tc_n, d_n, ncp_n)
        return s_n, d_n, tc_n, pw_n

    se, df, t_crit, est_power = _power_at(sample_size)
    req_ncp = noncentral_t_required_ncp(t_crit, df, target_power)
    mde = req_ncp * se

    max_n = 100000
    min_n: Optional[int]
    if est_power >= target_power:
        _, _, _, pw2 = _power_at(2)
        if pw2 >= target_power:
            min_n = 2
        else:
            lo_n, hi_n = 2, sample_size
            while lo_n + 1 < hi_n:
                mid_n = (lo_n + hi_n) // 2
                if _power_at(mid_n)[3] >= target_power:
                    hi_n = mid_n
                else:
                    lo_n = mid_n
            min_n = hi_n
    else:
        lo_n, hi_n = sample_size, min(max_n, max(sample_size * 2, 10))
        while hi_n < max_n and _power_at(hi_n)[3] < target_power:
            lo_n = hi_n
            hi_n = min(max_n, hi_n * 2)
        if _power_at(hi_n)[3] < target_power:
            min_n = None
        else:
            while lo_n + 1 < hi_n:
                mid_n = (lo_n + hi_n) // 2
                if _power_at(mid_n)[3] >= target_power:
                    hi_n = mid_n
                else:
                    lo_n = mid_n
            min_n = hi_n

    return {
        "unit": u,
        "sample_size": sample_size,
        "num_treatment_arms": num_treatment_arms,
        "effective_alpha": round(eff_alpha, 6),
        "df": round(df, 2),
        "se": round(se, 6),
        "t_crit": round(t_crit, 3),
        "expected_effect": round(expected_effect, 6),
        "mde_80": round(mde, 6),
        "estimated_power": round(est_power, 4),
        "underpowered": est_power < target_power,
        "min_n_for_80_power": min_n,
    }


def _spearman_rank_corr(xs: List[float], ys: List[float]) -> Optional[float]:
    n = len(xs)
    if n < 3 or n != len(ys):
        return None

    def _ranks(vals: List[float]) -> List[float]:
        indexed = sorted(enumerate(vals), key=lambda kv: kv[1])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            avg_rank = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                r[indexed[k][0]] = avg_rank
            i = j + 1
        return r

    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0.0 or dy == 0.0:
        return None
    return num / (dx * dy)


def audit_scaling_extrapolation(
    rows: List[Dict[str, Any]],
    metric_col: str,
    scale_col: str,
    pred_col: str,
    holdout_scale: float,
    max_extrap_error: float,
    status_col: str = "status",
    status_col_explicit: bool = False,
    group_col: str = "condition",
    group_col_explicit: bool = False,
    target_arm: Optional[str] = None,
    baseline_pred_col: Optional[str] = None,
    cost_col: Optional[str] = None,
    cost_budget: Optional[float] = None,
) -> Dict[str, Any]:
    """Audit out-of-range scaling-law extrapolation: >=4 fit scales + held-out MAE <= bound (+ crash/cost/baseline checks)."""
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(holdout_scale, (int, float)) or isinstance(holdout_scale, bool) or not math.isfinite(holdout_scale):
        return {"errors": [f"Invalid --holdout-scale={holdout_scale!r}: must be a finite number."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}
    if not isinstance(max_extrap_error, (int, float)) or isinstance(max_extrap_error, bool) or not math.isfinite(max_extrap_error) or max_extrap_error <= 0.0:
        return {"errors": [f"Invalid --max-extrap-error={max_extrap_error!r}: must be a finite number > 0."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}
    if cost_budget is not None and (not math.isfinite(cost_budget) or cost_budget < 0.0):
        return {"errors": [f"Invalid --cost-budget={cost_budget!r}: must be finite >= 0."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}
    if not rows:
        return {"errors": ["No rows found in scaling log."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}

    cols = set().union(*(r.keys() for r in rows))
    for req in (metric_col, scale_col, pred_col):
        if req not in cols:
            errors.append(f"Scaling extrapolation requires column '{req}', not found in {sorted(cols)}.")
    if status_col_explicit and status_col not in cols:
        errors.append(f"Explicit --status-col '{status_col}' not found in {sorted(cols)}.")
    if (group_col_explicit or target_arm is not None) and group_col not in cols:
        errors.append(f"Grouping column '{group_col}' not found in {sorted(cols)}.")
    if baseline_pred_col and baseline_pred_col not in cols:
        errors.append(f"Baseline prediction column '{baseline_pred_col}' not found in {sorted(cols)}.")
    if cost_col and cost_col not in cols:
        errors.append(f"Cost column '{cost_col}' not found in {sorted(cols)}.")
    if errors:
        return {"errors": errors, "warnings": warnings, "iteration_branch": "BLOCKED_AUDIT_ERRORS"}

    total_cost_acc = 0.0
    cost_entries_seen = 0
    total_arm_rows = 0
    err_arm_rows = 0
    matched_arm_any = False

    train_scales: Set[float] = set()
    holdout_abs_errs: List[float] = []
    holdout_rel_errs: List[float] = []
    baseline_abs_errs: List[float] = []
    holdout_scales_seen: Set[float] = set()

    for idx, r in enumerate(rows, start=1):
        if cost_col and cost_col in cols:
            cv = to_float(r.get(cost_col))
            if cv is not None:
                if cv < 0.0:
                    errors.append(f"Row {idx}: negative cost {cv} in '{cost_col}'.")
                else:
                    total_cost_acc += cv
                    cost_entries_seen += 1

        if target_arm is not None:
            arm_lbl = str(r.get(group_col, "") or "").strip()
            if arm_lbl.lower() != target_arm.strip().lower():
                continue
            matched_arm_any = True

        st = str(r.get(status_col, "ok") or "ok").strip().lower()
        if st in EXCLUDED_DISCARD_STATUSES:
            continue
        total_arm_rows += 1
        if st in EXCLUDED_ERROR_STATUSES:
            err_arm_rows += 1
            continue

        sc = to_float(r.get(scale_col))
        ac = to_float(r.get(metric_col))
        pr = to_float(r.get(pred_col))
        if sc is None:
            errors.append(f"Row {idx}: non-numeric or NaN scale value in '{scale_col}' on active row.")
            continue
        if ac is None:
            errors.append(f"Row {idx}: non-numeric or NaN metric value in '{metric_col}' on active row.")
            continue

        if sc < holdout_scale:
            train_scales.add(sc)
        else:
            holdout_scales_seen.add(sc)
            if pr is None:
                errors.append(f"Row {idx}: missing or non-numeric predicted value '{pred_col}' on held-out scale={sc}.")
                continue
            ae = abs(ac - pr)
            holdout_abs_errs.append(ae)
            if ac != 0.0:
                holdout_rel_errs.append(ae / abs(ac))
            if baseline_pred_col:
                bpr = to_float(r.get(baseline_pred_col))
                if bpr is None:
                    errors.append(f"Row {idx}: missing or non-numeric baseline prediction '{baseline_pred_col}' on held-out scale={sc}.")
                else:
                    baseline_abs_errs.append(abs(ac - bpr))

    if target_arm is not None and not matched_arm_any:
        errors.append(f"Specified --target-arm '{target_arm}' not found in '{group_col}'.")

    total_cost: Optional[float] = round(total_cost_acc, 6) if cost_entries_seen > 0 else None
    if cost_budget is not None and total_cost is not None and total_cost > cost_budget:
        errors.append(f"Budget overrun on '{cost_col}': cumulative spend {total_cost:.4f} exceeds budget {cost_budget:.4f}.")

    if len(train_scales) < 4:
        errors.append(
            f"Scaling extrapolation requires >=4 distinct fit scale points below holdout_scale={holdout_scale}; found {len(train_scales)}."
        )
    if not holdout_abs_errs:
        errors.append(f"No valid held-out extrapolation rows found at {scale_col} >= {holdout_scale}.")
    if errors:
        return {
            "errors": errors,
            "warnings": warnings,
            "template": "scaling_extrapolation",
            "train_scale_count": len(train_scales),
            "holdout_scale_count": len(holdout_scales_seen),
            "total_cost": total_cost,
            "iteration_branch": "BLOCKED_AUDIT_ERRORS",
        }

    crash_rate = (err_arm_rows / float(total_arm_rows)) if total_arm_rows > 0 else 0.0
    survivorship_risk = crash_rate > 0.05
    if survivorship_risk:
        warnings.append(
            f"Survivorship bias risk in scaling_extrapolation: {err_arm_rows}/{total_arm_rows} ({crash_rate * 100:.1f}%) runs crashed/OOMed and were dropped."
        )

    mae = statistics.mean(holdout_abs_errs)
    max_err = max(holdout_abs_errs)
    mean_rel = statistics.mean(holdout_rel_errs) if holdout_rel_errs else None
    baseline_mae = statistics.mean(baseline_abs_errs) if baseline_abs_errs else None
    beat_baseline = (baseline_mae is None) or (mae < baseline_mae)
    passed = mae <= max_extrap_error

    if not passed:
        warnings.append(
            f"Held-out scaling extrapolation MAE={mae:.6f} exceeds pre-registered --max-extrap-error={max_extrap_error:.6f}."
        )
    if not beat_baseline and baseline_mae is not None:
        warnings.append(
            f"Proposed scaling law MAE={mae:.6f} failed to beat baseline law '{baseline_pred_col}' MAE={baseline_mae:.6f}."
        )

    if survivorship_risk:
        branch = "INCONCLUSIVE_LOW_POWER"
    elif passed and beat_baseline:
        branch = "STRONG_SUPPORT"
    else:
        branch = "NULL_OR_NEGATIVE"

    return {
        "errors": errors,
        "warnings": warnings,
        "template": "scaling_extrapolation",
        "train_scale_count": len(train_scales),
        "holdout_scale_count": len(holdout_scales_seen),
        "holdout_n": len(holdout_abs_errs),
        "holdout_mae": round(mae, 6),
        "holdout_max_error": round(max_err, 6),
        "holdout_mean_rel_error": round(mean_rel, 6) if mean_rel is not None else None,
        "baseline_holdout_mae": round(baseline_mae, 6) if baseline_mae is not None else None,
        "max_extrap_error": max_extrap_error,
        "crash_rate": round(crash_rate, 4),
        "total_cost": total_cost,
        "cost_col": cost_col,
        "iteration_branch": branch,
    }


def audit_mechanistic_intervention(
    rows: List[Dict[str, Any]],
    metric_col: str,
    dose_col: str,
    expected_monotonicity: str = "increasing",
    min_spearman: float = 0.80,
    group_col: str = "condition",
    group_col_explicit: bool = False,
    control_labels: Optional[List[str]] = None,
    status_col: str = "status",
    status_col_explicit: bool = False,
    min_effect: Optional[float] = None,
) -> Dict[str, Any]:
    """Audit causal mechanistic dose-response curves (>=5 doses or >=3 replicated doses + per-control isolation)."""
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(min_spearman, (int, float)) or isinstance(min_spearman, bool) or not math.isfinite(min_spearman) or not (0.0 < min_spearman <= 1.0):
        return {"errors": [f"Invalid --min-spearman={min_spearman!r}: must be finite in (0, 1]."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}
    if min_effect is not None and (isinstance(min_effect, bool) or not math.isfinite(min_effect) or min_effect <= 0.0):
        return {"errors": [f"Invalid --min-effect={min_effect!r}: must be finite > 0."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}
    if not rows:
        return {"errors": ["No rows found in mechanistic log."], "warnings": [], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}

    cols = set().union(*(r.keys() for r in rows))
    for req in (metric_col, dose_col):
        if req not in cols:
            errors.append(f"Mechanistic intervention requires column '{req}', not found in {sorted(cols)}.")
    if status_col_explicit and status_col not in cols:
        errors.append(f"Explicit --status-col '{status_col}' not found in {sorted(cols)}.")
    ctrl_set = {c.strip().lower() for c in (control_labels or []) if c.strip()}
    if (group_col_explicit or ctrl_set) and group_col not in cols:
        errors.append(f"Grouping column '{group_col}' required for mechanistic controls/grouping, not found in {sorted(cols)}.")
    if errors:
        return {"errors": errors, "warnings": warnings, "iteration_branch": "BLOCKED_AUDIT_ERRORS"}

    active_by_dose: Dict[float, List[float]] = defaultdict(list)
    ctrl_by_label_and_dose: Dict[str, Dict[float, List[float]]] = defaultdict(lambda: defaultdict(list))
    active_total = 0
    active_err = 0
    ctrl_total: Dict[str, int] = defaultdict(int)
    ctrl_err: Dict[str, int] = defaultdict(int)

    for idx, r in enumerate(rows, start=1):
        st = str(r.get(status_col, "ok") or "ok").strip().lower()
        if st in EXCLUDED_DISCARD_STATUSES:
            continue
        cond = str(r.get(group_col, "intervention") or "intervention").strip().lower() if group_col in cols else "intervention"
        is_ctrl = cond in ctrl_set
        if is_ctrl:
            ctrl_total[cond] += 1
        else:
            active_total += 1
        if st in EXCLUDED_ERROR_STATUSES:
            if is_ctrl:
                ctrl_err[cond] += 1
            else:
                active_err += 1
            continue

        dv = to_float(r.get(dose_col))
        mv = to_float(r.get(metric_col))
        if dv is None:
            errors.append(f"Row {idx}: non-numeric or NaN dose value in '{dose_col}' on active row.")
            continue
        if mv is None:
            errors.append(f"Row {idx}: non-numeric or NaN metric value in '{metric_col}' on active row.")
            continue
        if is_ctrl:
            ctrl_by_label_and_dose[cond][dv].append(mv)
        else:
            active_by_dose[dv].append(mv)

    if len(active_by_dose) < 3:
        errors.append(
            f"Mechanistic intervention requires >=3 distinct '{dose_col}' levels; found {len(active_by_dose)}."
        )
    for req_ctrl in sorted(ctrl_set):
        c_doses = ctrl_by_label_and_dose.get(req_ctrl, {})
        if len(c_doses) < 2:
            errors.append(
                f"Specified negative control '{req_ctrl}' has only {len(c_doses)} active dose level(s) (<2); cannot verify causal specificity."
            )
    if errors:
        return {"errors": errors, "warnings": warnings, "template": "mechanistic_intervention", "iteration_branch": "BLOCKED_AUDIT_ERRORS"}

    doses = sorted(active_by_dose.keys())
    means = [statistics.mean(active_by_dose[d]) for d in doses]
    rho = _spearman_rank_corr(doses, means)
    signed_rho = (-rho if expected_monotonicity == "decreasing" else rho) if rho is not None else None
    active_span = abs(means[-1] - means[0])
    signed_span = (means[0] - means[-1]) if expected_monotonicity == "decreasing" else (means[-1] - means[0])
    full_range = max(means) - min(means)

    survivorship_risk = False
    if active_total > 0 and (active_err / float(active_total)) > 0.05:
        survivorship_risk = True
        warnings.append(f"Active intervention survivorship bias risk: {active_err}/{active_total} runs crashed/failed.")
    for c_lbl in sorted(ctrl_set):
        ct = ctrl_total.get(c_lbl, 0)
        ce = ctrl_err.get(c_lbl, 0)
        if ct > 0 and (ce / float(ct)) > 0.05:
            survivorship_risk = True
            warnings.append(f"Negative control '{c_lbl}' survivorship bias risk: {ce}/{ct} runs crashed/failed.")

    ctrl_rhos: Dict[str, Optional[float]] = {}
    ctrl_failed = False
    for c_lbl in sorted(ctrl_set):
        c_map = ctrl_by_label_and_dose[c_lbl]
        cdoses = sorted(c_map.keys())
        cmeans = [statistics.mean(c_map[d]) for d in cdoses]
        c_rho = _spearman_rank_corr(cdoses, cmeans)
        ctrl_rhos[c_lbl] = round(c_rho, 4) if c_rho is not None else None
        # Amplitude max-min catches BOTH same-direction shifts AND non-monotonic/opposite control spikes!
        c_amp = max(cmeans) - min(cmeans)
        ref_span = max(active_span, full_range)
        if ref_span > 0.0 and c_amp >= 0.5 * ref_span:
            ctrl_failed = True
            warnings.append(
                f"Negative control '{c_lbl}' varied with amplitude {c_amp:.6f} (>=50% of active span {ref_span:.6f}) — causal specificity falsified."
            )

    low_vals = active_by_dose[doses[0]]
    high_vals = active_by_dose[doses[-1]]
    ep_dir = "lower" if expected_monotonicity == "decreasing" else "higher"
    ep_wt = welch_test(low_vals, high_vals, ep_dir)
    ep_p = ep_wt.get("p_value")
    ep_delta = ep_wt.get("delta")
    has_replicated_endpoints = len(low_vals) >= 3 and len(high_vals) >= 3
    replicated_endpoints_sig = bool(has_replicated_endpoints and ep_p is not None and ep_p < 0.05 and ep_delta is not None and ep_delta > 0.0)

    if ctrl_failed:
        branch = "NULL_OR_NEGATIVE"
    elif survivorship_risk:
        branch = "INCONCLUSIVE_LOW_POWER"
    elif full_range == 0.0:
        branch = "NULL_OR_NEGATIVE"
        warnings.append("Dose-response curve is completely flat (zero span across all dose levels).")
    elif signed_rho is not None and signed_rho <= 0.0:
        branch = "NULL_OR_NEGATIVE"
        warnings.append(f"Dose-response trend ({expected_monotonicity}) failed: Spearman rho={rho:.3f}.")
    elif signed_rho is not None and signed_rho >= min_spearman:
        if len(doses) < 5 and not replicated_endpoints_sig:
            branch = "INCONCLUSIVE_LOW_POWER"
            warnings.append(
                f"Underpowered dose-response: only {len(doses)} dose levels without replicated endpoint separation "
                f"(n_low={len(low_vals)}, n_high={len(high_vals)}, endpoint p={ep_p}); supply >=5 dose levels (exact permutation p<=0.0083) or >=3 replicates per endpoint with Welch p<0.05."
            )
        elif has_replicated_endpoints and (ep_p is None or ep_p >= 0.05 or ep_delta is None or ep_delta <= 0.0):
            branch = "INCONCLUSIVE_LOW_POWER"
            warnings.append(
                f"Replicated endpoints (dose {doses[0]} vs {doses[-1]}) are not statistically separated (Welch p={ep_p})."
            )
        elif min_effect is not None and signed_span < min_effect:
            branch = "INCONCLUSIVE_LOW_POWER"
            warnings.append(
                f"Active dose-response span ({signed_span:.6f}) is below pre-registered --min-effect {min_effect:.6f}."
            )
        else:
            branch = "STRONG_SUPPORT"
    else:
        branch = "INCONCLUSIVE_LOW_POWER"
        warnings.append(f"Weak dose-response monotonicity: Spearman rho={rho} (required signed rho >= {min_spearman:.2f}).")

    first_ctrl_rho = next(iter(ctrl_rhos.values()), None) if ctrl_rhos else None
    return {
        "errors": errors,
        "warnings": warnings,
        "template": "mechanistic_intervention",
        "dose_levels": doses,
        "dose_means": [round(m, 6) for m in means],
        "active_span": round(signed_span, 6),
        "endpoint_p_value": _fmt_float(ep_p, 6) if ep_p is not None else None,
        "spearman_rho": round(rho, 4) if rho is not None else None,
        "control_spearman_rho": first_ctrl_rho,
        "control_spearman_rhos": ctrl_rhos,
        "iteration_branch": branch,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Statistical auditor & power/MDE calculator for empirical ML & AI-agent experiment logs.")
    parser.add_argument("--power-check", action="store_true", help="Run standalone pre-run power/MDE calculation instead of auditing a log file.")
    parser.add_argument("--power-unit", choices=["seeds", "paired_items", "paired_binary", "kendall_pairs"], default="paired_binary")
    parser.add_argument("--sample-size", type=int, default=None, help="Sample size (seeds per arm or paired items/pairs) for --power-check.")
    parser.add_argument("--expected-effect", type=float, default=None, help="Target effect size for --power-check.")
    parser.add_argument("--expected-sd", type=float, default=None, help="Expected std across seeds/items for --power-check.")
    parser.add_argument("--baseline-rate", type=float, default=0.5, help="Baseline pass rate for paired_binary --power-check.")
    parser.add_argument("--num-arms", type=int, default=1, help="Number of treatment arms (Holm/Bonferroni alpha=0.05/m) for --power-check.")
    parser.add_argument("--template", choices=["paired_benchmark_ab", "pareto_efficiency_tost", "scaling_extrapolation", "mechanistic_intervention"], default="paired_benchmark_ab", help="Experiment audit template (default: paired_benchmark_ab).")
    parser.add_argument("--input", default=None, help="Path to results.tsv, results.csv, or results.json.")
    parser.add_argument("--metric", default=None, help="Primary metric column name (e.g. val_bpb, pass_at_1, latency_ms).")
    parser.add_argument("--direction", choices=["lower", "higher"], default=None, help="Whether lower or higher metric is better.")
    parser.add_argument("--group-col", default=None, help="Grouping column name (default: 'condition', falls back to 'description').")
    parser.add_argument("--status-col", default=None, help="Status column name (default: 'status').")
    parser.add_argument("--baseline-label", default=None, help="Exact case-insensitive baseline label (default: 'baseline'; overrides is_baseline column when passed explicitly).")
    parser.add_argument("--baseline-regex", default=None, help="Optional regex for matching baseline labels.")
    parser.add_argument("--control-labels", default="", help="Optional comma-separated negative-control condition labels.")
    parser.add_argument("--target-arm", default=None, help="Optional specific treatment condition label to audit instead of argmax.")
    parser.add_argument("--subgroup-col", default=None, help="Optional subgroup/regime column to detect PARTIAL_OR_REGIME_SPECIFIC splits.")
    parser.add_argument("--item-col", default=None, help="Optional item/problem ID column for deterministic paired bootstrap CI.")
    parser.add_argument("--guardrail-col", default=None, help="Optional guardrail metric column name.")
    parser.add_argument("--guardrail-direction", choices=["lower", "higher"], default=None, help="Better direction for guardrail metric.")
    parser.add_argument("--guardrail-max-regression", type=float, default=0.0, help="Allowed guardrail regression percent before warning.")
    parser.add_argument("--quality-col", default=None, help="Quality metric column for --template pareto_efficiency_tost TOST non-inferiority gate.")
    parser.add_argument("--quality-direction", choices=["lower", "higher"], default="higher", help="Better direction for --quality-col.")
    parser.add_argument("--quality-deterministic", action="store_true", help="Acknowledge deterministic/lossless quality evaluation in pareto_efficiency_tost (allows exact delta=0.0 lossless certification alongside noisy wall-clock speedups).")
    parser.add_argument("--non-inferiority-margin", type=float, default=None, help="Allowed absolute quality drop margin for --template pareto_efficiency_tost.")
    parser.add_argument("--scale-col", default=None, help="Scale column for --template scaling_extrapolation.")
    parser.add_argument("--pred-col", default=None, help="Predicted metric column for --template scaling_extrapolation.")
    parser.add_argument("--baseline-pred-col", default=None, help="Optional competing baseline scaling-law prediction column for --template scaling_extrapolation.")
    parser.add_argument("--holdout-scale", type=float, default=None, help="Held-out minimum scale for --template scaling_extrapolation.")
    parser.add_argument("--max-extrap-error", type=float, default=None, help="Pre-registered held-out MAE bound for --template scaling_extrapolation.")
    parser.add_argument("--dose-col", default=None, help="Intervention strength/dose column for --template mechanistic_intervention.")
    parser.add_argument("--expected-monotonicity", choices=["increasing", "decreasing"], default="increasing", help="Predicted dose-response direction for --template mechanistic_intervention.")
    parser.add_argument("--min-spearman", type=float, default=0.80, help="Minimum signed Spearman rho for --template mechanistic_intervention.")
    parser.add_argument("--cost-col", default=None, help="Optional compute/API cost column (e.g. api_cost_usd, gpu_hours, tokens).")
    parser.add_argument("--cost-budget", type=float, default=None, help="Optional total cumulative spend cap for --cost-col.")
    parser.add_argument("--cost-parity-tol", type=float, default=0.10, help="Allowed treatment-over-baseline spend fraction (default: 0.10 = 10%%).")
    parser.add_argument("--min-effect", type=float, default=None, help="Optional pre-registered minimum absolute effect size for STRONG_SUPPORT.")
    parser.add_argument("--equivalence-margin", type=float, default=None, help="Optional TOST equivalence / non-superiority margin (+/-) for consensus_refutation nulls.")
    parser.add_argument("--expected-outcome", choices=["superiority", "equivalence", "non_superiority"], default="superiority", help="Expected outcome type ('equivalence' or 'non_superiority' with --equivalence-margin for consensus_refutation).")
    parser.add_argument("--fail-value", type=float, default=None, help="Optional intent-to-treat score assigned to crash/timeout rows (must not be better than baseline).")
    parser.add_argument("--deterministic-eval", action="store_true", help="Acknowledge deterministic evaluation (requires --item-col or --paired-ci-lower > 0 for STRONG_SUPPORT).")
    parser.add_argument("--paired-ci-lower", type=float, default=None, help="Optional precomputed paired item-level 95%% CI lower bound (in improving direction) for --deterministic-eval.")
    parser.add_argument("--include-discarded", action="store_true", help="Include status='discard' rows in active comparisons.")
    parser.add_argument("--json", action="store_true", help="Output full report as JSON.")
    args = parser.parse_args()

    if args.power_check:
        if args.sample_size is None or args.expected_effect is None:
            print("ERROR: --power-check requires --sample-size and --expected-effect.", file=sys.stderr)
            return 2
        try:
            prep = compute_power_mde(
                unit=args.power_unit,
                sample_size=args.sample_size,
                expected_effect=args.expected_effect,
                expected_sd=args.expected_sd,
                baseline_rate=args.baseline_rate,
                num_treatment_arms=args.num_arms,
            )
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(prep, indent=2))
        else:
            min_n_str = str(prep["min_n_for_80_power"]) if prep["min_n_for_80_power"] is not None else ">100000"
            print(f"Power/MDE Check ({prep['unit']}, n={prep['sample_size']}, m={prep['num_treatment_arms']}, alpha={prep['effective_alpha']}):")
            print(f"  SE={prep['se']} | df={prep['df']} | t_crit={prep['t_crit']} | MDE(80%)={prep['mde_80']}")
            print(f"  Expected effect={prep['expected_effect']} | Estimated power={prep['estimated_power'] * 100:.1f}% | Min n for 80%={min_n_str}")
        return 1 if prep["underpowered"] else 0

    if not args.input or not args.metric:
        print("ERROR: --input and --metric are required unless using --power-check.", file=sys.stderr)
        return 2

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    try:
        rows = load_rows(path)
    except (json.JSONDecodeError, ValueError, OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: failed to parse {path}: {exc}", file=sys.stderr)
        return 2

    ctrl_list = [c.strip() for c in args.control_labels.split(",") if c.strip()]

    if args.template == "scaling_extrapolation":
        if not args.scale_col or not args.pred_col or args.holdout_scale is None or args.max_extrap_error is None:
            print("ERROR: --template scaling_extrapolation requires --scale-col, --pred-col, --holdout-scale, and --max-extrap-error.", file=sys.stderr)
            return 2
        srep = audit_scaling_extrapolation(
            rows,
            metric_col=args.metric,
            scale_col=args.scale_col,
            pred_col=args.pred_col,
            holdout_scale=args.holdout_scale,
            max_extrap_error=args.max_extrap_error,
            status_col=args.status_col if args.status_col is not None else "status",
            status_col_explicit=args.status_col is not None,
            group_col=args.group_col if args.group_col is not None else "condition",
            group_col_explicit=args.group_col is not None,
            target_arm=args.target_arm,
            baseline_pred_col=args.baseline_pred_col,
            cost_col=args.cost_col,
            cost_budget=args.cost_budget,
        )
        if args.json:
            print(json.dumps(srep, indent=2))
        else:
            b_str = f", baseline_mae={srep['baseline_holdout_mae']}" if srep.get("baseline_holdout_mae") is not None else ""
            print(f"Scaling Extrapolation Audit: {path} -> {srep['iteration_branch']} (holdout_mae={srep.get('holdout_mae')}, bound={args.max_extrap_error}{b_str})")
            print(f"Errors: {len(srep['errors'])} | Warnings: {len(srep['warnings'])}")
            for e in srep["errors"]:
                print(f"  [ERROR] {e}")
            for w in srep["warnings"]:
                print(f"  [WARN]  {w}")
        return 1 if srep["errors"] else 0

    if args.template == "mechanistic_intervention":
        if not args.dose_col:
            print("ERROR: --template mechanistic_intervention requires --dose-col.", file=sys.stderr)
            return 2
        mrep = audit_mechanistic_intervention(
            rows,
            metric_col=args.metric,
            dose_col=args.dose_col,
            expected_monotonicity=args.expected_monotonicity,
            min_spearman=args.min_spearman,
            group_col=args.group_col if args.group_col is not None else "condition",
            group_col_explicit=args.group_col is not None,
            control_labels=ctrl_list,
            status_col=args.status_col if args.status_col is not None else "status",
            status_col_explicit=args.status_col is not None,
            min_effect=args.min_effect,
        )
        if args.json:
            print(json.dumps(mrep, indent=2))
        else:
            print(f"Mechanistic Intervention Audit: {path} -> {mrep['iteration_branch']} (Spearman rho={mrep.get('spearman_rho')}, endpoint_p={mrep.get('endpoint_p_value')})")
            print(f"Errors: {len(mrep['errors'])} | Warnings: {len(mrep['warnings'])}")
            for e in mrep["errors"]:
                print(f"  [ERROR] {e}")
            for w in mrep["warnings"]:
                print(f"  [WARN]  {w}")
        return 1 if mrep["errors"] else 0

    if not args.direction:
        print("ERROR: --direction (lower|higher) is required for paired_benchmark_ab and pareto_efficiency_tost.", file=sys.stderr)
        return 2

    report = audit_rows(
        rows,
        metric_col=args.metric,
        direction=args.direction,
        group_col=args.group_col if args.group_col is not None else "condition",
        group_col_explicit=args.group_col is not None,
        status_col=args.status_col if args.status_col is not None else "status",
        status_col_explicit=args.status_col is not None,
        baseline_label=args.baseline_label if args.baseline_label is not None else "baseline",
        baseline_label_explicit=args.baseline_label is not None,
        baseline_regex=args.baseline_regex,
        control_labels=ctrl_list,
        target_arm=args.target_arm,
        subgroup_col=args.subgroup_col,
        item_col=args.item_col,
        guardrail_col=args.guardrail_col,
        guardrail_direction=args.guardrail_direction,
        guardrail_max_regression_pct=args.guardrail_max_regression,
        cost_col=args.cost_col,
        cost_budget=args.cost_budget,
        cost_parity_tol=args.cost_parity_tol,
        min_effect=args.min_effect,
        equivalence_margin=args.equivalence_margin,
        expected_outcome=args.expected_outcome,
        fail_value=args.fail_value,
        deterministic_eval=args.deterministic_eval,
        paired_ci_lower=args.paired_ci_lower,
        include_discarded=args.include_discarded,
    )

    if args.template == "pareto_efficiency_tost":
        report["template"] = "pareto_efficiency_tost"
        if not args.quality_col or args.non_inferiority_margin is None or not math.isfinite(args.non_inferiority_margin) or args.non_inferiority_margin <= 0:
            report["errors"].append(
                "--template pareto_efficiency_tost requires --quality-col and positive finite --non-inferiority-margin."
            )
            report["iteration_branch"] = "BLOCKED_AUDIT_ERRORS"
        elif not report["errors"] and report["best_condition"]:
            # Quality non-inferiority: flip direction so "worse quality" = positive delta tested against non_superiority margin!
            inv_dir = "lower" if args.quality_direction == "higher" else "higher"
            qrep = audit_rows(
                rows,
                metric_col=args.quality_col,
                direction=inv_dir,
                group_col=args.group_col if args.group_col is not None else "condition",
                group_col_explicit=args.group_col is not None,
                status_col=args.status_col if args.status_col is not None else "status",
                status_col_explicit=args.status_col is not None,
                baseline_label=args.baseline_label if args.baseline_label is not None else "baseline",
                baseline_label_explicit=args.baseline_label is not None,
                baseline_regex=args.baseline_regex,
                control_labels=ctrl_list,
                target_arm=report["best_condition"],
                subgroup_col=args.subgroup_col,
                item_col=args.item_col,
                equivalence_margin=args.non_inferiority_margin,
                expected_outcome="non_superiority",
                fail_value=None,
                deterministic_eval=(args.deterministic_eval or args.quality_deterministic),
                include_discarded=args.include_discarded,
            )
            qni_out: Dict[str, Any] = {
                "quality_col": args.quality_col,
                "margin": args.non_inferiority_margin,
                "tost_non_inferior": qrep["tost_equivalent"],
                "branch": qrep["iteration_branch"],
                "baseline_mean": qrep["baseline_mean"],
                "best_mean": qrep["best_mean"],
            }
            if qrep["subgroup_summary"]:
                qni_out["subgroup_summary"] = qrep["subgroup_summary"]
            report["quality_non_inferiority"] = qni_out
            if qrep["errors"]:
                report["errors"].extend(qrep["errors"])
                report["iteration_branch"] = "BLOCKED_AUDIT_ERRORS"
            elif qrep["iteration_branch"] == "NULL_OR_NEGATIVE":
                report["warnings"].append(
                    f"Pareto efficiency quality violation: '{args.quality_col}' degraded beyond non-inferiority margin {args.non_inferiority_margin}."
                )
                if report["iteration_branch"] in ("STRONG_SUPPORT", "PARTIAL_OR_REGIME_SPECIFIC"):
                    report["iteration_branch"] = "GUARDRAIL_OR_COST_REGRESSION"
            elif qrep["iteration_branch"] == "PARTIAL_OR_REGIME_SPECIFIC":
                report["warnings"].append(
                    f"Pareto efficiency subgroup quality violation: '{args.quality_col}' degraded beyond non-inferiority margin {args.non_inferiority_margin} in >=1 subgroup."
                )
                if report["iteration_branch"] == "STRONG_SUPPORT":
                    report["iteration_branch"] = "PARTIAL_OR_REGIME_SPECIFIC"
            elif qrep["iteration_branch"] != "STRONG_SUPPORT_EQUIVALENCE":
                report["warnings"].append(
                    f"Pareto efficiency quality non-inferiority underpowered/inconclusive on '{args.quality_col}' (margin={args.non_inferiority_margin})."
                )
                for qw in qrep["warnings"]:
                    if "quality-deterministic" in qw or "Zero variance" in qw:
                        report["warnings"].append(qw)
                if report["iteration_branch"] in ("STRONG_SUPPORT", "PARTIAL_OR_REGIME_SPECIFIC"):
                    report["iteration_branch"] = "INCONCLUSIVE_LOW_POWER"

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Results Audit: {path} (metric={args.metric}, {args.direction} is better, expected={args.expected_outcome})")
        print(f"Iteration Branch: {report['iteration_branch']}")
        print(f"Statuses: {report['status_counts']}")
        print(f"Baseline mean: {report['baseline_mean']} | Best: {report['best_condition']} ({report['best_mean']})")
        if report["welch_t"] is not None:
            holm_s = f", p_holm={report['p_adj_holm']}" if report["p_adj_holm"] is not None else ""
            print(f"Best Welch t={report['welch_t']} (df={report['welch_df']}, t_crit={report['t_crit_05']}, p={report['p_value']}{holm_s}, SE_diff={report['se_diff']})")
        if report["tost_equivalent"] is not None:
            tost_lbl = "TOST Non-Superiority" if args.expected_outcome == "non_superiority" else "TOST Equivalence"
            print(f"{tost_lbl} (+/- {args.equivalence_margin}): {report['tost_equivalent']}")
        if report["paired_ci_95"] is not None:
            ci_pct = (1.0 - (report["paired_ci_alpha"] or 0.05)) * 100.0
            print(f"Paired Bootstrap {ci_pct:.1f}% CI (alpha={report['paired_ci_alpha']}): {report['paired_ci_95']}")
        if "quality_non_inferiority" in report:
            qni = report["quality_non_inferiority"]
            print(
                f"Quality Non-Inferiority ({qni['quality_col']}, margin={qni['margin']}): "
                f"tost_non_inferior={qni['tost_non_inferior']} | branch={qni['branch']} "
                f"(base={qni['baseline_mean']}, best={qni['best_mean']})"
            )
        if report["total_cost"] is not None:
            print(f"Total Spend ({args.cost_col}): {report['total_cost']} | Means: {report['cost_means']}")
        print("Active Conditions:")
        for cond, stats in report["summary"].items():
            std_s = f" +/- {stats['std']}" if stats["std"] is not None else (" (0 active)" if stats["n"] == 0 else " (single run)")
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
