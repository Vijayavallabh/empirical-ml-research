---
name: ml-result-iteration
description: >-
  Learns from the researcher's experimental results (TSV/CSV/JSON logs, metric
  tables, subgroup breakdowns, error slices, or null outcomes) to audit signal
  quality, update a persistent Hypothesis Ledger, and synthesize stronger
  next-round Spotlight/Oral (or explicit Workshop Oral) hypotheses, structural
  pivots, and targeted improvements within researcher-stated remaining resources.
  Use whenever you have empirical results back from testing a hypothesis.
---

# Post-Result Learning & Hypothesis Iteration Engine

Use this skill after running a hypothesis test yourself and bringing back **raw experimental results** (logs, metric tables, failure slices, trajectories, or unexpected curves). Treat researcher-stated remaining resources (GPUs/VRAM, compute hours, disk GB, API keys/dollar budget, timeline) as ground truth. Never rationalize null or noisy results, and never suggest generic hyperparameter tweaks when a deeper mechanistic lesson is hiding in the data.

- **Outcome-branching playbooks, Hypothesis Ledger template & copy-paste prompts:** [iteration-playbooks.md](./references/iteration-playbooks.md)

## Script Path Resolution

- **Claude Code:**
  - Results auditor: `"${CLAUDE_PLUGIN_ROOT}/scripts/audit_results_log.py"`
  - Spec validator: `"${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py"`
- **Antigravity:** `<plugin_root>/scripts/<script>.py` (two directories above this `SKILL.md`)

## 4-Step Closed-Loop Learning Protocol

### Step 1 — Deterministic Signal, Guardrail & Spend Audit (Before Theorizing!)
1. **If the researcher provides a TSV/CSV/JSON results log**, run `audit_results_log.py` FIRST:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_results_log.py" \
     --input <path/to/results.tsv> \
     --metric <primary_metric> --direction <lower|higher> \
     --guardrail-col <optional_guardrail> --guardrail-direction <lower|higher> \
     --guardrail-max-regression <pct> \
     --cost-col <optional_api_cost_or_gpu_hours> --cost-budget <optional_cap>
   ```
   Inspect per-condition `delta_vs_baseline`, `rel_pct`, two-sample `SE_diff`, `welch_t`, discarded/crashed exclusion, guardrail regressions, cumulative spend (including crashes), baseline spend parity, and `iteration_branch`.
2. **If the researcher pastes tabular numbers or qualitative failure slices without a file**, run an explicit **Observation Integrity Check** before generating hypotheses:
   - Quote exact raw numbers with units, metric direction, seed count `n`, and baseline vs. treatment compute/token/API-dollar parity.
   - Flag missing variance (`n < 3`), unmatched budgets, or possible metric/eval-definition drift between baseline and treatment (`Sakana v1` & `RE-Bench` noise-overfitting guards).

### Step 2 — Causal Post-Mortem & Hypothesis Ledger Update
Map what happened directly back to the previous round's **Same-Test Prediction Matrix**:
1. **Outcome Attribution:**
   - Which hypotheses (including mundane confounders) were **FALSIFIED / ELIMINATED**?
   - Which were **SUPPORTED** or **PARTIALLY SUPPORTED**?
   - Did any **Unexpected Anomaly or Subgroup Split** appear (e.g., works on regime A, fails on regime B; helps accuracy but explodes latency/API spend; control unexpectedly moved)?
2. **Update the Persistent Hypothesis Ledger (`hypothesis_ledger.md`):** Append the completed round (`Round | Tested Hypothesis | Pre-Registered Prediction | Observed Metric + Welch t + Guardrail/Cost | Status [CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED] | Concrete Mechanism Ruled Out / Learned`). Never propose a future hypothesis that repeats an already-falsified mechanism (`POPPER` failed-test memory rule).

### Step 3 — Outcome-Driven Next-Round Hypotheses & Improvements
Branch strictly based on the audited outcome regime (see [iteration-playbooks.md](./references/iteration-playbooks.md) for exact templates):

| Audited Outcome | Mandatory Next-Round Learning Strategy |
| :--- | :--- |
| **`NULL_OR_NEGATIVE`** *(Hypothesis Falsified)* | 1. Check the `bug_vs_null_diagnostic` first (separate code bug from true scientific null).<br>2. **Refutation Check:** If a clean null falsifies a widely held belief or popular method, reframe as a **`consensus_refutation`** or **`evaluation_expose`** Spotlight/Oral hypothesis.<br>3. **Error-Slice Reframing (`HypoRefine`):** Isolate concrete mispredicted examples/failure slices, negate the shared assumption that failed, and generate 3 genuinely new competing hypotheses (with explicit permission to abandon the old framing completely!). |
| **`STRONG_SUPPORT`** *(Core Mechanism Confirmed)* | Do **NOT** stop at a single-regime win (Poster-Ceiling!). Propose 3 high-leverage **Spotlight/Oral Elevation Hypotheses**:<br>1. **Simplification (`Karpathy` simplicity criterion):** Strip the method down to a cleaner/simpler core that keeps or improves the gain.<br>2. **Generalization / Scaling Prediction:** Predict quantitative behavior on a 2nd model family, larger scale, or harder domain within remaining stated resources.<br>3. **Failure-Boundary Prediction (Oral Signature):** Predict the exact regime where the confirmed mechanism *must break* if the causal explanation is right. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** *(Mixed / Subgroup Split)* | Exploit the exact contrast between winning and failing slices to formulate 3 competing **regime-boundary hypotheses** (e.g., capacity threshold, context length, data distribution skew, verifier reliability) plus ONE discriminating test separating them. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | Identify why the treatment blew cost/latency/memory/secondary utility and propose 2–3 **matched-budget redesign hypotheses** (e.g., adaptive/selective triggering only on uncertain examples, cheaper proxy control, or restoring baseline compute parity) predicting maintained gain with zero guardrail regression. |
| **`INCONCLUSIVE_LOW_POWER`** | Do **NOT** over-interpret noise (`RE-Bench` `0.88 → 0.69` trap). Propose either (a) exact variance-reduction / seed-count tightening within stated budget, or (b) a sharper diagnostic signal with higher effect-size-to-noise ratio before scaling. |

### Step 4 — Validate Next-Round Spec & Optional SAC Challenge
1. Format the next-round competing hypotheses/improvements into a **Same-Test Prediction Matrix** + `iteration_context` (`round`, `parent_hypothesis`, `observed_outcome`, `key_lesson`, `falsified_hypotheses`) + remaining ground-truth `user_resources` and validate deterministically:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" --input <path/to/next_round_spec.json>
   ```
   Confirm zero `[ERROR]` findings (including confirming no previously falsified hypothesis was repeated and all estimates fit remaining GPU/disk/API budgets).
2. Optionally delegate the updated Hypothesis Ledger, audited log summary, and `next_round_spec.json` to **`ml-sac-reviewer`** to confirm the new round moves decisively toward **Spotlight/Oral** (or explicit `workshop_oral`) rather than drifting into incremental tinkering.
3. Hand the crisp, validated Round `k+1` test design back to the researcher to execute.
