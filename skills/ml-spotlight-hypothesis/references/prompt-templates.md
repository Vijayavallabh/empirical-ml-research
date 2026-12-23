# Copy-Paste Empirical ML Hypothesis Prompts (v5.1.0 — Modes A & B)

Prefix script commands with `python "<PLUGIN_ROOT>/scripts/..."` (Windows) or `python3 "<PLUGIN_ROOT>/scripts/..."` (macOS/Linux).

Placeholders: `[TARGET_TRACK]` (`main_spotlight_oral` default | `workshop_oral`), `[WORKSHOP_JUSTIFICATION]` (`N/A` unless workshop), `[INTEREST_AREAS]`, `[USER_RESOURCES]` (GPUs/VRAM, GPU-hours, disk GB, API keys & USD cap, `model_access`, `timeline_days`), `[TASTE_ANCHORS]` (optional: 1–3 admired Orals & why), `[ANOMALY_OR_SOTA_GOAL]`.

---

## Mode B — Fast-Track From Concrete Anomaly, Hunch, or SOTA Task Goal (~4–6 Calls)

```text
Starting in Mode B (Empirical-Anomaly / Hunch Fast-Track — skip 40-paper Stage-1 waterfall). Treat [USER_RESOURCES] as ground truth (never profile hardware, inspect .env, write code, or draft prose).
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest area & concrete anomaly / SOTA goal: [ANOMALY_OR_SOTA_GOAL]
- Ground-truth resources: [USER_RESOURCES]

1. Initialize hypothesis_ledger.md (entry_mode="fast_track_hunch"). Spawn 1–2 parallel ml-frontier-scout subagents to map: (a) which glorious Grand Objectives (historical_tried + active_frontier) of this field the goal/anomaly serves, (b) closest prior attempts, SOTA ceiling & simplest 5-line baseline, and (c) 5–10 yr historical dead ends ("since_year": null / "scoop:dead_end") + grey-lit via `lit_harvest.py search --queries-file fast_queries.json --extra-sources fast_grey_lit.json --per-query 6 --mode fast_track --output lit_fast_track.json --markdown-out lit_fast_track.md`.
2. Spawn 2–3 isolated ideators in parallel: 1 tool-less ml-blinded-ideator (tools: [] — paste ONLY inline citation-free problem_brief_blinded with Grand Objectives + anomaly), 1 ml-basin-ideator (SOTA_BREAKTHROUGH_SYNTHESIS or ORTHOGONAL_BASIN_SYNTHESIS), and 1 MUNDANE_CONFOUNDER_DESIGNER. Validate candidates.json via `validate_hypothesis_spec.py --input candidates.json` and pause for my pick before Stage 4.
```

---

## Mode A — Stage 1: Intake, Taste Anchors, Grand Objectives & Optional Day-1 Probe (2–3 Scouts)

```text
Starting in Mode A (Broad-Interest Discovery — NO initial hypothesis, NO code, NO static basin menu). Treat [USER_RESOURCES] as ground truth.
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest areas: [INTEREST_AREAS]
- Ground-truth resources: [USER_RESOURCES]
- Taste anchors (optional — admired Orals & why): [TASTE_ANCHORS]

1. Pause if any critical resource limit is missing; otherwise initialize hypothesis_ledger.md & problem_brief_blinded.md and state bluntly which experimental scales are dead-on-arrival on [USER_RESOURCES].
2. Suggest ONE optional 20–50 example Day-1 Data/Trace Probe on a logged discovery split (day1_trace_probe_*) before heavy theorizing if I have a model/dataset ready.
3. Spawn 2–3 parallel ml-frontier-scout subagents:
   - FIELD_OBJECTIVES_HISTORIAN (probe:trajectory): map historical & active glorious Grand Objectives of this field (>=4 yrs), SOTA ceilings, classic walls/dead ends, and 2–3 exemplary past Orals showing "anyone could have done it, yet hard" taste.
   - 1–2 FRONTIER_LENS_SCOUTs: bleeding-edge papers, critiques/negative results, cross-community synonyms, and blogs/lab reports/OpenReview/GitHub repos.
4. Run unchained (20–45 focused sources + 5–12 grey-lit):
`lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 6 --snowball-top 3 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md`
```

## Mode A — Stage 2: Grand Objectives Map, Bottom-Up Basins & Citation-Free Brief (1–3 Scouts)

