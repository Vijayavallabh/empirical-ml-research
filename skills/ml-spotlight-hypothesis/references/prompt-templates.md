# Copy-Paste Anti-Drift Hypothesis Prompts (Stages 1–4 + Recovery)

Use when starting with **only broad interest areas and ground-truth resources** (no initial hypothesis or code). Prefix script commands below with `python "<PLUGIN_ROOT>/scripts/..."` on Windows or `python3 "<PLUGIN_ROOT>/scripts/..."` on macOS/Linux.

Placeholders: `[TARGET_TRACK]` (`main_spotlight_oral` default | `workshop_oral`), `[WORKSHOP_JUSTIFICATION]` (`N/A — main track` unless workshop), `[INTEREST_AREAS]`, `[USER_RESOURCES]` (GPUs/VRAM, GPU-hours, disk GB, API keys & USD cap, `model_access`, `timeline_days`).

---

## Stage 1: Intake & Longitudinal Unanchored Multi-Lens Harvest (Zero Pre-Baked Basins)

```text
Starting an empirical ML / AI-agent project with NO initial hypothesis, NO code, and NO pre-baked basin taxonomy. Treat [USER_RESOURCES] as ground truth (never profile hardware, inspect .env, write experiment code, or draft prose). Papers and blogs are instruments to reconstruct field evolution—never raw ingredients to combine into a 5-paper mashup.
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest areas: [INTEREST_AREAS]
- Ground-truth resources: [USER_RESOURCES]

1. Pause if any critical resource limit is missing. Otherwise initialize hypothesis_ledger.md and field_model.md ([PENDING STAGE-2 RECONSTRUCTION]) and state bluntly which experimental scales are dead-on-arrival on [USER_RESOURCES].
2. Strip [INTEREST_AREAS] into domain-neutral concept_primitive + target_assumption probes and spawn parallel ml-frontier-scout subagents strictly by evidence lens (NEVER invent topic basins beforehand!):
   - FIELD_EVOLUTION_HISTORIAN (probe:trajectory): multi-era paradigm shifts, classic failures, scaling retrospectives, Bitter-Lesson post-mortems (>=4 yrs)
   - EXPLORATORY_LENS_SCOUTs: probe:landscape, probe:bleeding_edge, probe:critique, probe:synonym, probe:reports_blogs, probe:openreview_repos, plus seed:<user_phrase>
3. Consolidate into queries.json (40–80 papers spanning >=4 years, foundational >=2) + grey_lit.json (10–20 domain-active blogs, lab reports, OpenReview critiques, repos) and run unchained:
`lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md`
(If offline, ask me for sources, log into lit_wide_scan.json, and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan --markdown-out lit_wide_scan.md`.)
```

## Stage 2: Longitudinal `field_model.md`, `emergent_basins.md` & Cross-Disciplinary Concepts

```text
From Stage 1's harvested corpus ([PASTE_HARVEST_IF_OFFLINE]):
1. Cluster the real corpus strictly BOTTOM-UP into orthogonal emergent basins (names and count from the data—zero static menu) and map each basin's era lineage and crutch. Save multi-label "emergent_basins" tags on >=70% of records in lit_clustered.json and audit with `lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins` (Jaccard < 0.7).
2. Spawn 1 parallel ml-frontier-scout (FULL_TEXT_DIGEST_READER) per 2–3 highest-signal multi-era sources (classics + retrospectives + >=4 critiques + top blogs/reports/OpenReview/repos) into full_text_digests.md, and write TWO physically separate files to seal the Stage-3 firewall:
   - field_model.md (4 stripped layers ONLY — ZERO recent-paper method names, citations, or baselines): (1) Core Problem Physics, (2) Paradigm Arc (Era 1 -> Era 2 -> Present), (3) Scale & Bitter-Lesson Survival Ledger, (4) Unspoken Era-1 Axioms
   - emergent_basins.md: Emergent Basins Table (Era Lineage & Crutch, Key Citations & Grey-Lit, Atomic Assumptions, Contradictions, Strongest Baselines & Budgets)
   Enforce the Grey-Lit Epistemic Guard, then PAUSE for my steering on field_model.md + emergent_basins.md before donor probes.
