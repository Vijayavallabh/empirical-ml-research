# Iteration Ledger, Failure-Trace Coding, Schema Rules & Prompts (v5.1.0)

## 1. Persistent Artifacts (`hypothesis_ledger.md` & Citation-Free `problem_brief_blinded.md`)

Initialize at Stage 1 (or bootstrap here in a fresh session). Pass `problem_brief_blinded.md` inline to tool-less `ml-blinded-ideator` (`tools: []`):

```markdown
# Citation-Free Problem Brief — [TOPIC] (Inline Input for Tool-Less ml-blinded-ideator)
- **Historical Grand Objectives Tried:** [What glorious goals the field pursued & what walls stalled them]
- **Active Frontier Grand Objectives:** [What north-star goals & SOTA ceilings the field chases now]
- **Taste Anchors (Admired Orals — "Anyone Could Have Done It, Yet Hard"):** [2–3 admired papers & why]
- **Core Problem Physics & Constraints:** [Fundamental computational/statistical bottleneck — zero recent-paper method names]
- **Empirical Findings So Far:** [Day-1 trace findings or audited Round k summary]
- **Ground-Truth Resources:** [GPUs/VRAM, GPU-hours, Disk GB, API USD, Timeline]
```

```markdown
# Hypothesis Ledger — [TOPIC] ([TARGET_TRACK] | [ENTRY_MODE])

## Ground-Truth Context
- **Track:** `main_spotlight_oral` *(Workshop Justification: N/A)* | **Distilled Title (`<=12`w):** `Controlling Response Length Flips LLM-Judge Leaderboards`
- **Grand Objectives Progress:** R1–R2 ruled out unverified peer debate for test-time SOTA; uncovered verbosity confounding blocking gaming-proof evaluation.
- **Model Access:** `black-box` | **GPUs / VRAM:** `0 / 0 GB` | **Timeline:** `14 days`
- **Used Splits (DO NOT REUSE):** `day1_trace_probe_30`, `stage_a_v1`, `stage_a_v2`

## Atomic Assumption Tracker (`invariant | verified | untested_linchpin | fragile_convention | unspoken_axiom | falsified | deleted`)
| ID | Atomic Assumption | Status | Implication |
| :---: | :--- | :---: | :--- |
| A1 | Preference-trained judges favor longer answers at equal correctness | `verified` | Prior work + R2 coded traces |
| A2 | Equalizing token length at fixed facts restores human alignment | `untested_linchpin` | Round-3 `target_assumption_ids` |
| A3 | Order-balanced A/B swapping alone isolates factual quality from length | `unspoken_axiom` | Core evaluation premise tested by H1 |
| A0 | Unverified peer deliberation cancels identical-model errors | `falsified` | Ruled out R1–R2 (DO NOT re-assume) |

## Budget & Cause-Typed Brake Ledger (Incl. Crashes & Discards)
| Resource | Initial | Spent | Remaining | Burn % |
| :--- | :---: | :---: | :---: | :---: |
| GPU-Hours / Disk (GB) | `0` / `40` | `0` / `5` | `0` / `35` | `0%` |
| API Budget (USD) / Timeline | `$200` / `14d` | `$50` / `4d` | `$150` / `10d` | `25.0%` |

- **Mechanism Falsification Strikes (`parent_basin`):** `2` *(Hard retirement at `>=2` strikes OR `>=40%` burn without signal; fixable engineering/cost snags do NOT increment strikes!)*
- **Retired Basins & Primitives:** `agent_coordination` | `unverified peer deliberation across identical replicas`

## Round History (`CONFIRMED | PARTIAL | FALSIFIED | ENGINEERING_SNAG | INCONCLUSIVE`)
| Round | Basin | Strikes | Split | Claim (`<=20`w) | Audited Stats & Failure Taxonomy | Status | Lesson |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | `stage_a_v1` | Unverified debate beats best-of-N | 0.61 vs 0.62 (df=4, p=0.61, $0.03) | FALSIFIED | Zero gain at matched USD |
| R2 | `agent_coordination` | 2 | `stage_a_v2` | Persona debate beats best-of-N | 0.63 vs 0.62 (p=0.44); 56% verbosity bias | FALSIFIED | Retired basin; pivoted to eval |
```

