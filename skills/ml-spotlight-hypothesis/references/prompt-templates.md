# Copy-Paste Anti-Drift Hypothesis Prompts (Stages 1–4 + Recovery)

Use when starting with **only broad interest areas and ground-truth resources** (no initial hypothesis or code).

Placeholders: `[TARGET_TRACK]` (`main_spotlight_oral` default | `workshop_oral`), `[WORKSHOP_JUSTIFICATION]` (`N/A — main track` unless workshop), `[INTEREST_AREAS]`, `[USER_RESOURCES]` (GPUs/VRAM, GPU-hours, disk GB, API keys & USD cap, `model_access`, `timeline_days`).

---

## Stage 1: Intake & Unanchored Multi-Lens Harvest (Zero Pre-Baked Basins)

```text
Starting an empirical ML / AI-agent project with NO initial hypothesis, NO code, and NO pre-baked basin taxonomy. Treat [USER_RESOURCES] as ground truth (never profile hardware, inspect .env, write experiment code, or draft prose).
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest areas: [INTEREST_AREAS]
- Ground-truth resources: [USER_RESOURCES]

1. Pause if any critical resource limit is missing. Otherwise initialize hypothesis_ledger.md (Emergent Basins = [PENDING STAGE-2 CORPUS CLUSTERING]) and state bluntly which experimental scales are dead-on-arrival on [USER_RESOURCES].
2. Strip [INTEREST_AREAS] into domain-neutral concept_primitive + target_assumption probes and spawn parallel ml-frontier-scout subagents (EXPLORATORY_LENS_SCOUT) strictly by evidence lens (probe:landscape, probe:bleeding_edge, probe:critique, probe:synonym, probe:reports_blogs, probe:openreview_repos, plus seed:<user_phrase>)—NEVER invent topic basins beforehand!
3. Consolidate into queries.json (40–80 papers) + grey_lit.json (10–20 domain-active blogs, lab reports, OpenReview critiques, repos) and run unchained:
`lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md`
(If offline, ask me for sources, log into lit_wide_scan.json, and run `lit_harvest.py audit-corpus`.)
```

## Stage 2: Bottom-Up Emergent Basins, Parallel Digests & Dynamic Bridges

```text
From Stage 1's harvested corpus ([PASTE_HARVEST_IF_OFFLINE]):
1. Cluster the real corpus strictly BOTTOM-UP into orthogonal emergent basins (names and count from the data—zero static menu). Save "emergent_basins" tags to lit_clustered.json and audit with `lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins` (Jaccard < 0.7).
2. Spawn 1 parallel ml-frontier-scout (FULL_TEXT_DIGEST_READER) per 2–3 highest-signal sources (>=4 critiques + top blogs/reports/OpenReview/repos) into full_text_digests.md and frontier_map.md. Enforce the Grey-Lit Epistemic Guard (never mark unverified blog claims verified).
3. Decompose macro gaps spanning >=2 emergent basins into atomic assumptions and delete any failing the 4 Spotlight/Oral Filters (<=12w title, 2x2 hindsight-obvious, anti-patchwork, high-stakes).
4. Strip each surviving untested_linchpin to a domain-free concept_primitive, run an unchained cross-field probe to discover unrelated donor disciplines dynamically, spawn 1 BRIDGE_DONOR_SCOUT per discovered field + 1–2 grey-lit reality scouts, and run `lit_harvest.py search --queries-file bridge_queries.json --extra-sources bridge_grey_lit.json --per-query 6 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md`. (Optionally suggest one 50–200 example discovery probe on a logged discovery split.)
```

## Stage 3: Strictly Isolated Parallel Ideation (`candidates.json`)

```text
Do NOT brainstorm sequentially in one thread! Spawn strictly isolated ml-basin-ideator subagents IN PARALLEL (zero sibling visibility) using our surviving gaps ([PASTE_GAPS_OR_PROBE]):
- 1 ORTHOGONAL_BASIN_SYNTHESIS ideator per surviving corpus-emergent basin
- 1 CROSS_DOMAIN_BRIDGE_SYNTHESIS ideator per verified Stage-2 donor bridge (zero decorative analogies)
- 1 MUNDANE_CONFOUNDER_DESIGNER (is_mundane_baseline=true + simplest 5-line baseline)
(Allow honest ABSTAIN.)

Assemble 3–4 non-mundane candidates (>=2 emergent basins) + mundane baseline into candidates.json conforming to spec-schema.json (<=12w distilled_title, 2–5 atomic first_principles_assumptions, 1.3x resource math, distinct {up, down, flat} predictions across >=2 shared tests) and validate with `validate_hypothesis_spec.py --input candidates.json`. Do not force a winner.
```

## Stage 4: Scoop-Check, Draft `spec.json`, Parallel DA/SAC Panels, Grounding & Lock

```text
1. Spawn 3–5 parallel SCOOP_AND_BASELINE_SCOUTs (brand-free + inverse academic queries, recent lab blogs/reports, OpenReview threads, GitHub repos/5-line baselines) into scoop_queries.json + scoop_grey_lit.json, run `lit_harvest.py search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --sort relevance --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md`, and deep-read top 2–3 closest hits.
2. Draft FULL spec.json conforming 1:1 to spec-schema.json (Stage A <=10–15% budget, target_assumption_ids, disjoint evaluation_split_id, stage_b_spotlight_plan, lit_review_audit).
3. Spawn 3–4 parallel single-mission ml-devils-advocate subagents (PRE_RUN_RED_TEAM: CONFOUNDER_AND_BASELINE, SCOOP_AND_GREY_LIT, ASSUMPTION_AND_HINDSIGHT, RESOURCE_AND_STATS) on neutral raw files ONLY.
4. Spawn 2 parallel unanimous ml-sac-reviewer chairs (Chair A Novelty/Distillation + Chair B Rigor/Baselines/Budget; stricter verdict governs).
5. Upon unanimous CONTENDER clearance, spawn 1–2 EXECUTION_GROUNDING_VERIFIER scouts to confirm live dataset splits/columns, baseline repos, pinned snapshots, and API pricing; record all audits + subagent_coverage_audit; validate via `validate_hypothesis_spec.py --input spec.json` (0 errors); lock hypothesis_ledger.md and stop.
```

## On-Demand Drift / Rejection Recovery

```text
This batch smells like local variations, pre-baked framing, or Poster-Ceiling ([PASTE_CANDIDATES_AND_LEDGER]).
1. Spawn 2–3 parallel ml-devils-advocate (DRIFT_AUTOPSY) on neutral raw artifacts ONLY to expose shared A_hidden, 5-line baseline kills, or grey-lit red flags.
2. Retire the dead basin (abandoned_basins) AND dead concept_primitive (abandoned_concept_primitives) in hypothesis_ledger.md.
3. Spawn parallel jump scouts on untouched corpus-emergent basins (or fresh unanchored lenses) + grey-lit via `lit_harvest.py search --queries-file jump_queries.json --extra-sources jump_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_jump.json --markdown-out lit_jump.md`, and launch parallel isolated ml-basin-ideators (Invert Consensus, Untouched Basin, Cross-Domain Bridge, Mundane).
4. If nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and stop.
```
