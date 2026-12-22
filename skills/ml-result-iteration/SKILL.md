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

Use this skill whenever the researcher brings back **raw experimental results** (logs, metrics, error slices, trajectories, or null outcomes). Treat researcher-stated remaining resources (GPUs/VRAM, GPU-hours, disk GB, API keys/USD cap, timeline) as ground truth—**pause if remaining resource limits are missing; never profile hardware, inspect `.env`, print API keys, write/run ML experiment code, or draft paper prose**.

**Core Inline Laws (Mirrored from `<PLUGIN_ROOT>/rules/AGENTS.md` for Claude Code & Antigravity):**
- **Brutal Honesty & Anti-Tunneling:** Attack ideas, assumptions, and weak runs plainly (never the researcher); say **"Kill this now"** for done, obvious, baroque, niche, poster-ceiling, or infeasible ideas. Call failed, underpowered (`p >= 0.05` at exact Welch `df` / `p_adj_holm >= 0.05`), survivorship-biased, or unmatched-cost tests failed; enforce disjoint splits and the Hard 2-Round Non-Confirmed Brake; never reverse a kill unless *new evidence, a verified distinction, or a redesign* passes fresh DA + SAC.
- **Track & Hindsight Bar:** Default to **`main_spotlight_oral`**; use **`workshop_oral`** ONLY for explicit workshops (`workshop_justification` required)—never silently downgrade. For **BOTH** tracks, aim for ideas **surprising ex ante yet inevitable in hindsight** and shrink only *apparatus*, never *question importance*. If nothing clears the bar, emit **`NO SPOTLIGHT-CALIBER HYPOTHESIS YET`** (or **`NO WORKSHOP-ORAL HYPOTHESIS YET`**) and stop cleanly.
- **First-Principles, Same-Test & Citation Discipline:** Decompose hypotheses into `2–5` atomic `first_principles_assumptions` (`{id, assumption, kind: invariant | verified | untested_linchpin | fragile_convention, if_false}`), bind `first_experiment.target_assumption_ids` directly to remaining `untested_linchpin` IDs, enforce `{up, down, flat}` Same-Test discrimination across `>=2` shared tests (+ mundane baseline), keep basins `< 0.7` overlap, never fabricate citations, and tag recalled facts `[UNVERIFIED — CHECK MANUALLY]`.

- **Outcome-branching playbooks, Budget/Basin Hypothesis Ledger & copy-paste prompts (A–D):** [iteration-playbooks.md](./references/iteration-playbooks.md)
- **Standalone validator-clean Round >= 2 JSON schema:** [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Cross-Platform Script & Fresh-Subagent Protocol

Resolve `<PLUGIN_ROOT>` once for your environment (use `python` on Windows, `python3` on macOS/Linux; keep CLI commands single-line so they work in both bash and Windows PowerShell):
- **Primary (both Antigravity and Claude Code):** the **absolute directory two directories above this skill's folder** (i.e., `../../` from `SKILL.md` — the directory containing `plugin.json` and `scripts/`) *(reliable across all shells—prefer this over shell env vars!)*.
- **Secondary fallback (Claude Code only, if non-empty):** `"$CLAUDE_PLUGIN_ROOT"` (bash) or `"$env:CLAUDE_PLUGIN_ROOT"` (PowerShell).

**Mandatory Fresh-Subagent Rule (Zero Self-Play, Zero Subagent Reuse):**
- **Devil's Advocate (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md`):** ALWAYS spawn a **brand-new isolated read-only subagent** passing ONLY raw artifact files (`hypothesis_ledger.md`, audited log JSON, raw error slices, `next_round_spec.json`, `lit_round_check.json`/`md` if Step 3.5 ran else prior `lit_scoop_check.json`/`md`—never the main thread's narrative!). **Claude Code:** spawn a new `empirical-ml-research:ml-devils-advocate`. **Antigravity:** read `<PLUGIN_ROOT>/agents/ml-devils-advocate.md` and call `invoke_subagent` with a fresh read-only subagent—NEVER reuse/message a prior subagent or role-play in-thread. *(If subagents are unavailable, ask the user to paste the prompt into a fresh chat.)*
- **Senior Area Chair (`<PLUGIN_ROOT>/agents/ml-sac-reviewer.md`):** Spawn a **brand-new isolated read-only subagent** for every Step-5 SAC gate. **Claude Code:** spawn a new `empirical-ml-research:ml-sac-reviewer`. **Antigravity:** read `<PLUGIN_ROOT>/agents/ml-sac-reviewer.md` and call `invoke_subagent` with a fresh read-only subagent—never reuse an earlier round's SAC subagent.

