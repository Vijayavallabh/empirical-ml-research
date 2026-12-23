---
name: ml-spotlight-hypothesis
description: >-
  High-parallelism, brutally honest empirical ML & AI-agent hypothesis engine
  (v5.2.0) for NeurIPS, ICLR, or ICML Spotlight/Oral research (and opt-in
  Workshop Orals). Combines scientific taste ("anyone could have done it, yet
  hard"), Grand Objectives tracking, wide 1-slice-per-subagent scouting &
  Wave-1/Wave-2 ideation, exact noncentral-t Power/MDE across 4 ML templates,
  and 4 web-armed single-axis DA Kill-Shot Memos routed to a Human Decision Gate.
---

# Empirical ML Spotlight Hypothesis Engine (v5.2.0)

Treat user-stated GPUs/VRAM, GPU-hours, disk GB, API keys/USD caps, and timeline as ground truth—**never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**. Stop at a validated `spec.json` approved at the **Human Decision Gate**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Scientific Taste ("Anyone Could Have Done It, Yet Hard"):** Calibrate to `taste_anchors` (2–3 admired Orals). Compress every candidate into a **4-Line Oral Poster Card**: **`<=8`w `distilled_title`**, **30s `whiteboard_explanation` (`<=3` sentences, `<=65`w)**, **1 `killer_figure_sketch`**, and a real **`why_hard_despite_simplicity`** barrier. Favor subtraction over addition; say **"Kill this now"** for boring-even-if-true, 5-paper-mashup, or infeasible ideas.
- **Grand Objectives + Unique SOTA Breakthroughs:** Map `grand_objectives.historical_tried` & `active_frontier` across every stage and emergent basin; bind every hypothesis (`grand_objective_link`). Welcome `sota_task_breakthrough` (fair parity + causal ablation) and systems/alignment wins (honest `scaling_sensitivity_risk`, zero Bitter-Lesson dogma) across all **4 templates** (`paired_benchmark_ab | scaling_extrapolation | pareto_efficiency_tost | mechanistic_intervention`). Default to `main_spotlight_oral` (`workshop_oral` strictly opt-in).
- **Wide Parallelism, Zero Bureaucracy:** Spend subagent compute aggressively on coverage and adversarial depth (1 lens/source per scout, 6–10 Wave-1 ideators → Wave-2 mundane baselines, 4 parallel web-armed single-axis DAs) while keeping final go/no-go approval strictly at **`human_decision_gate`** (never correlated LLM-SAC vetoes).
- **Method-Blinding & Grey-Lit Guard:** Run `ml-blinded-ideator` (`tools: []` natively in Claude Code; prompt-enforced zero-tool isolation in Antigravity) on an inline citation-free `problem_brief_blinded.md`. Merge papers with blogs, lab reports, OpenReview, and GitHub repos (`--extra-sources`) + **5–15 yr historical dead ends** (`since_year: null` / `*:dead_end`). Never mark unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`.
- **Exact Power/MDE & Proxy Validity:** Confirm exact noncentral-$t$ `estimated_power >= 80%` (`audit_results_log.py --power-check`) and Stage-A `proxy_validity_check` BEFORE DA review.

**References:** [archetypes-and-resources.md](./references/archetypes-and-resources.md) · [spec-schema.json](./references/spec-schema.json) · [prompt-templates.md](./references/prompt-templates.md) · [source-evidence.md](./references/source-evidence.md) · [iteration-playbooks.md](../ml-result-iteration/references/iteration-playbooks.md)

## Scripts & 4-Role High-Parallelism Fleet

Resolve `<PLUGIN_ROOT>` as `../../` from `SKILL.md` (fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, single-line commands.

1. **`ml-frontier-scout`** (`<PLUGIN_ROOT>/agents/ml-frontier-scout.md` — Read-Only + Web): 1 slice per scout (Grand Objectives historian, individual lens scouts, 1–2 source full-text readers, optional donor scouts, specialized scoop/dead-end/live-grounding scouts).
2. **`ml-blinded-ideator`** (`<PLUGIN_ROOT>/agents/ml-blinded-ideator.md` — Zero-Tool Method-Blinded): 4 orthogonal lenses (`SUBTRACTION_DELETION`, `SOTA_CAPABILITY_UNLOCK`, `SCALING_OR_SYSTEMS_LAW`, `AXIOM_INVERSION`) on inline `problem_brief_blinded.md` only.
3. **`ml-basin-ideator`** (`<PLUGIN_ROOT>/agents/ml-basin-ideator.md` — Isolated Read-Only Offline): Grounded in `emergent_basins.md` & Grand Objectives (Wave-1 `SOTA_BREAKTHROUGH_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, optional `CROSS_DOMAIN_BRIDGE_SYNTHESIS`, `CONSENSUS_INVERSION_SYNTHESIS`; Wave-2 `MUNDANE_CONFOUNDER_DESIGNER`).
4. **`ml-devils-advocate`** (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md` — **4 Fresh Web-Armed Single-Axis DAs**): `BASELINE_CONFOUNDER_AND_EXECUTION`, `STATS_POWER_AND_PROXY_VALIDITY`, `SCOOP_DEADEND_AND_HISTORY`, `TASTE_SIMPLICITY_AND_IMPACT`.

- **Claude Code:** Call `Agent` in parallel targeting `empirical-ml-research:<role>`. (`ml-blinded-ideator` enforces `tools: []` natively; `ml-devils-advocate` and `ml-frontier-scout` get read-only + web tools.)
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and call `invoke_subagent` in parallel in one turn:
  - `TypeName="self"` with an explicit **read-only + web-only mandate (forbid file edits, shell execution, and `.env` access)** for `ml-frontier-scout` and `ml-devils-advocate` (so DAs verify live scoops/repos!).
  - `TypeName="research"` with an explicit ban on `search_web` for offline `ml-basin-ideator`.
  - `TypeName="research"` with an explicit ban on **ALL tool calls** (`read_file`, `search_web`, `run_command`, `.env`) and **zero file paths passed** (paste `problem_brief_blinded.md` inline) for `ml-blinded-ideator`.

## 3-Mode Entry Router

| Starting State | Mode | Route |
| :--- | :--- | :--- |
| Broad `interest_areas` + `user_resources` only | **Mode A: Broad Discovery** | **Stages 1 → 2 → 3 → 4** |
| Concrete training anomaly, failure slice, SOTA goal, or hunch | **Mode B: Anomaly / SOTA Fast-Track** | **Fast-Track** → **Stage 4** |
| Raw Stage-A/B results or direct Stage-B escalation | **Mode C: Post-Result / Stage-B** | Switch to **`ml-result-iteration`** |
| Recent-paper mashup, niche, or rejected batch | **Drift Recovery** | **Drift Recovery** → **Stage 4** |

---

## Mode B — Empirical-Anomaly / Hunch Fast-Track

Skip the 40–80 paper Stage-1 waterfall when starting from a concrete anomaly, failure slice, or SOTA benchmark goal:
1. **Intake & Taste Anchors:** Confirm `user_resources`, `target_track`, `model_access`, optional `taste_anchors`, and concrete anomaly/SOTA target. Initialize `hypothesis_ledger.md` (`entry_mode: "fast_track_hunch"`) and citation-free `problem_brief_blinded.md`.
2. **Parallel Targeted Grounding (3–4 `ml-frontier-scout`s):** Split 1 slice per scout: (a) `FIELD_OBJECTIVES_HISTORIAN` (Grand Objectives + Taste Anchors), (b) recent SOTA ceiling + simplest 5-line baseline + grey-lit, (c) **5–15 yr historical dead ends** (`"since_year": null` / `scoop:dead_end`), and (d) 1–2 `FULL_TEXT_DIGEST_READER`s on the top closest attempts. Run:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file fast_queries.json --extra-sources fast_grey_lit.json --per-query 6 --mode fast_track --output lit_fast_track.json --markdown-out lit_fast_track.md
   ```
   *(Omit `--extra-sources` if 0 grey-lit hits; if offline, log user sources and run `audit-corpus --input lit_fast_track.json --mode fast_track --markdown-out lit_fast_track.md`.)*
3. **Wave-1 Competing Ideation (4–6 Isolated Ideators) → Wave-2 Mundane Foils (1–2 `MUNDANE_CONFOUNDER_DESIGNER`s):** Run 2–3 `ml-blinded-ideator`s (inline `problem_brief_blinded.md`) + 2–3 `ml-basin-ideator`s (`SOTA_BREAKTHROUGH_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, `CONSENSUS_INVERSION_SYNTHESIS`) in Wave 1; then feed surviving mechanisms to Wave-2 `MUNDANE_CONFOUNDER_DESIGNER` so Same-Test `{up, down, flat}` keys match exactly. Compress into **4-Line Oral Poster Cards**, validate `candidates.json`, pause for human pick, then run **Stage 4**.

---

## Mode A — 4-Stage Broad-Interest Discovery

Execute one stage at a time and pause for human steering.

### Stage 1 — Intake, Taste Anchors, Wide Grand-Objectives Harvest & Optional Day-1 Probe (6–8 Parallel Scouts)
1. **Intake & Taste Calibration (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` requires `workshop_justification`), `model_access`, `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `timeline_days`), and optional `taste_anchors` (1–3 admired Orals & why). State bluntly which scales are dead-on-arrival on `user_resources`. Initialize `hypothesis_ledger.md` and `problem_brief_blinded.md`.
2. **Optional Day-1 Empirical Trace Probe *(Strongly Recommended)*:** Offer ONE tiny logged discovery probe (20–50 real benchmark items or error traces on `day1_trace_probe_*`) before theorizing.
3. **Wide 1-Lens-Per-Scout Harvest (6–8 Parallel `ml-frontier-scout`s, Zero Pre-Baked Basins):** Spawn one dedicated scout per lens:
   - `FIELD_OBJECTIVES_HISTORIAN` (`probe:trajectory`): historical & active Grand Objectives (`>=4` yrs), SOTA ceilings, classic dead ends, and 2–3 admired Oral `taste_anchors`.
   - Separate `FRONTIER_LENS_SCOUT`s for `probe:landscape`, `probe:bleeding_edge`, `probe:critique`, `probe:synonym`, `probe:reports_blogs`, `probe:openreview_repos`, plus optional `seed:<user_phrase>`.
   Merge queries + grey-lit (target **40–80 papers + 10–20 grey-lit** spanning `>=4` yrs):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 5 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, log user-supplied sources and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan --markdown-out lit_wide_scan.md`.)*

