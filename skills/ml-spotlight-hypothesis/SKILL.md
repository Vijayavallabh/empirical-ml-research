---
name: ml-spotlight-hypothesis
description: >-
  High-parallelism, brutally honest empirical ML & AI-agent hypothesis engine
  (v6.1.0) for NeurIPS, ICLR, or ICML Spotlight/Oral research (and opt-in
  Workshop Orals). Features a dedicated ml-taste-curator that forensically
  dissects Spotlight/Oral/high-citation papers to build scientific taste
  intuition, Compute-Moat routing, Grand Objectives tracking, Wave-1.5 Taboo-
  List ideation, a 2-Round Adversarial Mutation Tournament (4 web-armed DAs +
  ml-theory-auditor on 2-3 finalists), exact noncentral-t Power/MDE, 5-10%
  Scale-Transfer Bridge probes, and a side-by-side Human Decision Gate.
---

# Empirical ML Spotlight Hypothesis Engine (v6.1.0)

Treat user-stated GPUs/VRAM, GPU-hours, disk GB, API keys/USD caps, and timeline as ground truth—**never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**. Stop at a validated `spec.json` approved at the **Human Decision Gate**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Forensic Scientific Taste (`ml-taste-curator`) + Analytical Theory Audit:** Spawn dedicated **`ml-taste-curator`** (standalone or at Stage 1/Mode B) to dissect verified Spotlight/Oral/Best-Paper/high-citation papers + OpenReview meta-reviews + Poster anti-patterns into **`taste_brief.md`** (Section A forensic exemplars for human/basin/DA; Section B citation-free taste laws pasted into `problem_brief_blinded.md` with zero method leakage!). Compress every candidate into a **4-Line Oral Poster Card** (`<=8`w `distilled_title`, `<=65`w `whiteboard_explanation`, 1 `killer_figure_sketch`, `why_hard_despite_simplicity`), and pair **4 web-armed `ml-devils-advocate` lenses** with **`ml-theory-auditor`** (2-variable toy-model math check).
- **Taboo-List Wave 1.5 + 2-Round Adversarial Mutation Tournament:** Break LLM mode collapse by banning all Wave-1 concepts in a **Wave-1.5 Taboo-List Swarm**, then battle-testing **2–3 mutually distinct finalists** in parallel through DA + Theory Audit + 1 Mutation/Simplification round before presenting survivors **side-by-side at ONE Human Decision Gate** (zero Stage-3 blind-pick sunk-cost bias, zero LLM-SAC veto!).
- **Compute-Moat Alignment, Grand Objectives & 5–10% Scale-Transfer Bridge:** Map `grand_objectives.historical_tried` & `active_frontier` everywhere; route ideation to problem geometries where the user's exact compute tier has an unfair structural advantage (`compute_moat_rationale`), welcome `sota_task_breakthrough` (fair parity + causal ablation) and systems/alignment wins across all **4 templates** (`paired_benchmark_ab | scaling_extrapolation | pareto_efficiency_tost | mechanistic_intervention`), and require a **5–10% `scale_transfer_bridge`** probe before large Stage-B scale jumps. Default to `main_spotlight_oral` (`workshop_oral` strictly opt-in).
- **Method-Blinding & Grey-Lit Guard:** Run `ml-blinded-ideator` (`tools: []` natively in Claude Code; strict prompt-enforced zero-tool isolation in Antigravity) on inline `problem_brief_blinded.md`. Merge papers with blogs, lab reports, OpenReview, and GitHub repos (`--extra-sources`) + **5–15 yr historical dead ends** (`since_year: null` / `*:dead_end`). Never mark unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`.
- **Exact Noncentral-$t$ Power/MDE & Proxy Validity:** Confirm exact noncentral-$t$ `estimated_power >= 80%` (`audit_results_log.py --power-check`) and Stage-A `proxy_validity_check` BEFORE DA review.

**References:** [archetypes-and-resources.md](./references/archetypes-and-resources.md) · [spec-schema.json](./references/spec-schema.json) · [prompt-templates.md](./references/prompt-templates.md) · [source-evidence.md](./references/source-evidence.md) · [iteration-playbooks.md](../ml-result-iteration/references/iteration-playbooks.md)

## Scripts & 6-Role High-Parallelism Fleet

Resolve `<PLUGIN_ROOT>` as `../../` from `SKILL.md` (fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, single-line commands.

1. **`ml-frontier-scout`** (`<PLUGIN_ROOT>/agents/ml-frontier-scout.md` — Read-Only + Web): 1 slice per scout (Grand Objectives historian, lens scouts, 1–2 source full-text readers, optional donor scouts, specialized scoop/dead-end/live-grounding scouts).
2. **`ml-taste-curator`** (`<PLUGIN_ROOT>/agents/ml-taste-curator.md` — **Read-Only + Web Scientific Taste Curator**): Forensically dissects NeurIPS/ICLR/ICML Spotlight, Oral, Best Paper, and seminal high-citation papers (+ OpenReview meta-reviews & Poster anti-patterns) across 7 Taste Anatomy axes into `taste_brief.md` (Section A case studies + Section B citation-free taste laws). Usable both at Stage 1/Mode B AND standalone (`STANDALONE_TASTE_COACH`).
3. **`ml-blinded-ideator`** (`<PLUGIN_ROOT>/agents/ml-blinded-ideator.md` — Zero-Tool Method-Blinded): 4 orthogonal lenses (`SUBTRACTION_DELETION`, `SOTA_CAPABILITY_UNLOCK`, `SCALING_OR_SYSTEMS_LAW`, `AXIOM_INVERSION`) on inline `problem_brief_blinded.md` (+ Section B citation-free taste laws + inline `TABOO_LIST` in Wave 1.5).
4. **`ml-basin-ideator`** (`<PLUGIN_ROOT>/agents/ml-basin-ideator.md` — Isolated Read-Only Offline): Grounded in `emergent_basins.md` + `taste_brief.md` (Wave-1/1.5 `SOTA_BREAKTHROUGH_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, optional `CROSS_DOMAIN_BRIDGE_SYNTHESIS`, `CONSENSUS_INVERSION_SYNTHESIS`; Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`; Stage-4 `MUTATION_SIMPLIFICATION_PASS`).
5. **`ml-devils-advocate`** (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md` — **4 Fresh Web-Armed Single-Axis DAs**): `BASELINE_CONFOUNDER_AND_EXECUTION`, `STATS_POWER_AND_PROXY_VALIDITY`, `SCOOP_DEADEND_AND_HISTORY`, `TASTE_SIMPLICITY_AND_IMPACT` (benchmarked directly against `taste_brief.md`).
6. **`ml-theory-auditor`** (`<PLUGIN_ROOT>/agents/ml-theory-auditor.md` — **Read-Only Analytical Auditor**): 2-variable toy-model derivation, dimensional/scaling check, gradient/variance/identifiability sanity, trivial algebraic reduction check, and exact analytical failure boundary.

