---
name: ml-result-iteration
description: >-
  Anti-tunneling post-result learning engine: audits experimental results
  (TSV/CSV/JSON logs, metric tables, subgroup splits, or null outcomes) with
  exact Welch df/p, Holm-Bonferroni multiplicity, negative controls, and
  survivorship guards; updates first-principles assumption statuses to expose
  remaining Spotlight/Oral gaps and distill simpler, clearer paper titles;
  spawns brand-new isolated Devil's Advocate & SAC subagents; enforces a hard
  2-round anti-tunneling brake; and proposes elevations or orthogonal basin /
  cross-domain bridge jumps.
---

# Anti-Tunneling Post-Result Learning & Hypothesis Iteration Engine

Use this skill whenever the researcher brings back **raw experimental results** (logs, metrics, error slices, trajectories, or null outcomes). Treat researcher-stated remaining resources (GPUs/VRAM, GPU-hours, disk GB, API keys/USD cap, timeline) as ground truth—**never profile hardware, inspect `.env`, print API keys, write/run ML experiment code, or draft paper prose**.

**Core Anti-Tunneling & Brutal Honesty Law:** After weak, partial, or null results, LLM agents sycophantically spin noise as *"encouraging directional trends"* and tunnel into hyper-niche patches. Break both reflexes structurally: **call failed, underpowered (Welch `df` `p >= 0.05` / `p_adj_holm >= 0.05`), survivorship-biased, or unmatched-cost tests failed; enforce disjoint held-out splits; run brand-new isolated Devil's Advocate & SAC subagents; enforce the Hard 2-Round Non-Confirmed Brake; and always pair in-basin moves with an Orthogonal Basin / Cross-Domain Bridge Escape Hatch.**

