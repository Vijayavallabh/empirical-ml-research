---
name: ml-experiment-execution
description: >-
  Greenfield experiment engineering starting from ZERO initial code: bootstraps
  a clean git-tracked workspace, acquires and verifies disk-safe datasets with
  split-hash manifests, builds and reproduces the strongest compute/cost-matched
  baseline first (baseline-verified), locks the eval harness read-only, wires
  low-disk checkpointing and deterministic AI-agent API caching/dollar caps, and
  enforces Stage A to Stage B kill/escalate gating.
---

# Greenfield Experiment Execution & Stage A→B Gating (From Zero Code)

Assume you are starting from an **empty directory (zero initial code, no existing harness, no pre-run baseline)** with only a validated `spec.json` (including `bootstrap_plan`) and `resource_profile.json`. Build everything cleanly, verify the baseline first, lock evaluation before coding any novel method, and respect VRAM, 75% disk space, and API dollar caps at every step.

- **Verbatim source guardrails, greenfield scaffold, low-disk & AI-agent caching recipes:** [execution-protocols.md](./references/execution-protocols.md)

## Phase 0 — Greenfield Workspace, Dataset & Verified Baseline Bootstrap (Empty Dir → `baseline-verified`)

Do **NOT** implement the hypothesized treatment (`H1`) during Phase 0!

### 0.1 Minimal Reproducible Scaffold & Git Init
Create a clean, minimal workspace from scratch and run `git init`:
```text
project/
├── resource_profile.json       # From ml-resource-profiler
├── spec.json                   # Validated Turn 6 pre-registration
├── eval/                       # LOCKED READ-ONLY after Phase 0 (metrics, split manifest, scorer)
├── baselines/                  # Unmodified strongest compute/cost-matched baseline
├── src/                        # Mutable treatment / agent implementation (coded in Phase 2 only)
├── cache/                      # Deterministic SQLite/JSONL API cache & small streamed dataset shards
├── results/                    # Structured TSV/CSV/JSON logs (every run, including crashes/discards)
└── scripts/                    # Reproducible smoke, Stage A, Stage B, and plotting entry points
```
Add `.gitignore` excluding raw checkpoints, large caches, `.env`, and temp logs.

### 0.2 Real Dataset Acquisition & Column/Disk Verification
- Acquire or stream the exact `bootstrap_plan.dataset_source` (never substitute a synthetic stub or fake toy split pretending to be the real benchmark!).
- Verify total disk usage stays strictly under `safe_budget_gb` (75% of free disk). On `S0`/`S1`, use streaming iterators (`streaming=True`) or download only the required split shards.
- Print and inspect exact schema/columns/sample rows to eliminate missing-metadata hallucinations (`Si et al., ICLR 2026`).
- Write a deterministic `eval/split_manifest.json` storing exact sample IDs and SHA-256 hashes for train/val/test so train-test leakage is impossible.

### 0.3 Build, Smoke-Test & Verify the Unmodified Baseline First
- Implement or clone `bootstrap_plan.baseline_source` inside `baselines/` and write the standalone scorer in `eval/`.
- Run a fast **end-to-end smoke test** (e.g., 1-batch overfit check for training, or 5-task cached dry run with cost extrapolation for AI agents).
- Run and log the full **Stage A unmodified baseline** across planned seeds into `results/stage_a_results.tsv` (recording commit, condition=`baseline`, seed, primary metric, guardrail metric, `api_cost_usd` or `gpu_hours`, status).
- Sanity-check reproduced baseline performance against published reference ranges (accounting for scale/seed).
- Commit and tag **`git tag baseline-verified`**, then **lock `eval/` and `eval/split_manifest.json` as read-only** (filesystem read-only bit, `.claude/settings.json` `Edit(./eval/**)` deny rule, and SHA-256 check).

## Phase 1 — Resource & AI-Agent Safeguards (Before Coding Treatment)

1. **Disk-Space Guard (`S0`/`S1`):** Check free disk at script startup (abort cleanly if `< max(5 GB, 10% total)`), save weights-only `best.pt` (`save_total_limit=1`, drop optimizer state unless resuming), and auto-delete checkpoints of discarded runs.
2. **AI-Agent API Cache & Dollar Circuit-Breaker (whenever `api_cost_usd > 0`):**
   - Implement a **deterministic local SQLite/JSONL cache** in `cache/` keyed on `(provider, model, system_prompt, messages, tools_schema, temperature, seed)` so re-scoring and analysis cost `$0`.
   - Enforce a **hard runtime dollar circuit-breaker** (`BudgetExceededError`) tracking cumulative spend across *all* threads, turns, and retries (including crashed/timed-out calls).
   - Match total API dollars, tokens, tool permissions, and timeouts identically between baseline and treatment.

## Phase 2 — Treatment Implementation & Debugging Hygiene

1. Implement ONLY the pre-registered treatment and Popperian control inside `src/` (touching zero files in `eval/`).
2. Run the `bug_vs_null_diagnostic` (e.g., identical step-0 loss, gradient norm logs, or 5-trajectory sandbox audit) before launching multi-seed Stage A runs.
3. Redirect noisy logs (`> results/run.log 2>&1`) and grep summary metrics; make one minimal git commit per change; **reset chat context cleanly** if debugging loops stall >2 turns (`RE-Bench` anti-context-poisoning rule).
4. Zero mocks, stubs, hardcoded scores, or silent scoping-down. Hand `git diff baseline-verified..HEAD` + raw stdout to **`ml-experiment-audit` (Mode B)**.

## Phase 3 — Stage A → Stage B Kill / Escalate Gate

Audit `results/stage_a_results.tsv` via **`ml-experiment-audit` (Mode C)** (`audit_results_log.py` with `--guardrail-col` and `--cost-col`/`--cost-budget`):

| Auditor `stage_gate_recommendation` | Mandatory Next Action |
| :--- | :--- |
| `BLOCKED_AUDIT_ERRORS` | Fix missing baseline, `0.0` crash sentinels, negative cost, or budget overrun before interpreting anything. |
| `KILL_OR_PIVOT_NULL` | **Stop immediately.** Run `bug_vs_null_diagnostic`; if no bug exists, either return to **`ml-spotlight-ideation` (Turn 4)** armed with the real failure slices, OR check if the clean negative finding itself warrants a `consensus_refutation` paper. |
| `HOLD_GUARDRAIL_OR_COST_REGRESSION` | Treatment regressed a guardrail or spent `>1.2x` baseline budget. Re-run baseline at matched compute/API spend or simplify treatment. |
| `HOLD_LOW_POWER_OR_NOISE` | Effect is within `SE_diff` (`Welch t < 1.96`) or `n < 3`. Add seeds only within Stage A budget, or kill. |
| `ESCALATE_TO_STAGE_B` | **Unlock Stage B** (`stage_b_spotlight_plan` for `main_spotlight_oral`: cross-model/cross-domain generalization, key ablations, and failure-boundary stress test; lean focused ablations for `workshop_oral`). Apply the simplicity criterion before keeping extra complexity. |

Once Stage B passes Mode C auditing, proceed to **`ml-oral-writing-rebuttal`**.