- **Claude Code:** Call `Agent` in parallel targeting `empirical-ml-research:<role>`. (`ml-blinded-ideator` enforces `tools: []` natively; `ml-frontier-scout`, `ml-taste-curator`, and `ml-devils-advocate` get read-only + web tools; `ml-basin-ideator` and `ml-theory-auditor` are offline read-only.)
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and call `invoke_subagent` in parallel in one turn:
  - `TypeName="self"` with an explicit **read-only + web-only mandate (forbid file edits, shell execution, and `.env` access)** for `ml-frontier-scout`, `ml-taste-curator`, and `ml-devils-advocate`.
  - `TypeName="research"` with an explicit ban on `search_web` for offline `ml-basin-ideator` and `ml-theory-auditor`.
  - `TypeName="research"` with an explicit ban on **ALL tool calls** (`read_file`, `search_web`, `run_command`, `.env`) and **zero file paths passed** (paste `problem_brief_blinded.md` + optional `TABOO_LIST` inline) for `ml-blinded-ideator`.

## Entry Router (+ Standalone Taste Study)

| Starting State | Mode | Route |
| :--- | :--- | :--- |
| Want to study Spotlight/Oral/high-citation papers to build taste intuition | **Standalone Taste Study** | Spawn `ml-taste-curator` (`STANDALONE_TASTE_COACH`) directly → `taste_brief.md` |
| Broad `interest_areas` + `user_resources` only | **Mode A: Broad Discovery** | **Stages 1 → 2 → 3 → 4 Tournament** |
| Concrete training anomaly, failure slice, SOTA goal, or hunch | **Mode B: Anomaly / SOTA Fast-Track** | **Fast-Track** → **Stage 4 Tournament** |
| Raw Stage-A/B results or direct Stage-B escalation | **Mode C: Post-Result / Stage-B** | Switch to **`ml-result-iteration`** |
| Recent-paper mashup, mode collapse, or rejected batch | **Drift Recovery** | **Drift Recovery** → **Stage 4 Tournament** |

