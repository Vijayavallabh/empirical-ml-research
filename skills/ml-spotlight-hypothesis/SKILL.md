---
name: ml-spotlight-hypothesis
description: >-
  Brutally honest, field-evolution & first-principles hypothesis engine for
  NeurIPS, ICLR, or ICML Main-Track Spotlight/Oral empirical ML and AI-agent
  research (or explicit Workshop Orals strictly for workshop tracks). Builds a
  longitudinal conceptual Field Model across eras (zero pre-baked basins),
  ideates method-blinded from trajectory, unspoken Era-1 axioms, and diverse
  cross-field concepts, then stress-tests via reality/scoop/dead-end anvils and
  parallel DA + unanimous SAC panels to emit a validated spec.json.
---

# Anti-Drift Field-Evolution & First-Principles Hypothesis Engine

Start from **broad interest areas** and **ground-truth resources** only (no initial hypothesis, no initial code). Treat stated GPUs/VRAM, GPU-hours, disk GB, API keys/USD caps, and timeline as ground truth—**never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**. Stop at a validated `spec.json` ready for the researcher to execute.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Trajectory & concept-first — never "5-paper mashups":** Papers and blogs are **(1) instruments to reconstruct the field's deep physics and multi-era evolution (`field_model.md`)** and **(2) post-ideation reality, scoop, and historical dead-end anvils**—NEVER raw ingredients to combine into a recent-paper remix. Reason purely in first-principles, trajectory, and cross-disciplinary concept space to generate a **`natural_progression`**, **`paradigm_shift`**, or **`foundational_diagnostic`** that still holds up 5 years from now.
- **Brutal honesty & no pushback drift:** Critique substance plainly; say **"Kill this now"** for done, obvious, baroque, niche, poster-ceiling, 5-paper-mashup, Bitter-Lesson-fragile, or infeasible ideas. Never reverse a rejection unless new evidence, a verified distinction, or a redesign clears fresh parallel DA + SAC panels.
- **100% dynamic bottom-up discovery:** Never invent basin buckets or pull from static domain lists before reading. Harvest multi-era history (`probe:trajectory`, `era_span >= 4` yrs) + unanchored lenses (`probe:*`, `seed:*`) first, discover emergent basins bottom-up (`--mode emergent_basins`, `< 0.7` Jaccard), and discover cross-disciplinary concepts via unchained concept-primitive probes.
- **First-principles & 2×2 hindsight bar:** Decompose field physics, debates, gaps, and hypotheses into `2–5` atomic `first_principles_assumptions` (`invariant | verified | untested_linchpin | fragile_convention | unspoken_era_axiom` + `if_false`), distill `distilled_title <= 12` plain words, and shrink only *apparatus*—never *question importance*—within `Stage A + Stage B <= user_resources`. Default to `main_spotlight_oral` (`workshop_oral` strictly opt-in with `workshop_justification`). Require ideas **surprising ex ante yet inevitable in hindsight** (*"of course!"*).
- **Grey-Lit Epistemic Guard:** Weave multi-era papers with domain-active blogs, lab reports/system cards, OpenReview/review-forum critiques, and public repos (`--extra-sources`). Never mark unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`.

**References:** [archetypes-and-resources.md](./references/archetypes-and-resources.md) · [spec-schema.json](./references/spec-schema.json) · [prompt-templates.md](./references/prompt-templates.md) · [source-evidence.md](./references/source-evidence.md) · [iteration-playbooks.md](../ml-result-iteration/references/iteration-playbooks.md)

## Scripts & Parallel Subagent Fleet Protocol

Resolve `<PLUGIN_ROOT>` as the **absolute path two directories above this file** (`../../` from `SKILL.md`; fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, and single-line commands.

**Four Read-Only Subagent Roles (Launch Independent Calls IN PARALLEL in One Turn; Never Reuse Across Stages):**
1. **`ml-frontier-scout`** (`<PLUGIN_ROOT>/agents/ml-frontier-scout.md` — Read-Only + Web): Multi-era `FIELD_EVOLUTION_HISTORIAN`, unanchored retrieval lenses, 2–3 source full-text digests, broad cross-disciplinary concept bridges, scoop + historical dead-end hunts, live execution grounding.
2. **`ml-basin-ideator`** (`<PLUGIN_ROOT>/agents/ml-basin-ideator.md` — Isolated Read-Only): **Method-blinded** `TRAJECTORY_EXTRAPOLATION` & `PARADIGM_SHIFT` ideators (reading ONLY stripped `field_model.md` + diverse donor concepts, blind to recent-paper method recipes) plus isolated single-basin/bridge/inversion/mundane ideators with zero sibling visibility (honest `ABSTAIN` allowed).
3. **`ml-devils-advocate`** (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md` — 2–4 Parallel Single-Mission Panel): Orthogonal lenses (`CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT`, `RESOURCE_AND_STATS`) enforcing 5-paper-mashup, Bitter-Lesson, and historical dead-end kills on neutral raw files ONLY.
4. **`ml-sac-reviewer`** (`<PLUGIN_ROOT>/agents/ml-sac-reviewer.md` — 2-Chair Unanimous Panel): Chair A (5-Year Trajectory Durability, Novelty, Distillation & Anti-Mashup) + Chair B (Empirical Wedge, Baselines, Stats & Budget); **stricter verdict governs** (`unanimous_contender: true` required).

