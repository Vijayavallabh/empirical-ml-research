# Iteration Ledger, Field Model Bootstrap, Schema Rules & Copy-Paste Prompts (A–D)

Grounded in `POPPER` (ICML 2025), `HypoRefine` (ACL 2025), `RE-Bench` (ICML 2025 Spotlight), `Sakana v1/v2`, and `karpathy/autoresearch`.

## 1. Persistent Artifacts (`hypothesis_ledger.md`, Stripped `field_model.md` & `emergent_basins.md`)

Initialize at Stage 1 (or bootstrap here in a fresh session). Keep **`field_model.md`** physically separate from **`emergent_basins.md`** so method-blinded ideators see ONLY Layers 1–4 (zero recent-paper citations/baselines):

```markdown
# Field Model — [TOPIC] (Stripped 4-Layer Conceptual Model — ZERO Recent-Paper Method Names/Citations)
- **Layer 1 — Core Problem Physics:** What fundamental mathematical/computational object the field solves & hard invariants.
- **Layer 2 — Paradigm Arc (`Era 1 → Era 2 → Present`):** What wall broke each past paradigm, what crutch replaced it, and what is saturating now.
- **Layer 3 — Scale & Bitter-Lesson Survival Ledger:** Which complex heuristics died under 10× scale vs. which simple general principles compounded.
- **Layer 4 — Unspoken Era-1 Axioms:** Bedrock inherited premises rarely stated or questioned in recent work.
- **Latest Empirical Trajectory Update:** How Round `k` updated the physics, survivor ledger, or unspoken axioms above.
```

```markdown
# Emergent Basins Map (`emergent_basins.md` — Corpus-Grounded, Withheld from Method-Blinded Ideators)
| Emergent Basin | Era Lineage & Crutch | Key Citations & Grey-Lit | Atomic Assumptions | Active Contradictions | Strongest Baseline & Budgets |
| :--- | :--- | :--- | :--- | :--- | :--- |
```

```markdown
# Hypothesis Ledger — [TOPIC] ([TARGET_TRACK])

## Ground-Truth Context
- **Track:** `main_spotlight_oral` *(Workshop Justification: N/A)*
- **Distilled Working Title (`<=12`w):** `Controlling Response Length Flips LLM-Judge Leaderboards`
- **Field Model Trajectory Update (`field_model.md`):** R1–R2 falsified the Era-2 peer-deliberation premise; exposed an inherited Era-1/Era-2 evaluation axiom on response verbosity confounding.
- **Interest Areas:** `...` | **Model Access:** `black-box` | **GPUs / VRAM:** `0 / 0 GB` | **Timeline:** `14 days`
- **Used Discovery & Eval Splits (DO NOT REUSE):** `stage2_discovery_probe_50`, `stage_a_v1`, `stage_a_v2`

## Atomic Assumption Tracker (`invariant | verified | untested_linchpin | fragile_convention | unspoken_era_axiom | falsified | deleted`)
| ID | Atomic Assumption | Status | Implication / Spotlight Gap |
| :---: | :--- | :---: | :--- |
| A1 | Preference-trained judges favor longer answers at equal correctness | `verified` | Grounded in prior work + R2 slices |
| A2 | Equalizing token length at fixed facts removes spurious rank inversions | `untested_linchpin` | Round-3 `target_assumption_ids` |
| A3 | Order-balanced A/B position swapping alone isolates factual quality from length | `unspoken_era_axiom` | Era-1/Era-2 evaluation premise broken if H1 wins |
| A0 | Unverified peer deliberation cancels identical-model errors | `falsified` | Ruled out R1–R2 (DO NOT re-assume) |

## Budget Ledger (Incl. Crashes & Discards)
| Resource | Initial | Spent | Remaining |
| :--- | :---: | :---: | :---: |
| GPU-Hours / Disk (GB) | `0` / `40` | `0` / `5` | `0` / `35` |
| API Budget (USD) / Timeline (Days) | `$200` / `14` | `$50` / `4` | `$150` / `10` |
| Available APIs | `OPENAI_API_KEY, ANTHROPIC_API_KEY` | — | `OPENAI_API_KEY, ANTHROPIC_API_KEY` |

## Abandoned Basins & Concept Primitives (DO NOT RE-ENTER)
- **Basin:** `agent_coordination` (R1–R2 null vs. matched-dollar best-of-N: Welch p=0.61, p=0.44).
- **Concept Primitive:** `unverified peer deliberation across identical replicas`.

## Literature, Grey-Lit & Subagent Audit Registry
- **Grounding:** `full_text` | **Emergent Basins:** `agent_coordination`, `inference_scaling`, `evaluation_validity` | **Critiques:** `7` | **Grey-Lit:** `16`
- **Artifacts:** `lit_wide_scan.json`, `lit_clustered.json`, `full_text_digests.md`, `emergent_basins.md`, `lit_scoop_check.json`, `lit_round_check.json`
- **Subagent & DA/SAC Log:** R1 (23 scouts, 6 ideators, 3 DAs, 2 unanimous SACs); R2→R3 (2 Post-Result DAs, 4 scouts, 4 ideators, 2 grounding scouts, 3 Pre-Run DAs, 2 unanimous SACs).

## Round History (`CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE`; Non-Conf. Streak resets to `0` on `CONFIRMED`)
| Round | Basin | Streak | Split | Claim (`<=20`w) | Audited Stats (Mean±SE, n, df, p, p_holm, Comp%, Spend) | Status | Lesson |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | `stage_a_v1` | Unverified debate beats best-of-N | 0.61 vs 0.62 (df=4, p=0.61, 100%, $0.03) | FALSIFIED | Zero gain at matched USD |
| R2 | `agent_coordination` | 2 | `stage_a_v2` | Persona debate beats best-of-N | 0.63 vs 0.62 (df=4, p=0.44, 96%, $0.03) | FALSIFIED | Retiring basin; judge verbosity exposed |
```

