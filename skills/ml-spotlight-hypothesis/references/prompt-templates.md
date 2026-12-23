# Copy-Paste Hypothesis Triggers (v5.2.0 — Modes A & B)

Follow the full protocol & CLI commands in [SKILL.md](../SKILL.md).
Placeholders: `[TARGET_TRACK]` (`main_spotlight_oral` default | `workshop_oral`), `[WORKSHOP_JUSTIFICATION]` (`N/A` unless workshop), `[INTEREST_AREAS]`, `[USER_RESOURCES]` (GPUs/VRAM, GPU-hours, disk GB, API keys & USD cap, `model_access`, `timeline_days`), `[TASTE_ANCHORS]` (optional: 1–3 admired Orals & why), `[ANOMALY_OR_SOTA_GOAL]`.

---

## Mode B — Fast-Track From Concrete Anomaly, Hunch, or SOTA Task Goal

```text
Run ml-spotlight-hypothesis in Mode B (Anomaly / SOTA Fast-Track). Treat [USER_RESOURCES] as ground truth (never profile hardware, inspect .env, write code, or draft prose).
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest area & concrete anomaly / SOTA goal: [ANOMALY_OR_SOTA_GOAL]
- Taste anchors (optional): [TASTE_ANCHORS]
- Ground-truth resources: [USER_RESOURCES]

Execute Mode B in SKILL.md: initialize hypothesis_ledger.md & citation-free problem_brief_blinded.md, spawn 3–4 parallel ml-frontier-scout subagents (Grand Objectives + Taste Anchors, live SOTA + 5-line baseline + grey-lit, 5–15 yr historical dead ends with "since_year": null, full-text digests on top closest attempts) -> lit_harvest.py search --queries-file fast_queries.json --mode fast_track -> Wave-1 isolated ideation (2–3 ml-blinded-ideator + 2–3 ml-basin-ideator) -> Wave-2 MUNDANE_CONFOUNDER_DESIGNER -> 4-Line Oral Poster Cards + validate candidates.json -> pause for my pick before Stage 4.
```

---

## Mode A — Stage 1: Intake, Taste Anchors, Wide Grand-Objectives Harvest & Optional Day-1 Probe

```text
Run ml-spotlight-hypothesis in Mode A Stage 1 (NO initial hypothesis, NO code, NO static basin menu). Treat [USER_RESOURCES] as ground truth.
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest areas: [INTEREST_AREAS]
- Taste anchors (optional — admired Orals & why): [TASTE_ANCHORS]
- Ground-truth resources: [USER_RESOURCES]

Execute Stage 1 in SKILL.md: pause if any resource limit is missing, state dead-on-arrival scales bluntly, offer one optional 20–50 trace Day-1 probe, spawn 6–8 parallel ml-frontier-scout subagents (1 lens each: FIELD_OBJECTIVES_HISTORIAN + landscape, bleeding_edge, critique, synonym, reports_blogs, openreview_repos), and harvest 40–80 papers + 10–20 grey-lit via lit_harvest.py search --queries-file queries.json --mode wide_scan.
```

## Mode A — Stage 2: Bottom-Up Emergent Basins & Parallel Full-Text Digests

```text
Execute Stage 2 in SKILL.md from Stage 1's corpus ([PASTE_HARVEST_IF_OFFLINE]):
1. Cluster bottom-up into orthogonal emergent basins mapped to Grand Objectives, tag >=70% of records in lit_clustered.json, and audit via lit_harvest.py audit-corpus --mode emergent_basins (Jaccard < 0.7).
2. Spawn 5–8 parallel FULL_TEXT_DIGEST_READERs (1–2 sources each -> 8–16 deep sources) into full_text_digests.md, then write citation-free problem_brief_blinded.md and emergent_basins.md.
3. (Optional — ONLY if core physics invites cross-field transfer, zero quota) Spawn 2–3 parallel BRIDGE_DONOR_SCOUTs and harvest via lit_harvest.py search --sources openalex --queries-file bridge_queries.json --per-query 8 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md.
Pause for my steering on Grand Objectives and emergent basins before Stage 3.
```

## Mode A — Stage 3: Wave-1 Wide Ideation → Wave-2 Mundane Foils & 4-Line Oral Poster Cards

```text
Execute Stage 3 in SKILL.md:
1. Wave 1 (6–10 strictly isolated ideators in parallel): 3–4 ml-blinded-ideator (SUBTRACTION_DELETION, SOTA_CAPABILITY_UNLOCK, SCALING_OR_SYSTEMS_LAW, AXIOM_INVERSION on inline problem_brief_blinded.md ONLY) + 1 ORTHOGONAL_BASIN_SYNTHESIS per basin + 1–2 SOTA_BREAKTHROUGH_SYNTHESIS + 1 CONSENSUS_INVERSION_SYNTHESIS (allow honest ABSTAIN).
2. Wave 2 (1–2 MUNDANE_CONFOUNDER_DESIGNERs): build tailored matched-cost mundane baselines sharing exact {up, down, flat} Same-Test keys with surviving Wave-1 mechanisms + name the simplest 5-line baseline.
3. Deduplicate and compress into 3–5 crisp 4-Line Oral Poster Cards (<=8w title, <=65w whiteboard_explanation, 1 killer_figure_sketch, why_hard_despite_simplicity + grand_objective_link), validate candidates.json, and pause for my pick.
```

## Stage 4 (Shared Modes A & B): Parallel Anvil, Exact Power/MDE, 4 Web-Armed DAs & Human Gate

```text
Execute Stage 4 in SKILL.md on my selected candidate:
1. Spawn 3–4 parallel anvil scouts (recent scoops/SOTA/5-line + 5–15 yr dead-end archaeologist with "since_year": null + live dataset/split/column/pricing verifier + full-text reader on top 1–3 closest scoops) and harvest via lit_harvest.py search --queries-file scoop_queries.json --mode scoop_check.
2. Draft spec.json (matching spec-schema.json) and run audit_results_log.py --power-check to confirm >=80% exact noncentral-t power BEFORE DA review.
3. Spawn all 4 fresh web-armed ml-devils-advocate lenses in parallel (BASELINE_CONFOUNDER_AND_EXECUTION, STATS_POWER_AND_PROXY_VALIDITY, SCOOP_DEADEND_AND_HISTORY, TASTE_SIMPLICITY_AND_IMPACT) on neutral raw files ONLY.
4. Present grounded spec.json, Power/MDE output, and a 1-page Kill-Shot Digest + Verbatim Novelty Delta for my Human Decision Gate (Approve / Revise / Kill). Once approved, record human_decision_gate & devils_advocate_audit, validate spec.json (0 errors), update hypothesis_ledger.md, and stop.
```
