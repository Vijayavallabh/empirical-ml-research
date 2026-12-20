---
name: ml-experiment-execution
description: >-
  Guides resource-safe empirical ML and AI-agent experiment engineering,
  read-only eval harness locking, low-disk checkpointing, deterministic API
  caching/cost control, debugging hygiene, and Stage A to Stage B kill/escalate
  gating. Use after a hypothesis passes Turn 6 pre-registration and before
  writing final manuscript claims.
---

# Resource-Safe Experiment Execution & Stage A→B Gating

Execute pre-registered Stage A kill tests and Stage B Spotlight/Oral evidence matrices without blowing VRAM, disk quotas, API dollar budgets, or evaluation integrity.

- **Verbatim source protocols, low-disk & AI-agent caching recipes:** [execution-protocols.md](./references/execution-protocols.md)

## Phase 1 — Harness Locking & Resource Safeguards (Before Coding)

Require a short **Pre-Edit Contract** listing:
1. **Read-only files** (eval harness, data splits, tokenizer, metric scorer, timeouts) vs. **mutable files** (model/agent implementation only).
2. **Disk-space guard:** Confirm `weights + dataset + retained_checkpoints + cache <= safe_budget_gb` from `resource_profile.json`. On `S0`/`S1` storage tiers, enforce dataset streaming, `save_total_limit=1`, weights-only checkpoints (drop optimizer state unless resuming), and immediate pruning of discarded runs.
3. **AI-agent API cost & reproducibility guard (whenever LLM APIs are used):**
   - Implement a **deterministic local SQLite/JSONL prompt-response cache** keyed on `(provider, model, messages, tools, temperature, seed)` so re-scoring and debugging cost `$0`.
   - Enforce a **hard runtime dollar circuit-breaker** (`max_cost_usd` per run) and log exact `prompt_tokens`, `completion_tokens`, `retries`, and `api_cost_usd` per row—including crashed/timed-out episodes.
   - Verify baseline and treatment use identical tool permissions, wall-clock timeouts, and matched token/dollar budgets.

## Phase 2 — Baseline-First Implementation & Debugging

Follow strict execution discipline:
1. **Run and log the unmodified baseline FIRST** (smoke check + full Stage A baseline) before writing treatment code. Record exact git commit, command, exit code, primary metric, guardrail metric, and compute/API cost.
2. **Sanity checks before scaling:** Single-batch overfit check (training) or 5-task deterministic dry run with cached cost projection (AI agents) to separate implementation bugs from a false hypothesis.
3. **Context hygiene:** Redirect noisy logs (`> run.log 2>&1`) and grep summary metrics; keep one minimal git commit per hypothesis change; **reset chat context cleanly** if debugging loops stall for >2 iterations (prevents `RE-Bench` context poisoning).
4. **Zero shortcuts:** Forbid mocks, stubs, hardcoded outputs, silent scoping-down ("partial reproduction"), or editing evaluation scripts. Hand `git diff` + raw stdout to **`ml-experiment-audit` (Mode B)**.

## Phase 3 — Stage A → Stage B Kill / Escalate Gate

After Stage A completes across planned seeds, run deterministic auditing via **`ml-experiment-audit` (Mode C)** (`audit_results_log.py` with `--guardrail-col` and `--cost-col`/`--cost-budget`):

| Auditor `stage_gate_recommendation` | Mandatory Next Action |
| :--- | :--- |
| `BLOCKED_AUDIT_ERRORS` | Fix missing baseline, crash sentinels (`0.0` loss/bpb), negative costs, or budget overrun before interpreting anything. |
| `KILL_OR_PIVOT_NULL` | **Stop immediately.** Do not rationalize into a win or tune on test splits. Run the pre-registered `bug_vs_null_diagnostic`; if no bug exists, either pivot in **`ml-spotlight-ideation` (Turn 4)** OR evaluate whether a clean negative/refutation result itself is a genuine `consensus_refutation` paper! |
| `HOLD_GUARDRAIL_OR_COST_REGRESSION` | Treatment regressed a guardrail or spent >1.2x baseline compute/API budget. Re-run baseline at matched compute/API spend or simplify the treatment before escalating. |
| `HOLD_LOW_POWER_OR_NOISE` | Effect is within `SE_diff` (`Welch t < 1.96`) or `n < 3`. Run additional seeds (only if within Stage A budget) or kill. |
| `ESCALATE_TO_STAGE_B` | **Unlock Stage B** (`stage_b_spotlight_plan` for `main_spotlight_oral`: cross-model/cross-domain generalization, key ablations, and explicit failure-boundary stress test; lean focused ablations for `workshop_oral`). Apply the simplicity criterion before keeping extra complexity. |

Once Stage B passes Mode C auditing, proceed to **`ml-oral-writing-rebuttal`**.