- **Claude Code:** Call `Agent` in parallel targeting `empirical-ml-research:<role>`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and call `invoke_subagent` in parallel in the same turn—use `TypeName="self"` with an explicit **read-only + web-only mandate (forbid file edits, shell execution, and `.env` access)** for `ml-frontier-scout` (which requires web search and URL fetching; `research` has no network access), and `TypeName="research"` (explicitly instructing it NOT to invoke `search_web` or shell tools) for offline `ml-basin-ideator`, `ml-devils-advocate`, and `ml-sac-reviewer`. *(If subagents are unavailable, tell the user plainly rather than simulating diversity in one thread.)*

## Entry Router

| Starting State | Jump To |
| :--- | :--- |
| Broad `interest_areas` + `user_resources` only | **Stage 1** (Intake & Longitudinal Multi-Lens Harvest) |
| Harvested `lit_wide_scan.json` | **Stage 2** (Longitudinal `field_model.md`, `emergent_basins.md` & Cross-Field Concepts) |
| Grounded `field_model.md` + donor invariants | **Stage 3** (Method-Blinded Trajectory, Paradigm-Shift & Isolated Ideation → `candidates.json`) |
| 2–4 surviving candidates | **Stage 4** (Reality/Dead-End Anvil, Draft `spec.json`, Live Grounding, DA/SAC Panels & Validate) |
| Recent-paper mashup, niche, or rejected batch | **Drift Recovery** (Parallel DA Autopsy & Method-Blinded Paradigm/Trajectory Jumps) |

## 4-Stage Pipeline (+ On-Demand Recovery)

Execute one stage at a time and pause for human steering.

### Stage 1 — Intake & Longitudinal Unanchored Multi-Lens Harvest (Zero Pre-Baked Basins)
1. **Ground-Truth Intake (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` requires `workshop_justification`), `model_access` (`black-box` | `open-weights` | `hybrid`), and `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `timeline_days`). State bluntly which scales/interventions are dead-on-arrival on `user_resources` without inventing a topic taxonomy.
2. **Initialize `hypothesis_ledger.md` & `field_model.md`:** Record ground-truth context, empty Atomic Assumption Tracker, Budget Ledger (`$0/0h` spent), `field_model.md` `[PENDING STAGE-2 LONGITUDINAL RECONSTRUCTION]`, Emergent Basins `[PENDING STAGE-2 CORPUS CLUSTERING]`, empty Abandoned Basins & Concept Primitives, Literature/Grey-Lit Registry, and Subagent/Audit logs.
3. **Launch Parallel `ml-frontier-scout`s (`FIELD_EVOLUTION_HISTORIAN` + `EXPLORATORY_LENS_SCOUT`):** Strip `interest_areas` into domain-neutral `concept_primitive` + `target_assumption` probes and dispatch scouts strictly by **evidence lens** (never pre-invented topic basins!):
   - **`probe:trajectory` (`FIELD_EVOLUTION_HISTORIAN` — Mandatory):** Multi-era landmark paradigm shifts, classic failures/abandoned approaches, scaling retrospectives, and Bitter-Lesson post-mortems spanning `>=4` years.
   - **Current Frontier & Critique Lenses:** `probe:landscape` (surveys/anchors), `probe:bleeding_edge` (0–1 yr preprints/Orals), `probe:critique` (failures/negative results), `probe:synonym` (cross-community synonyms), `probe:reports_blogs` (domain-active lab reports/system cards/blogs), `probe:openreview_repos` (OpenReview/review forums & GitHub/benchmark issues), plus dynamic `seed:<user_phrase>` scouts per distinct interest phrase.
