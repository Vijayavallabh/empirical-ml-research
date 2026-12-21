---
name: ml-result-iteration
description: >-
  Anti-tunneling post-result learning engine: audits experimental results
  (TSV/CSV/JSON logs, metric tables, subgroup splits, or null outcomes) with
  df-aware Welch tests, Holm-Bonferroni multiplicity, negative controls, and
  survivorship guards; enforces a hard 2-round anti-tunneling brake; updates a
  basin- and budget-aware Hypothesis Ledger; and proposes Spotlight/Oral
  elevations or orthogonal macro basin jumps within remaining resources.
---

# Anti-Tunneling Post-Result Learning & Hypothesis Iteration Engine

Use this skill whenever the researcher brings back **raw experimental results** (logs, metrics, error slices, trajectories, or null outcomes). Treat researcher-stated remaining resources (GPUs/VRAM, compute hours, disk GB, API keys/dollar budget, timeline) as ground truth.

**Core Anti-Tunneling & Brutal Honesty Law:** After weak, partial, or null results, LLM agents sycophantically spin noise as *"encouraging directional trends"* and tunnel into hyper-niche micro-patches. Break both reflexes structurally: **call failed, underpowered (`p >= 0.05` at actual Welch `df`), survivorship-biased, or unmatched-cost tests failed without sugar-coating; enforce disjoint held-out splits to prevent error-slice snooping; enforce the Hard 2-Round Tunneling Brake; and always pair in-basin moves with a Basin-Jump Escape Hatch.**