3. Decompose deep conceptual bottlenecks and unspoken Era-1 axioms collectively spanning >=2 emergent basins into atomic assumptions (invariant | verified | untested_linchpin | fragile_convention | unspoken_era_axiom) and delete any failing the 5 Spotlight/Oral Filters (<=12w title, 2x2 hindsight-obvious, anti-patchwork, high-stakes, 5-year trajectory durability—zero 5-paper mashups!).
4. Strip Core Problem Physics and surviving unspoken_era_axiom / untested_linchpin primitives to pure domain-free concepts, run an unchained cross-field probe (`lit_harvest.py search --sources openalex --query "bridge:probe::<concept_primitive>" --per-query 10 --mode bridge --output bridge_probe.json --markdown-out bridge_probe.md` or 1–2 web scouts) to discover unrelated disciplines dynamically, spawn 1 BRIDGE_DONOR_SCOUT per discovered field + 1–2 BASIN_GREY_LIT_SCOUTs for deep conceptual reformulation, and run `lit_harvest.py search --queries-file bridge_queries.json --extra-sources bridge_grey_lit.json --per-query 6 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md` (omit --extra-sources only if 0 grey-lit hits; if offline, log donor sources and run `lit_harvest.py audit-corpus --input lit_bridges.json --mode bridge --markdown-out lit_bridges.md`).
```

## Stage 3: Method-Blinded Trajectory, Paradigm-Shift & Isolated Ideation (`candidates.json`)

```text
Do NOT brainstorm sequentially or recombine 5 recent papers! Spawn strictly isolated ml-basin-ideator subagents IN PARALLEL (zero sibling visibility) using field_model.md ([PASTE_FIELD_MODEL_AND_BRIDGES]):
- METHOD-BLINDED TRACK (pass ONLY stripped field_model.md [Layers 1–4] + verified donor invariants + [USER_RESOURCES], WITHHOLDING emergent_basins.md, full_text_digests.md, lit_*.md, and recent-paper method recipes!):
  * 1–2 TRAJECTORY_EXTRAPOLATION_SYNTHESIS (evolutionary_role="natural_progression": inevitable next bottleneck or deleting an obsolete Era-1/Era-2 crutch)
  * 1–2 PARADIGM_SHIFT_SYNTHESIS (evolutionary_role="paradigm_shift": inverting an unspoken_era_axiom via first principles + distant-field isomorphism)
- CORPUS-GROUNDED ISOLATED TRACK (field_model.md + assigned basin slice of emergent_basins.md / full_text_digests.md):
  * 1 ORTHOGONAL_BASIN_SYNTHESIS per surviving corpus-emergent basin
  * 1 CROSS_DOMAIN_BRIDGE_SYNTHESIS per verified Stage-2 donor bridge (zero decorative analogies)
  * Optional 1 CONSENSUS_INVERSION_SYNTHESIS (foundational_diagnostic)
  * 1 MUNDANE_CONFOUNDER_DESIGNER (is_mundane_baseline=true + simplest 5-line baseline)
(Allow honest ABSTAIN—never pad abstentions with weak fillers.)