- **Outcome-branching playbooks, Budget/Basin Hypothesis Ledger & copy-paste prompts (A–D):** [iteration-playbooks.md](./references/iteration-playbooks.md)
- **Standalone validator-clean Round >= 2 JSON schema:** [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Cross-Platform Script & Fresh-Subagent Protocol

Resolve `<PLUGIN_ROOT>` once for your environment (use `python` on Windows, `python3` on macOS/Linux; keep CLI commands single-line so they work in both bash and Windows PowerShell):
- **Primary (both Antigravity and Claude Code):** the **absolute directory two levels above this `SKILL.md`** *(reliable across all shells—prefer this over shell env vars!)*.
- **Secondary fallback (Claude Code only, if non-empty):** `"$CLAUDE_PLUGIN_ROOT"` (bash) or `"$env:CLAUDE_PLUGIN_ROOT"` (PowerShell).

**Mandatory Fresh-Subagent Rule (Zero Self-Play, Zero Subagent Reuse):**
- **Devil's Advocate (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md`):** ALWAYS spawn a **brand-new isolated read-only subagent** passing ONLY raw artifact files (`hypothesis_ledger.md`, audited log JSON, raw error slices, `next_round_spec.json`—never the main thread's narrative!). **Claude Code:** spawn a new `empirical-ml-research:ml-devils-advocate`. **Antigravity:** read `<PLUGIN_ROOT>/agents/ml-devils-advocate.md` and call `invoke_subagent` with a fresh read-only subagent—NEVER reuse/message a prior subagent or role-play in-thread. *(If subagents are unavailable, ask the user to paste the prompt into a fresh chat.)*
- **Senior Area Chair (`<PLUGIN_ROOT>/agents/ml-sac-reviewer.md`):** Spawn a **brand-new isolated read-only subagent** for every Step-5 SAC gate (never reuse an earlier round's SAC subagent).

## 5-Step Anti-Tunneling Learning Protocol

### Step 1 — Deterministic Signal, Survivorship, Control & Spend Audit (Before Theorizing!)
1. **For TSV/CSV/JSON logs**, run `audit_results_log.py` FIRST (single-line command; include `--control-labels`, `--subgroup-col`, `--fail-value 0.0` for timeout intent-to-treat scoring, `--min-effect`, `--equivalence-margin` + `--expected-outcome equivalence` for `consensus_refutation` nulls → `STRONG_SUPPORT_EQUIVALENCE`, and `--cost-parity-tol 0.10`):
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0
   ```
   Inspect per-condition `delta_vs_baseline`, `completion_rate` (survivorship on both baseline & treatment), exact Welch-Satterthwaite `df` + `t_crit_05` + `p_value` + Holm-Bonferroni `p_adj_holm` (over all attempted arms), negative-control checks, Holm-adjusted subgroup breakdown (`PARTIAL_OR_REGIME_SPECIFIC`), cumulative spend (incl. crashes), spend parity, and `iteration_branch`.
2. **For pasted tables/slices without a file**, run an explicit **Observation Integrity Check** quoting exact numbers, seed count `n` (note `n = 3` has `2 <= Welch df <= 4`, requiring `t >= 2.78–4.30` raw and `p_adj_holm < 0.05` across arms, NEVER `z = 1.96`), item count `N`, completion rates, and compute/tuning/API-dollar parity before hypothesizing.

### Step 2 — First-Principles Assumption Post-Mortem, Split Hygiene & Ledger Update
1. **Map Outcomes to BOTH Predictions AND Atomic Assumptions:** State explicitly which hypotheses (including mundane confounders and controls) were **FALSIFIED**, **SUPPORTED**, or **CONFOUNDED**, AND decompose the outcome back onto Round `k`'s `first_principles_assumptions` (`A1: CONFIRMED | A2: FALSIFIED | A3: UNTESTED_GAP | A4: DELETED_UNNECESSARY`)—pinpointing *which exact assumption* held, broke, or remains untested as a Spotlight/Oral gap!
2. **Update `hypothesis_ledger.md`:** Deduct cumulative spend (including crashed/discarded runs) from the **Budget Ledger**, update the **Atomic Assumption Tracker** and current `distilled_title`, log `used_discovery_splits` / completed split IDs, update `consecutive_non_confirmed_same_basin_rounds` (**resets to `0`** on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` so Stage-A winners aren't falsely killed on a single Stage-B hiccup!), and add any retired dead-end basins to **Abandoned Local-Minimum Basins**.
3. **Anti-Snooping Split Hygiene:** Any Round `k+1` hypothesis inspired by Round `k` error slices MUST evaluate on a **disjoint fresh `evaluation_split_id`** not in `used_splits`; Stage A and Stage B task splits must stay strictly disjoint.

### Step 3 — Macro Zoom-Out, Hard 2-Round Brake & Fresh Devil's Advocate (`POST_RESULT_SKEPTIC`)
1. **2-Round Non-Confirmed Tunneling Brake:** Is `consecutive_non_confirmed_same_basin_rounds >= 2` without `STRONG_SUPPORT`? If **YES**, **FORBID further in-basin patching!** Either retire `parent_basin` into `abandoned_basins` and execute a **Fresh-Context Basin Jump / Cross-Domain Bridge**, OR—strictly when `observed_outcome == "null_or_negative"` disproves a well-cited consensus with verified TOST equivalence/power—pivot explicitly on `parent_basin` with `consensus_refutation_pivot: true` and `archetype: "consensus_refutation"` / `"evaluation_expose"`.
2. **Patchwork Debt Alarm:** Does keeping the idea alive require `>=2` special-case rules, gating heuristics, or narrow subgroup carve-outs? If **YES**, **STOP PATCHING!** Return to first principles: extract the single broken assumption behind the boundary or abandon the basin.
3. **Fresh-Subagent Devil's Advocate (`POST_RESULT_SKEPTIC` — MANDATORY on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`, `PARTIAL_OR_REGIME_SPECIFIC`, `GUARDRAIL_OR_COST_REGRESSION`, claimed `consensus_refutation` pivots, and ANY pushback to rescue a weak/failing basin):**
   - Spawn a **brand-new `ml-devils-advocate` subagent** passing ONLY the audited log JSON, raw error slices, and `hypothesis_ledger.md` (zero author spin!).
   - On `STRONG_SUPPORT`, expose the **remaining untested assumptions (`A_untested`)** that still cap the work as a Poster, check if `distilled_title` overclaims, and prosecute up to 3 concrete confound/mirage risks before designing Stage B.
   - On weak/null/split runs, pinpoint *which atomic assumption failed* or which hidden assumption explains the subgroup split; on pushback, spawn a **brand-new** `ml-devils-advocate` (`PUSHBACK_STRESS_TEST`) and hold ground unless new evidence passes BOTH DA and a fresh SAC re-verdict.

### Step 3.5 — Triggered Concept-Space Post-Result Mini-Lit-Check (Point 3 Lit Review)
**Search in first-principles concept & assumption space, not surface keywords!** Before writing `round_queries.json`, strip the broken assumption, unexpected anomaly, or Stage-A mechanism down to its **domain-neutral `concept_primitive` + `target_assumption`** (`[{"axis": "...", "concept_primitive": "...", "target_assumption": "...", "query": "..."}]`) and run a focused **10–25 paper targeted search** via `lit_harvest.py search` (adapt `--arxiv-cats` to `interest_areas` or omit for cross-domain checks; if offline, STOP and ask the user for results—never fake `scoop_check_done: true`):
1. **Hard Basin Jump / Cross-Domain Bridge:** Harvest **15–25 papers** (pro + critique) in concept space using `--sort relevance --snowball-top 2 --mode basin_jump` so canonical and foundational work isn't missed (`bridge:*` keys automatically bypass ML `--arxiv-cats`).
2. **Unexpected Anomaly or Clean Null Refutation:** Harvest **10–20 recent papers** (`--mode scoop_check`, keyed across `>=2` concept-space synonym axes) checking whether that broken assumption or failure signature is already published under different names; inspect full text of top 2–3 closest hits.
3. **Stage-A `STRONG_SUPPORT` Escalation:** Run a **10–15 paper bleeding-edge check** (`--sort recent --mode scoop_check`) in concept space for newest baselines or concurrent preprints since Turn 1.
```text
python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --per-query 8 --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md
```

### Step 4 — Dual-Track Next-Round Proposals & Step 4.5 Pre-Run Red-Team
Branch cleanly by audited outcome AND always present an explicit escape hatch:

| Audited Outcome | Track 1: First-Principles In-Basin Move (Anti-Patchwork) | Track 2: Mandatory Macro Escape Hatch / Cross-Domain Reframe |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Check `bug_vs_null_diagnostic` first. Identify **which atomic assumption `A_k` broke**—**NO micro-patching**: pivot in-basin ONLY if inverting `A_k` via clean TOST equivalence refutes a well-cited consensus (`consensus_refutation_pivot: true`) with a sharper `distilled_title`. | **Fresh-Context Basin Jump / Cross-Domain Bridge (`HypoRefine`):** Inspect raw error slices, retire `parent_basin` into `abandoned_basins`, run Step 3.5 lit check, and jump to an untouched `interest_areas` orthogonal basin OR import a clean invariant from a *seemingly unrelated domain* replacing broken `A_k`, tested on a **disjoint split**. |
| **`STRONG_SUPPORT`** *(or `STRONG_SUPPORT_EQUIVALENCE`)* | **Spotlight/Oral Elevation (`experiment_stage: "stage_b"`):** (1) **First-Principles Simplification & Title Distillation** (delete every unnecessary assumption/knob and compress `distilled_title` to its clearest `<=12`-word core), (2) **Close Remaining `untested_linchpin` Gaps** (cross-regime/2nd-family generalization on disjoint Stage B splits), (3) **Failure-Boundary Prediction** (exact regime where assumption `A_j` breaks). | **Cross-Domain Unification Option:** Ask whether the confirmed first-principles mechanism reveals a broader structural isomorphism with a seemingly unrelated field or exposes a flaw across an entire benchmark family. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** | Identify the **hidden assumption holding on the winning subgroup and breaking on the losing subgroup** → derive a clean general regime-boundary law from first principles (NEVER a hacky subgroup patch!). | **Basin-Jump / Bridge Option:** Retire the method if the winning slice is an unimportant micro-corner; turn the failing slice into an `evaluation_expose`, `consensus_refutation`, or cross-domain reframing. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | Strip unnecessary complexity from first principles to propose a **simpler, cost-matched redesign** restoring `<=10%` spend parity and guardrails. | **Trade-off Law Option:** Pivot to a **`scaling_or_structural_law`** mapping the exact Pareto frontier between primary gain and compute/API cost. |
| **`INCONCLUSIVE_LOW_POWER`** | Fix survivorship bias (`--fail-value`), verify seed variance, or tighten sample size / paired item-level design—never chase `p >= 0.05` noise. | **Kill & Jump Option:** If effect size is tiny even at optimistic variance, retire the basin immediately instead of burning remaining budget. |

- **Step 4.5 — Fresh `PRE_RUN_RED_TEAM` DA on New Hypotheses:** Whenever Step 4 introduces a **new hypothesis, Hard Basin Jump, Cross-Domain Bridge, or new refutation design**, spawn a **brand-new `ml-devils-advocate` (`PRE_RUN_RED_TEAM`)** on the drafted candidate + `lit_round_check.json`/`md` + `hypothesis_ledger.md` before Step 5!

### Step 5 — Validate `next_round_spec.json`, Brand-New SAC Gate & Controlled Handoff
1. **Serialize `next_round_spec.json`** conforming 1:1 to [next-round-spec-schema.json](./references/next-round-spec-schema.json):
   - Include `target_track`, `interest_areas`, `model_access`, `grounding_mode`, optional `workshop_justification`, remaining `user_resources` (from `hypothesis_ledger.md`), cumulative `lit_review_audit` (including the new basin in `basins_covered`, `concept_primitives_searched`, and `scoop_check_done: true`), `devils_advocate_audit` (`fresh_subagent_used: true`, `strongest_kill_argument`, `how_addressed`), `iteration_context` (`consecutive_non_confirmed_same_basin_rounds`, `used_splits`, `abandoned_basins`, `falsified_hypotheses`), `hypotheses` (with updated `distilled_title`, atomic `first_principles_assumptions`, optional `cross_domain_bridge`, and mundane baseline), and `first_experiment` (`experiment_stage: "stage_a" | "stage_b"`, disjoint `evaluation_split_id`, `anti_niche_audit` incl. `why_natural_in_hindsight`).
   - Include `stage_b_spotlight_plan` ONLY when `experiment_stage == "stage_a"` on `main_spotlight_oral` (**omit it when `experiment_stage == "stage_b"`**).
2. **Validate deterministically:**
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
3. **Fresh-Context SAC Gate (BEFORE Handoff — MANDATORY on Hard Basin Jumps, `consensus_refutation` pivots, and Stage-B escalations; optional on clean power reruns):** Spawn a **brand-new** read-only `ml-sac-reviewer` subagent receiving `hypothesis_ledger.md`, audited Round `k` report, the fresh `ml-devils-advocate` prosecution, `lit_round_check.json`/`md`, and `next_round_spec.json`.
   - **`CONTENDER — READY TO TEST`** → hand `next_round_spec.json` to the researcher to execute on the **disjoint split**.
   - **`REVISE SPECIFIC FLAW`** → fix the flaw, re-run `validate_hypothesis_spec.py`, and run a fresh SAC check on the revision before handoff.
   - **`REJECT` / `NICHE-LOCAL-MINIMUM` / `POSTER-CEILING`** → do NOT hand off; update `hypothesis_ledger.md` and return to Step 4 (or emit an honest stop).
