---
name: ml-result-iteration
description: >-
  Anti-tunneling post-result learning engine: audits experimental results
  (TSV/CSV/JSON logs, metric tables, subgroup splits, or null outcomes),
  enforces a hard anti-tunneling brake against endless micro-patching, updates
  a basin-aware Hypothesis Ledger, and proposes either Spotlight/Oral
  elevations or orthogonal macro basin jumps within researcher-stated remaining
  resources.
---

# Anti-Tunneling Post-Result Learning & Hypothesis Iteration Engine

Use this skill whenever the researcher brings back **raw experimental results** (logs, metrics, error slices, trajectories, or null outcomes). Treat researcher-stated remaining resources (GPUs/VRAM, compute hours, disk GB, API keys/dollar budget, timeline) as ground truth.

**Core Anti-Tunneling & Brutal Honesty Law:** After weak, partial, or null results, LLM agents sycophantically spin noise as *"encouraging directional trends"* and tunnel into hyper-niche micro-patches. Break both reflexes structurally: **call failed, noisy, or unmatched-cost tests failed without sugar-coating; state bluntly when a clean Stage-A win is still only Poster-level; enforce the Hard 2-Round Tunneling Brake; and always pair in-basin moves with a Basin-Jump Escape Hatch.**

- **Outcome-branching playbooks, Basin-Aware Hypothesis Ledger & copy-paste prompts:** [iteration-playbooks.md](./references/iteration-playbooks.md)

## Script Path Resolution

- **Claude Code:**
  - Results auditor: `"${CLAUDE_PLUGIN_ROOT}/scripts/audit_results_log.py"`
  - Literature harvester (for triggered basin-jump / anomaly checks): `"${CLAUDE_PLUGIN_ROOT}/scripts/lit_harvest.py"`
  - Spec validator: `"${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py"`
- **Antigravity:** `<plugin_root>/scripts/<script>.py` (two directories above this `SKILL.md`)

## 5-Step Anti-Tunneling Learning Protocol

### Step 1 — Deterministic Signal, Guardrail & Spend Audit (Before Theorizing!)
1. **For TSV/CSV/JSON logs**, run `audit_results_log.py` FIRST:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/audit_results_log.py" \
     --input <path/to/results.tsv> \
     --metric <primary_metric> --direction <lower|higher> \
     --guardrail-col <optional_guardrail> --guardrail-direction <lower|higher> \
     --guardrail-max-regression <pct> \
     --cost-col <optional_api_cost_or_gpu_hours> --cost-budget <optional_cap>
   ```
   Inspect per-condition `delta_vs_baseline`, `rel_pct`, `SE_diff`, `welch_t`, discarded/crashed exclusion, guardrail regressions, cumulative spend (including crashes), spend parity, and `iteration_branch`.
2. **For pasted tables or failure slices without a file**, run an explicit **Observation Integrity Check** quoting exact numbers, units, metric direction, seed count `n`, and compute/API-dollar parity before hypothesizing.

### Step 2 — Causal Post-Mortem & Basin-Aware Hypothesis Ledger Update
1. Map observed outcomes back to the previous round's **Same-Test Prediction Matrix**: state explicitly which hypotheses (including mundane confounders) were **FALSIFIED**, **SUPPORTED**, or **CONFOUNDED**, and highlight any unexpected subgroup split or control movement.
2. Update **`hypothesis_ledger.md`** recording BOTH the tested round AND its `basin` + **`consecutive_same_basin_rounds`** + any newly retired **`Abandoned Local-Minimum Basins`**.

### Step 3 — Mandatory Macro Zoom-Out & Anti-Tunneling Brake (BEFORE Proposing Round `k+1`!)
Check these **three hard anti-drift alarms** before proposing ANY improvement:
1. **2-Round Tunneling Brake:** Is `consecutive_same_basin_rounds >= 2` without `STRONG_SUPPORT`? If **YES**, **FORBID further in-basin patching!** Retire `parent_basin` into `abandoned_basins` and execute a **Fresh-Context Basin Jump** (or convert the clean repeated failure into a field-wide `consensus_refutation` if it disproves popular wisdom).
2. **Patchwork Debt Alarm:** Does keeping the current idea alive now require adding `>=2` special-case rules, gating heuristics, or narrow subgroup carve-outs (*"only works when length > 2k and temp = 0 and subset B"*)? If **YES**, **STOP PATCHING!** Either extract the *macro law* explaining why that boundary exists, or abandon the basin.
3. **3-Second Human Sniff & Anti-Sycophancy Reality Check:**
   - Never call `Welch t < 1.96`, `+0.3%` margins, or unmatched-cost wins an *"encouraging trend"*—state bluntly that the result is noise or confounded.
   - If the result is `STRONG_SUPPORT` on one benchmark/model, tell the researcher plainly that **Stage A passing proves the effect is real, NOT that the paper is Spotlight/Oral-ready yet**—name the exact generality, baseline, and failure-boundary gaps that would still cap it as a Poster.
   - If a human researcher would look at the proposed Round `k+1` move and say *"you're just polishing a tiny niche corner,"* kill it and zoom out. Hold your ground if the user wants to keep tweaking a dead basin unless new evidence warrants it.

### Step 3.5 — Triggered Post-Result Mini-Lit-Check (Point 3 Lit Review)
Run a focused **10–25 paper targeted search** via `lit_harvest.py` (or live search) **BEFORE finalizing Round `k+1`** whenever any of these three events occur:
1. **Hard Basin Jump** (retiring `parent_basin` into `abandoned_basins` and leaping to a new basin): harvest **15–25 papers** (pro + critique) in the *new* basin (`--mode basin_jump`) so you don't jump into an already-solved corner.
2. **Unexpected Anomaly or Clean Null Refutation** (considering a `consensus_refutation` or `evaluation_expose` pivot): harvest **10–20 recent papers** checking whether that exact negative result or failure slice was already published under another name (`--mode scoop_check`).
3. **Stage-A `STRONG_SUPPORT` Escalation** (before running Stage B): run a **10–15 paper bleeding-edge check** (`--sort recent`) for newer competing baselines or concurrent arXiv preprints released since Turn 1 so Stage B never benchmarks against outdated baselines.

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/lit_harvest.py" search \
  --query "new_basin_or_anomaly::<targeted terms>" \
  --query "adjacent_synonym::<alternative framing or critique>" \
  --per-query 8 --sort recent --mode basin_jump \
  --output lit_round_check.json --markdown-out lit_round_check.md
```