---

## Mode B — Empirical-Anomaly / Hunch Fast-Track

Skip the 40–80 paper Stage-1 waterfall when starting from a concrete anomaly, failure slice, or SOTA benchmark goal:
1. **Intake, Compute-Moat Classification & Taste Anchors:** Confirm `user_resources`, classify the **Compute-Moat Regime** (`zero_gpu_api_only | entry_consumer_gpu | mid_multi_gpu | frontier_cluster`), confirm `target_track`, `model_access`, optional `taste_anchors`, and concrete anomaly/SOTA target. Initialize `hypothesis_ledger.md` (`entry_mode: "fast_track_hunch"`) and citation-free `problem_brief_blinded.md`.
2. **Parallel Targeted Grounding + Taste Autopsy (3–4 `ml-frontier-scout`s + 1 `ml-taste-curator`):** Split 1 slice per scout: (a) `FIELD_OBJECTIVES_HISTORIAN`, (b) live SOTA ceiling + simplest 5-line baseline + grey-lit, (c) **5–15 yr historical dead ends** (`"since_year": null` / `scoop:dead_end`), and (d) `FULL_TEXT_DIGEST_READER` on top closest attempts—while **`ml-taste-curator`** (`IN_DOMAIN_SPOTLIGHT_AUTOPSY`) dissects 3–5 Spotlight/Oral/high-citation papers into `taste_brief.md` (Section B citation-free taste laws pasted into `problem_brief_blinded.md`). Run:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file fast_queries.json --extra-sources fast_grey_lit.json --per-query 6 --mode fast_track --output lit_fast_track.json --markdown-out lit_fast_track.md
   ```
   *(Omit `--extra-sources` if 0 grey-lit hits; offline: `audit-corpus --input lit_fast_track.json --mode fast_track --markdown-out lit_fast_track.md`.)*
3. **Wave-1 (4–6 Ideators) → Wave-1.5 Taboo-List (2–3) → Wave-2 Mundane Foils (1–2):** Generate orthogonal competing explanations of the anomaly/SOTA target, build tailored mundane baselines, shortlist the **top 2–3 distinct finalists** in `candidates.json` (4-Line Oral Poster Cards), validate, and advance them into **Stage 4's Adversarial Mutation Tournament**.

---

## Mode A — 4-Stage Broad-Interest Discovery + Adversarial Mutation Tournament

Execute one stage at a time and pause for human steering where indicated.

### Stage 1 — Intake, Compute-Moat Routing, Forensic Taste Autopsy & Wide Harvest (6–8 Scouts + 2 Taste Curators)
1. **Intake, Compute-Moat Classification & Taste Anchors (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` requires `workshop_justification`), `model_access`, `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `timeline_days`), and optional user-named `taste_anchors`. Classify the **Compute-Moat Regime** (see [archetypes-and-resources.md](./references/archetypes-and-resources.md)) and state bluntly both (a) dead-on-arrival scales and (b) unfair-advantage problem geometries for this compute tier. Initialize `hypothesis_ledger.md` and `problem_brief_blinded.md`.
2. **Optional Day-1 Empirical Trace Probe *(Strongly Recommended)*:** Offer ONE tiny logged discovery probe (20–50 real benchmark items or error traces on `day1_trace_probe_*`) before theorizing.
3. **Wide Parallel Harvest + Parallel Forensic Spotlight/Oral Taste Autopsy (In One Parallel Turn!):**
   - **2 Parallel `ml-taste-curator`s → `taste_brief.md`:** Curator 1 (`IN_DOMAIN_SPOTLIGHT_AUTOPSY`) thoroughly dissects 3–5 Spotlight/Oral/Best-Paper/high-citation papers + OpenReview meta-reviews + Poster anti-patterns in `interest_areas`; Curator 2 (`COMPUTE_MOAT_EXEMPLAR_STUDY`) dissects 2–3 cross-subfield Orals won within the user's exact Compute-Moat Regime. Merge into **`taste_brief.md`** (Section A full case studies + `taste_anchors`; Section B **citation-free taste laws** for `problem_brief_blinded.md`!).
   - **6–8 Parallel `ml-frontier-scout`s (1 Lens Each, Zero Pre-Baked Basins):** `FIELD_OBJECTIVES_HISTORIAN` (`probe:trajectory`) plus separate `FRONTIER_LENS_SCOUT`s for `probe:landscape`, `probe:bleeding_edge`, `probe:critique`, `probe:synonym`, `probe:reports_blogs`, `probe:openreview_repos`, and optional `seed:<user_phrase>`. Merge queries + grey-lit (target **40–80 papers + 10–20 grey-lit** spanning `>=4` yrs):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 5 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(Offline: log user-supplied sources and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan --markdown-out lit_wide_scan.md`.)*