4. **Harvest Multi-Era Corpus Unchained (Target 40–80 Papers + 10–20 Grey-Lit, `era_span >= 4` yrs, `foundational >= 2`):** Merge scout outputs into `queries.json` + `grey_lit.json` and run (omit `--arxiv-cats` unless homonym noise requires filtering):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, output the exact queries, log user-supplied sources into `lit_wide_scan.json`, and run `python "<PLUGIN_ROOT>/scripts/lit_harvest.py" audit-corpus --input lit_wide_scan.json --mode wide_scan --markdown-out lit_wide_scan.md`.)*

### Stage 2 — Longitudinal `field_model.md`, `emergent_basins.md` & Cross-Disciplinary Concepts
1. **Bottom-Up Emergent Basins + Historical Lineage:** Fix any Stage-1 diversity/era-span warning, then cluster `lit_wide_scan.md` bottom-up around observed causal levers, citation neighborhoods, and Pro-vs-Critique clashes—noting **which earlier paradigm bottleneck spawned each basin and what crutch it carries**. Let basin names and count emerge from the data (no preset menu). Tag `"emergent_basins": [...]` in `lit_clustered.json` (`>=70%` corpus coverage, multi-label allowed) and verify `< 0.7` Jaccard overlap:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" audit-corpus --input lit_clustered.json --mode emergent_basins
   ```
2. **Parallel Full-Text Digest Funnel (`FULL_TEXT_DIGEST_READER`) → Physically Split `field_model.md` & `emergent_basins.md`:** Select the highest-signal **multi-era** sources (foundational classics + scaling retrospectives + `>=4` critiques + top blogs/reports/OpenReview/repos). Spawn **1 parallel scout per 2–3 assigned sources** (typically 5–8+ scouts) into **`full_text_digests.md`** (`>=8` full texts on `main_spotlight_oral`, `>=4` on `workshop_oral`). Enforce the **Grey-Lit Epistemic Guard**, set `grounding_mode`, and write **two physically separate files** to guarantee the Stage-3 method-blinded firewall:
   - **`field_model.md` *(Stripped 4-Layer Conceptual Model — ZERO Recent-Paper Method Names, Citations, or Baselines)*:**
     - **Layer 1 — Core Problem Physics:** What fundamental mathematical, computational, or physical object the field is *actually* solving (stripped of ALL method names) and its known invariants/trade-offs.
     - **Layer 2 — Paradigm Arc (`Era 1 → Era 2 → Present`):** What wall broke each past paradigm, what temporary crutch replaced it, and what is visibly saturating or cracking now.
     - **Layer 3 — Scale & Bitter-Lesson Survival Ledger:** Which complex heuristics/inductive biases died under 10× compute/data shifts vs. which simple general principles compounded across generations.
     - **Layer 4 — Unspoken Era-1 Axioms:** Bedrock assumptions inherited so early that the latest 5–20 papers take them for granted without ever stating or questioning them.
   - **`emergent_basins.md` *(Corpus-Grounded Map — Withheld from Method-Blinded Ideators)*:**
     - `| Emergent Basin | Era Lineage & Crutch | Key Citations & Grey-Lit | Atomic Assumptions | Active Contradictions | Strongest Baseline & Budgets |`
   Update `hypothesis_ledger.md` and **pause for human steering on `field_model.md` + `emergent_basins.md`** before cross-disciplinary concept discovery.
3. **First-Principles & Trajectory Filtering (5 Spotlight/Oral Filters — Main & Workshop):** From `field_model.md` and `emergent_basins.md`, decompose candidate structural bottlenecks and unspoken Era-1 axioms into atomic assumptions (`invariant | verified | untested_linchpin | fragile_convention | unspoken_era_axiom`; confirm zero `invariant`/`verified` premises were falsified) and keep only deep conceptual tensions **collectively spanning `>=2` emergent basins** that pass: (a) `<=12`-word distilled title / `<=20`-word pitch, (b) **2×2 Hindsight-Obvious**, (c) **Anti-Patchwork**, (d) **High-Stakes**, and (e) **5-Year Trajectory Durability** (`natural_progression` | `paradigm_shift` | `foundational_diagnostic` — zero recent-paper mashups!).
4. **Unconstrained Cross-Disciplinary Concept Discovery:** Strip **Core Problem Physics** and surviving `unspoken_era_axiom` / `untested_linchpin` primitives to pure domain-free mathematical/physical/systems concepts, run unchained cross-field probes (`python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --sources openalex --query "bridge:probe::<concept_primitive>" --per-query 10 --mode bridge --output bridge_probe.json --markdown-out bridge_probe.md` or 1–2 web scouts, zero category filter) to discover which completely unrelated disciplines solve the isomorphic problem, then spawn **1 `BRIDGE_DONOR_SCOUT` per discovered field** + **1–2 grey-lit reality scouts** (`BASIN_GREY_LIT_SCOUT`) for **deep conceptual reformulation** (not narrow gap-patching):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file bridge_queries.json --extra-sources bridge_grey_lit.json --per-query 6 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md
   ```
   *(Omit `--extra-sources` only if 0 grey-lit hits; if offline, log user-supplied donor sources and run `audit-corpus --input lit_bridges.json --mode bridge --markdown-out lit_bridges.md`. Optional: suggest one 50–200 example discovery probe on a logged discovery split before Stage 3.)*