## 5-Step Anti-Tunneling Learning Protocol

### Step 1 — Deterministic Signal, Survivorship, Control & Spend Audit (Before Theorizing!)
1. **For TSV/CSV/JSON logs**, run `audit_results_log.py` FIRST (single-line command; include `--control-labels`, `--subgroup-col`, `--target-arm` if auditing a specific arm in a multi-arm mixed-prediction spec, direction-appropriate `--fail-value`—e.g. `0.0` for higher-is-better `pass@1`, NEVER `0.0` for lower-is-better loss!—`--min-effect`, `--equivalence-margin` + `--expected-outcome equivalence|non_superiority` for `consensus_refutation` nulls → `STRONG_SUPPORT_EQUIVALENCE`, `--item-col` or `--paired-ci-lower` when using `--deterministic-eval`, and `--cost-parity-tol 0.10`):
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0
   ```
   Inspect per-condition `delta_vs_baseline`, `completion_rate` (survivorship on baseline, treatment, controls, and subgroups), exact Welch-Satterthwaite `df` + `t_crit_05` + `p_value` + Holm-Bonferroni `p_adj_holm` (over all attempted arms and `m_treatments * k_sg` subgroups), negative-control checks, cumulative spend (incl. crashes), active + amortized spend parity, and `iteration_branch`.
2. **For pasted tables/slices without a file**, run an explicit **Observation Integrity Check** quoting exact numbers, seed count `n` (note `n = 3` has `2 <= Welch df <= 4`, requiring `t >= 2.78–4.30` raw and `p_adj_holm < 0.05` across arms, NEVER `z = 1.96`), item count `N` (with paired 95% CI if deterministic), completion rates, and compute/tuning/API-dollar parity before hypothesizing.

### Step 2 — First-Principles Assumption Post-Mortem, Split Hygiene & Ledger Update
1. **Map Outcomes to BOTH Predictions AND Unified Atomic Assumption Lifecycle:** State explicitly which hypotheses (including mundane confounders and controls) were **FALSIFIED**, **SUPPORTED**, or **CONFOUNDED**, AND update each atomic assumption's single lifecycle state in `hypothesis_ledger.md` (`invariant | verified | untested_linchpin | fragile_convention | falsified | deleted`)—pinpointing *which exact assumption* held, broke (`falsified`), was removed (`deleted`), or remains an `untested_linchpin` Spotlight/Oral gap!
2. **Update `hypothesis_ledger.md`:** Deduct cumulative spend (including crashed/discarded runs) and elapsed days from the **Budget Ledger**, update the **Atomic Assumption Tracker** and current `distilled_title`, append completed split IDs to **Used Discovery & Evaluation Splits**, update `consecutive_non_confirmed_same_basin_rounds` (**resets to `0`** on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`—note: if Stage B subsequently fails, allow at most **1** in-basin failure-boundary redesign before retiring!), and record any retired dead-end basins AND dead `concept_primitive`s in **Abandoned Basins & Concept Primitives**.
3. **Anti-Snooping Split Hygiene:** Any Round `k+1` hypothesis inspired by Round `k` error slices MUST evaluate on a **disjoint fresh `evaluation_split_id`** not in `used_splits`; Stage A, Stage B, and Turn-2 discovery splits must stay strictly disjoint.