Assemble 2–4 surviving non-mundane candidates (collectively spanning >=2 emergent basins, with >=1 natural_progression or paradigm_shift) + mundane baseline into candidates.json conforming to spec-schema.json (evolutionary_role, era_axiom_or_bottleneck, <=12w distilled_title, 2–5 atomic assumptions, 1.3x resource math, distinct {up, down, flat} predictions) and validate with `validate_hypothesis_spec.py --input candidates.json`. Do not force a winner—pause for my selection.
```

## Stage 4: Reality & Historical Dead-End Anvil, Pre-DA Grounding, Anti-Mashup DA/SAC & Lock

```text
1. Spawn 3–5 parallel SCOOP_AND_BASELINE_SCOUTs to test the conceptually derived hypothesis against the reality anvil: brand-free + inverse academic queries, HISTORICAL DEAD-END CHECKS (was this "paradigm shift" already tried & killed 5–10 years ago under another name? — mark dead-end entries in scoop_queries.json with "since_year": null or axis "scoop:dead_end" / "probe:trajectory" to bypass global --since-year!), recent lab blogs/reports, OpenReview/review-forum threads, and GitHub repos/simplest 5-line baselines into scoop_queries.json + scoop_grey_lit.json; run `lit_harvest.py search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md` (omit --sort so output sorts by recency; if offline, log user-supplied hits via `audit-corpus --input lit_scoop_check.json --mode scoop_check --markdown-out lit_scoop_check.md` before setting scoop_check_done=true—never from memory), and deep-read top 2–3 closest scoop/historical-precedent hits.
2. Draft FULL spec.json conforming 1:1 to spec-schema.json (field_evolution_audit, evolutionary_role, era_axiom_or_bottleneck, Stage A <=10–15% budget, Stage A + Stage B <= user_resources, simplest 5-line baseline in conditions, target_assumption_ids, disjoint evaluation_split_id, stage_b_spotlight_plan, lit_review_audit), THEN immediately spawn 1–2 EXECUTION_GROUNDING_VERIFIER scouts BEFORE DA & SAC to verify live dataset splits/columns, baseline repos, pinned snapshots, and current API pricing.
3. Spawn 3–4 parallel single-mission ml-devils-advocate subagents (PRE_RUN_RED_TEAM: CONFOUNDER_AND_BASELINE, SCOOP_AND_GREY_LIT [incl. historical dead-ends], ASSUMPTION_AND_HINDSIGHT [incl. 5-Paper Mashup & Bitter-Lesson Kill Tests], RESOURCE_AND_STATS [fold into DA 1 if 3-DA panel]) on neutral grounded raw files ONLY (spec.json, field_model.md, emergent_basins.md, hypothesis_ledger.md, lit_wide_scan.json/md, lit_bridges.md, full_text_digests.md, lit_scoop_check.json/md). Fix confirmed gaps and re-DA modified sections before SAC.
4. Spawn 2 parallel unanimous ml-sac-reviewer chairs (Chair A 5-Year Trajectory Durability/Novelty/Anti-Mashup + Chair B Empirical Wedge/Baselines/Budget; stricter verdict governs; pushback requires fresh 2-DA PUSHBACK_STRESS_TEST + fresh 2-chair SAC; any substantive post-SAC edit invalidates clearance).
5. Upon unanimous CONTENDER clearance, record all audits + subagent_coverage_audit; validate via `validate_hypothesis_spec.py --input spec.json` (resolve all [ERROR]s and address every [WARN]); lock field_model.md, emergent_basins.md & hypothesis_ledger.md and stop.
```

## On-Demand Drift / Mashup Recovery

```text
This batch smells like a 5-paper mashup, Bitter-Lesson-fragile heuristic, or Poster-Ceiling ([PASTE_FIELD_MODEL_CANDIDATES_AND_LEDGER]).
1. Spawn 2–3 parallel ml-devils-advocate (DRIFT_AUTOPSY) on neutral raw artifacts ONLY (field_model.md, emergent_basins.md, candidates.json, hypothesis_ledger.md, lit_wide_scan.json/md) to expose recent-paper recombination, inherited Era-1 A_hidden, 5-line baseline kills, or grey-lit red flags.
2. Retire the dead basin (abandoned_basins) AND dead concept_primitive (abandoned_concept_primitives) in hypothesis_ledger.md, and update field_model.md with the newly exposed Era-1 axiom or trajectory wall.
3. Spawn parallel jump scouts on untouched emergent basins / historical trajectories / distant concepts + grey-lit via `lit_harvest.py search --queries-file jump_queries.json --extra-sources jump_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_jump.json --markdown-out lit_jump.md`, and launch method-blinded + isolated ml-basin-ideators (PARADIGM_SHIFT_SYNTHESIS, TRAJECTORY_EXTRAPOLATION_SYNTHESIS, CONSENSUS_INVERSION_SYNTHESIS, untouched ORTHOGONAL_BASIN_SYNTHESIS, CROSS_DOMAIN_BRIDGE_SYNTHESIS, MUNDANE_CONFOUNDER_DESIGNER). Assemble surviving jumps into candidates.json and re-enter Stage 4.
4. If nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and stop.
```