## 2. `iteration_context` Validator Rules (See [next-round-spec-schema.json](./next-round-spec-schema.json))

Strict `observed_outcome` enum: `"strong_support" | "strong_support_equivalence" | "partial_or_regime_specific" | "null_or_negative" | "inconclusive_low_power" | "guardrail_or_cost_regression"`.

Hard `[ERROR]` blocks in `validate_hypothesis_spec.py`:
- Repeating `falsified_hypotheses` (exact or fuzzy overlap; exempting polarity-inverted `consensus_refutation_pivot`).
- Re-entering `abandoned_basins` or `abandoned_concept_primitives`, or re-assuming `falsified_assumptions` under ANY assumption kind (`invariant | verified | untested_linchpin | fragile_convention | unspoken_era_axiom`).
- Staying in `parent_basin` at `consecutive_non_confirmed_same_basin_rounds >= 2` without confirmed support *(only exception: strictly once at `consec == 2`—hard-blocked at `consec >= 3`—with `consensus_refutation_pivot: true` on a superiority `null_or_negative` + diagnostic tight-null evidence where `>=1` hypothesis actually pivots inside `parent_basin` using `consensus_refutation` / `evaluation_expose` to pre-register formal TOST on a disjoint split; jumping to a new basin with `consensus_refutation_pivot: true` while omitting `parent_basin` from `abandoned_basins` is hard-blocked)*.
- Missing `parent_basin`/`used_splits` (`round >= 2`), missing `consecutive_non_confirmed_same_basin_rounds` (`round >= 3`), `consec == 0` on non-confirmed outcome, reusing `evaluation_split_id`, omitting `evolutionary_role` / `era_axiom_or_bottleneck` (hard `[ERROR]` on BOTH `main_spotlight_oral` and `workshop_oral`), omitting `field_evolution_audit` / `subagent_coverage_audit` / `concept_primitives_searched` (`main_spotlight_oral` error; `workshop_oral` warn), omitting `target_assumption_ids` / `devils_advocate_audit` / `sac_review_audit`, or `sac_review_audit.unanimous_contender: false` (or omitted on multi-chair/`main_spotlight_oral`). *(Also record `iteration_context.trajectory_update` documenting how Round `k` updated `field_model.md`.)*

## 3. Copy-Paste Iteration Prompts (A–D)

Prefix script commands below with `python "<PLUGIN_ROOT>/scripts/..."` on Windows or `python3 "<PLUGIN_ROOT>/scripts/..."` on macOS/Linux.
Placeholders: `[K]` (round), `[TARGET_TRACK]`, `[INTEREST_AREAS]`, `[PASTE_FIELD_MODEL_AND_LEDGER]`, `[PASTE_AUDIT_AND_SLICES]`.

