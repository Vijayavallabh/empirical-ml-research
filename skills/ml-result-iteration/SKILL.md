---
name: ml-result-iteration
description: >-
  Anti-tunneling post-result learning engine: audits experimental results
  (TSV/CSV/JSON logs, metric tables, subgroup splits, or null outcomes) with
  exact Welch df/p, Holm-Bonferroni multiplicity, negative controls, and
  survivorship guards; updates first-principles assumption statuses to expose
  remaining Spotlight/Oral gaps and distill simpler, clearer paper titles;
  deploys parallel read-only subagent swarms at every step (2-3 post-result DAs,
  3-5 paper/blog/report/OpenReview/repo scouts, 3-4 isolated basin/bridge
  ideators, 2-3 pre-run red-team DAs, and 2 unanimous SAC chairs); enforces a
  hard 2-round anti-tunneling brake; and proposes elevations or orthogonal
  basin / cross-domain bridge jumps.
---

# Anti-Tunneling Post-Result Learning & Hypothesis Iteration Engine

Use this skill whenever the researcher brings back **raw experimental results** (logs, metrics, error slices, trajectories, or null outcomes). Treat researcher-stated remaining resources (GPUs/VRAM, GPU-hours, disk GB, API keys/USD cap, timeline) as ground truth—**pause if remaining resource limits are missing; never profile hardware, inspect `.env`, print API keys, write/run ML experiment code, or draft paper prose**.

**Core Inline Laws (Mirrored from `<PLUGIN_ROOT>/rules/AGENTS.md` for Claude Code & Antigravity):**
- **Brutal Honesty & Anti-Tunneling:** Attack ideas, assumptions, and weak runs plainly (never the researcher); say **"Kill this now"** for done, obvious, baroque, niche, poster-ceiling, or infeasible ideas. Call failed, underpowered (`p >= 0.05` at exact Welch `df` / `p_adj_holm >= 0.05`), survivorship-biased, or unmatched-cost tests failed; enforce disjoint splits and the Hard 2-Round Non-Confirmed Brake; never reverse a kill unless *new evidence, a verified distinction, or a redesign* clears fresh parallel DA + SAC panels.
- **Per-Step Dynamic Parallel Swarms, Zero Pre-Baked Taxonomies & Grey-Lit Coverage:** Never simulate adversarial skepticism, post-result scouting, or multi-track ideation in one thread, and never pull jump basins from a canned taxonomy! Launch **dynamically scaled parallel read-only subagent swarms at every step** across all 4 specialized roles (`ml-devils-advocate` panels, `ml-frontier-scout`s, strictly isolated `ml-basin-ideator`s, and 2-chair unanimous `ml-sac-reviewer` panels) and weave **papers + technical blogs, lab reports/system cards, OpenReview critiques, and GitHub/benchmark issue trackers** active in the domain into every post-result check (never marking unverified blog/marketing claims `verified`). Record actual parallel counts/roles in `subagent_coverage_audit`.
- **Track, Hindsight Bar, First-Principles & Same-Test Discipline:** Default to **`main_spotlight_oral`**; use **`workshop_oral`** ONLY for explicit workshops (`workshop_justification` required)—never silently downgrade. Aim for ideas **surprising ex ante yet inevitable in hindsight** and shrink only *apparatus*, never *question importance*. Decompose hypotheses into `2–5` atomic `first_principles_assumptions` (`{id, assumption, kind: invariant | verified | untested_linchpin | fragile_convention, if_false}`), bind `first_experiment.target_assumption_ids` directly to remaining `untested_linchpin` IDs, enforce `{up, down, flat}` Same-Test discrimination across `>=2` shared tests (+ mundane baseline), keep basins `< 0.7` overlap, never fabricate citations, and tag recalled facts `[UNVERIFIED — CHECK MANUALLY]`. If nothing clears the bar, emit **`NO SPOTLIGHT-CALIBER HYPOTHESIS YET`** (or **`NO WORKSHOP-ORAL HYPOTHESIS YET`**) and stop cleanly.