```text
From Stage 1's corpus ([PASTE_HARVEST_IF_OFFLINE]):
1. Cluster bottom-up into orthogonal emergent basins (names/count from the data), explicitly mapping which Grand Objective(s) each basin serves. Tag "emergent_basins" on >=70% of records in lit_clustered.json and run `lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins` (Jaccard < 0.7).
2. Spawn 1–2 FULL_TEXT_DIGEST_READERs on the 4–8 highest-signal multi-era sources into full_text_digests.md, and write two clean files:
   - problem_brief_blinded.md (citation-free inline brief for tool-less ml-blinded-ideator: historical & active Grand Objectives, Core Problem Physics, [USER_RESOURCES], Day-1 trace findings)
   - emergent_basins.md (| Emergent Basin | Grand Objective Served | Closest Prior Attempts & Limits | Simplest 5-Line Baseline | Active Contradictions |)
3. (Optional — ONLY if a core physics bottleneck invites cross-field transfer, zero quota) Run 1 unchained BRIDGE_DONOR_SCOUT (`lit_harvest.py search --sources openalex --query "bridge:probe::<concept_primitive>" --per-query 8 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md`).
Pause for my steering on Grand Objectives and emergent basins before Stage 3.
```

## Mode A — Stage 3: Tool-Less Method-Blinded + SOTA/Basin Isolated Ideation (3–4 Ideators)

```text
Spawn 3–4 strictly isolated ideators IN PARALLEL (zero sibling visibility):
- 1–2 tool-less ml-blinded-ideator (tools: [] — paste ONLY inline problem_brief_blinded.md with zero file access and no forced basin tag)
- 1–2 ml-basin-ideator (SOTA_BREAKTHROUGH_SYNTHESIS aiming to be best on a hard task advancing an active Grand Objective, ORTHOGONAL_BASIN_SYNTHESIS, optional CROSS_DOMAIN_BRIDGE_SYNTHESIS, or CONSENSUS_INVERSION_SYNTHESIS)
- 1 MUNDANE_CONFOUNDER_DESIGNER (is_mundane_baseline=true + simplest 5-line baseline)
(Allow honest ABSTAIN.)

Assemble 2–4 surviving non-mundane candidates + mundane baseline into candidates.json—running a Strip-to-the-Bone Taste Compression pass so each outputs a 4-Line Oral Poster Card (<=8w distilled_title, <=65w 30-second whiteboard_explanation ["anyone could have done it!"], 1 unforgettable killer_figure_sketch, why_hard_despite_simplicity + grand_objective_link), 2–5 atomic assumptions, experiment_template, 1.3x resource math, and {up, down, flat} predictions. Validate via `validate_hypothesis_spec.py --input candidates.json` and pause for my pick.
```

## Stage 4 (Shared Modes A & B): Anvil, Power/Proxy Check, 1–2 DA Kill-Shot Memos & Human Decision Gate

```text
1. Spawn 1–2 SCOOP_AND_GROUNDING_SCOUTs to verify: recent scoops, current SOTA + simplest 5-line baseline, 5–10 yr historical dead ends ("since_year": null or axis "scoop:dead_end" in scoop_queries.json), AND live dataset splits/columns, repo commits, pinned snapshots, and API pricing:
`lit_harvest.py search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md`
2. Draft lean spec.json conforming to spec-schema.json (problem_grounding incl. grand_objectives, grand_objective_link, chosen experiment_template, proxy_validity_check, power_analysis, disjoint evaluation_split_id, Stage A + Stage B <= [USER_RESOURCES]) and run `audit_results_log.py --power-check ...` to confirm >=70–80% statistical power BEFORE DA review.
3. Spawn 1–2 fresh parallel ml-devils-advocate subagents (PRE_RUN_KILL_SHOT: CONFOUNDER_BASELINE_AND_STATS + SCOOP_DEADEND_AND_NOVELTY) on neutral raw files ONLY to write concise Kill-Shot Memos directly for me.
4. Present grounded spec.json, Power/MDE output, and both DA Kill-Shot Memos for my Human Decision Gate (Approve / Revise / Kill — NO correlated LLM-SAC veto!). Once I approve, record human_decision_gate (decision="approved") and devils_advocate_audit, validate via `validate_hypothesis_spec.py --input spec.json` (0 errors), update hypothesis_ledger.md, and stop.
```
