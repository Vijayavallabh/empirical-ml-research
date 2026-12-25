---
name: ml-result-iteration
description: >-
  Cause-typed post-result empirical ML learning engine (v6.1.0): audits logs
  across 4 ML templates + exact noncentral-t Power/MDE, programmatically binds
  Round k+1 specs via --audit-json, pairs parallel 20-30 trace failure coding
  with an Anomaly-Outlier Harvesting Swarm (anomaly_serendipity_pivot),
  calibrates pivots against ml-taste-curator's taste_brief.md, enforces Stage-A
  Ablation-Equivalence & 5-10% Scale-Transfer Bridge checks, runs
  ml-theory-auditor + 4 web-armed DAs, and routes approval to the Human Gate.
---

# Cause-Typed Empirical Post-Result Learning Engine (v6.1.0)

Use whenever the researcher returns with **raw experimental results** (TSV/CSV/JSON logs, tables, or failure traces). Treat stated remaining resources as ground truth—**pause if missing; never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Audit raw logs (`--json`) + programmatic `--audit-json` binding:** Always save `audit_results_log.py --json` to `round_k_audit.json` and pass `--audit-json round_k_audit.json` to `validate_hypothesis_spec.py` at Step 4 so `observed_outcome`, crash rates, and minimum spend burn floor are programmatically locked against ledger drift!
- **Parallel 20–30 Trace Coding + Anomaly-Outlier Harvesting Swarm:** On non-confirmed or mixed outcomes, split 20–30 failing traces across `2–3` coders (`failure_trace_taxonomy`: if `harness_bug + data_artifact >= 40%`, **fix the bug first!**) AND spawn **`2–3` `ANOMALY_OUTLIER_HUNTER` scouts** in parallel to scan the 5–10 weirdest residual outliers for genuine unexpected phenomena (`NOVEL_EMPIRICAL_ANOMALY` → clean disjoint-split, new-basin **`anomaly_serendipity_pivot`**, NEVER noise-spinning!).
- **Cause-Typed Brake & Grand Objectives Progress:** Record `objective_progress_update` every round. Increment `consecutive_mechanism_falsifications` ONLY on powered mechanism falsifications (`null_or_negative` with `<40%` bug share, narrow-corner `partial`, or tiny-effect null). Retire `parent_basin` + dead `concept_primitive` at `strikes >= 2` **OR** `cumulative_budget_burned_pct >= 40%` without confirmed support (1-time `consensus_refutation_pivot: true` allowed at `strikes == 2` on a clean null only if `burn < 60%`).
- **Stage-B Ablation-Equivalence, 5–10% Scale-Transfer Bridge & Theory Audit:** On Stage-A wins (`Mode C`), require a cheap Stage-A **Ablation-Equivalence Check** if Taste Simplification deletes components, a **5–10% `scale_transfer_bridge`** probe before jumping `>=5x` in scale, and a fresh **`ml-theory-auditor` + 4 web-armed DAs** before the **Human Decision Gate**.