### Step 3 — Macro Zoom-Out, Hard 2-Round Brake & Fresh Devil's Advocate (`POST_RESULT_SKEPTIC`)
1. **2-Round Non-Confirmed Tunneling Brake:** Is `consecutive_non_confirmed_same_basin_rounds >= 2` without `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`? If **YES**, **FORBID further in-basin patching!** Either retire `parent_basin` into `abandoned_basins` (and its `concept_primitive` into `abandoned_concept_primitives`) and execute a **Fresh-Context Basin Jump / Cross-Domain Bridge**, OR—strictly once (`consec == 2`) when `observed_outcome == "null_or_negative"` disproves a well-cited consensus with verified TOST equivalence/non-superiority—pivot on `parent_basin` with `consensus_refutation_pivot: true` and `archetype: "consensus_refutation"` / `"evaluation_expose"`.
2. **Patchwork Debt Alarm:** Does keeping the idea alive require `>=2` special-case rules, gating heuristics, or narrow subgroup carve-outs? If **YES**, **STOP PATCHING!** Return to first principles: extract the single broken assumption behind the boundary or abandon the basin.
3. **Fresh-Subagent Devil's Advocate (`POST_RESULT_SKEPTIC` — MANDATORY on ALL Audited Outcomes: `STRONG_SUPPORT`, `STRONG_SUPPORT_EQUIVALENCE`, `NULL_OR_NEGATIVE`, `PARTIAL_OR_REGIME_SPECIFIC`, `GUARDRAIL_OR_COST_REGRESSION`, `INCONCLUSIVE_LOW_POWER`, and ANY pushback):**
   - Spawn a **brand-new `ml-devils-advocate` subagent** passing ONLY the audited log JSON, raw error slices, and `hypothesis_ledger.md` (zero author spin!).
   - On `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`, expose the **remaining `untested_linchpin` assumptions** that still cap the work as a Poster, check if `distilled_title` overclaims, and prosecute up to 3 concrete confound/mirage risks before designing Stage B.
   - On `INCONCLUSIVE_LOW_POWER`, rule bluntly whether a single bug/seed fix is justified or the effect is too small/noisy and must be killed now. On weak/null/split runs, pinpoint *which atomic assumption failed*; on pushback, spawn a **brand-new** `ml-devils-advocate` (`PUSHBACK_STRESS_TEST`) and hold ground unless new evidence passes BOTH DA and a fresh SAC re-verdict.

### Step 3.5 — Triggered Concept-Space Post-Result Mini-Lit-Check (Point 3 Lit Review)
**Search in first-principles concept & assumption space, not surface keywords!** Before writing `round_queries.json`, strip the broken assumption, unexpected anomaly, or Stage-A mechanism down to domain-neutral `concept_primitive` + `target_assumption` entries (`[{"axis": "...", "concept_primitive": "...", "target_assumption": "...", "query": "..."}]`) and run a focused **10–25 paper targeted search** via `lit_harvest.py search` (adapt `--arxiv-cats` to `interest_areas` or omit for cross-domain checks; if offline, STOP, ask the user for results, log them into `lit_round_check.json`, and run `audit-corpus`—never fake `scoop_check_done: true`):
1. **Hard Basin Jump / Cross-Domain Bridge:** Harvest **15–25 papers** (pro + critique) in concept space using `--sort relevance --snowball-top 2 --mode basin_jump` (`bridge:*` and `*:synonym` keys auto-bypass ML `--arxiv-cats`):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md
   ```
2. **Unexpected Anomaly or Clean Null Refutation:** Harvest **10–20 recent papers** (`--sort relevance --since-year <YYYY-1> --mode scoop_check`, keyed across `>=2` concept-space + inverse-claim axes); inspect full text of top 2–3 closest hits and append to `full_text_digests.md`:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --per-query 8 --sort relevance --since-year 2024 --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md
   ```