### Stage 2 — Bottom-Up Emergent Basins & Deep Parallel Full-Text Digests (5–10 Parallel Scouts)
1. **Bottom-Up Emergent Basins Mapped to Grand Objectives:** Cluster `lit_wide_scan.md` strictly bottom-up by causal levers and contradictions (zero static menus!), binding each basin to the Grand Objective(s) it serves. Tag `"emergent_basins": [...]` on `>=70%` of records in `lit_clustered.json` and audit (`Jaccard < 0.7`):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" audit-corpus --input lit_clustered.json --mode emergent_basins
   ```
2. **Deep Parallel Full-Text Reading (5–8 `FULL_TEXT_DIGEST_READER`s, 1–2 Sources Each → 8–16 Deep Sources):** Read tables, appendices, limitations, blog post-mortems, OpenReview threads, and baseline repos into `full_text_digests.md`, and write:
   - **`problem_brief_blinded.md` *(Citation-Free Inline Brief)*:** Historical & Active Grand Objectives, `taste_anchors`, Core Problem Physics & constraints (zero recent-paper method names), `user_resources`, and Day-1 trace findings.
   - **`emergent_basins.md`:** `| Emergent Basin | Grand Objective Served | Closest Prior Attempts & Limits | Simplest 5-Line Baseline | Active Contradictions |`
   *(Optional: spawn 2–3 parallel `BRIDGE_DONOR_SCOUT`s ONLY when core physics genuinely invites distant-field transfer—zero mandatory quota; run `lit_harvest.py search --sources openalex --queries-file bridge_queries.json --per-query 8 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md`.)*
   **Pause for human steering on Grand Objectives and emergent basins before Stage 3.**

### Stage 3 — Wave-1 Wide Isolated Ideation (6–10 Ideators) → Wave-2 Mundane Foils (1–2) & Taste Compression
1. **Wave 1 — Strictly Isolated Parallel Ideation (Zero Sibling Visibility):**
   - **3–4 `ml-blinded-ideator`s** (one per orthogonal lens: `SUBTRACTION_DELETION`, `SOTA_CAPABILITY_UNLOCK`, `SCALING_OR_SYSTEMS_LAW`, `AXIOM_INVERSION`) receiving ONLY inline `problem_brief_blinded.md`.
   - **1 `ml-basin-ideator` (`ORTHOGONAL_BASIN_SYNTHESIS`) per emergent basin** + **1–2 `SOTA_BREAKTHROUGH_SYNTHESIS`** + **1 `CONSENSUS_INVERSION_SYNTHESIS`** + optional `CROSS_DOMAIN_BRIDGE_SYNTHESIS`.
   Allow honest `ABSTAIN`.
2. **Wave 2 — Tailored Mundane Baselines (1–2 `MUNDANE_CONFOUNDER_DESIGNER`s):** Feed surviving Wave-1 mechanisms into Wave-2 mundane designers so every mundane baseline (`is_mundane_baseline: true`) directly competes on the exact same `{up, down, flat}` Same-Test keys and identifies the simplest 5-line unsexy baseline.
3. **Deduplicate, Strip-to-the-Bone & Present 3–5 Crisp 4-Line Oral Poster Cards:** Deduplicate overlapping Wave-1 ideas into 3–5 sharp non-mundane candidates + mundane baselines in `candidates.json` (`<=8`w `distilled_title`, `<=65`w `whiteboard_explanation`, 1 `killer_figure_sketch`, `why_hard_despite_simplicity` + `grand_objective_link`). Validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input candidates.json
   ```
   **Never force a winner**—ask the human researcher which candidate excites them enough to bet weeks of compute (and what else can be deleted to make it simpler/bolder), or trigger **Drift Recovery**.