**References:** [iteration-playbooks.md](./references/iteration-playbooks.md) · [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Scripts & 6-Role Parallel Subagent Protocol

Resolve `<PLUGIN_ROOT>` as `../../` from `SKILL.md` (fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux.
- **Claude Code:** Parallel `Agent` calls targeting `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-theory-auditor`, `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-taste-curator`, `empirical-ml-research:ml-blinded-ideator` (`tools: []`), `empirical-ml-research:ml-basin-ideator`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and launch parallel `invoke_subagent` calls—`TypeName="self"` (read-only + web-only, forbidding edits/shell/`.env`) for `ml-frontier-scout`, `ml-taste-curator`, and `ml-devils-advocate`, `TypeName="research"` (forbidding `search_web`) for offline `ml-basin-ideator` and `ml-theory-auditor`, and `TypeName="research"` (forbidding ALL tool calls; paste `problem_brief_blinded.md` inline) for `ml-blinded-ideator`.

**Missing-State Bootstrap:** If invoked without `hypothesis_ledger.md` or `problem_brief_blinded.md`, bootstrap both from the prior spec/results and remaining `user_resources` via [iteration-playbooks.md](./references/iteration-playbooks.md) before Step 1.

## 4-Step Post-Result Protocol (+ Mode C Stage-B & Serendipity Pivot)

### Step 1 — Deterministic Template Audit (`--json`), Parallel Trace Coding & Anomaly-Outlier Swarm
1. **Audit Raw Logs FIRST & Save `round_k_audit.json` (Pick Matching `--template`):**
   - **`paired_benchmark_ab` (default):**
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --item-col item_id --deterministic-eval --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0 --json > round_k_audit.json
     ```
     *(Omit `--deterministic-eval` for stochastic multi-seed runs; for refutation nulls add `--equivalence-margin <m> --expected-outcome equivalence|non_superiority`.)*
   - **`pareto_efficiency_tost`:** Primary metric is latency/VRAM/cost (`--direction lower`); add `--quality-deterministic` for lossless deterministic quality evals alongside noisy wall-clock timings, and `--subgroup-col` to catch subgroup quality collapses:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template pareto_efficiency_tost --input results.csv --metric latency_ms --direction lower --quality-col accuracy --quality-direction higher --non-inferiority-margin 0.01 --json > round_k_audit.json
     ```
   - **`scaling_extrapolation`:** Requires `>=4` fit scales below `--holdout-scale` (+ optional `--baseline-pred-col` competing null law & `--cost-col`/`--cost-budget`):
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template scaling_extrapolation --input scaling.csv --metric val_loss --scale-col params_m --pred-col pred_loss --holdout-scale 1000 --max-extrap-error 0.02 --json > round_k_audit.json
     ```
   - **`mechanistic_intervention`:** Requires `>=5` dose levels (or `>=3` replicated dose levels with Welch `p<0.05` endpoint separation) + per-control amplitude isolation:
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --template mechanistic_intervention --input interp.csv --metric logit_diff --dose-col alpha --expected-monotonicity decreasing --control-labels random_direction --json > round_k_audit.json
     ```
   *(Stop immediately on `BLOCKED_AUDIT_ERRORS` or `HOLD_NO_TREATMENT` before theorizing.)*
2. **Parallel 20–30 Trace Coding + 2–3 `ANOMALY_OUTLIER_HUNTER` Scouts *(In One Parallel Turn)*:**
   - **Failure Coders (2–3 parallel read-only coders, ~10 traces each):** Populate `failure_trace_taxonomy` (`category`, `count`, `share_pct` matching `100*count/total` and summing to `95–105%`, `root_cause_type`). **If `harness_bug + data_artifact >= 40%`, stop and fix the bug first!**
   - **Anomaly-Outlier Hunters (2–3 parallel `ml-frontier-scout`s in `ANOMALY_OUTLIER_HUNTER` mode):** Inspect the 5–10 weirdest residual outliers in the raw logs/traces (unexpected wins on hard items, bimodal variance spikes, sharp phase jumps, surprising control behavior) and verify via web search whether each is `ARTIFACT_OR_KNOWN_QUIRK` vs. `NOVEL_EMPIRICAL_ANOMALY` worth a disjoint-split `anomaly_serendipity_pivot`.
3. **Update `hypothesis_ledger.md` & Grand Objectives Progress:** Record `objective_progress_update`, update atomic assumption statuses, compute `cumulative_budget_burned_pct`, append completed splits to `used_splits`, and update `consecutive_mechanism_falsifications` (resets to `0` on confirmed support; stays `0` on `>=40%` bug-caused nulls or first fixable cost/engineering snags).

### Step 2 — Cause-Typed Brake, Parallel Post-Result DAs & Targeted Scouting
1. **Enforce Cause-Typed Brake:** If `strikes >= 2` OR `cumulative_budget_burned_pct >= 40%` without confirmed support, **FORBID in-basin patching!** Retire `parent_basin` + dead `concept_primitive` (1-time exception: `consensus_refutation_pivot: true` at `strikes == 2` on a clean null with burn `< 60%` to pre-register TOST; `anomaly_serendipity_pivot` MUST jump to a new `basin` and disjoint split!).
2. **2–3 Fresh Parallel `ml-devils-advocate` (`POST_RESULT_SKEPTIC`):** Pass ONLY `round_k_audit.json`, `failure_trace_taxonomy`, `ANOMALY_OUTLIER_HUNTER` memos, `problem_brief_blinded.md`, and `hypothesis_ledger.md` to confirm mechanism falsification vs. engineering snag vs. genuine serendipitous outlier (blocking noise-spinning!)—or on a Stage-A win, expose residual confounds and exact Stage-B failure boundaries.
3. **Terminal Completion Check:** If `experiment_stage == "stage_b"` achieved `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (or `workshop_oral` Stage A completed cleanly) AND Step-2 DAs find no fatal confound, **STOP with `STAGE B / WORKSHOP COMPLETE — READY FOR PAPER WRITE-UP`**.
4. **Parallel Targeted Scouting:**
   - **Mode C — Stage-B Escalation (2 `ml-frontier-scout`s):** Scout 1 verifies live Stage-B splits/models/pricing (and **5–10% `scale_transfer_bridge`** intermediate model/split if scale jumps `>=5x`); Scout 2 checks newest SOTA/scoops + historical precursors (`--mode scoop_check --since-year <YYYY-1>` with `"since_year": null` on historical queries).
   - **Hard Pivot / Basin Jump / Anomaly Serendipity (3–4 `ml-frontier-scout`s + optional 1 `ml-taste-curator`):** Parallel scouts across untouched basins, verified anomaly mechanisms, new SOTA angles, 5–15 yr historical dead ends (`since_year: null` / `*:dead_end`), and GitHub/OpenReview (`--mode basin_jump` or `--mode fast_track`)—plus 1 `ml-taste-curator` if pivoting into a new subfield whose Spotlight/Oral exemplars aren't yet in `taste_brief.md`!

### Step 3 — Parallel Ideation, Exact Power/MDE, `ml-theory-auditor` & 4 Web-Armed DAs
1. **Wave-1 Isolated Ideators → Wave-2 Mundane Foils:**
   - **Mode C (`STRONG_SUPPORT` → Stage B):** `2` parallel `STAGE_B_ELEVATION_SYNTHESIS` ideators (`experiment_stage: "stage_b"`, omit stale `stage_b_spotlight_plan`; run a Taste Simplification Pass mandating a cheap Stage-A **Ablation-Equivalence Check** if any component is removed, plus a **5–10% `scale_transfer_bridge`** stop/go check before full Stage-B spend when jumping `>=5x` in scale!) → `1` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`.
   - **Verified Serendipitous Outlier (`NOVEL_EMPIRICAL_ANOMALY`):** `2` `ANOMALY_SERENDIPITY_SYNTHESIS` (`ml-basin-ideator`) + `2` `ml-blinded-ideator`s on updated inline `problem_brief_blinded.md` → `1` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER` targeting a **new `basin`** and **disjoint `evaluation_split_id`** (`iteration_context.anomaly_serendipity_pivot` populated).
   - **Fixable Engineering/Cost Snag (`strikes < 2`, burn `< 40%`):** `2` focused simplification / `pareto_efficiency_tost` ideators → `1` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`.
   - **Mechanism Falsified / Hard Jump (`strikes >= 2` or burn `>= 40%`):** `2–3` `ml-blinded-ideator`s + `2–3` `ml-basin-ideator`s (respecting `taboo_list.md` of dead ideas) → `1–2` Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`s.
2. **Draft `next_round_spec.json` & Verify Exact Power/MDE:** Conform to [next-round-spec-schema.json](./references/next-round-spec-schema.json) (`problem_grounding` incl. `compute_moat_rationale`, `objective_progress_update`, `failure_trace_taxonomy`, optional `anomaly_serendipity_pivot`, `consecutive_mechanism_falsifications`, `cumulative_budget_burned_pct`, `power_analysis`, `proxy_validity_check` + `scale_transfer_bridge` if Stage A, disjoint `evaluation_split_id`). Run `audit_results_log.py --power-check` targeting `>=80%` power BEFORE DA review.
3. **5 Fresh Parallel Pre-Run Auditors (4 Web-Armed `ml-devils-advocate` Lenses + 1 `ml-theory-auditor`):** Never reuse Step-2 DAs. Audit baselines/execution, stats/power/proxy/bridge, live web scoops/5–15 yr dead ends, scientific taste, AND 2-variable analytical toy-model math on neutral raw files ONLY.

### Step 4 — Human Decision Gate & Programmatically Bound Validation (`--audit-json`)
1. **Present Concisely to Human Researcher:** Show `round_k_audit.json` + failure taxonomy + any verified anomalies, proposed `next_round_spec.json`, Power/MDE report, `ml-theory-auditor` toy-model check, and a crisp 1-page **Kill-Shot Digest** of all 4 DA memos. Ask for explicit **`Approve` / `Revise` / `Kill`**.
2. **Record Gate & Validate Programmatically Bound Against `round_k_audit.json`:** Upon approval, record `devils_advocate_audit`, `theory_audit`, and `human_decision_gate` (`decision: "approved"`), then run:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json --audit-json round_k_audit.json
   ```
   Resolve all `[ERROR]`s and address every `[WARN]`, update `hypothesis_ledger.md` and `problem_brief_blinded.md`, and hand off on the **disjoint split**.
