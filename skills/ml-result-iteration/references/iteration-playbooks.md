# Iteration Ledger, Failure-Trace Rules & Prompts (v5.2.0)

Follow the full protocol & template CLI commands in [SKILL.md](../SKILL.md).

## 1. Persistent Artifacts (`problem_brief_blinded.md` & `hypothesis_ledger.md`)

Initialize at Stage 1 (or bootstrap here in a fresh session). Paste `problem_brief_blinded.md` inline into zero-tool `ml-blinded-ideator`:

```markdown
# Citation-Free Problem Brief — [TOPIC] (Inline Input for Zero-Tool ml-blinded-ideator)
- **Historical Grand Objectives Tried:** [North-star goals pursued historically & what stalled them]
- **Active Frontier Grand Objectives:** [North-star goals & SOTA ceilings chased now]
- **Taste Anchors (Admired Orals — "Anyone Could Have Done It, Yet Hard"):** [2–3 admired papers & why]
- **Core Problem Physics & Constraints:** [Fundamental computational/statistical bottleneck — zero recent-paper method names]
- **Empirical Findings So Far:** [Day-1 trace probe or audited Round k summary]
- **Ground-Truth Resources:** [GPUs/VRAM, GPU-hours, Disk GB, API USD, Timeline]
```

```markdown
# Hypothesis Ledger — [TOPIC] ([TARGET_TRACK] | [ENTRY_MODE])

## Ground-Truth Context
- **Track:** `main_spotlight_oral` *(Workshop Justification: N/A)* | **Distilled Title (`<=8`w):** `Controlling Response Length Flips LLM-Judge Leaderboards`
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

- **Mechanism Falsification Strikes (`parent_basin`):** `2` *(Hard retirement at `>=2` strikes OR `>=40%` burn without signal; fixable engineering/cost snags or `>=40%` bug-caused nulls do NOT increment strikes!)*
- **Retired Basins & Primitives:** `agent_coordination` | `unverified peer deliberation across identical replicas`

## Round History (`CONFIRMED | PARTIAL | FALSIFIED | ENGINEERING_SNAG | INCONCLUSIVE`)
| Round | Basin | Strikes | Split | Claim (`<=20`w) | Audited Stats & Failure Taxonomy | Status | Lesson |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | `stage_a_v1` | Unverified debate beats best-of-N | 0.61 vs 0.62 (df=4, p=0.61, $0.03) | FALSIFIED | Zero gain at matched USD |
| R2 | `agent_coordination` | 2 | `stage_a_v2` | Persona debate beats best-of-N | 0.63 vs 0.62 (p=0.44); 56% verbosity bias | FALSIFIED | Retired basin; pivoted to eval |
```

## 2. Hard Validator Gates (See [next-round-spec-schema.json](./next-round-spec-schema.json))

- Required on `main_spotlight_oral` test specs: `user_resources`, `problem_grounding` (`grand_objectives` + `taste_anchors`), `grand_objective_link`, `whiteboard_explanation` (`<=65`w, `<=3` sentences), `why_hard_despite_simplicity`, `killer_figure_sketch`, `proxy_validity_check` (Stage A), `lit_review_audit` (`sources_reviewed`, `scoop_check_done`), `devils_advocate_audit`, `human_decision_gate` (`decision: "approved"`).
- Exact noncentral-$t$ `power_analysis`: warns `<70%` severely underpowered and `70–79.9%` marginally underpowered with exact `min_n_for_80_power`.
- `failure_trace_taxonomy`: `total_count > 0` (warns `<20`), `share_pct` matches `100*count/total` within `2.5` pp and sums to `95–105%` (warns if `harness_bug + data_artifact >= 40%`: fix bug first!).
- **Cause-Typed Brake:** Required `consecutive_mechanism_falsifications` + `cumulative_budget_burned_pct` on `round >= 3`; retires `parent_basin` at `strikes >= 2` OR `burn >= 40%` (1-time `consensus_refutation_pivot: true` allowed at `strikes == 2` on a clean null only if `burn < 60%`). Blocks reusing splits, abandoned basins/primitives, or falsified assumptions.

## 3. Copy-Paste Iteration Triggers (Prompts A–D)

Placeholders: `[K]`, `[TARGET_TRACK]`, `[PASTE_LEDGER_AND_BRIEF]`, `[PASTE_AUDIT_AND_TRACES]`.