## 2. Cause-Typed Validator & Failure-Trace Rules (See [next-round-spec-schema.json](./next-round-spec-schema.json))

Hard `[ERROR]` blocks in `validate_hypothesis_spec.py`:
- Missing `problem_grounding` (`grand_objectives.historical_tried` + `active_frontier`, `concrete_unknown_or_failure`, `closest_prior_attempts_and_limits`, `simplest_5line_baseline`, `scaling_sensitivity_risk`), `grand_objective_link`, `whiteboard_explanation`, `why_hard_despite_simplicity`, or `killer_figure_sketch` on `main_spotlight_oral` test specs (warns on `distilled_title > 10`w or `whiteboard_explanation > 65`w).
- Missing `proxy_validity_check` on Stage-A `main_spotlight_oral` specs, missing template-specific fields (`scale_points >= 4` / `non_inferiority_margin` / `causal_intervention`), or invalid `power_analysis` (warns with exact `min_n_for_80_power` whenever `estimated_power < 70%` or `MDE(80%) > expected_effect`!).
- Missing `devils_advocate_audit` (`fresh_subagent_used: true`) or `human_decision_gate` (`decision: "approved"`).
- **Cause-Typed Brake:** Staying in `parent_basin` when `consecutive_mechanism_falsifications >= 2` **OR** `cumulative_budget_burned_pct >= 40%` without confirmed support *(1-time exception at `strikes == 2` on `null_or_negative` with `consensus_refutation_pivot: true` and `>=1` hypothesis pivoting inside `parent_basin`)*.
- Re-entering `abandoned_basins` / `abandoned_concept_primitives`, re-assuming `falsified_assumptions` under ANY assumption kind, repeating `falsified_hypotheses`, reusing `evaluation_split_id`, or `failure_trace_taxonomy` `share_pct` not summing to `95..105%` (warns if `harness_bug + data_artifact >= 40%`: fix bug first!).

## 3. Copy-Paste Iteration Prompts (Mode C + Prompts A–D)

Prefix script commands with `python "<PLUGIN_ROOT>/scripts/..."` (Windows) or `python3 "<PLUGIN_ROOT>/scripts/..."` (macOS/Linux).
Placeholders: `[K]`, `[TARGET_TRACK]`, `[PASTE_LEDGER_AND_BRIEF]`, `[PASTE_AUDIT_AND_TRACES]`.

### Mode C / Prompt B — `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (Direct Stage-B Escalation, ~3–4 Calls)
```text
Round [K] achieved STRONG SUPPORT passing template audit, controls, survivorship, and spend parity ([TARGET_TRACK]). Run Mode C (Direct Stage-B Escalation — lean 3–4 calls).
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Audit: [PASTE_AUDIT_AND_TRACES]

1. Update objective_progress_update and spawn 1 POST_RESULT_SKEPTIC DA to check residual confounds and name the decisive failure boundary. (If this already completed Stage B or workshop_oral Stage A cleanly, emit "STAGE B / WORKSHOP COMPLETE — READY FOR PAPER WRITE-UP" and STOP!)
2. Spawn 1 SCOOP_AND_GROUNDING_SCOUT for Stage-B splits/models/pricing + latest SOTA (`lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md`, marking historical queries "since_year": null).
3. Spawn 1 STAGE_B_ELEVATION_SYNTHESIS ideator (experiment_stage="stage_b", omit stale stage_b_spotlight_plan; run a Taste Simplification Pass deleting every unnecessary knob so the hypothesis has a <=8w title, <=65w whiteboard_explanation & 1 unforgettable killer_figure_sketch, expand to 2nd family/scale, add failure boundary), draft next_round_spec.json (strikes=0, power_analysis >= 80%), run 1 fresh PRE_RUN_KILL_SHOT DA Memo, and present for my Human Decision Gate (Approve / Revise / Kill) before validating with `validate_hypothesis_spec.py --input next_round_spec.json`.
```