### Step 4 — Dual-Track Next-Round Proposals (Never Offer Only Local Tweaks!)
Branch cleanly by audited outcome AND always present an explicit escape hatch:

| Audited Outcome | Track 1: In-Basin Move (Strictly Anti-Patchwork) | Track 2: Mandatory Macro Escape Hatch / Reframe |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Check `bug_vs_null_diagnostic` first. If truly falsified, **NO micro-patching**: reframe ONLY if the clean null itself refutes a widely held belief (`consensus_refutation` / `evaluation_expose`). | **Fresh-Context Basin Jump (`HypoRefine`):** Inspect raw error slices, retire the failed basin into `abandoned_basins`, negate the failed consensus assumption, and jump to an orthogonal macro basin fitting remaining resources. |
| **`STRONG_SUPPORT`** | **Spotlight/Oral Elevation (Not Poster-Ceiling!):** (1) **Simplification** (delete complexity while keeping/growing gain), (2) **Cross-regime / scaling prediction** on a 2nd model family or domain, (3) **Failure-boundary prediction** (predict where the mechanism *must* break). | **Macro Unification Option:** Ask whether the confirmed mechanism reveals a broader cross-paradigm law or exposes a flaw in an entire benchmark family beyond the current framing. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** | Formulate **clean regime-boundary hypotheses** explaining *why* the split happens (general threshold/law—NEVER a hacky subgroup patch!). | **Basin-Jump Option:** Retire the method if the winning slice is an uninteresting micro-corner, and turn the failure slice into a higher-stakes `evaluation_expose` or `consensus_refutation`. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | Propose a **structurally simpler, cost-matched redesign** (not a complex patch) restoring baseline budget parity. | **Trade-off Law Option:** Pivot to a **`scaling_or_structural_law`** mapping the exact Pareto frontier between primary gain and compute/API cost. |
| **`INCONCLUSIVE_LOW_POWER`** | Prescribe exact variance reduction or sharper signal diagnostic before scaling—never chase `t < 1.96` noise. | **Kill & Jump Option:** If effect size is tiny even at optimistic variance, retire the basin immediately instead of burning seeds on a Poster-Ceiling `+0.4%` gain. |

### Step 5 — Validate Next-Round Spec & Optional SAC Anti-Drift Audit
1. Serialize the chosen next-round candidates into `next_round_spec.json` with `iteration_context` (`round`, `parent_hypothesis`, `parent_basin`, `consecutive_same_basin_rounds`, `observed_outcome`, `key_lesson`, `falsified_hypotheses`, `abandoned_basins`), `user_resources` (remaining ground-truth budget), `anti_niche_audit`, and a Same-Test Prediction Matrix, then run:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" --input <path/to/next_round_spec.json>
   ```
   The validator deterministically blocks repeating falsified hypotheses, re-entering `abandoned_basins`, staying in `parent_basin` past 2 non-confirmed rounds, or exceeding remaining resources.
2. Optionally delegate `hypothesis_ledger.md`, the audited log report, and `next_round_spec.json` to **`ml-sac-reviewer`** to verify the next round passes the **3-Second Human Sniff Test** and moves decisively toward Spotlight/Oral (or explicit `workshop_oral`).
3. Hand the crisp, validated Round `k+1` falsifiable test design back to the researcher to execute.
