---
name: ml-spotlight-hypothesis
description: >-
  Brutally honest, anti-drift hypothesis engine for NeurIPS, ICLR, or ICML
  Main-Track Spotlight/Oral empirical ML and AI-agent research (or explicit
  Workshop Orals strictly for workshop tracks). Starts from broad interest areas
  and ground-truth resources with zero pre-baked basin taxonomies, deploying
  dynamic parallel read-only subagents at every stage across papers, blogs, lab
  reports, OpenReview critiques, and repos to produce a validated spec.json.
---

# Anti-Drift Spotlight & Oral Hypothesis Engine

Start from **broad interest areas** and **ground-truth resources** only (no initial hypothesis, no initial code). Treat stated GPUs/VRAM, GPU-hours, disk GB, API keys/USD caps, and timeline as ground truth—**never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**. Stop at a validated `spec.json` ready for the researcher to execute.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Brutal honesty & no pushback drift:** Critique substance plainly; say **"Kill this now"** for done, obvious, baroque, niche, poster-ceiling, or infeasible ideas. Never reverse a rejection unless new evidence, a verified distinction, or a redesign clears fresh parallel DA + SAC panels.
- **100% dynamic bottom-up discovery:** Never invent basin buckets or pull from static domain lists before reading. Harvest unanchored first (`probe:*`, `seed:*`), discover emergent basins bottom-up (`--mode emergent_basins`, `< 0.7` Jaccard), and discover cross-domain donor fields via unchained concept-primitive probes.
- **First-principles & 2×2 hindsight bar:** Decompose debates, gaps, and hypotheses into `2–5` atomic `first_principles_assumptions` (`invariant | verified | untested_linchpin | fragile_convention` + `if_false`), distill `distilled_title <= 12` plain words, and shrink only *apparatus*—never *question importance*—within `Stage A + Stage B <= user_resources`. Default to `main_spotlight_oral` (`workshop_oral` strictly for explicit workshops with `workshop_justification`). Require ideas **surprising ex ante yet inevitable in hindsight** (*"of course!"*).
- **Papers + grey-lit in every stage:** Weave papers with domain-active blogs, lab reports/system cards, OpenReview critiques, and public repos (`--extra-sources`). Never mark unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`.

**References:** [archetypes-and-resources.md](./references/archetypes-and-resources.md) · [spec-schema.json](./references/spec-schema.json) · [prompt-templates.md](./references/prompt-templates.md) · [source-evidence.md](./references/source-evidence.md) · [iteration-playbooks.md](../ml-result-iteration/references/iteration-playbooks.md)

## Scripts & Parallel Subagent Fleet Protocol

Resolve `<PLUGIN_ROOT>` as the **absolute path two directories above this file** (`../../` from `SKILL.md`; fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, and single-line commands.

**Four Read-Only Subagent Roles (Launch Independent Calls IN PARALLEL in One Turn; Never Reuse Across Stages):**
1. **`ml-frontier-scout`** (`<PLUGIN_ROOT>/agents/ml-frontier-scout.md` — Read-Only + Web): Unanchored retrieval lenses, 2–3 source full-text digests, dynamic donor-field bridges, scoop/baseline hunts, live execution grounding.
2. **`ml-basin-ideator`** (`<PLUGIN_ROOT>/agents/ml-basin-ideator.md` — Isolated Read-Only): Single-basin/bridge/mundane ideation with zero sibling visibility (honest `ABSTAIN` allowed).
3. **`ml-devils-advocate`** (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md` — 2–4 Parallel Single-Mission Panel): Orthogonal lenses (`CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT`, `RESOURCE_AND_STATS`) on neutral raw files ONLY.
4. **`ml-sac-reviewer`** (`<PLUGIN_ROOT>/agents/ml-sac-reviewer.md` — 2-Chair Unanimous Panel): Chair A (Novelty/Distillation/Scope) + Chair B (Rigor/Baselines/Stats/Budget); **stricter verdict governs** (`unanimous_contender: true` required).

- **Claude Code:** Call `Agent` in parallel targeting `empirical-ml-research:<role>`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and call `invoke_subagent` in parallel in the same turn—use `TypeName="self"` with an explicit **read-only + web-only mandate (forbid file edits, shell execution, and `.env` access)** for `ml-frontier-scout` (since `research` has no network access), and `TypeName="research"` for offline `ml-basin-ideator`, `ml-devils-advocate`, and `ml-sac-reviewer`. *(If subagents are unavailable, tell the user plainly rather than simulating diversity in one thread.)*