### Stage 3 — Method-Blinded Trajectory, Paradigm-Shift & Isolated Ideation (`candidates.json`)
1. **Method-Blinded + Isolated Parallel Fan-Out (`ml-basin-ideator`, Zero Sibling Visibility):** Launch in parallel in one turn across two complementary tracks:
   - **Method-Blinded First-Principles Track *(CRITICAL Anti-Mashup Firewall)*:** Pass **ONLY `field_model.md` (stripped Layers 1–4) + verified donor-field invariants + `user_resources` — explicitly WITHHOLDING `emergent_basins.md`, `full_text_digests.md`, `lit_*.md`, and recent-paper method recipes** so ideators *cannot* combine 5 latest papers:
     - **1–2 `TRAJECTORY_EXTRAPOLATION_SYNTHESIS`** (`evolutionary_role: "natural_progression"`): Derive the inevitable next structural bottleneck or delete an obsolete Era-1/Era-2 crutch completely.
     - **1–2 `PARADIGM_SHIFT_SYNTHESIS`** (`evolutionary_role: "paradigm_shift"`): Invert an `unspoken_era_axiom` using first principles and a deep structural isomorphism from a distant field.
   - **Corpus-Grounded Isolated Track:** **1 `ORTHOGONAL_BASIN_SYNTHESIS`** per surviving emergent basin (receiving `field_model.md` + ONLY its basin slice of `emergent_basins.md` / `full_text_digests.md`), **1 `CROSS_DOMAIN_BRIDGE_SYNTHESIS`** per verified donor bridge (zero decorative analogies), optional **1 `CONSENSUS_INVERSION_SYNTHESIS`** (`foundational_diagnostic`), and **1 `MUNDANE_CONFOUNDER_DESIGNER`** (`is_mundane_baseline: true` + simplest 5-line baseline).
   Allow honest `ABSTAIN`—never pad abstentions with weak fillers.
