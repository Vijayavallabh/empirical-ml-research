---
name: ml-experiment-audit
description: >-
  Orchestrates deterministic verification scripts and fresh-context Area Chair
  audits for empirical ML research across three modes: pre-flight proposal
  checks, implementation/diff integrity checks, and post-run log and LaTeX
  grounding audits. Use before burning GPU hours, after coding an experiment,
  or before drafting/submitting NeurIPS, ICLR, or ICML results.
---

# Empirical ML Experiment & Results Audit

Run deterministic checks first, capture raw tool output, and then delegate an independent, substance-only review to the read-only `ml-area-chair` subagent (or apply its rubric in a fresh turn when subagent delegation is unavailable).

**Script path resolution:**
- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py"`
- **Antigravity:** `<plugin_root>/scripts/<script>.py` (two directories above this `SKILL.md`)

## Mode A — Pre-Flight Audit (Before Compute)

1. If a structured JSON hypothesis/experiment spec exists, run:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" --input <spec.json>
   ```
2. Gather the proposal/plan, closest retrieved prior papers, dataset schema, and validator output.
3. Delegate to **`ml-area-chair`** (read-only fresh context) asking for a substance-only verdict (`DROP | REVISE SPECIFIC FLAW | READY FOR PILOT`) covering prior-work overlap, compute-matched baselines, access/dataset consistency, Popperian implication validity, and test-case label leakage.

## Mode B — Implementation & Diff Audit (During / After Coding)

1. Collect raw evidence directly from the repo:
   - `git diff` and `git status --short` (confirming locked eval/split/timeout files were untouched).
   - Exact command and raw stdout/stderr from running the **unmodified baseline** and the **treatment** (never accept `"all tests pass"` without output).
2. Delegate the spec, diff, and raw command output to **`ml-area-chair`** to audit for stubs/mocks, evaluation tampering, metric-definition drift, and missing baseline parity.

## Mode C — Post-Run Results & Manuscript Grounding Audit

1. **Audit experiment logs** (`results.tsv`, `.csv`, or `.json`):
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_results_log.py" \
     --input <path/to/results.tsv> \
     --metric <primary_metric> \
     --direction <lower|higher> \
     --guardrail-col <optional_guardrail> \
     --guardrail-direction <lower|higher>
   ```
   Verify baseline presence (exact label match), discarded/crashed rows excluded from winners, multi-seed standard error of the difference (`SE_diff`), guardrail regressions, and simplicity trade-offs.
2. **Audit LaTeX manuscript integrity** (if `.tex` draft exists):
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_latex_grounding.py" \
     --tex <path/to/paper.tex> \
     --bib <optional/references.bib> \
     --fig-dir <optional/figures_dir>
   ```
   Catches undefined `\cite{}` keys, `?` placeholders, missing or duplicate `\includegraphics{}`, duplicate `\section{}` headers, unclosed environments, and `TODO`/`TBD` markers.
3. Delegate both validator reports + raw logs + draft Results/Claims section to **`ml-area-chair`** to verify every headline number traces to a real log entry and that null/negative outcomes are reported without rationalization.