## Entry Router

| Starting State | Jump To |
| :--- | :--- |
| Broad `interest_areas` + `user_resources` only | **Stage 1** (Intake & Unanchored Multi-Lens Harvest) |
| Harvested `lit_wide_scan.json` | **Stage 2** (Bottom-Up Emergent Basins, Digests & Dynamic Bridges) |
| Grounded `frontier_map.md` + gaps | **Stage 3** (Strictly Isolated Parallel Ideation → `candidates.json`) |
| 1–3 surviving candidates | **Stage 4** (Scoop-Check, Draft `spec.json`, Live Grounding, DA/SAC Panels & Validate) |
| Niche, variation-locked, or rejected batch | **Drift Recovery** (Parallel DA Autopsy & Dynamic Escape Jumps) |

## 4-Stage Pipeline (+ On-Demand Recovery)

Execute one stage at a time and pause for human steering.

### Stage 1 — Intake & Unanchored Multi-Lens Harvest (Zero Pre-Baked Basins)
1. **Ground-Truth Intake (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` requires `workshop_justification`), `model_access` (`black-box` | `open-weights` | `hybrid`), and `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `timeline_days`). State bluntly which scales/interventions are dead-on-arrival on `user_resources` without inventing a topic taxonomy.
2. **Initialize `hypothesis_ledger.md`:** Record ground-truth context, empty Atomic Assumption Tracker, Budget Ledger (`$0/0h` spent), Emergent Basins `[PENDING STAGE-2 CORPUS CLUSTERING]`, empty Abandoned Basins & Concept Primitives, Literature/Grey-Lit Registry, and Subagent/Audit logs.
3. **Launch Parallel `ml-frontier-scout`s (`EXPLORATORY_LENS_SCOUT`):** Strip `interest_areas` into domain-neutral `concept_primitive` + `target_assumption` probes and dispatch scouts strictly by **evidence lens** (never pre-invented topic basins!): `probe:landscape` (surveys/anchors), `probe:bleeding_edge` (0–1 yr preprints/Orals), `probe:critique` (failures/negative results), `probe:synonym` (cross-community synonyms), `probe:reports_blogs` (domain-active lab reports/system cards/blogs), `probe:openreview_repos` (OpenReview/review forums & GitHub/benchmark issues), plus dynamic `seed:<user_phrase>` scouts per distinct interest phrase.
4. **Harvest Unchained (Target 40–80 Papers + 10–20 Grey-Lit):** Merge scout outputs into `queries.json` + `grey_lit.json` and run (omit `--arxiv-cats` unless homonym noise requires filtering):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, output the exact queries, log user-supplied sources into `lit_wide_scan.json`, and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan`.)*

### Stage 2 — Bottom-Up Emergent Basins, Parallel Digests & Dynamic Bridges
1. **Bottom-Up Basin Discovery (Strictly From the Corpus):** Fix any Stage-1 diversity warning, then cluster `lit_wide_scan.md` bottom-up around observed causal levers, citation neighborhoods, and Pro-vs-Critique clashes. Let **basin names and count emerge from the data** (no preset menu, no fixed count). Tag `"emergent_basins": [...]` in `lit_clustered.json` (allow multi-label tags when a source spans multiple levers, covering `>=70%` of the corpus) and verify `< 0.7` Jaccard overlap:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" audit-corpus --input lit_clustered.json --mode emergent_basins
   ```
