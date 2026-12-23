---
name: ml-result-iteration
description: >-
  Lean, cause-typed post-result learning engine (v5.1.0): audits logs across 4
  ML experiment templates + Power/MDE, enforces 20-30 trace failure coding,
  runs a Taste Simplification Pass on Stage-A wins ("anyone could have done it,
  yet hard"), tracks Grand Objective progress, applies a cause-typed brake, and
  routes 1-2 DA Kill-Shot Memos to the Human Decision Gate.
---

# Cause-Typed Empirical Post-Result Learning Engine (v5.1.0)

Use whenever the researcher returns with **raw experimental results** (TSV/CSV/JSON logs, tables, or failure traces). Treat stated remaining resources as ground truth—**pause if missing; never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Audit numbers + code 20–30 failure traces BEFORE theorizing:** Run `audit_results_log.py` using the matching experiment template (`paired_benchmark_ab | pareto_efficiency_tost | scaling_extrapolation | mechanistic_intervention`). On any non-confirmed or mixed outcome, code **20–30 failing traces** into `failure_trace_taxonomy`—if `>=40%` are `harness_bug` or `data_artifact`, **fix the bug first** rather than inventing a new ML theory!
- **Track Grand Objective progress every round:** Record `objective_progress_update` explicitly asking: *Did Round `k` advance the field's Grand Objectives, expose a structural barrier blocking them, or point to a stronger SOTA/pivot angle?*
- **Cause-typed anti-tunneling brake (NO blind punishment of engineering snags!):** Only increment `consecutive_mechanism_falsifications` on clean, adequately powered mechanism falsifications (`null_or_negative`, narrow-corner `partial`, or tiny-effect null). Fixable engineering/cost snags (`guardrail_or_cost_regression` like an 11% spend overrun or a powered rerun of a noisy large signal) do **NOT** consume a mechanism-falsification strike (max 1 fix retry). Hard-retire `parent_basin` + dead `concept_primitive` when `consecutive_mechanism_falsifications >= 2` **OR** `cumulative_budget_burned_pct >= 40%` without confirmed signal (1-time `consensus_refutation_pivot: true` allowed at `strikes == 2` on a clean null to pre-register TOST).
- **Direct Stage-B Escalation (`Mode C`, ~3–4 calls) & Human Decision Gate:** Never burn 18 subagents escalating a clean Stage-A win, and never use correlated identical-LLM "SAC" vetoes. Spawn **1–2 fresh `ml-devils-advocate` Kill-Shot Memos** and route final approval to **`human_decision_gate`**.

**References:** [iteration-playbooks.md](./references/iteration-playbooks.md) · [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Scripts & Lean Subagent Protocol

Resolve `<PLUGIN_ROOT>` as `../../` from `SKILL.md` (fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux.
- **Claude Code:** Parallel `Agent` calls targeting `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-blinded-ideator` (`tools: []`), `empirical-ml-research:ml-basin-ideator`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and launch parallel `invoke_subagent` calls—`TypeName="self"` (read-only + web-only, forbidding edits/shell/`.env`) for `ml-frontier-scout`, and `TypeName="research"` for offline `ml-devils-advocate`, `ml-basin-ideator`, and `ml-blinded-ideator` (paste `problem_brief_blinded` inline and forbid file/search tool calls!).

**Missing-State Bootstrap:** If invoked without `hypothesis_ledger.md` or `problem_brief_blinded.md`, bootstrap them from the prior spec/results and stated remaining `user_resources` using [iteration-playbooks.md](./references/iteration-playbooks.md) before Step 1.

## 4-Step Post-Result Protocol (+ Mode C Fast-Path)

### Step 1 — Deterministic Template Audit, 20–30 Trace Coding & Ledger Update
1. **Audit Raw Logs FIRST (Pick the Matching `--template`):**
   - **Paired Benchmark A/B or SOTA (`paired_benchmark_ab`, default):**
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --item-col item_id --deterministic-eval --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0
     ```
     *(For stochastic multi-seed logs, omit `--deterministic-eval`; for refutation nulls, pass `--equivalence-margin <m> --expected-outcome equivalence|non_superiority`.)*
   - **Systems / Efficiency Pareto (`pareto_efficiency_tost`):** Primary metric is latency/VRAM/cost (`--direction lower`); quality is a TOST non-inferiority guardrail:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template pareto_efficiency_tost --input results.csv --metric latency_ms --direction lower --quality-col accuracy --quality-direction higher --non-inferiority-margin 0.01
     ```
   - **Scaling-Law Out-of-Range Extrapolation (`scaling_extrapolation`):** Requires `>=4` training scales below `--holdout-scale`:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template scaling_extrapolation --input scaling.csv --metric val_loss --scale-col params_m --pred-col pred_loss --holdout-scale 1000 --max-extrap-error 0.02
     ```
   - **Mechanistic Causal Intervention (`mechanistic_intervention`):** Verifies `>=3` dose levels + Spearman monotonicity + negative-control flatness:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template mechanistic_intervention --input interp.csv --metric logit_diff --dose-col alpha --expected-monotonicity decreasing --control-labels random_direction
     ```
   *(Stop immediately on `BLOCKED_AUDIT_ERRORS` or `HOLD_NO_TREATMENT` before theorizing.)*
2. **Code 20–30 Failure Traces *(Mandatory on Non-Confirmed / Mixed Outcomes)*:** Inspect `20–30` concrete failing examples/trajectories and populate `failure_trace_taxonomy` (`category`, `count`, `share_pct` summing to `~100%`, `root_cause_type`: `harness_bug | data_artifact | baseline_confound | core_mechanism_failure`). **If `harness_bug + data_artifact >= 40%`, stop and fix the harness/data bug first!**
3. **Update `hypothesis_ledger.md` & Grand Objectives Progress:** Record `objective_progress_update`, update atomic assumption statuses (`falsified`/`deleted` stay ledger-only), deduct cumulative spend & compute `cumulative_budget_burned_pct`, append completed split IDs to `used_splits`, and update `consecutive_mechanism_falsifications` (**resets to `0`** on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`; does **NOT** increment on a first fixable cost/engineering snag).

### Step 2 — Cause-Typed Brake, Post-Result DA & Targeted Scouting (2–3 Calls)
1. **Enforce Cause-Typed Brake:** If `consecutive_mechanism_falsifications >= 2` OR `cumulative_budget_burned_pct >= 40%` without confirmed support, **FORBID in-basin patching!** Retire `parent_basin` + dead `concept_primitive` and jump (exception: strictly once at `strikes == 2` on a clean superiority `null_or_negative` with tight-null evidence, setting `consensus_refutation_pivot: true` with `>=1` hypothesis pivoting inside `parent_basin` to pre-register formal TOST).
2. **1–2 Parallel `ml-devils-advocate` (`POST_RESULT_SKEPTIC`):** Pass ONLY audited log JSON, `failure_trace_taxonomy`, `problem_brief_blinded.md`, and `hypothesis_ledger.md` to confirm whether this was a mechanism falsification vs. engineering snag (or on a Stage-A win, expose residual confounds & the exact Stage-B failure boundary).
3. **Terminal Completion Check:** If `experiment_stage == "stage_b"` achieved `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (or `workshop_oral` Stage A completed cleanly) AND Step-2 DA finds no fatal confound, **STOP cleanly with `STAGE B / WORKSHOP COMPLETE — READY FOR PAPER WRITE-UP`**.
4. **Targeted Scouting (1–2 `ml-frontier-scout`s):**
   - **Mode C — Direct Stage-B Escalation (1 `SCOOP_AND_GROUNDING_SCOUT`):** Verify Stage-B datasets/splits/models/pricing + newest SOTA/scoops (`--mode scoop_check --since-year <YYYY-1>` with `"since_year": null` on historical precedent queries).
   - **Pivot / Basin Jump (1–2 scouts):** Search untouched basins, new SOTA angles, historical dead ends (`since_year: null` / `*:dead_end`), and GitHub/benchmark issues (`--mode basin_jump` or `--mode fast_track`).

### Step 3 — Lean Ideation, Power/MDE Check & Fresh DA Kill-Shot Memos (3–4 Calls)
1. **Spawn 1–3 Isolated Ideators (Scaled to Outcome):**
   - **Mode C (`STRONG_SUPPORT` → Stage B):** 1 `STAGE_B_ELEVATION_SYNTHESIS` (`experiment_stage: "stage_b"`, omit stale `stage_b_spotlight_plan`) running an explicit **Taste Simplification Pass** (*delete every knob/component that doesn't pull weight so the final hypothesis reads like an inevitable classic with a `<=8`w title and 1 unforgettable `killer_figure_sketch`*), expanding to a 2nd family/scale, and adding a failure boundary + optional `MUNDANE_CONFOUNDER_DESIGNER`.
   - **Fixable Engineering/Cost Snag (`strikes < 2`):** 1 focused simplification/parity ideator (e.g., switching to `pareto_efficiency_tost` or pruning token waste) + `MUNDANE_CONFOUNDER_DESIGNER`.
   - **Mechanism Falsified / Hard Jump (`strikes >= 2` or `>=40%` burn):** 1 tool-less **`ml-blinded-ideator` (`tools: []`)** on updated inline `problem_brief_blinded.md` + 1 corpus-grounded `ml-basin-ideator` (`SOTA_BREAKTHROUGH_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, or 1-time `CONSENSUS_INVERSION_SYNTHESIS`) + 1 `MUNDANE_CONFOUNDER_DESIGNER`.
2. **Draft `next_round_spec.json` & Verify Power/MDE:** Conform to [next-round-spec-schema.json](./references/next-round-spec-schema.json) with updated `problem_grounding` (Grand Objectives), `objective_progress_update`, `failure_trace_taxonomy`, `consecutive_mechanism_falsifications`, `cumulative_budget_burned_pct`, `power_analysis`, `proxy_validity_check` (if still Stage A), disjoint `evaluation_split_id`, and live-grounded datasets/prices. Run `audit_results_log.py --power-check` to ensure `>=70–80%` power BEFORE DA review.
3. **1–2 Fresh `PRE_RUN_KILL_SHOT` DA Memos (`ml-devils-advocate`):** Never reuse Step-2 DAs. Audit confounders/baselines/Power/MDE/proxy-validity and scoops/dead-ends/Grand Objective significance on neutral raw files ONLY.

### Step 4 — Human Decision Gate & Deterministic Validation
1. **Present Concisely to Human Researcher:** Show the Round `k` audit + failure taxonomy, proposed `next_round_spec.json`, Power/MDE calculation, and the 1–2 **DA Kill-Shot Memos**. Ask for explicit **`Approve` / `Revise` / `Kill`**.
2. **Record Gate & Validate:** Upon approval, record `devils_advocate_audit` + `human_decision_gate` (`decision: "approved"`), run:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
   Resolve all `[ERROR]`s and address every `[WARN]`, update `hypothesis_ledger.md` and `problem_brief_blinded.md`, and hand off on the **disjoint split**.