2. **Assemble, Validate `candidates.json` & Pause for Human Selection:** Keep `2–4` surviving non-mundane candidates **collectively spanning `>=2` emergent basins** (including `>=1` `natural_progression` or `paradigm_shift` from the method-blinded track!) + `>=1` mundane baseline. Every candidate MUST state `evolutionary_role`, `era_axiom_or_bottleneck`, atomic `first_principles_assumptions` (`untested_linchpin` / `unspoken_era_axiom` / `fragile_convention` — never `%` restatements of `H1`), and `{up, down, flat}` predictions (within-basin + mundane discrimination on multi-basin `candidates.json`, escalating to all-pairs `>=2` shared tests in Stage 4 `spec.json`). Validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input candidates.json
   ```
   **Do not force a winner**—present competing conceptual hypotheses neutrally and pause for human selection (or trigger **Drift Recovery** on any mashup/basin-collapse warning, user steering, or Stage-4 rejection).

### Stage 4 — Reality & Dead-End Anvil, Pre-DA Grounding, Anti-Mashup DA/SAC & Lock
1. **Reality, Scoop & Historical Dead-End Anvil (3–5 `SCOOP_AND_BASELINE_SCOUT`s):** Now stress-test the conceptually derived hypothesis against the real literature & grey-lit anvil in parallel across: (a) brand-free + inverse academic queries (`scoop_queries.json`), (b) **historical dead-end checks** (*was this "revolutionary" concept already tried and killed 5–10 years ago under a different name?* — mark historical dead-end entries in `scoop_queries.json` with `"since_year": null` or axis `scoop:dead_end` / `probe:trajectory`, which automatically bypasses global `--since-year` in the same run!), (c) recent lab blogs/reports/system cards, (d) OpenReview/review-forum threads, and (e) GitHub repos & simplest 5-line baselines (`scoop_grey_lit.json`). Run (omitting `--sort` so APIs rank by relevance while output sorts by recency; replace `<YYYY-1>` with `current_year - 1`; omit `--extra-sources` only if 0 grey-lit hits):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
   *(Never set `scoop_check_done: true` from recalled memory: if offline, output exact queries, log user-supplied scoop/dead-end hits into `lit_scoop_check.json`, run `audit-corpus --input lit_scoop_check.json --mode scoop_check --markdown-out lit_scoop_check.md` before setting `scoop_check_done: true`, and tag unverified gaps `[UNVERIFIED — CHECK MANUALLY]`.)* Spawn 1–2 `FULL_TEXT_DIGEST_READER`s on the top 2–3 closest scoop/historical-precedent hits.
2. **Draft Full `spec.json` & Verify Live Grounding BEFORE DA & SAC:**
   - **4.2a Draft `spec.json`:** Conform 1:1 to [spec-schema.json](./references/spec-schema.json), including **`field_evolution_audit`** (`core_problem_physics`, `paradigm_arc`, `bitter_lesson_survivors`, `unspoken_era1_axioms`, `method_blinded_ideation_used`), `evolutionary_role`, `era_axiom_or_bottleneck`, Stage A (`<=10–15%` budget, `1.3x` retry buffer) as the cleanest empirical wedge testing the deep conceptual claim within `Stage A + Stage B <= user_resources`, simplest 5-line baseline in `conditions` alongside `strongest_baseline`, `target_assumption_ids` (`untested_linchpin` / `fragile_convention` / `unspoken_era_axiom`), disjoint `evaluation_split_id`, `stage_b_spotlight_plan`, and `lit_review_audit`.
   - **4.2b Live Execution Grounding (`EXECUTION_GROUNDING_VERIFIER`):** Spawn **1–2 scouts BEFORE DA & SAC** to confirm live dataset splits/column schemas, baseline repo commits, pinned API snapshots, and current API pricing—patching any phantom split/column or stale price in `spec.json` before adversarial review.
3. **Parallel 3–4 Single-Mission DA Panel (`PRE_RUN_RED_TEAM`):** Pass ONLY neutral grounded raw files (`spec.json`, `field_model.md`, `emergent_basins.md`, `hypothesis_ledger.md`, `lit_wide_scan.json`/`md`, `lit_bridges.md`, `full_text_digests.md`, `lit_scoop_check.json`/`md`) across `CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT` (incl. historical dead-ends), `ASSUMPTION_AND_HINDSIGHT` (incl. **5-Paper Mashup & Bitter-Lesson Kill Test**), and `RESOURCE_AND_STATS` *(for a 3-DA panel, fold `RESOURCE_AND_STATS` into DA 1; spawn all 4 whenever GPU/API/seed math is nontrivial)*. Fix any confirmed flaw or missing scoop/dead-end query (re-running fresh DAs on modified sections) before Stage 4.4.
4. **Parallel 2-Chair Unanimous SAC Gate (`ml-sac-reviewer`):** Pass grounded raw artifacts + ALL DA reports to Chair A (5-Year Trajectory Durability, Novelty, Distillation & Anti-Mashup) and Chair B (Empirical Wedge, 5-Line Baselines, Stats & Resources) in parallel. **Stricter verdict governs:**
   - **Both `CONTENDER — READY TO TEST`** (`unanimous_contender: true`) → proceed to Stage 4.5.
   - **Either `REVISE SPECIFIC FLAW`** → fix and re-run a fresh 2-chair SAC check.
   - **Either `POSTER-CEILING`** → elevate/simplify from `field_model.md` first principles (or jump) and re-run fresh DA + SAC panels.
   - **Either `REJECT` / `NICHE-LOCAL-MINIMUM`** → retire basin + `concept_primitive` in ledger and run **Drift Recovery** (or stop cleanly). Pushback requires BOTH a fresh 2-DA `PUSHBACK_STRESS_TEST` panel AND fresh 2-chair SAC confirmation.
   - **Post-SAC Invalidation Rule:** Any substantive edit to datasets, baselines, controls, seeds, splits, or budgets after SAC approval invalidates clearance and requires a fresh DA + 2-chair SAC pass.
5. **Validate & Lock `spec.json`:** Record `devils_advocate_audit`, `sac_review_audit`, and accurate `subagent_coverage_audit` in `spec.json`, then validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
   ```
   Resolve all `[ERROR]`s and inspect/address every `[WARN]`, update `field_model.md` and `hypothesis_ledger.md`, and hand `spec.json` to the researcher. Switch to **`ml-result-iteration`** when raw results return.