### Prompt A — `NULL_OR_NEGATIVE` (Parallel 20–30 Trace Coding + Cause-Typed Pivot or Refutation)
```text
Round [K] returned NULL/NEGATIVE ([TARGET_TRACK]). Run ml-result-iteration Steps 1–4 with zero noise-spinning.
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Audited JSON & Raw Failure Traces: [PASTE_AUDIT_AND_TRACES]

1. Run 2–3 parallel trace coders on 20–30 failing traces into failure_trace_taxonomy. If harness_bug + data_artifact >= 40%, STOP and name the exact bug to fix first (do NOT increment strikes!).
2. Otherwise increment consecutive_mechanism_falsifications, update cumulative_budget_burned_pct & objective_progress_update, and spawn 2–3 POST_RESULT_SKEPTIC DAs. If strikes >= 2 OR burn >= 40%, retire parent_basin & dead concept_primitive (unless 1-time consensus_refutation_pivot=true at strikes==2 & burn < 60% on a clean null to pre-register TOST).
3. Spawn 3–4 parallel scouts (untouched basins, SOTA ceilings, 5–15 yr dead ends with "since_year": null, GitHub/OpenReview via --mode basin_jump or --mode fast_track) -> Wave-1 (2–3 ml-blinded-ideator + 2–3 ml-basin-ideator) -> Wave-2 MUNDANE_CONFOUNDER_DESIGNER -> verify >=80% power (`audit_results_log.py --power-check --power-unit <unit> --sample-size <N> --expected-effect <eff> --num-arms <m>`) -> 4 fresh web-armed PRE_RUN_KILL_SHOT DAs -> Human Decision Gate -> validate next_round_spec.json on a DISJOINT split.
```

### Prompt B / Mode C — `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (Direct Stage-B Escalation)
```text
Round [K] achieved STRONG SUPPORT passing template audit, controls, survivorship, and spend parity ([TARGET_TRACK]). Run Mode C (Direct Stage-B Escalation) in SKILL.md.
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Audited JSON: [PASTE_AUDIT_AND_TRACES]

1. Update objective_progress_update and spawn 2 POST_RESULT_SKEPTIC DAs to check residual confounds and name the decisive Stage-B failure boundary. (If this already completed Stage B or workshop_oral Stage A cleanly, emit "STAGE B / WORKSHOP COMPLETE — READY FOR PAPER WRITE-UP" and STOP!)
2. Spawn 2 parallel Stage-B scouts (live splits/models/pricing + latest SOTA/scoops with "since_year": null on historical queries via --mode scoop_check).
3. Spawn 2 parallel STAGE_B_ELEVATION_SYNTHESIS ideators (experiment_stage="stage_b", omit stale stage_b_spotlight_plan; run Taste Simplification Pass deleting non-essential knobs—mandating a cheap Stage-A Ablation-Equivalence Check if any component is removed before full Stage-B spend!—expand to 2nd family/scale, add failure boundary) -> Wave-2 mundane designer -> verify >=80% power (`audit_results_log.py --power-check --power-unit <unit> --sample-size <N> --expected-effect <eff> --num-arms <m>`) -> 4 fresh web-armed PRE_RUN_KILL_SHOT DAs -> Human Decision Gate -> validate next_round_spec.json (strikes=0).
```

### Prompt C — `GUARDRAIL_OR_COST_REGRESSION` or `PARTIAL_OR_REGIME_SPECIFIC`
```text
Round [K] returned MIXED or GUARDRAIL/COST REGRESSION ([TARGET_TRACK]). Run ml-result-iteration Steps 1–4.
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Per-Subgroup Audited JSON & 20–30 Traces: [PASTE_AUDIT_AND_TRACES]

1. Code 20–30 failure/cost traces in parallel into failure_trace_taxonomy and update objective_progress_update + cumulative_budget_burned_pct.
2. Cause-typed brake: a first fixable cost/latency snag does NOT increment strikes (max 1 fix retry unless burn >= 40%); narrow-corner partial with global null DOES increment strikes. Spawn 2–3 POST_RESULT_SKEPTIC DAs to separate fixable engineering snag vs. core mechanism limit.
3. Spawn targeted scouts + Wave-1 ideators (clean simplification / pareto_efficiency_tost if fixable snag & burn < 40%; else full ml-blinded-ideator + basin pivot) -> Wave-2 mundane designer -> verify >=80% power -> 4 fresh web-armed PRE_RUN_KILL_SHOT DAs -> Human Decision Gate -> validate next_round_spec.json on a DISJOINT split.
```

### Prompt D — `INCONCLUSIVE_LOW_POWER`
```text
Round [K] returned INCONCLUSIVE_LOW_POWER ([TARGET_TRACK]). Do NOT spin p >= 0.05 or tune hyperparameters on noise.
Ledger & Brief: [PASTE_LEDGER_AND_BRIEF] | Audited JSON & 20–30 Traces: [PASTE_AUDIT_AND_TRACES]

1. Code 20–30 traces into failure_trace_taxonomy and run `audit_results_log.py --power-check --power-unit <unit> --sample-size <N> --expected-effect <eff> [--expected-sd <sd>] --num-arms <m>` on observed variance to classify: (a) tiny effect (upper CI < min_effect -> increment strike, kill & switch to Prompt A), (b) >=40% harness_bug -> fix bug first, vs. (c) genuine large noisy signal worth 1 powered rerun (do NOT increment strike if burn < 40%).
2. Spawn 2 POST_RESULT_SKEPTIC DAs to judge rerun ROI vs. kill. Only if DAs clear ROI and burn < 40%, redesign for >=80% exact power on a DISJOINT split -> 4 fresh web-armed PRE_RUN_KILL_SHOT DAs -> Human Decision Gate -> validate next_round_spec.json.
```