- **Outcome-branching playbooks, Budget/Basin Hypothesis Ledger & copy-paste prompts:** [iteration-playbooks.md](./references/iteration-playbooks.md)
- **Standalone validator-clean Round >= 2 JSON schema:** [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Cross-Platform Script & Fresh-Subagent Protocol

Resolve `<PLUGIN_ROOT>` once for your environment (use `python` on Windows, `python3` on macOS/Linux; keep CLI commands single-line so they work in both bash and Windows PowerShell):
- **Claude Code (bash):** `"$CLAUDE_PLUGIN_ROOT"`
- **Claude Code (Windows PowerShell):** `"$env:CLAUDE_PLUGIN_ROOT"`
- **Antigravity:** absolute directory two levels above this `SKILL.md`

**Mandatory Fresh-Subagent Rule (Zero Self-Play, Zero Subagent Reuse):**
- **Devil's Advocate (`agents/ml-devils-advocate.md`):** Whenever ANY devil's advocate scenario arises (prosecuting apparent Stage-A wins, auditing partial/weak runs, or stress-testing pushback to rescue a dead basin), ALWAYS spawn a **brand-new isolated read-only subagent** passing ONLY raw artifacts (`hypothesis_ledger.md`, audited logs, raw error slices, `user_resources`—never the main agent's narrative!). **Claude Code:** spawn a new `empirical-ml-research:ml-devils-advocate`. **Antigravity:** read `<PLUGIN_ROOT>/agents/ml-devils-advocate.md` and call `invoke_subagent` with a fresh read-only subagent—NEVER reuse/message a prior subagent or role-play devil's advocate in the main thread.
- **Senior Area Chair (`agents/ml-sac-reviewer.md`):** Spawn a **brand-new isolated read-only subagent** for every Step-5 SAC gate too (never reuse an earlier round's SAC subagent).

## 5-Step Anti-Tunneling Learning Protocol

### Step 1 — Deterministic Signal, Survivorship, Control & Spend Audit (Before Theorizing!)
1. **For TSV/CSV/JSON logs**, run `audit_results_log.py` FIRST (single-line command; include `--control-labels`, `--subgroup-col`, `--fail-value 0.0` for agent timeout intent-to-treat scoring, `--min-effect`, `--equivalence-margin` for `consensus_refutation` nulls, and `--cost-parity-tol 0.10`):
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0
   ```
   Inspect per-condition `delta_vs_baseline`, `completion_rate` (survivorship check on dropped crashes/timeouts), exact Welch-Satterthwaite `df` + `t_crit_05` + `p_value` + Holm-Bonferroni `p_adj_holm`, negative-control checks, subgroup breakdown (`PARTIAL_OR_REGIME_SPECIFIC`), cumulative spend (including crashes), spend parity, and `iteration_branch`.
2. **For pasted tables or failure slices without a file**, run an explicit **Observation Integrity Check** quoting exact numbers, seed count `n` (remembering `n = 3` requires `t >= 2.78` at `df = 4`, NOT `1.96`), item-level sample size `N`, completion rates, and compute/tuning/API-dollar parity before hypothesizing.

### Step 2 — Causal Post-Mortem, Split Hygiene & Basin/Budget Ledger Update
1. Map observed outcomes back to the previous round's **Same-Test Prediction Matrix**: state explicitly which hypotheses (including mundane confounders and negative controls) were **FALSIFIED**, **SUPPORTED**, or **CONFOUNDED**.
2. **Update `hypothesis_ledger.md`:** Deduct cumulative spend (including crashed/discarded runs) from the **Budget Ledger** to get true remaining resources, record the completed round (`basin`, `consecutive_same_basin_rounds`, observed metrics & `p`-values), and add any retired dead-end basins to **Abandoned Local-Minimum Basins**.
3. **Anti-Snooping Split Hygiene:** Any Round `k+1` hypothesis discovered by inspecting Round `k` error slices MUST be tested on a **disjoint fresh evaluation split** (never re-tested on the slice-discovery pool); Stage A and Stage B task splits must stay strictly disjoint.

### Step 3 — Mandatory Macro Zoom-Out, Anti-Tunneling Brake & Fresh Devil's Advocate (BEFORE Proposing Round `k+1`!)
Check these **three hard anti-drift alarms** AND run a fresh Devil's Advocate prosecution before proposing ANY improvement:
1. **2-Round Tunneling Brake:** Is `consecutive_same_basin_rounds >= 2` without `STRONG_SUPPORT`? If **YES**, **FORBID further in-basin patching!** Either retire `parent_basin` into `abandoned_basins` and execute a **Fresh-Context Basin Jump** to an untouched orthogonal basin derived from `interest_areas`, OR—strictly when `observed_outcome == "null_or_negative"` disproves a well-cited consensus with adequate power/TOST equivalence—pivot explicitly with `consensus_refutation_pivot: true` and `archetype: "consensus_refutation"` / `"evaluation_expose"`.
2. **Patchwork Debt Alarm:** Does keeping the current idea alive require `>=2` special-case rules, gating heuristics, or narrow subgroup carve-outs? If **YES**, **STOP PATCHING!** Extract the macro law behind the boundary or abandon the basin.
3. **Fresh-Subagent Devil's Advocate Prosecution (MANDATORY on `STRONG_SUPPORT`, `PARTIAL_OR_REGIME_SPECIFIC`, and ANY Pushback to Rescue a Dead/Weak Basin):**
   - Spawn a **brand-new `ml-devils-advocate` subagent** (`POST_RESULT_SKEPTIC` or `PUSHBACK_STRESS_TEST` mode) passing ONLY the audited log JSON, raw error slices, and `hypothesis_ledger.md`—never your own spin or an earlier subagent!
   - Never call `p >= 0.05` (or `p_adj_holm >= 0.05`), zero-variance unverified runs, survivorship-biased drops, `+0.3%` noise, or unmatched-cost gains an *"encouraging trend"*—call failed/confounded tests failed.
   - If the result is `STRONG_SUPPORT` on Stage A, have the fresh Devil's Advocate prosecute the 3 sharpest ways this apparent win could still be a confound, survivorship/split-snooping artifact, or **Poster-Ceiling** mirage before designing Stage B.
   - Hold ground if the user pushes back to keep tweaking a dead basin unless new evidence survives a fresh `ml-devils-advocate` (`PUSHBACK_STRESS_TEST`).

### Step 3.5 — Triggered Post-Result Mini-Lit-Check (Point 3 Lit Review)
Run a focused **10–25 paper targeted search** via `lit_harvest.py` (single-line command) **BEFORE finalizing Round `k+1`** whenever any of these three events occur:
1. **Hard Basin Jump:** Harvest **15–25 papers** (pro + critique) in the *new* interest-area orthogonal basin (`--mode basin_jump`).
2. **Unexpected Anomaly or Clean Null Refutation:** Harvest **10–20 recent papers** (`--sort recent --mode scoop_check`) checking whether that exact negative result or failure mode is already published under adjacent-field synonyms.
3. **Stage-A `STRONG_SUPPORT` Escalation:** Run a **10–15 paper bleeding-edge check** (`--sort recent`) for newest baselines or concurrent preprints released since Turn 1.
```text
python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --sort recent --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md
```

### Step 4 — Dual-Track Next-Round Proposals (Never Offer Only Local Tweaks!)
Branch cleanly by audited outcome AND always present an explicit escape hatch:

| Audited Outcome | Track 1: In-Basin Move (Strictly Anti-Patchwork) | Track 2: Mandatory Macro Escape Hatch / Cross-Domain Reframe |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Check `bug_vs_null_diagnostic` first. If truly falsified, **NO micro-patching**: pivot in-basin ONLY if clean equivalence/null refutes a well-cited consensus (`consensus_refutation_pivot: true`). | **Fresh-Context Basin Jump / Cross-Domain Bridge (`HypoRefine`):** Inspect raw error slices, retire `parent_basin` into `abandoned_basins`, run Step 3.5 lit check, and jump to an untouched `interest_areas` orthogonal basin OR import a clean mechanism from a *seemingly unrelated domain* (surprising ex ante, natural in hindsight) tested on a **disjoint split**. |
| **`STRONG_SUPPORT`** | **Spotlight/Oral Elevation:** (1) **Hindsight-Obvious Simplification** (delete every non-essential knob until only the clean, inevitable mechanism remains), (2) **Cross-regime / scaling prediction** (`experiment_stage: "stage_b"` on disjoint Stage B splits & 2nd model family), (3) **Failure-boundary prediction** (where H *must* break). | **Cross-Domain Unification Option:** Ask whether the confirmed mechanism reveals a broader structural isomorphism with a seemingly unrelated field or exposes a flaw across an entire benchmark family. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** *(from `--subgroup-col` or manual slice audit)* | Formulate **clean regime-boundary hypotheses** explaining *why* the split happens (natural general law—NEVER a hacky subgroup patch!). | **Basin-Jump / Bridge Option:** Retire the method if the winning slice is an unimportant micro-corner; turn the failing slice into an `evaluation_expose`, `consensus_refutation`, or cross-domain structural reframing. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | Propose a **structurally simpler, cost-matched redesign** restoring `<=10%` spend parity and guardrails. | **Trade-off Law Option:** Pivot to a **`scaling_or_structural_law`** mapping the exact Pareto frontier between primary gain and compute/API cost. |
| **`INCONCLUSIVE_LOW_POWER`** | Fix survivorship bias (`--fail-value`), verify seed variance, or tighten sample size / paired item-level design—never chase `p >= 0.05` noise. | **Kill & Jump Option:** If effect size is tiny even at optimistic variance, retire the basin immediately instead of burning remaining budget. |

### Step 5 — Validate `next_round_spec.json` & Brand-New Fresh-Context SAC Gate
1. Serialize Round `k+1` conforming to [next-round-spec-schema.json](./references/next-round-spec-schema.json)—including `target_track`, `model_access`, `grounding_mode`, `user_resources` (remaining budget from `hypothesis_ledger.md`), `lit_review_audit` (`scoop_check_done: true`), `devils_advocate_audit` (`fresh_subagent_used: true`, `strongest_kill_argument`, `how_addressed`), `iteration_context`, `hypotheses`, `first_experiment` (with nested `anti_niche_audit` and `experiment_stage: "stage_a" | "stage_b"`), and `stage_b_spotlight_plan` (when still in Stage A on `main_spotlight_oral`)—and validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
2. **Fresh-Context SAC Review (MANDATORY on Hard Basin Jumps, `consensus_refutation` pivots, and Stage-B escalations; optional on clean power reruns):** Always spawn a **brand-new** read-only SAC subagent (never reuse an earlier round's SAC subagent!) receiving `hypothesis_ledger.md`, audited log summary, the Step-3 `ml-devils-advocate` prosecution, `lit_round_check.json`/`md`, and `next_round_spec.json`:
   - **Claude Code:** Spawn a new `empirical-ml-research:ml-sac-reviewer`.
   - **Antigravity:** Read `<PLUGIN_ROOT>/agents/ml-sac-reviewer.md` and call `invoke_subagent` with a fresh read-only subagent + the isolated artifacts above.
3. Hand the crisp, validated Round `k+1` falsifiable test design back to the researcher to execute on a **disjoint split**.