### Stage 2 — Bottom-Up Emergent Basins & Deep Parallel Full-Text Digests (5–10 Parallel Scouts)
1. **Bottom-Up Emergent Basins Mapped to Grand Objectives:** Cluster `lit_wide_scan.md` strictly bottom-up by causal levers and contradictions, binding each basin to the Grand Objective(s) it serves and tagging `"emergent_basins": [...]` on `>=70%` of records in `lit_clustered.json` (`Jaccard < 0.7`):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" audit-corpus --input lit_clustered.json --mode emergent_basins
   ```
2. **Deep Parallel Full-Text Reading (5–8 `FULL_TEXT_DIGEST_READER`s, 1–2 Sources Each → 8–16 Deep Sources):** Read tables, appendices, limitations, blog post-mortems, OpenReview threads, and repos into `full_text_digests.md`, and write:
   - **`problem_brief_blinded.md` *(Citation-Free Inline Brief)*:** Historical & Active Grand Objectives, **Section B Citation-Free Distilled Taste Principles from `taste_brief.md` (zero paper/method names!)**, **Compute-Moat Regime**, Core Problem Physics & constraints, `user_resources`, and Day-1 trace findings.
   - **`emergent_basins.md`:** `| Emergent Basin | Grand Objective Served | Closest Prior Attempts & Limits | Simplest 5-Line Baseline | Active Contradictions |`
   *(Optional: spawn 2–3 parallel `BRIDGE_DONOR_SCOUT`s ONLY when core physics genuinely invites distant-field transfer—zero quota; run `lit_harvest.py search --sources openalex --queries-file bridge_queries.json --per-query 8 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md`.)*
   **Pause for human steering on Grand Objectives, Compute-Moat framing, and emergent basins before Stage 3.**

### Stage 3 — Wave-1 Wide Ideation (6–10) → Wave-1.5 Taboo-List Swarm (4–6) → Wave-2 Mundane Foils (1–2)
1. **Wave 1 — Strictly Isolated Parallel Ideation (Zero Sibling Visibility):**
   - **3–4 `ml-blinded-ideator`s** (one per orthogonal lens: `SUBTRACTION_DELETION`, `SOTA_CAPABILITY_UNLOCK`, `SCALING_OR_SYSTEMS_LAW`, `AXIOM_INVERSION`) receiving ONLY inline `problem_brief_blinded.md`.
   - **1 `ml-basin-ideator` (`ORTHOGONAL_BASIN_SYNTHESIS`) per emergent basin** + **1–2 `SOTA_BREAKTHROUGH_SYNTHESIS`** + **1 `CONSENSUS_INVERSION_SYNTHESIS`** + optional `CROSS_DOMAIN_BRIDGE_SYNTHESIS`.
2. **Wave 1.5 — Taboo-List Orthogonalization Swarm (4–6 Fresh Isolated Ideators):** Extract EVERY mechanism, buzzword, causal lever, and `concept_primitive` produced in Wave 1 into **`taboo_list.md`**. Launch `2–3` fresh `ml-blinded-ideator`s (pasting `problem_brief_blinded.md` + `taboo_list.md` inline) and `2–3` fresh `ml-basin-ideator`s strictly **FORBIDDEN** from reusing anything on `taboo_list.md`. Allow honest `ABSTAIN`.
3. **Wave 2 — Tailored Mundane Baselines (1–2 `MUNDANE_CONFOUNDER_DESIGNER`s):** Feed surviving distinct Wave-1 & Wave-1.5 mechanisms into Wave-2 mundane designers so every mundane foil (`is_mundane_baseline: true`) competes on exact `{up, down, flat}` Same-Test keys and names the simplest 5-line baseline.
4. **Shortlist `2–3` Mutually Distinct Finalists:** Deduplicate and compress into `2–3` crisp **4-Line Oral Poster Cards** (`candidates.json`). Validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input candidates.json
   ```
   *(Do NOT force a blind single-winner pick before adversarial scrutiny! Optionally let the user swap/add a finalist, then advance all `2–3` finalists together into Stage 4's Adversarial Mutation Tournament.)*

### Stage 4 — 2-Round Adversarial Mutation Tournament (2–3 Finalists) & Side-by-Side Human Decision Gate
1. **Parallel Anvil per Finalist (`2–3` `ml-frontier-scout`s per Finalist):** For each finalist in parallel, check recent scoops/SOTA/5-line baselines, **5–15 yr historical dead ends** (`"since_year": null` / `scoop:dead_end`), live dataset splits/columns/pricing/commits, and full-text digests of the top 1–3 closest scoops (`lit_harvest.py search --queries-file scoop_queries_<id>.json --extra-sources scoop_grey_lit_<id>.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check_<id>.json --markdown-out lit_scoop_check_<id>.md`).
2. **Tournament Round 1 — Draft Candidate Specs, Exact Power/MDE & 5-Auditor Attack per Finalist:**
   - Draft `spec_<id>.json` for each finalist conforming to [spec-schema.json](./references/spec-schema.json) (`problem_grounding` incl. `grand_objectives`, `taste_anchors`, `compute_moat_rationale`; `grand_objective_link`; natural `experiment_template`; `proxy_validity_check`; `power_analysis`; `stage_b_spotlight_plan.scale_transfer_bridge` [5–10% intermediate-scale probe]; disjoint `evaluation_split_id`; `Stage A + Stage B <= user_resources`).
   - Run exact noncentral-$t$ Power/MDE upfront (`>=80%` power target):
     ```text
     python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --power-check --power-unit paired_binary --sample-size 250 --expected-effect 0.14 --baseline-rate 0.6 --num-arms 2
     ```
   - Spawn **5 fresh independent auditors per finalist IN PARALLEL** on neutral raw files ONLY: the **4 web-armed `ml-devils-advocate` lenses** (`BASELINE_CONFOUNDER_AND_EXECUTION`, `STATS_POWER_AND_PROXY_VALIDITY`, `SCOOP_DEADEND_AND_HISTORY`, `TASTE_SIMPLICITY_AND_IMPACT`) **+ 1 `ml-theory-auditor`** (2-variable toy-model, dimensional, variance, identifiability & trivial-reduction check!).
3. **Tournament Round 2 — Mutation / Simplification Pass & Fresh Re-Audit:**
   - Immediately **KILL** any finalist hit by a fatal scoop, analytical contradiction (`contradictory_kill`), or "boring even if true" kill-shot (record why in `tournament_audit.eliminated_finalists_summary`).
   - For each surviving finalist (up to 2–3), spawn 1 fresh `ml-basin-ideator` (`MUTATION_SIMPLIFICATION_PASS`) to resolve concrete flaws, strip unnecessary complexity, and tighten Power/MDE → re-run **fresh** targeted `ml-devils-advocate` + `ml-theory-auditor` on the mutated spec to verify `theory_audit.verdict == "analytically_sound"` and zero unresolved kill-shots!
4. **Side-by-Side Human Decision Gate & Lock:** Present all surviving battle-tested finalists **side-by-side** (each with its 4-Line Oral Poster Card, Power/MDE, Theory Audit toy-model check, `scale_transfer_bridge`, and 1-page **Kill-Shot Digest + Verbatim Novelty Delta**) for ONE informed human decision: **`Approve <finalist>` / `Revise` / `Kill`**. Once approved, finalize `spec.json` (`devils_advocate_audit`, `theory_audit`, `tournament_audit`, `taste_calibration_audit`, `human_decision_gate` with `decision: "approved"`), validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
   ```
   Resolve all `[ERROR]`s and address every `[WARN]`, update `hypothesis_ledger.md`, and hand `spec.json` to the researcher.

### On-Demand Drift / Mode-Collapse Recovery
1. Spawn **2–3 fresh `ml-devils-advocate` (`DRIFT_AUTOPSY`)** on neutral raw artifacts (`candidates.json`, `problem_brief_blinded.md`, `emergent_basins.md`, `hypothesis_ledger.md`) to expose 5-paper mashups, Compute-Moat mismatch, or shared `A_hidden`.
2. Retire dead `abandoned_basins` + `abandoned_concept_primitives`, expand `taboo_list.md` with every stale mechanism, spawn `2–3` parallel jump scouts (`--mode basin_jump`) + Wave-1.5 Taboo-List ideators → Wave-2 mundane foils, and re-enter **Stage 4 Tournament** (or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET`).