3. **Stage-A `STRONG_SUPPORT` Escalation:** Run a **10–15 paper bleeding-edge check** (`--sort relevance --since-year <YYYY-1> --mode scoop_check`, same command above—avoids noisy brand-new OpenAlex false positives while preserving recent output sorting!) in concept space for newest baselines or concurrent preprints since Turn 1.

### Step 4 — Dual-Track Next-Round Proposals & Step 4.5 Pre-Run Red-Team
Every Round `k+1` proposal MUST explicitly bind `first_experiment.target_assumption_ids` to a remaining `untested_linchpin` / `fragile_convention` ID from `hypothesis_ledger.md` and verify zero `falsified` assumptions or `abandoned_concept_primitives` are smuggled back in. Branch cleanly by audited outcome AND always present an explicit escape hatch:

| Audited Outcome | Track 1: First-Principles In-Basin Move (Anti-Patchwork) | Track 2: Mandatory Macro Escape Hatch / Cross-Domain Reframe |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Check `bug_vs_null_diagnostic` first. Identify **which atomic assumption `A_k` broke**—**NO micro-patching**: pivot in-basin ONLY once if inverting `A_k` via clean TOST equivalence/non-superiority refutes a well-cited consensus (`consensus_refutation_pivot: true`) with a sharper `distilled_title`. | **Fresh-Context Basin Jump / Cross-Domain Bridge (`HypoRefine`):** Inspect raw error slices, retire `parent_basin` & dead `concept_primitive`, run Step 3.5 lit check, and jump to an untouched `interest_areas` orthogonal basin OR import a clean invariant from a *seemingly unrelated domain* replacing broken `A_k`, tested on a **disjoint split**. |
| **`STRONG_SUPPORT`** *(or `STRONG_SUPPORT_EQUIVALENCE`)* | **Spotlight/Oral Elevation (`experiment_stage: "stage_b"`):** (1) **First-Principles Simplification & Title Distillation** (delete every unnecessary `fragile_convention` and compress `distilled_title` to `<=12` words), (2) **Close Remaining `untested_linchpin` Gaps** (cross-regime/2nd-family generalization on disjoint Stage B splits), (3) **Failure-Boundary Prediction** (exact regime where assumption `A_j` breaks). | **Cross-Domain Unification Option:** Ask whether the confirmed first-principles mechanism reveals a broader structural isomorphism with a seemingly unrelated field or exposes a flaw across an entire benchmark family. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** | *(Blocked if `consec >= 2`!)* Identify the **hidden assumption holding on the winning subgroup and breaking on the losing subgroup** → derive a clean general regime-boundary law from first principles (NEVER a hacky subgroup patch!). | **Basin-Jump / Bridge Option:** Retire the method if the winning slice is an unimportant micro-corner; turn the failing slice into an `evaluation_expose`, `consensus_refutation`, or cross-domain reframing. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | *(Blocked if `consec >= 2`!)* Strip unnecessary complexity from first principles to propose a **simpler, cost-matched redesign** restoring `<=10%` active + amortized spend parity and guardrails. | **Trade-off Law Option:** Pivot to a **`scaling_or_structural_law`** mapping the exact Pareto frontier between primary gain and compute/API cost. |
| **`INCONCLUSIVE_LOW_POWER`** | *(Blocked if `consec >= 2`!)* Only if Step-3 fresh DA agrees signal is worth powering: fix survivorship bias, verify seed variance, or tighten sample size / paired item-level design—never chase `p >= 0.05` noise. | **Kill & Jump Option:** If effect size is tiny even at optimistic variance, retire the basin & concept primitive immediately instead of burning remaining budget. |