### Prompt A — `NULL_OR_NEGATIVE` (Trajectory / Paradigm Shift or Clean Refutation)
```text
Round [K] returned NULL/NEGATIVE ([TARGET_TRACK] | [INTEREST_AREAS]). Zero noise-spinning, micro-patches, or 5-paper mashups.
Field Model & Ledger: [PASTE_FIELD_MODEL_AND_LEDGER] | Audit & Error Slices: [PASTE_AUDIT_AND_SLICES] | Bug Diagnostic: [PASTE_DIAG]

1. Update field_model.md (trajectory_update) and spawn 2–3 parallel ml-devils-advocate (POST_RESULT_SKEPTIC) on raw audit/slices/field_model/emergent_basins/ledger to pinpoint broken A_k (mark falsified in ledger) and distinguish a Core Problem Physics wall vs. broken Era-1 axiom vs. Bitter-Lesson fragility. If non-confirmed streak >= 2 (or >=2 patches needed), retire parent_basin & dead concept_primitive.
2. Spawn 3–5 parallel ml-frontier-scout subagents (multi-era papers + historical dead-end checks [mark dead-end queries "since_year": null or axis "scoop:dead_end" when using --since-year], lab blogs/reports, OpenReview, GitHub issues, top digests) into round_queries.json + round_grey_lit.json and run `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md` (or `--mode scoop_check --since-year <YYYY-1>` omitting `--sort` for a refutation null).
3. Spawn 3–4 strictly isolated ml-basin-ideators in parallel on a DISJOINT evaluation_split_id: 1-time CONSENSUS_INVERSION_SYNTHESIS inside parent_basin only if consec==2 with diagnostic tight-null evidence to pre-register formal TOST; method-blinded PARADIGM_SHIFT_SYNTHESIS / TRAJECTORY_EXTRAPOLATION_SYNTHESIS on stripped field_model.md ONLY; untouched ORTHOGONAL_BASIN_SYNTHESIS or CROSS_DOMAIN_BRIDGE_SYNTHESIS; MUNDANE_CONFOUNDER_DESIGNER.
4. Draft next_round_spec.json (incl. field_evolution_audit + trajectory_update) → spawn 1–2 EXECUTION_GROUNDING_VERIFIER scouts BEFORE DA/SAC → run 2–3 parallel PRE_RUN_RED_TEAM DAs (incl. Anti-Mashup & Bitter-Lesson checks) → 2 parallel unanimous SAC chairs, record audits, validate via `validate_hypothesis_spec.py --input next_round_spec.json` (0 errors), and update field_model.md + emergent_basins.md + hypothesis_ledger.md.
```

### Prompt B — `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (Stage-B Spotlight Elevation or Terminal Completion)
```text
Round [K] achieved STRONG SUPPORT passing exact Welch/Holm, controls, survivorship, guardrails, and <=10% spend parity ([TARGET_TRACK]).
Field Model & Ledger: [PASTE_FIELD_MODEL_AND_LEDGER] | Audit & Edge Slices: [PASTE_AUDIT_AND_SLICES]

1. Update field_model.md (trajectory_update) and spawn 2–3 parallel ml-devils-advocate (POST_RESULT_SKEPTIC) on raw audit/slices/field_model/emergent_basins/ledger to expose remaining untested_linchpin gaps capping this as a Poster and up to 3 confound risks. (If this already completed Stage B with no fatal confounds—or completed workshop_oral Stage A cleanly—emit "STAGE B / WORKSHOP COMPLETE — READY FOR PAPER WRITE-UP" summarizing the verified trajectory/paradigm finding and STOP!)
2. Otherwise spawn 3–4 parallel ml-frontier-scout subagents for newest papers, historical precedents ("since_year": null / "scoop:dead_end"), lab blogs/reports, OpenReview, and GitHub baselines (`lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md`, omitting --sort so output sorts by recency).
3. Spawn 3–4 strictly isolated ml-basin-ideators in parallel: STAGE_B_ELEVATION_SYNTHESIS (experiment_stage="stage_b", omit stale stage_b_spotlight_plan; delete fragile_convention knobs, tighten distilled_title <=12w, test Bitter-Lesson durability across 2nd family/regime on disjoint splits, add TOST failure boundary), method-blinded TRAJECTORY_EXTRAPOLATION_SYNTHESIS / CROSS_DOMAIN_BRIDGE_SYNTHESIS check (stripped field_model.md ONLY), and MUNDANE_CONFOUNDER_DESIGNER.
4. Draft next_round_spec.json (streak=0, updated field_evolution_audit + trajectory_update) → spawn 1–2 Stage-B EXECUTION_GROUNDING_VERIFIER scouts BEFORE DA/SAC → run 2–3 PRE_RUN_RED_TEAM DAs → 2 unanimous SAC chairs, record audits, validate via `validate_hypothesis_spec.py --input next_round_spec.json`, and update field_model.md + emergent_basins.md + hypothesis_ledger.md.
```