### On-Demand Drift / Mashup Recovery
1. Spawn **2–3 parallel `ml-devils-advocate` (`DRIFT_AUTOPSY`)** on neutral raw artifacts (`field_model.md`, `emergent_basins.md`, `candidates.json`, `hypothesis_ledger.md`, `lit_wide_scan.json`/`md`) to expose whether the batch collapsed into **recent-paper recombination**, **Bitter-Lesson fragility**, or an **inherited Era-1 hidden assumption (`A_hidden`)**.
2. Retire the dead basin (`abandoned_basins`) AND dead `concept_primitive` (`abandoned_concept_primitives`) in `hypothesis_ledger.md`, and revise `field_model.md` to expose the newly uncovered Era-1 axiom or trajectory bottleneck.
3. Spawn parallel jump scouts on untouched emergent basins / historical trajectories / distant concepts + grey-lit (`lit_harvest.py search --queries-file jump_queries.json --extra-sources jump_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_jump.json --markdown-out lit_jump.md`; omit `--extra-sources` only if 0 grey-lit hits) and launch **method-blinded** + isolated `ml-basin-ideator`s (`PARADIGM_SHIFT_SYNTHESIS`, `TRAJECTORY_EXTRAPOLATION_SYNTHESIS`, `CONSENSUS_INVERSION_SYNTHESIS`, untouched `ORTHOGONAL_BASIN_SYNTHESIS`, `CROSS_DOMAIN_BRIDGE_SYNTHESIS`, + `MUNDANE_CONFOUNDER_DESIGNER`). Assemble surviving jumps into `candidates.json` and re-enter **Stage 4**.
4. **Honesty Gate:** If nothing clears the bar, emit **`NO SPOTLIGHT-CALIBER HYPOTHESIS YET`** (or **`NO WORKSHOP-ORAL HYPOTHESIS YET`**) and stop cleanly.