- **Step 4.5 — Draft `next_round_spec.json` & Run Fresh `PRE_RUN_RED_TEAM` DA on New Designs:** Whenever Step 4 introduces a **new hypothesis, Stage-B escalation, in-basin redesign, Hard Basin Jump, Cross-Domain Bridge, or new refutation design**, draft `next_round_spec.json` and spawn a **brand-new `ml-devils-advocate` (`PRE_RUN_RED_TEAM`)** on the drafted `next_round_spec.json` + (`lit_round_check.json`/`md` if Step 3.5 ran, else prior `lit_scoop_check.json`/`md`) + `hypothesis_ledger.md` before Step 5!

### Step 5 — Brand-New SAC Gate, Finalize & Validate `next_round_spec.json`, and Controlled Handoff
1. **Fresh-Context SAC Gate (MANDATORY on ALL Round `>=2` `next_round_spec.json` handoffs!):** Spawn a **brand-new** read-only `ml-sac-reviewer` subagent receiving `hypothesis_ledger.md`, audited Round `k` report, the fresh `ml-devils-advocate` prosecution(s), (`lit_round_check.json`/`md` if Step 3.5 ran, else prior `lit_scoop_check.json`/`md`), `full_text_digests.md`, and drafted `next_round_spec.json`.
   - **`SPOTLIGHT/ORAL CONTENDER — READY TO TEST`** *(or **`WORKSHOP ORAL CONTENDER — READY TO TEST`**)* → record `sac_review_audit`, run final validation, and hand off on the **disjoint split**.
   - **`REVISE SPECIFIC FLAW`** → fix the flaw, re-run fresh SAC on the revision before handoff.
   - **`POSTER-CEILING (NEEDS ELEVATION)` / `WORKSHOP POSTER-CEILING`** → elevate/simplify from first principles (or jump via Step 4) and re-audit.
   - **`REJECT` / `NICHE-LOCAL-MINIMUM (ABANDON BASIN)`** → do NOT hand off; retire dead basin & concept primitive in `hypothesis_ledger.md` and return to Step 4 (or emit an honest stop).
2. **Finalize `next_round_spec.json`** conforming 1:1 to [next-round-spec-schema.json](./references/next-round-spec-schema.json):
   - Include `target_track`, `interest_areas`, `model_access`, `grounding_mode`, optional `workshop_justification`, remaining `user_resources` (with updated `timeline_days`), cumulative `lit_review_audit` (`wide_scan_papers`, `full_text_papers_read`, `basins_covered` incl. any new basin, `critical_negative_papers`, `scoop_check_done: true`, `scoop_check_queries`, `concept_primitives_searched`), `devils_advocate_audit` (`round`, `fresh_subagent_used: true`, `strongest_kill_argument`, `how_addressed`), `sac_review_audit` (`round`, `fresh_subagent_used: true`, `verdict`, `da_adjudication`), full `iteration_context` (`round`, `parent_hypothesis`, `parent_basin`, `consecutive_non_confirmed_same_basin_rounds`, `observed_outcome` incl. `"strong_support_equivalence"`, `consensus_refutation_pivot`, `used_splits`, `key_lesson`, `falsified_hypotheses`, `abandoned_basins`, `abandoned_concept_primitives`, `falsified_assumptions`), `hypotheses` (updated `distilled_title`, `concept_primitive`, atomic `first_principles_assumptions`, optional `cross_domain_bridge`, mundane baseline, `>=2` shared tests), and `first_experiment` (`experiment_stage: "stage_a" | "stage_b"`, `target_assumption_ids`, disjoint `evaluation_split_id`, `previously_used_splits`, `anti_niche_audit`).
   - Include `stage_b_spotlight_plan` ONLY when `experiment_stage == "stage_a"` on `main_spotlight_oral` (**omit it when `experiment_stage == "stage_b"`**).
3. **Validate deterministically:**
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
   Resolve every `[ERROR]` and inspect every `[WARN]`, update `hypothesis_ledger.md` with the locked Round `k+1` spec & DA/SAC audit, and hand off to the researcher to execute on the **disjoint split**.
