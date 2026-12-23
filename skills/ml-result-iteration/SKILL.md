---
name: ml-result-iteration
description: >-
  Cause-typed post-result empirical ML learning engine (v5.2.0): audits logs
  across 4 ML templates + exact noncentral-t Power/MDE, runs parallel 20-30
  trace failure coding, enforces a Stage-A Ablation-Equivalence Check when
  simplifying for Stage B, tracks Grand Objective progress, applies a cause-
  typed brake, and routes fresh web-armed DA Kill-Shot Memos to the Human Gate.
---

# Cause-Typed Empirical Post-Result Learning Engine (v5.2.0)

Use whenever the researcher returns with **raw experimental results** (TSV/CSV/JSON logs, tables, or failure traces). Treat stated remaining resources as ground truth—**pause if missing; never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Audit numbers + code 20–30 failure traces BEFORE theorizing:** Run `audit_results_log.py --json` under the matching `--template`. On any non-confirmed or mixed outcome, code **20–30 failing traces** into `failure_trace_taxonomy` (counts + `share_pct` summing to `95–105%`)—if `harness_bug + data_artifact >= 40%`, **fix the bug first** rather than inventing a new ML theory!
- **Track Grand Objective progress every round:** Record `objective_progress_update` stating how Round `k` shifted progress toward the field's Grand Objectives.
- **Cause-typed anti-tunneling brake:** Only increment `consecutive_mechanism_falsifications` on powered mechanism falsifications (`null_or_negative` with `<40%` bug share, narrow-corner `partial`, or tiny-effect null). Fixable engineering/cost snags do **NOT** increment strikes (max 1 fix retry). Retire `parent_basin` + dead `concept_primitive` when `strikes >= 2` **OR** `cumulative_budget_burned_pct >= 40%` without confirmed support (1-time `consensus_refutation_pivot: true` allowed at `strikes == 2` on a clean null if burn `< 60%`).
- **Stage-B Taste Simplification + Ablation-Equivalence Check:** When elevating a Stage-A win (`Mode C`), delete unnecessary knobs—and if any component is removed, require a cheap Stage-A **Ablation-Equivalence Check** confirming the simpler version keeps the win before spending full Stage-B budget! Route final sign-off strictly to **`human_decision_gate`**.

