---
name: ml-experiment-audit
description: >-
  Cross-cutting 4-mode deterministic audit orchestrator paired with fresh-context
  Senior Area Chair (ml-sac-reviewer) review: Mode A profiles resources and
  validates Spotlight/Oral hypothesis specs; Mode B audits code diffs and
  read-only eval harnesses; Mode C audits multi-seed logs, guardrails, and
  compute/API spend; Mode D audits LaTeX grounding and submission readiness.
---

# Empirical ML 4-Mode Deterministic & SAC Audit

Run deterministic verification scripts first, capture raw tool output, and delegate independent, substance-only review to the strictly read-only **`ml-sac-reviewer`** subagent (or apply its rubric in a fresh turn when subagent delegation is unavailable).

**Script path resolution:**
- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py"`
- **Antigravity:** `<plugin_root>/scripts/<script>.py` (two directories above this `SKILL.md`)

## Mode A — Resource & Pre-Flight Proposal Audit (Before Compute / API Spend)

1. Verify or generate the hardware, disk-space, and API-key profile (boolean presence only; never expose secrets):
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/profile_environment.py" \
     --target-track <main_spotlight_oral|workshop_oral> \
     --output resource_profile.json
   ```
2. Validate the hypothesis & Stage A/B pre-registration JSON against the resource profile:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" \
     --input <path/to/spec.json> \
     --env-profile resource_profile.json
   ```
3. Delegate `resource_profile.json`, `<spec.json>`, closest retrieved prior papers, and validator output to **`ml-sac-reviewer`** for a Tier Verdict (`REJECT | POSTER-CEILING | REVISE SPECIFIC FLAW | SPOTLIGHT/ORAL CONTENDER`) and Resource Feasibility Verdict.

## Mode B — Implementation, Diff & Harness Audit (During / After Coding)

1. Capture raw repository and execution evidence directly:
   - `git diff` and `git status --short` (confirm read-only eval scripts, splits, and timeouts were untouched).
   - Exact command, exit code, and raw stdout/stderr from running the **unmodified baseline** and **treatment**.
   - Verification of disk-quota checkpoint limits (`S0`/`S1`) and deterministic API caching + dollar circuit-breaker (for AI-agent runs).
2. Delegate the spec, diff, and raw command output to **`ml-sac-reviewer`** to catch mocks/stubs, metric drift, leakage, or missing baseline parity.

## Mode C — Post-Run Multi-Seed Log, Guardrail & Spend Audit (Stage A→B Gate)

1. Audit experiment logs (`results.tsv`, `.csv`, or `.json`):
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_results_log.py" \
     --input <path/to/results.tsv> \
     --metric <primary_metric> --direction <lower|higher> \
     --guardrail-col <optional_guardrail> --guardrail-direction <lower|higher> \
     --guardrail-max-regression <pct> \
     --cost-col <optional_api_cost_or_gpu_hours> --cost-budget <optional_cap>
   ```
   Verifies exact baseline presence, crash/discard exclusion, two-sample `SE_diff` & Welch `t`, guardrail regressions, cumulative spend (including crashed runs), spend parity (`<=1.2x` baseline), and emits `stage_gate_recommendation` (`ESCALATE_TO_STAGE_B | KILL_OR_PIVOT_NULL | HOLD_LOW_POWER_OR_NOISE | HOLD_GUARDRAIL_OR_COST_REGRESSION`).
2. Delegate the auditor report and raw log slices to **`ml-sac-reviewer`** to confirm whether Stage B should unlock or whether the hypothesis must be killed/pivoted.

## Mode D — Manuscript, LaTeX & Submission-Readiness Audit

1. Audit the compiled-ready `.tex` draft, `.bib`, and figure directory:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_latex_grounding.py" \
     --tex <path/to/paper.tex> \
     --bib <optional/references.bib> \
     --fig-dir <optional/figures_dir> \
     --track <main_spotlight_oral|workshop_oral>
   ```
   Catches undefined `\cite{}`, `[?]`/`??`, missing/duplicate `\includegraphics`, duplicate `\section`, unclosed environments, `</end` HTML tags, numeric tables missing `\pm`/uncertainty, leftover `TODO`/`TBD`/`XX`, and missing Limitations sections on main-track drafts.
2. Delegate the LaTeX report, raw logs, and draft Results/Limitations sections to **`ml-sac-reviewer`** to verify 100% claim-to-log provenance before submission.