2. **Parallel Full-Text Digest Funnel (`FULL_TEXT_DIGEST_READER`):** Select the highest-signal sources across emergent debates (`>=4` critiques + top blogs/reports/OpenReview/repos). Spawn **1 parallel scout per 2–3 assigned sources** (typically 5–8+ scouts) to read full tables, appendices, post-mortems, and rebuttals into **`full_text_digests.md`** (`>=8` full texts on `main_spotlight_oral`, `>=4` on `workshop_oral`). Apply the **Grey-Lit Epistemic Guard** (never mark unverified blog claims `verified`), set `grounding_mode` (`full_text` vs. `abstract_only`), save **`frontier_map.md`** (`| Emergent Basin | Key Citations & Grey-Lit | Atomic Assumptions | Active Contradictions | Strongest Baseline & Budgets |`), update `hypothesis_ledger.md`, and **pause for human steering** before running donor bridges.
3. **First-Principles Gap Filtering (4 Spotlight/Oral Filters — Main & Workshop):** From `frontier_map.md`, decompose candidate gaps into atomic assumptions (confirming zero `invariant`/`verified` premises were already falsified) and keep only gaps **collectively spanning `>=2` emergent basins** that pass: (a) `<=12`-word distilled title / `<=20`-word pitch, (b) **2×2 Hindsight-Obvious** (surprising ex ante, natural in hindsight), (c) **Anti-Patchwork** (no local remixes/4-adjective stacks), and (d) **High-Stakes** practitioner impact.
4. **Dynamic Unchained Donor-Field Bridges & Grey-Lit Check:** Strip each surviving `untested_linchpin` to a domain-free `concept_primitive`, run an unchained cross-field probe (`python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --sources openalex --query "bridge:probe::<concept_primitive>" --per-query 10` or 1–2 web scouts, zero category filter) to discover which unrelated disciplines publish on it, then spawn **1 `BRIDGE_DONOR_SCOUT` per discovered field** + **1–2 grey-lit reality scouts** (`BASIN_GREY_LIT_SCOUT`), harvesting via:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file bridge_queries.json --extra-sources bridge_grey_lit.json --per-query 6 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md
   ```
   *(Omit `--extra-sources` only if 0 grey-lit hits. Optional: suggest one 50–200 example discovery probe on a logged discovery split before Stage 3.)*

### Stage 3 — Strictly Isolated Parallel Ideation (`candidates.json`)
1. **Dynamic Isolated Fan-Out (`ml-basin-ideator`, Zero Sibling Visibility):** Spawn in parallel in one turn: **1 `ORTHOGONAL_BASIN_SYNTHESIS` per surviving corpus-emergent basin** (receiving only its basin slice), **1 `CROSS_DOMAIN_BRIDGE_SYNTHESIS` per verified Stage-2 donor bridge** (only if genuine; zero decorative analogies), optional **1 `CONSENSUS_INVERSION_SYNTHESIS`** if a widely repeated `fragile_convention` exists, and **1 `MUNDANE_CONFOUNDER_DESIGNER`** (`is_mundane_baseline: true` + simplest 5-line baseline). Allow honest `ABSTAIN`—never pad abstentions with weak fillers.
2. **Assemble, Validate `candidates.json` & Pause for Human Selection:** Keep `2–4` surviving non-mundane candidates **collectively spanning `>=2` emergent basins** + `>=1` mundane baseline with distinct `{up, down, flat}` predictions (`untested_linchpin` must be an atomic causal premise, never a `%` restatement of `H1`; `fragile_convention` states the inherited default; within-basin + mundane Same-Test discrimination on multi-basin `candidates.json`, escalating to all-pairs `>=2` shared tests in Stage 4 `spec.json`). Validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input candidates.json
   ```
   **Do not force a winner**—present competing candidates neutrally and pause for human selection (or trigger **Drift Recovery** on any basin-collapse/patchwork warning, user steering, or Stage-4 rejection).

### Stage 4 — Scoop-Check, Draft `spec.json`, Live Grounding, Parallel DA/SAC Panels & Lock
1. **Parallel Scoop & Baseline Check (3–5 `SCOOP_AND_BASELINE_SCOUT`s):** Sweep in parallel across (a) brand-free domain-neutral + inverse academic queries (`scoop_queries.json`), (b) recent lab blogs/reports/system cards, (c) OpenReview/review-forum submissions & rebuttals, and (d) GitHub repos & simplest 5-line baselines (`scoop_grey_lit.json`). Run (omitting `--sort` so APIs rank by relevance while output sorts by recency; replace `<YYYY-1>` with `current_year - 1`; omit `--extra-sources` only if 0 grey-lit hits):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
   *(Never set `scoop_check_done: true` from recalled memory: if offline, output exact queries, log user-supplied hits via `audit-corpus --mode scoop_check`, and tag unverified checks `[UNVERIFIED — CHECK MANUALLY]`.)* Spawn 1–2 `FULL_TEXT_DIGEST_READER`s on the top 2–3 closest scoop hits.