**References:** [iteration-playbooks.md](./references/iteration-playbooks.md) · [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Scripts & Parallel Subagent Protocol

Resolve `<PLUGIN_ROOT>` as `../../` from `SKILL.md` (fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux.
- **Claude Code:** Parallel `Agent` calls targeting `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-blinded-ideator` (`tools: []`), `empirical-ml-research:ml-basin-ideator`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and launch parallel `invoke_subagent` calls—`TypeName="self"` (read-only + web-only, forbidding edits/shell/`.env`) for `ml-frontier-scout` and `ml-devils-advocate`, `TypeName="research"` (forbidding `search_web`) for offline `ml-basin-ideator`, and `TypeName="research"` (forbidding ALL tool calls; paste `problem_brief_blinded.md` inline) for `ml-blinded-ideator`.

**Missing-State Bootstrap:** If invoked without `hypothesis_ledger.md` or `problem_brief_blinded.md`, bootstrap both from the prior spec/results and remaining `user_resources` via [iteration-playbooks.md](./references/iteration-playbooks.md) before Step 1.

## 4-Step Post-Result Protocol (+ Mode C Stage-B Fast-Path)

### Step 1 — Deterministic Template Audit, Parallel 20–30 Trace Coding & Ledger Update
1. **Audit Raw Logs FIRST (Always Save JSON via `--json` for DAs):**
   - **`paired_benchmark_ab` (default):**
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --item-col item_id --deterministic-eval --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0 --json
     ```
     *(Omit `--deterministic-eval` for stochastic multi-seed runs; for refutation nulls add `--equivalence-margin <m> --expected-outcome equivalence|non_superiority`.)*
   - **`pareto_efficiency_tost`:** Primary metric is latency/VRAM/cost (`--direction lower`); add `--quality-deterministic` for lossless deterministic quality evals alongside noisy wall-clock timings, and `--subgroup-col` to catch subgroup quality collapses:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template pareto_efficiency_tost --input results.csv --metric latency_ms --direction lower --quality-col accuracy --quality-direction higher --non-inferiority-margin 0.01 --json
     ```
   - **`scaling_extrapolation`:** Requires `>=4` fit scales below `--holdout-scale` (+ optional `--baseline-pred-col` competing null law & `--cost-col`/`--cost-budget`):
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template scaling_extrapolation --input scaling.csv --metric val_loss --scale-col params_m --pred-col pred_loss --holdout-scale 1000 --max-extrap-error 0.02 --json
     ```
   - **`mechanistic_intervention`:** Requires `>=5` dose levels (or `>=3` replicated dose levels with Welch `p<0.05` endpoint separation) + per-control amplitude isolation:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template mechanistic_intervention --input interp.csv --metric logit_diff --dose-col alpha --expected-monotonicity decreasing --control-labels random_direction --json
     ```
   *(Stop immediately on `BLOCKED_AUDIT_ERRORS` or `HOLD_NO_TREATMENT` before theorizing.)*
2. **Parallel 20–30 Trace Failure Coding *(Mandatory on Non-Confirmed / Mixed Outcomes)*:** Split `20–30` concrete failing trajectories across **2–3 parallel read-only coders** (`~10` traces each) to populate `failure_trace_taxonomy` (`category`, `count`, `share_pct` matching `100*count/total` and summing to `95–105%`, `root_cause_type`: `harness_bug | data_artifact | baseline_confound | core_mechanism_failure`). **If `harness_bug + data_artifact >= 40%`, stop and fix the bug first!**
3. **Update `hypothesis_ledger.md` & Grand Objectives Progress:** Record `objective_progress_update`, update atomic assumption statuses, compute `cumulative_budget_burned_pct`, append completed splits to `used_splits`, and update `consecutive_mechanism_falsifications` (resets to `0` on confirmed support; stays `0` on bug-caused nulls with `>=40%` bug share or first fixable cost/engineering snags).

### Step 2 — Cause-Typed Brake, Parallel Post-Result DAs & Targeted Scouting
1. **Enforce Cause-Typed Brake:** If `strikes >= 2` OR `cumulative_budget_burned_pct >= 40%` without confirmed support, **FORBID in-basin patching!** Retire `parent_basin` + dead `concept_primitive` (1-time exception: `consensus_refutation_pivot: true` at `strikes == 2` on a clean null with burn `< 60%` to pre-register TOST).
2. **2–3 Fresh Parallel `ml-devils-advocate` (`POST_RESULT_SKEPTIC`):** Pass ONLY audited log JSON, `failure_trace_taxonomy`, `problem_brief_blinded.md`, and `hypothesis_ledger.md` to confirm mechanism falsification vs. engineering snag (or on a Stage-A win, expose residual confounds & exact Stage-B failure boundaries).
3. **Terminal Completion Check:** If `experiment_stage == "stage_b"` achieved `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (or `workshop_oral` Stage A completed cleanly) AND Step-2 DAs find no fatal confound, **STOP with `STAGE B / WORKSHOP COMPLETE — READY FOR PAPER WRITE-UP`**.
4. **Parallel Targeted Scouting:**
   - **Mode C — Stage-B Escalation (2 `ml-frontier-scout`s):** Scout 1 checks live Stage-B splits/columns/models/pricing; Scout 2 checks newest SOTA/scoops + historical precursors (`--mode scoop_check --since-year <YYYY-1>` with `"since_year": null` on historical queries).
   - **Hard Pivot / Basin Jump (3–4 `ml-frontier-scout`s):** Parallel scouts across untouched basins, new SOTA angles, 5–15 yr historical dead ends (`since_year: null` / `*:dead_end`), and GitHub/OpenReview issues (`--mode basin_jump` or `--mode fast_track`).

### Step 3 — Parallel Ideation, Exact Power/MDE & 4 Fresh Web-Armed DA Memos
1. **Wave-1 Isolated Ideators → Wave-2 Mundane Foils:**
   - **Mode C (`STRONG_SUPPORT` → Stage B):** `2` parallel `STAGE_B_ELEVATION_SYNTHESIS` ideators (`experiment_stage: "stage_b"`, omit stale `stage_b_spotlight_plan`) running a **Taste Simplification Pass** (if any component is deleted, include a cheap Stage-A **Ablation-Equivalence Check** before full Stage-B spend!), expanding to a 2nd model family/scale, and pre-registering a failure boundary → `1` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`.
   - **Fixable Engineering/Cost Snag (`strikes < 2`, burn `< 40%`):** `2` focused simplification / `pareto_efficiency_tost` ideators → `1` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`.
   - **Mechanism Falsified / Hard Jump (`strikes >= 2` or burn `>= 40%`):** `2–3` `ml-blinded-ideator`s (updated inline `problem_brief_blinded.md`) + `2–3` `ml-basin-ideator`s (`SOTA_BREAKTHROUGH_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, or 1-time `CONSENSUS_INVERSION_SYNTHESIS`) → `1–2` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`s.
2. **Draft `next_round_spec.json` & Verify Exact Power/MDE:** Conform to [next-round-spec-schema.json](./references/next-round-spec-schema.json) (`problem_grounding`, `objective_progress_update`, `failure_trace_taxonomy`, `consecutive_mechanism_falsifications`, `cumulative_budget_burned_pct`, `power_analysis`, `proxy_validity_check` if Stage A, disjoint `evaluation_split_id`). Run `audit_results_log.py --power-check` targeting `>=80%` power BEFORE DA review.
3. **4 Fresh Parallel Web-Armed `PRE_RUN_KILL_SHOT` DAs (`ml-devils-advocate`):** Never reuse Step-2 DAs. Run all 4 orthogonal lenses (`BASELINE_CONFOUNDER_AND_EXECUTION`, `STATS_POWER_AND_PROXY_VALIDITY`, `SCOOP_DEADEND_AND_HISTORY`, `TASTE_SIMPLICITY_AND_IMPACT`) on neutral raw files ONLY.

### Step 4 — Human Decision Gate & Deterministic Validation
1. **Present Concisely to Human Researcher:** Show the Round `k` audit + failure taxonomy, proposed `next_round_spec.json`, Power/MDE report, and a crisp 1-page **Kill-Shot Digest** of all 4 DA memos. Ask for explicit **`Approve` / `Revise` / `Kill`**.
2. **Record Gate & Validate:** Upon approval, record `devils_advocate_audit` + `human_decision_gate` (`decision: "approved"`), run:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
   Resolve all `[ERROR]`s and address every `[WARN]`, update `hypothesis_ledger.md` and `problem_brief_blinded.md`, and hand off on the **disjoint split**.