- **Outcome-branching playbooks, Budget/Basin Hypothesis Ledger & copy-paste prompts (A–D):** [iteration-playbooks.md](./references/iteration-playbooks.md)
- **Standalone validator-clean Round >= 2 JSON schema:** [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Cross-Platform Script & Parallel Subagent Fleet Protocol

Resolve `<PLUGIN_ROOT>` once for your environment (use `python` on Windows, `python3` on macOS/Linux; keep CLI commands single-line so they work in both bash and Windows PowerShell):
- **Primary (both Antigravity and Claude Code):** the **absolute directory two directories above this skill's folder** (i.e., `../../` from `SKILL.md` — the directory containing `plugin.json` and `scripts/`) *(reliable across all shells—prefer this over shell env vars!)*.
- **Secondary fallback (Claude Code only, if non-empty):** `"$CLAUDE_PLUGIN_ROOT"` (bash) or `"$env:CLAUDE_PLUGIN_ROOT"` (PowerShell).

### Four Specialized Read-Only Subagent Roles (Launch Independent Calls IN PARALLEL in One Turn!)

Never reuse an earlier round's or earlier step's subagent—always spawn brand-new isolated subagents passing ONLY neutral raw artifact files (`hypothesis_ledger.md`, audited log JSON, raw error slices, `next_round_spec.json`, `lit_round_check.json`/`md` or prior `lit_scoop_check.json`/`md`, `full_text_digests.md`):
1. **`ml-devils-advocate` (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md`):** Parallel 2–3 single-mission prosecutors in Step 3 (`POST_RESULT_SKEPTIC`) AND a fresh parallel 2–3 panel in Step 4.5 (`PRE_RUN_RED_TEAM`) across orthogonal lenses (`CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT`, `RESOURCE_AND_STATS`).
2. **`ml-frontier-scout` (`<PLUGIN_ROOT>/agents/ml-frontier-scout.md` — Read-Only + Web):** Parallel 3–5 scouts in Step 3.5 (papers + lab blogs/reports + OpenReview + GitHub/benchmark issue trackers + top-hit full-text digests) AND 1–2 `EXECUTION_GROUNDING_VERIFIER` scouts in Step 5 when introducing new benchmarks/repos/snapshots.
3. **`ml-basin-ideator` (`<PLUGIN_ROOT>/agents/ml-basin-ideator.md` — Strictly Isolated Read-Only):** Parallel 3–4 isolated ideators in Step 4 with zero sibling visibility (`STAGE_B_ELEVATION_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, `CROSS_DOMAIN_BRIDGE_SYNTHESIS` / `CONSENSUS_INVERSION_SYNTHESIS`, `MUNDANE_CONFOUNDER_DESIGNER`, plus honest `ABSTAIN`).
4. **`ml-sac-reviewer` (`<PLUGIN_ROOT>/agents/ml-sac-reviewer.md` — Parallel 2-Chair Unanimous Panel):** Parallel 2 chairs in Step 5 (**Chair A** Novelty/Distillation/Scope + **Chair B** Rigor/Baselines/Splits/Budget)—**stricter verdict governs** (`unanimous_contender: true` required!).

**Platform-Specific Parallel Dispatch Rules:**
- **Claude Code:** Issue ALL independent `Agent` calls **in the same turn** targeting `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-basin-ideator`, `empirical-ml-research:ml-devils-advocate`, and `empirical-ml-research:ml-sac-reviewer`.
- **Google Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and issue ALL independent `invoke_subagent` calls **in the same turn**:
  - For **`ml-frontier-scout`** (needs live web access): pass `TypeName="self"` with an explicit **strictly read-only + web-research mandate** (forbid file edits, shell execution, and `.env` access—Antigravity's `research` subagent has no network access!).
  - For **`ml-basin-ideator`**, **`ml-devils-advocate`**, and **`ml-sac-reviewer`** (offline local file audits): pass `TypeName="research"` (offline read-only sandbox).
  - *(If subagents are unavailable, ask the user to run independent fresh sessions rather than simulating diversity in one thread.)*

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
2. **Update `hypothesis_ledger.md`:** Deduct cumulative spend (including crashed/discarded runs) and elapsed days from the **Budget Ledger**, update the **Atomic Assumption Tracker** and current `distilled_title`, append completed split IDs to **Used Discovery & Evaluation Splits**, update `consecutive_non_confirmed_same_basin_rounds` (**resets to `0`** on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`—if Stage B subsequently fails, allow at most **1** in-basin failure-boundary redesign before retiring!), and record any retired dead-end basins AND dead `concept_primitive`s in **Abandoned Basins & Concept Primitives**.
3. **Anti-Snooping Split Hygiene:** Any Round `k+1` hypothesis inspired by Round `k` error slices MUST evaluate on a **disjoint fresh `evaluation_split_id`** not in `used_splits`; Stage A, Stage B, and Turn-2 discovery splits must stay strictly disjoint.

### Step 3 — Macro Zoom-Out, Hard 2-Round Brake & Parallel DA Panel (2–3 `POST_RESULT_SKEPTIC`s)
1. **2-Round Non-Confirmed Tunneling Brake:** Is `consecutive_non_confirmed_same_basin_rounds >= 2` without `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`? If **YES**, **FORBID further in-basin patching!** Either retire `parent_basin` into `abandoned_basins` (and its `concept_primitive` into `abandoned_concept_primitives`) and execute a **Fresh-Context Basin Jump / Cross-Domain Bridge**, OR—strictly once (`consec == 2`) when `observed_outcome == "null_or_negative"` disproves a well-cited consensus with verified TOST equivalence/non-superiority—pivot on `parent_basin` with `consensus_refutation_pivot: true` and `archetype: "consensus_refutation"` / `"evaluation_expose"`.
2. **Patchwork Debt Alarm:** Does keeping the idea alive require `>=2` special-case rules, gating heuristics, or narrow subgroup carve-outs? If **YES**, **STOP PATCHING!** Extract the single broken assumption behind the boundary or abandon the basin.
3. **Parallel 2–3 `ml-devils-advocate` Panel (`POST_RESULT_SKEPTIC` — MANDATORY on ALL Audited Outcomes: `STRONG_SUPPORT`, `STRONG_SUPPORT_EQUIVALENCE`, `NULL_OR_NEGATIVE`, `PARTIAL_OR_REGIME_SPECIFIC`, `GUARDRAIL_OR_COST_REGRESSION`, `INCONCLUSIVE_LOW_POWER`, and ANY pushback):**
   - Launch **2–3 brand-new parallel single-mission DAs IN ONE TURN** passing ONLY audited log JSON, raw error slices, and `hypothesis_ledger.md` (zero author spin!):
     - **DA 1 (`CONFOUNDER_AND_BASELINE`):** Prosecutes instrumentation bugs, survivorship bias, cost/turn mismatches, and whether a simpler baseline explains the win or null.
     - **DA 2 (`ASSUMPTION_AND_HINDSIGHT`):** On wins, exposes remaining `untested_linchpin` assumptions still capping the work as a Poster and checks `distilled_title` overclaiming; on nulls/splits, pinpoints *which exact atomic assumption broke* or whether the winning slice is an unimportant micro-corner.
     - **DA 3 (`RESOURCE_AND_STATS` — required on `INCONCLUSIVE_LOW_POWER` or tight budgets):** Rules bluntly whether a single bug/seed fix has real ROI or the effect is too small/noisy and must be killed now.
   - On researcher pushback, spawn a **fresh 2-DA `PUSHBACK_STRESS_TEST` panel** and hold ground unless new evidence clears BOTH DA AND a fresh 2-chair SAC re-verdict.

### Step 3.5 — Parallel Concept-Space Post-Result Frontier Swarm (3–5 `ml-frontier-scout`s: Papers + Blogs/Reports/OpenReview/Repos)
**Search in first-principles concept & assumption space across BOTH papers AND grey literature—never simulate coverage with one query!** Strip the broken assumption, unexpected error-slice anomaly, or Stage-A mechanism down to domain-neutral `concept_primitive` + `target_assumption` probes and launch **3–5 parallel `ml-frontier-scout`s IN ONE TURN**:
- **Scout 1 (Academic Concept-Space & Inverse Claims):** Searches arXiv/OpenAlex in concept space for the jump basin, anomaly explanation, or newest Stage-B baselines (`round_queries.json`).
- **Scout 2 (Lab Technical Reports, System Cards & Researcher Blogs):** Hunts un-arXived engineering post-mortems, frontier lab reports, and practitioner failure-mode write-ups explaining the observed anomaly or competing baseline.
- **Scout 3 (OpenReview & Preprint Critiques):** Hunts OpenReview reviewer critiques, rejected papers, and rebuttals in the target basin or anomaly space.
- **Scout 4 (GitHub Repos & Benchmark Issue Trackers):** Checks whether observed error slices are an already-known benchmark harness bug, data contamination issue, or solved community baseline!
- **Scout 5 (`FULL_TEXT_DIGEST_READER`):** Deep-reads the top 2–3 closest hits (papers, blogs, or reports) and appends verified compact digests to `full_text_digests.md` (applying the Grey-Lit Epistemic Guard—never marking unverified blog claims `verified`).

Merge all non-paper hits into `round_grey_lit.json` and execute deterministically (adapt `--arxiv-cats` to `interest_areas` or omit for cross-domain checks; if offline, STOP, ask the user for results, log into `lit_round_check.json`, and run `audit-corpus`):
1. **Hard Basin Jump / Cross-Domain Bridge (15–25 sources, pro + critique):**
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md
   ```
2. **Unexpected Anomaly, Clean Null Refutation, or Stage-A `STRONG_SUPPORT` Escalation (10–20 recent sources):**
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --since-year 2024 --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md
   ```
   *(Update `--since-year` to `<current_year - 1>`; omit `--extra-sources` only if 0 grey-lit hits were found.)*

### Step 4 — Strictly Isolated Parallel Multi-Track Ideation (3–4 `ml-basin-ideator`s) & Step 4.5 Parallel Pre-Run DA Panel (2–3 DAs)
**DO NOT generate Track 1 (in-basin) and Track 2 (escape hatch) sequentially in one thread where Track 1 anchors Track 2 into a weak strawman!**
1. **Launch 3–4 Strictly Isolated `ml-basin-ideator` Subagents IN PARALLEL (Zero Sibling Visibility!):** Every ideator binds `first_experiment.target_assumption_ids` directly to remaining `untested_linchpin` / `fragile_convention` IDs from `hypothesis_ledger.md` and verifies zero `falsified` assumptions or `abandoned_concept_primitives` are smuggled back in:
   - **Ideator 1 (Track 1 — First-Principles In-Basin Elevation/Redesign, ONLY when allowed!):** `STAGE_B_ELEVATION_SYNTHESIS` on `STRONG_SUPPORT`/`STRONG_SUPPORT_EQUIVALENCE` (delete `fragile_convention` knobs, compress `distilled_title <= 12` words, close remaining `untested_linchpin` gaps on 2nd family/regime, predict exact failure boundary); OR clean general regime/Pareto law on mixed outcomes *(FORBIDDEN if `consec >= 2`!)*; OR `CONSENSUS_INVERSION_SYNTHESIS` strictly once (`consec == 2`) on a clean TOST-verified `null_or_negative` refutation (`consensus_refutation_pivot: true`).
   - **Ideator 2 (Track 2A — Mandatory Orthogonal Basin Jump):** `ORTHOGONAL_BASIN_SYNTHESIS` starting fresh from raw error slices + `lit_round_check.md` (incl. grey-lit findings!) inside an **untouched corpus-emergent basin** (or a freshly discovered lever from unanchored Step 3.5 scouting if all Turn-1 basins are exhausted!) and brand-new `concept_primitive` on a **disjoint split**.
   - **Ideator 3 (Track 2B — Cross-Domain Structural Bridge / Unification):** `CROSS_DOMAIN_BRIDGE_SYNTHESIS` importing a clean invariant from a *seemingly unrelated domain* replacing broken `A_k` (or unifying a confirmed Stage-A mechanism across domains); emits honest `ABSTAIN` if no clean structural bridge exists.
   - **Ideator 4 (Mundane Baseline & Control Arm):** `MUNDANE_CONFOUNDER_DESIGNER` designing the sharpest Round `k+1` matched-cost mundane alternative and negative control!
2. **Branching Reference Matrix:**

| Audited Outcome | Track 1: First-Principles In-Basin Move (Ideator 1) | Track 2: Mandatory Escape Hatch / Cross-Domain Reframe (Ideators 2–3) |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Check `bug_vs_null_diagnostic`. Pinpoint broken `A_k`—**NO micro-patching**: pivot in-basin ONLY once (`consec == 2`) if inverting `A_k` via TOST equivalence/non-superiority refutes consensus (`consensus_refutation_pivot: true`). | Retire `parent_basin` & dead `concept_primitive`, inspect raw error slices + Step 3.5 papers/blogs/issues, and jump to an untouched orthogonal basin OR cross-domain bridge on a **disjoint split**. |
| **`STRONG_SUPPORT`** *(or `STRONG_SUPPORT_EQUIVALENCE`)* | **Stage-B Spotlight/Oral Elevation (`experiment_stage: "stage_b"`):** delete `fragile_convention` knobs, compress `distilled_title <= 12` words, close remaining `untested_linchpin` gaps across 2nd model family/regime, and specify failure-boundary TOST test. | **Cross-Domain Unification Option:** Test whether the confirmed first-principles mechanism reveals a broader structural isomorphism or exposes a benchmark-family flaw. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** | *(Blocked if `consec >= 2`!)* Expose the hidden assumption separating winning vs. losing subgroups → clean general regime-boundary law (NEVER a hacky subgroup patch!). | Retire method if winning slice is a micro-corner; turn failing slice into an `evaluation_expose`, `consensus_refutation`, or cross-domain reframing. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | *(Blocked if `consec >= 2`!)* Strip complexity from first principles for a simpler, cost-matched redesign restoring `<=10%` spend parity and guardrails. | Pivot to a **`scaling_or_structural_law`** mapping the Pareto frontier between gain and compute/API cost. |
| **`INCONCLUSIVE_LOW_POWER`** | *(Blocked if `consec >= 2`!)* ONLY if Step-3 DA panel agrees signal justifies powering: fix survivorship/RNG/paired-CI—never chase `p >= 0.05` noise. | Kill & retire basin + `concept_primitive` immediately if effect size is tiny even at optimistic variance. |

3. **Step 4.5 — Draft `next_round_spec.json` & Launch Parallel 2–3 `ml-devils-advocate` Panel (`PRE_RUN_RED_TEAM`):** Draft `next_round_spec.json` conforming to [next-round-spec-schema.json](./references/next-round-spec-schema.json) and launch **2–3 brand-new parallel single-mission DAs** (`CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT` / `RESOURCE_AND_STATS`—NEVER reusing Step-3 DAs!) on drafted `next_round_spec.json` + (`lit_round_check.json`/`md` or prior `lit_scoop_check.json`/`md`) + `hypothesis_ledger.md` before Step 5!

### Step 5 — Parallel 2-Chair Unanimous SAC Gate, Live Grounding, Validation & Controlled Handoff
1. **Parallel 2-Chair Unanimous `ml-sac-reviewer` Panel (MANDATORY on ALL Round `>=2` `next_round_spec.json` Handoffs!):** Launch **2 brand-new parallel chairs IN ONE TURN** (**Chair A** Novelty/Distillation/Scope + **Chair B** Rigor/Baselines/Splits/Budget) receiving `hypothesis_ledger.md`, audited Round `k` report, Step-3 & Step-4.5 DA panel prosecutions, (`lit_round_check.json`/`md` or prior `lit_scoop_check.json`/`md`), `full_text_digests.md`, and drafted `next_round_spec.json`. **Stricter chair verdict governs!**
   - **BOTH chairs rule `SPOTLIGHT/ORAL CONTENDER — READY TO TEST`** *(or `WORKSHOP ORAL CONTENDER — READY TO TEST`)* (`unanimous_contender: true`) → proceed to Grounding & Validation.
   - **Either chair rules `REVISE SPECIFIC FLAW`** → fix the flaw, re-run a fresh 2-chair SAC check on the revision before handoff.
   - **Either chair rules `POSTER-CEILING (NEEDS ELEVATION)` / `WORKSHOP POSTER-CEILING`** → elevate/simplify from first principles (or jump via Step 4) and re-audit.
   - **Either chair rules `REJECT` / `NICHE-LOCAL-MINIMUM (ABANDON BASIN)`** → do NOT hand off; retire dead basin & concept primitive in `hypothesis_ledger.md` and return to Step 4 (or emit an honest stop).
2. **Parallel Live Grounding Check (1–2 `ml-frontier-scout`s in `EXECUTION_GROUNDING_VERIFIER` Mode):** Whenever Round `k+1` adds a new public dataset/split, baseline repo, or pinned model snapshot, spawn 1–2 parallel `EXECUTION_GROUNDING_VERIFIER` scouts to confirm exact split names, columns, commits, and API pricing before locking `next_round_spec.json`.
3. **Finalize `next_round_spec.json`** conforming 1:1 to [next-round-spec-schema.json](./references/next-round-spec-schema.json):
   - Include `target_track`, `interest_areas`, `model_access`, `grounding_mode`, optional `workshop_justification`, remaining `user_resources` (with updated `timeline_days`), cumulative `lit_review_audit` (`wide_scan_papers`, `full_text_papers_read`, `basins_covered`, `critical_negative_papers`, `grey_lit_sources_checked`, `scoop_check_done: true`, `scoop_check_queries`, `concept_primitives_searched`), `devils_advocate_audit` (`round`, `fresh_subagent_used: true`, `panel_size`, `strongest_kill_argument`, `how_addressed`), `sac_review_audit` (`round`, `fresh_subagent_used: true`, `panel_size: 2`, `unanimous_contender: true`, `verdict`, `da_adjudication`), **`subagent_coverage_audit`** (`parallel_scouts_spawned`, `parallel_ideators_spawned`, `parallel_da_panel_size`, `parallel_sac_panel_size`, `subagent_roles_summary`), full `iteration_context` (`round`, `parent_hypothesis`, `parent_basin`, `consecutive_non_confirmed_same_basin_rounds`, `observed_outcome`, `consensus_refutation_pivot`, `used_splits`, `key_lesson`, `falsified_hypotheses`, `abandoned_basins`, `abandoned_concept_primitives`, `falsified_assumptions`), `hypotheses` (updated `distilled_title`, `concept_primitive`, atomic `first_principles_assumptions`, optional `cross_domain_bridge`, mundane baseline, `>=2` shared tests), and `first_experiment` (`experiment_stage: "stage_a" | "stage_b"`, `target_assumption_ids`, disjoint `evaluation_split_id`, `previously_used_splits`, `anti_niche_audit`).
   - Include `stage_b_spotlight_plan` ONLY when `experiment_stage == "stage_a"` on `main_spotlight_oral` (**omit it when `experiment_stage == "stage_b"`**).
4. **Validate Deterministically:**
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
   Resolve every `[ERROR]` and inspect every `[WARN]`, update `hypothesis_ledger.md` with the locked Round `k+1` spec, Subagent Fan-Out Log, and DA/SAC panel audit, and hand off to the researcher to execute on the **disjoint split**.