### Prompt A — `NULL_OR_NEGATIVE` (20–30 Trace Coding + Cause-Typed Pivot or Refutation)
```text
Round [K] returned NULL/NEGATIVE ([TARGET_TRACK]). Zero noise-spinning or micro-patching.
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Audit & Raw Failure Traces: [PASTE_AUDIT_AND_TRACES]

1. Code 20–30 failing traces into failure_trace_taxonomy (category, count, share_pct summing to 100%, root_cause_type). If harness_bug + data_artifact >= 40%, STOP and tell me the exact bug to fix first!
2. Otherwise increment consecutive_mechanism_falsifications, compute cumulative_budget_burned_pct, update objective_progress_update, and spawn 1–2 POST_RESULT_SKEPTIC DAs. If strikes >= 2 OR burn >= 40%, retire parent_basin & dead concept_primitive (unless 1-time consensus_refutation_pivot=true at strikes==2 on a clean null to pre-register TOST).
3. Spawn 1–2 scouts (untouched basins, SOTA ceilings, historical dead ends "since_year": null, GitHub issues via `--mode basin_jump` or `--mode fast_track`) + 2–3 isolated ideators (1 tool-less ml-blinded-ideator on updated inline problem_brief_blinded.md + 1 SOTA_BREAKTHROUGH_SYNTHESIS / ORTHOGONAL_BASIN_SYNTHESIS / CONSENSUS_INVERSION_SYNTHESIS + 1 MUNDANE_CONFOUNDER_DESIGNER).
4. Draft next_round_spec.json on a DISJOINT split with pre-run Power/MDE >= 80% (`audit_results_log.py --power-check`) + proxy_validity_check -> run 1–2 fresh PRE_RUN_KILL_SHOT DA Memos -> present for my Human Decision Gate -> validate via `validate_hypothesis_spec.py --input next_round_spec.json`.
```

### Prompt C — `GUARDRAIL_OR_COST_REGRESSION` or `PARTIAL_OR_REGIME_SPECIFIC`
```text
Round [K] returned a MIXED or COST/GUARDRAIL REGRESSION outcome ([TARGET_TRACK]).
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Per-Subgroup Audit & 20–30 Traces: [PASTE_AUDIT_AND_TRACES]

1. Code 20–30 failure/cost traces into failure_trace_taxonomy and update objective_progress_update + cumulative_budget_burned_pct.
2. Cause-typed brake check: a first fixable cost/latency engineering snag does NOT increment consecutive_mechanism_falsifications (max 1 fix retry unless burn >= 40%); a narrow-corner partial with global null DOES increment strikes. Spawn 1–2 POST_RESULT_SKEPTIC DAs to separate fixable engineering snag vs. fundamental mechanism limit.
3. Spawn 1–2 targeted scouts + 2–3 isolated ideators on a DISJOINT split (clean simplification / pareto_efficiency_tost redesign if fixable snag & burn < 40%; else tool-less ml-blinded-ideator + fresh SOTA/basin pivot). Verify Power/MDE >= 80%, run 1–2 fresh PRE_RUN_KILL_SHOT DA Memos, present for my Human Decision Gate, and validate via `validate_hypothesis_spec.py --input next_round_spec.json`.
```

### Prompt D — `INCONCLUSIVE_LOW_POWER`
```text
Round [K] returned INCONCLUSIVE_LOW_POWER ([TARGET_TRACK]). Do NOT spin p >= 0.05 or tune hyperparameters on noise.
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Audit & Crash/Failure Traces: [PASTE_AUDIT_AND_TRACES]

1. Code 20–30 traces into failure_trace_taxonomy and run `audit_results_log.py --power-check` on the observed variance to separate: (a) tiny effect size (upper CI < min_effect -> increment strike, kill & switch to Prompt A!), (b) harness/crash bug (>=40% harness_bug -> fix first), vs. (c) clean large noisy signal worth 1 properly powered rerun (do NOT increment strike if burn < 40%).
2. Spawn 1 POST_RESULT_SKEPTIC DA to rule brutally on rerun ROI vs. kill. Only if DA clears ROI and burn < 40%, redesign with >=80% power (e.g., paired --item-col N>=200 on a DISJOINT split), run 1 fresh PRE_RUN_KILL_SHOT DA Memo, present for my Human Decision Gate, and validate via `validate_hypothesis_spec.py --input next_round_spec.json`.
```
