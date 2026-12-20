---
name: ml-experiment-audit
description: >-
  Cross-cutting 4-mode deterministic audit orchestrator paired with fresh-context
  Senior Area Chair (ml-sac-reviewer) review across the full greenfield lifecycle:
  Mode A audits resource profiles, frontier grounding, and Spotlight/Oral specs
  (including greenfield bootstrap plans); Mode B audits greenfield baseline
  reproduction, locked eval hashes, and diffs; Mode C audits multi-seed logs,
  guardrails, and compute/API spend; Mode D audits greenfield LaTeX and BibTeX.
---

# Empirical ML 4-Mode Greenfield Deterministic & SAC Audit

Run deterministic verification scripts first, capture raw tool output, and delegate independent, substance-only review to the strictly read-only **`ml-sac-reviewer`** subagent (or apply its rubric in a fresh turn when subagent delegation is unavailable).

**Script path resolution:**
- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py"`
- **Antigravity:** `<plugin_root>/scripts/<script>.py` (two directories above this `SKILL.md`)

## Mode A — Resource, Frontier Grounding & Pre-Flight Proposal Audit

1. Verify or generate the hardware, disk-space, and API-key profile (boolean presence only; zero secrets exposed):
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/profile_environment.py" \
     --target-track <main_spotlight_oral|workshop_oral> \
     --output resource_profile.json
   ```
2. Validate the greenfield hypothesis, `bootstrap_plan`, and Stage A/B pre-registration JSON against `resource_profile.json`:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" \
     --input <path/to/spec.json> \
     --env-profile resource_profile.json
   ```
3. Delegate `resource_profile.json`, `<spec.json>`, harvested Frontier Map (or micro-probe logs), and validator output to **`ml-sac-reviewer`** to verify real literature/dataset grounding (no hallucinated papers/benchmarks), Spotlight/Oral vs. Poster-Ceiling caliber, and resource feasibility.

## Mode B — Greenfield Bootstrap, Eval-Lock & Implementation Diff Audit

1. Capture raw repository and execution evidence directly:
   - Verify the `baseline-verified` git tag/commit exists and inspect `git diff --stat baseline-verified..HEAD` + full `git diff baseline-verified..HEAD` (confirming `eval/` and `eval/split_manifest.json` were untouched after locking).
   - Inspect raw command, exit code, and stdout/stderr from BOTH the **unmodified baseline** (reproduced from scratch) and the **treatment**.
   - Confirm real dataset/benchmark loading (zero synthetic stubs pretending to be benchmarks), `S0`/`S1` disk-quota checkpoint guards, and SQLite/JSONL API caching + dollar circuit-breaker code for AI-agent runs.
2. Delegate `spec.json`, diffs, and raw stdout/stderr to **`ml-sac-reviewer`** to catch mocks/stubs, leakage, metric drift, or unmatched baseline budgets.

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
   Verifies exact baseline presence, crash/discard exclusion, two-sample `SE_diff` & Welch `t`, guardrail regressions, cumulative spend across *all* rows (including crashes), spend parity (`<=1.2x` baseline), and emits `stage_gate_recommendation`.
2. Delegate the auditor report and raw log slices to **`ml-sac-reviewer`** to confirm whether Stage B unlocks or whether the hypothesis must be killed/pivoted.

## Mode D — Greenfield Manuscript, BibTeX & Submission-Readiness Audit

1. Audit the generated `.tex`, `.bib`, and figure directory:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_latex_grounding.py" \
     --tex <path/to/paper.tex> \
     --bib <path/to/references.bib> \
     --fig-dir <path/to/figures_dir> \
     --track <main_spotlight_oral|workshop_oral>
   ```
   Verifies citation/figure integrity, balanced environments, numeric table uncertainty markers, zero `TODO`/`TBD`/`XX`, and Limitations/Reproducibility readiness on `main_spotlight_oral`.
2. Verify every figure/table traces to a deterministic plotting script reading from `results/`, confirm zero leaked secrets in git history, and delegate the final draft + logs to **`ml-sac-reviewer`**.