2. **Draft Full `spec.json` & Verify Live Grounding BEFORE DA & SAC:**
   - **4.2a Draft `spec.json`:** Conform 1:1 to [spec-schema.json](./references/spec-schema.json) (including `first_experiment` Stage A `<=10–15%` budget with `1.3x` retry buffer, `Stage A + Stage B <= user_resources`, simplest 5-line unsexy baseline in `conditions` alongside `strongest_baseline`, `target_assumption_ids` bound to `untested_linchpin`/`fragile_convention` IDs, disjoint `evaluation_split_id`, `stage_b_spotlight_plan` for `main_spotlight_oral`, and `lit_review_audit`).
   - **4.2b Live Execution Grounding (`EXECUTION_GROUNDING_VERIFIER`):** Spawn **1–2 scouts BEFORE DA & SAC** to confirm live dataset splits/column schemas, baseline repo commits, pinned API snapshots, and current API pricing—patching any phantom split/column or stale price in `spec.json` before adversarial review.
3. **Parallel 3–4 Single-Mission DA Panel (`PRE_RUN_RED_TEAM`):** Pass ONLY neutral raw files (`spec.json`, `hypothesis_ledger.md`, `lit_wide_scan.md`, `lit_bridges.md`, `full_text_digests.md`, `frontier_map.md`, `lit_scoop_check.json`/`md`) across `CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT`, and `RESOURCE_AND_STATS`. Fix any confirmed confounder or run missing scoop queries caught by DAs (re-running fresh DAs on modified sections) before Stage 4.4.
4. **Parallel 2-Chair Unanimous SAC Gate (`ml-sac-reviewer`):** Pass grounded raw artifacts + ALL DA reports to Chair A and Chair B in parallel. **Stricter verdict governs:**
   - **Both `CONTENDER — READY TO TEST`** (`unanimous_contender: true`) → proceed to Stage 4.5.
   - **Either `REVISE SPECIFIC FLAW`** → fix and re-run a fresh 2-chair SAC check.
   - **Either `POSTER-CEILING`** → elevate/simplify from first principles (or jump) and re-run fresh DA + SAC panels.
   - **Either `REJECT` / `NICHE-LOCAL-MINIMUM`** → retire basin + `concept_primitive` in ledger and run **Drift Recovery** (or stop cleanly). Pushback requires BOTH a fresh 2-DA `PUSHBACK_STRESS_TEST` panel AND fresh 2-chair SAC confirmation.
   - **Post-SAC Invalidation Rule:** Any substantive edit to datasets, baselines, controls, seeds, splits, or budgets after SAC approval invalidates clearance and requires a fresh DA + 2-chair SAC pass.
5. **Validate & Lock `spec.json`:** Record `devils_advocate_audit`, `sac_review_audit`, and accurate `subagent_coverage_audit` in `spec.json`, then validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
   ```
   Resolve all `[ERROR]`s and inspect/address every `[WARN]`, update `hypothesis_ledger.md`, and hand `spec.json` to the researcher. Switch to **`ml-result-iteration`** when raw results return.

### On-Demand Drift / Rejection Recovery
1. Spawn **2–3 parallel `ml-devils-advocate` (`DRIFT_AUTOPSY`)** on neutral raw artifacts to expose shared `A_hidden`, pre-baked taxonomy bias, or 5-line baseline kills.
2. Retire the dead basin (`abandoned_basins`) AND dead `concept_primitive` (`abandoned_concept_primitives`) in `hypothesis_ledger.md`.
3. Spawn parallel jump scouts on untouched corpus-emergent basins (or fresh unanchored lenses if exhausted) + grey-lit (`lit_harvest.py search --queries-file jump_queries.json --extra-sources jump_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_jump.json --markdown-out lit_jump.md`; omit `--extra-sources` only if 0 grey-lit hits) and parallel isolated `ml-basin-ideator`s (`CONSENSUS_INVERSION_SYNTHESIS`, untouched `ORTHOGONAL_BASIN_SYNTHESIS`, `CROSS_DOMAIN_BRIDGE_SYNTHESIS`, + `MUNDANE_CONFOUNDER_DESIGNER`). Assemble surviving jumps into `candidates.json` and re-enter **Stage 4** (scoop-check → draft `spec.json` → live grounding → DA → unanimous SAC → validate).
4. **Honesty Gate:** If nothing clears the bar, emit **`NO SPOTLIGHT-CALIBER HYPOTHESIS YET`** (or **`NO WORKSHOP-ORAL HYPOTHESIS YET`**) and stop cleanly.
