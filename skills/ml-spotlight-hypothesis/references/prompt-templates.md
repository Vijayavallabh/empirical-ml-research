# Copy-Paste Hypothesis Triggers (v6.0.0 — Modes A & B)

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

Execute Mode B in SKILL.md: classify my Compute-Moat Regime, initialize hypothesis_ledger.md & citation-free problem_brief_blinded.md, spawn 3–4 parallel ml-frontier-scout subagents (Grand Objectives + Taste Anchors, live SOTA + 5-line baseline + grey-lit, 5–15 yr dead ends with "since_year": null, full-text digests) -> lit_harvest.py search --queries-file fast_queries.json --mode fast_track -> Wave-1 ideation -> Wave-1.5 Taboo-List orthogonalization -> Wave-2 MUNDANE_CONFOUNDER_DESIGNER -> shortlist 2–3 distinct finalists in candidates.json and advance them into Stage 4's 2-Round Adversarial Mutation Tournament.
```

---

## Mode A — Stage 1: Intake, Compute-Moat Routing, Taste Anchors & Wide Harvest

```text
Run ml-spotlight-hypothesis in Mode A Stage 1 (NO initial hypothesis, NO code, NO static basin menu). Treat [USER_RESOURCES] as ground truth.
- Target track: [TARGET_TRACK] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Interest areas: [INTEREST_AREAS]
- Taste anchors (optional — admired Orals & why): [TASTE_ANCHORS]
- Ground-truth resources: [USER_RESOURCES]

Execute Stage 1 in SKILL.md: pause if any resource limit is missing, classify my Compute-Moat Regime (state dead-on-arrival scales AND unfair-advantage problem geometries), offer one optional 20–50 trace Day-1 probe, spawn 6–8 parallel ml-frontier-scout subagents (1 lens each), and harvest 40–80 papers + 10–20 grey-lit via lit_harvest.py search --queries-file queries.json --mode wide_scan.
```

## Mode A — Stage 2: Bottom-Up Emergent Basins & Parallel Full-Text Digests

```text
Execute Stage 2 in SKILL.md from Stage 1's corpus ([PASTE_HARVEST_IF_OFFLINE]):
1. Cluster bottom-up into orthogonal emergent basins mapped to Grand Objectives, tag >=70% of records in lit_clustered.json, and audit via lit_harvest.py audit-corpus --mode emergent_basins (Jaccard < 0.7).
2. Spawn 5–8 parallel FULL_TEXT_DIGEST_READERs (1–2 sources each -> 8–16 deep sources) into full_text_digests.md, then write citation-free problem_brief_blinded.md (incl. Compute-Moat Regime) and emergent_basins.md.
3. (Optional — ONLY if core physics invites cross-field transfer, zero quota) Spawn 2–3 parallel BRIDGE_DONOR_SCOUTs and harvest via lit_harvest.py search --sources openalex --queries-file bridge_queries.json --per-query 8 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md.
Pause for my steering on Grand Objectives, Compute-Moat framing, and emergent basins before Stage 3.
```

## Mode A — Stage 3: Wave-1 (6–10) → Wave-1.5 Taboo-List Swarm (4–6) → Wave-2 Mundane Foils

```text
Execute Stage 3 in SKILL.md:
1. Wave 1 (6–10 strictly isolated ideators in parallel): 3–4 ml-blinded-ideator (SUBTRACTION_DELETION, SOTA_CAPABILITY_UNLOCK, SCALING_OR_SYSTEMS_LAW, AXIOM_INVERSION on inline problem_brief_blinded.md ONLY) + 1 ORTHOGONAL_BASIN_SYNTHESIS per basin + 1–2 SOTA_BREAKTHROUGH_SYNTHESIS + 1 CONSENSUS_INVERSION_SYNTHESIS.
2. Wave 1.5 (Taboo-List Orthogonalization): extract every Wave-1 mechanism/lever/concept_primitive into taboo_list.md and spawn 4–6 fresh isolated ideators (2–3 blinded + 2–3 basin) strictly FORBIDDEN from reusing anything on taboo_list.md (allow honest ABSTAIN).
3. Wave 2 (1–2 MUNDANE_CONFOUNDER_DESIGNERs): build tailored matched-cost mundane baselines sharing exact {up, down, flat} Same-Test keys with surviving Wave-1/1.5 mechanisms + name the simplest 5-line baseline.
4. Shortlist 2–3 mutually distinct finalists (4-Line Oral Poster Cards) into candidates.json, validate, and advance all 2–3 finalists into Stage 4's Adversarial Mutation Tournament.
```

## Stage 4 (Shared Modes A & B): 2-Round Adversarial Mutation Tournament & Side-by-Side Human Gate

```text
Execute Stage 4 in SKILL.md on the 2–3 shortlisted finalists:
1. Parallel Anvil per finalist (2–3 scouts/finalist): recent scoops/SOTA/5-line + 5–15 yr dead ends ("since_year": null) + live dataset/split/column/pricing + full-text closest scoops via lit_harvest.py search --queries-file scoop_queries_<id>.json --mode scoop_check.
2. Round 1 Attack: draft spec_<id>.json (incl. compute_moat_rationale & 5–10% scale_transfer_bridge), verify >=80% exact noncentral-t power via audit_results_log.py --power-check, and spawn 5 fresh auditors per finalist in parallel (all 4 web-armed ml-devils-advocate lenses + 1 ml-theory-auditor 2-variable toy-model check).
3. Round 2 Mutation: kill fatal finalists; for each survivor run 1 fresh MUTATION_SIMPLIFICATION_PASS + fresh re-audit confirming theory_audit.verdict="analytically_sound".
4. Present all surviving battle-tested finalists SIDE-BY-SIDE (4-Line Card, Power/MDE, Theory Audit, scale_transfer_bridge, 1-page Kill-Shot Digest) for my single Human Decision Gate (Approve <finalist> / Revise / Kill), then lock and validate spec.json (0 errors).
```