### Stage 4 — Parallel Anvil (3–4 Scouts), Exact Power/MDE, 4 Web-Armed DAs & Human Decision Gate
1. **Specialized Parallel Anvil (3–4 `ml-frontier-scout`s):** Split 1 slice per scout: (a) recent scoops, live SOTA leaderboards, simplest 5-line baselines & grey-lit, (b) **5–15 yr historical dead-end archaeologist** (`"since_year": null` / `scoop:dead_end`), (c) live dataset splits/columns, repo commits, pinned snapshots & API pricing, and (d) `FULL_TEXT_DIGEST_READER` on the 1–3 closest scoop papers! Run:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
   *(Omit `--extra-sources` if 0 grey-lit hits; offline: `audit-corpus --input lit_scoop_check.json --mode scoop_check --markdown-out lit_scoop_check.md`.)*
2. **Draft `spec.json` + Exact Noncentral-$t$ Power/MDE Check:** Conform to [spec-schema.json](./references/spec-schema.json) (`problem_grounding` incl. `grand_objectives` & `taste_anchors`, `grand_objective_link`, `experiment_template`, `proxy_validity_check`, `power_analysis`, disjoint `evaluation_split_id`, `Stage A + Stage B <= user_resources`, `lit_review_audit`). Verify `>=80%` power upfront:
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --power-check --power-unit paired_binary --sample-size 250 --expected-effect 0.14 --baseline-rate 0.6 --num-arms 2
   ```
   Fix any `<80%` power or `MDE > expected_effect` flaw *before* DA review.
3. **4 Fresh Parallel Web-Armed DA Kill-Shot Memos (`ml-devils-advocate`, `PRE_RUN_KILL_SHOT`):** Spawn all 4 orthogonal lenses in parallel on neutral raw files (`spec.json`, `problem_brief_blinded.md`, `emergent_basins.md`, `hypothesis_ledger.md`, `lit_scoop_check.json`/`md`, `full_text_digests.md`):
   - `BASELINE_CONFOUNDER_AND_EXECUTION` · `STATS_POWER_AND_PROXY_VALIDITY` · `SCOOP_DEADEND_AND_HISTORY` *(actively searches web/OpenReview/GitHub!)* · `TASTE_SIMPLICITY_AND_IMPACT` *("Boring Even If True" + "Simple-Yet-Hard vs. Trivial")*.
4. **1-Page Kill-Shot Digest → Human Decision Gate & Lock:** Synthesize the 4 DA memos into a crisp 1-page **Kill-Shot Digest + Verbatim Novelty Delta** (preserving every fatal kill-shot verbatim) alongside `spec.json` and the Power/MDE report for explicit human **`Approve` / `Revise` / `Kill`**. Upon approval, record `devils_advocate_audit` + `human_decision_gate` (`decision: "approved"`), validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
   ```
   Resolve all `[ERROR]`s and address every `[WARN]`, update `hypothesis_ledger.md`, and hand `spec.json` to the researcher.

### On-Demand Drift / Mashup Recovery
1. Spawn **2–3 fresh `ml-devils-advocate` (`DRIFT_AUTOPSY`)** on neutral raw artifacts (`candidates.json`, `problem_brief_blinded.md`, `emergent_basins.md`, `hypothesis_ledger.md`) to expose 5-paper mashups, Grand Objective drift, or shared `A_hidden`.
2. Retire dead `abandoned_basins` + `abandoned_concept_primitives`, sharpen `problem_brief_blinded.md`, spawn `2–3` parallel jump scouts (`--mode basin_jump`) + Wave-1 (`4–6` fresh ideators) → Wave-2 (`1` mundane designer), and re-enter **Stage 4** (or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET`).