### Prompt C — `PARTIAL_OR_REGIME_SPECIFIC` or `GUARDRAIL_OR_COST_REGRESSION`
```text
Round [K] returned a MIXED / COST-REGRESSION outcome ([TARGET_TRACK]). No hacky subgroup carve-outs or recent-paper patches.
Field Model & Ledger: [PASTE_FIELD_MODEL_AND_LEDGER] | Per-Subgroup Audit & Winning vs. Failing Slices: [PASTE_AUDIT_AND_SLICES]

1. Increment non-confirmed streak and update field_model.md (trajectory_update); if streak >=2, forbid Track 1 and retire parent_basin & concept_primitive immediately.
2. Spawn 2–3 parallel POST_RESULT_SKEPTIC DAs to isolate the exact Era-1 axiom or assumption separating winning vs. failing slices, plus 3–4 parallel scouts checking papers, historical precedents ("since_year": null / "scoop:dead_end"), blogs, OpenReview, and GitHub issues (`lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md`, or `--mode scoop_check --since-year <YYYY-1>` omitting `--sort` if staying in-basin with streak < 2).
3. Spawn 3–4 isolated ml-basin-ideators in parallel on a DISJOINT split: Track 1 (clean general regime/Pareto law ONLY if streak < 2), Track 2 (method-blinded PARADIGM_SHIFT_SYNTHESIS / TRAJECTORY_EXTRAPOLATION_SYNTHESIS on stripped field_model.md ONLY, or CONSENSUS_INVERSION_SYNTHESIS / CROSS_DOMAIN_BRIDGE_SYNTHESIS), and MUNDANE_CONFOUNDER_DESIGNER.
4. Draft next_round_spec.json (incl. field_evolution_audit + trajectory_update) → spawn 1–2 EXECUTION_GROUNDING_VERIFIER scouts BEFORE DA/SAC → run 2–3 PRE_RUN_RED_TEAM DAs → 2 unanimous SAC chairs, record all audits + subagent_coverage_audit, validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update field_model.md + emergent_basins.md + hypothesis_ledger.md.
```

### Prompt D — `INCONCLUSIVE_LOW_POWER`
```text
Round [K] returned INCONCLUSIVE_LOW_POWER ([TARGET_TRACK]). Do NOT spin p >= 0.05 or tune hyperparameters on noise.
Field Model & Ledger: [PASTE_FIELD_MODEL_AND_LEDGER] | Audit & Crash Slices: [PASTE_AUDIT_AND_SLICES]

1. Increment non-confirmed streak and update field_model.md (trajectory_update); if streak >=2, retire parent_basin & concept_primitive and switch to Prompt A.
2. Spawn 2–3 parallel POST_RESULT_SKEPTIC DAs (CONFOUNDER_AND_BASELINE + ASSUMPTION_AND_HINDSIGHT + RESOURCE_AND_STATS) + 1–2 scouts checking GitHub/benchmark issues to separate survivorship (--fail-value), broken RNG, missing paired CI (--item-col), tiny effect size (kill now!), vs. clean underpowered signal.
3. Kill & switch to Prompt A if --fail-value flips negative, any DA finds a kill-shot, or optimistic effect is Poster-Ceiling. Only if streak < 2 AND DA panel clears rerun ROI, spawn 1–2 isolated ml-basin-ideators (rerun/control refinement + MUNDANE_CONFOUNDER_DESIGNER so parallel_ideators_spawned >= 1), draft next_round_spec.json (incl. field_evolution_audit + trajectory_update) on a DISJOINT split → verify live splits/prices (EXECUTION_GROUNDING_VERIFIER) → run 2–3 fresh PRE_RUN_RED_TEAM DAs → clear 2 unanimous SAC chairs → record all audits + subagent_coverage_audit → validate via `validate_hypothesis_spec.py --input next_round_spec.json` → update field_model.md + emergent_basins.md + hypothesis_ledger.md.
```
