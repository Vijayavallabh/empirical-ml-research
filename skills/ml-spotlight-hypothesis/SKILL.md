---
name: ml-spotlight-hypothesis
description: >-
  Lean, brutally honest empirical ML & AI-agent hypothesis engine (v5.1.0) for
  NeurIPS, ICLR, or ICML Spotlight/Oral research (and explicit Workshop Orals).
  Embeds explicit scientific taste ("anyone could have done it, yet it was
  hard": <=8w titles, 30s whiteboard explanations, 1 killer figure, Taste
  Anchors), maps each field's Grand Objectives across stages/basins, supports
  unique SOTA task breakthroughs + 4 ML experiment templates, runs true
  tool-less method-blinded ideation, enforces Power/MDE & proxy validity, and
  routes 1-2 DA Kill-Shot Memos to a Human Decision Gate.
---

# Empirical ML Spotlight Hypothesis Engine (v5.1.0)

Treat user-stated GPUs/VRAM, GPU-hours, disk GB, API keys/USD caps, and timeline as ground truth—**never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**. Stop at a validated `spec.json` approved at the **Human Decision Gate**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Scientific Taste — "Anyone Could Have Done It, Yet It Was Hard":** Rigor alone prevents bad papers; **scientific taste** produces Spotlights/Orals. Calibrate to **Taste Anchors** (`taste_anchors`: 2–3 admired Orals + why they hit hard) and demand hypotheses that feel effortlessly simple at a whiteboard (**`<=8`-word memorable title**, **30-second `whiteboard_explanation` <=65w**, **1 unforgettable `killer_figure_sketch`**) yet rest on a **genuinely hard** conceptual, diagnostic, or stabilization barrier (`why_hard_despite_simplicity`). Prefer **subtraction over addition** and strip half the moving parts before locking.
- **Grand Objectives at every stage, turn & basin:** Continuously map what **glorious Grand Objectives** each field and emergent basin has historically tried to achieve and is actively trying to achieve now (`grand_objectives.historical_tried` & `active_frontier`). Every non-mundane hypothesis must explicitly declare its `grand_objective_link` so research targets high-stakes problems rather than isolated micro-corners.
- **Unique SOTA breakthroughs & 4 native experiment templates:** Support **trying to be the best on a hard task (`sota_task_breakthrough`)** alongside minimal mechanisms, scaling laws, systems Pareto wins, mechanistic causal interventions, and consensus refutations—using the natural template (`paired_benchmark_ab | scaling_extrapolation | pareto_efficiency_tost | mechanistic_intervention`). No Bitter-Lesson dogmatism (hardware/systems/alignment wins like FlashAttention, LoRA, DPO, Muon are welcome when `scaling_sensitivity_risk` is stated honestly!).
- **Lean ~8–12 subagent fleet & Human Decision Gate:** Kill 40-subagent bureaucracy and correlated identical-LLM "SAC" vetoes. Use **1–2 surgical DA Kill-Shot Memos** (`ml-devils-advocate`, including the **"Boring Even If True"** kill test!) + automated **Power/MDE** and **proxy-validity** checks, leaving final scientific taste and go/no-go approval strictly to the **Human Decision Gate (`human_decision_gate`)**.
- **True tool-less method-blinding & Grey-Lit Epistemic Guard:** Use **`ml-blinded-ideator` (`tools: []`)** on an inline citation-free brief (`problem_brief_blinded`) alongside isolated corpus-grounded `ml-basin-ideator`s to prevent 5-paper mashups. Weave papers with blogs, lab reports, OpenReview critiques, and GitHub repos (`--extra-sources`), plus 5–10 yr historical dead-end checks (`since_year: null` / `*:dead_end`). Never mark unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`. Default to `main_spotlight_oral` (`workshop_oral` strictly opt-in with `workshop_justification`).

**References:** [archetypes-and-resources.md](./references/archetypes-and-resources.md) · [spec-schema.json](./references/spec-schema.json) · [prompt-templates.md](./references/prompt-templates.md) · [source-evidence.md](./references/source-evidence.md) · [iteration-playbooks.md](../ml-result-iteration/references/iteration-playbooks.md)

## Scripts & Lean 4-Agent Fleet Protocol

Resolve `<PLUGIN_ROOT>` as the **absolute path two directories above this file** (`../../` from `SKILL.md`; fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, single-line commands.

1. **`ml-frontier-scout`** (`<PLUGIN_ROOT>/agents/ml-frontier-scout.md` — Read-Only + Web): Grand Objectives historian, lens scouts, focused full-text digests, optional cross-field donor scouts, scoop + 5–10 yr historical dead-end + live execution grounding.
2. **`ml-blinded-ideator`** (`<PLUGIN_ROOT>/agents/ml-blinded-ideator.md` — **Tool-Less `tools: []`**): Receives ONLY an inline citation-free `problem_brief_blinded` (Grand Objectives + Core Problem Physics + constraints + optional donor invariants) with zero filesystem/web access and no forced corpus-basin tag.
3. **`ml-basin-ideator`** (`<PLUGIN_ROOT>/agents/ml-basin-ideator.md` — Isolated Read-Only): Grounded in `emergent_basins.md` & Grand Objectives for `SOTA_BREAKTHROUGH_SYNTHESIS`, `ORTHOGONAL_BASIN_SYNTHESIS`, optional `CROSS_DOMAIN_BRIDGE_SYNTHESIS`, `CONSENSUS_INVERSION_SYNTHESIS`, and `MUNDANE_CONFOUNDER_DESIGNER`.
4. **`ml-devils-advocate`** (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md` — **1–2 Parallel Kill-Shot Memos**): Fresh single-mission prosecutors (`CONFOUNDER_BASELINE_AND_STATS` + `SCOOP_DEADEND_AND_NOVELTY`) writing concise Kill-Shot Memos directly for the **Human Decision Gate**.

- **Claude Code:** Call `Agent` in parallel targeting `empirical-ml-research:<role>`. (`ml-blinded-ideator` enforces `tools: []` natively.)
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and call `invoke_subagent` in parallel in one turn—`TypeName="self"` with an explicit **read-only + web-only mandate (forbid file edits, shell execution, and `.env` access)** for `ml-frontier-scout`, and `TypeName="research"` for offline `ml-basin-ideator`, `ml-devils-advocate`, and `ml-blinded-ideator` (for `ml-blinded-ideator`, paste `problem_brief_blinded` inline and explicitly forbid calling any file/search tools!).

## 3-Mode Entry Router (Pick the Shortest Path That Fits)

| Starting State | Mode & Budget | Route |
| :--- | :--- | :--- |
| Broad `interest_areas` + `user_resources` only (no hunch/data yet) | **Mode A: Broad-Interest Discovery** (~8–12 calls) | **Stages 1 → 2 → 3 → 4** |
| Concrete training anomaly, failure slice, SOTA goal, or math hunch | **Mode B: Empirical-Anomaly / Hunch Fast-Track** (~4–6 calls) | **Fast-Track Protocol** (below) → **Stage 4** |
| Raw Stage-A/B results or direct Stage-B escalation | **Mode C: Post-Result / Direct Stage-B** (~3–4 calls) | Switch to **`ml-result-iteration`** |
| Recent-paper mashup, niche, or rejected batch | **Drift Recovery** (~4–5 calls) | **Drift Recovery** (below) |

---

## Mode B — Empirical-Anomaly / Hunch Fast-Track (~4–6 Subagents Total)

Use whenever the researcher already has a weird curve, failure slice, concrete SOTA benchmark target, or first-principles hunch—**skip the 40-paper Stage-1 waterfall**:
1. **Ground-Truth Intake & Grand Objectives Check:** Confirm `user_resources`, `target_track`, `model_access`, and the concrete anomaly/SOTA target. Initialize `hypothesis_ledger.md` (`entry_mode: "fast_track_hunch"`).
2. **Targeted Grounding Swarm (1–2 `ml-frontier-scout`s):** Map (a) which **Grand Objectives** of the field this anomaly/task serves (`FIELD_OBJECTIVES_HISTORIAN`), (b) the closest prior attempts, SOTA ceiling, and simplest 5-line baseline, and (c) **5–10 yr historical dead ends** (`since_year: null` / `*:dead_end`) + grey-lit (`--extra-sources`):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file fast_queries.json --extra-sources fast_grey_lit.json --per-query 6 --mode fast_track --output lit_fast_track.json --markdown-out lit_fast_track.md
   ```
   *(Omit `--extra-sources` if 0 grey-lit hits; if offline, log user sources and run `audit-corpus --input lit_fast_track.json --mode fast_track --markdown-out lit_fast_track.md`.)*
3. **Competing Explanations (2–3 Isolated Ideators):** Run 1 tool-less `ml-blinded-ideator` (inline brief with Grand Objectives + anomaly) + 1 `ml-basin-ideator` (`SOTA_BREAKTHROUGH_SYNTHESIS` or `ORTHOGONAL_BASIN_SYNTHESIS`) + 1 `MUNDANE_CONFOUNDER_DESIGNER` -> assemble `candidates.json`, validate, pause for human selection, then proceed directly to **Stage 4**.

---

## Mode A — 4-Stage Broad-Interest Discovery (~8–12 Subagents Total)

Execute one stage at a time and pause for human steering.

### Stage 1 — Intake, Taste Anchors, Grand Objectives Harvest & Optional Day-1 Probe (2–3 Scouts)
1. **Ground-Truth Intake & Taste Calibration Ritual (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` requires `workshop_justification`), `model_access` (`black-box | open-weights | hybrid`), `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `timeline_days`), plus optional **`taste_anchors`** (ask: *name 1–3 Oral/Spotlight papers you genuinely admire and why — and what accepted papers bore you*; if omitted, `FIELD_OBJECTIVES_HISTORIAN` extracts 2–3 iconic field exemplars!). State bluntly which scales are dead-on-arrival on `user_resources`. Initialize `hypothesis_ledger.md` and `problem_brief_blinded.md`.
2. **Optional Day-1 Empirical Data/Trace Probe *(Strongly Recommended)*:** Before reading dozens of papers, offer ONE tiny logged discovery probe (20–50 real benchmark items, error traces, or baseline curves on a logged `day1_trace_probe_*` split) so ideation is anchored in real empirical behavior rather than abstracts alone.
3. **Lean Multi-Era & Grand Objectives Harvest (2–3 Parallel `ml-frontier-scout`s, Zero Pre-Baked Basins):**
   - **Scout 1 (`FIELD_OBJECTIVES_HISTORIAN`, `probe:trajectory`):** Reconstruct the field's **glorious Grand Objectives** across eras (`>=4` yrs)—historical Grand Objectives tried (what succeeded vs. stalled), active frontier Grand Objectives & SOTA ceilings, classic dead ends, and unspoken axioms.
   - **Scouts 2–3 (`FRONTIER_LENS_SCOUT`):** Sweep bleeding-edge papers, critiques/negative results, cross-community synonyms (`probe:synonym`), and domain-active blogs/lab reports/OpenReview/GitHub repos (`grey_lit.json`).
   Run unchained (target 20–45 focused sources spanning `>=4` yrs + 5–12 grey-lit):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --extra-sources grey_lit.json --per-query 6 --snowball-top 3 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, log user-supplied sources and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan --markdown-out lit_wide_scan.md`.)*

### Stage 2 — Grand Objectives Map, Bottom-Up Emergent Basins & Lean `problem_grounding` (1–3 Scouts)
1. **Bottom-Up Emergent Basins Mapped to Grand Objectives:** Cluster `lit_wide_scan.md` strictly bottom-up by causal levers and contradictions (zero static basin menu!), explicitly noting **which Grand Objective(s) each basin serves**. Tag `"emergent_basins": [...]` in `lit_clustered.json` (`>=70%` coverage) and verify `< 0.7` Jaccard:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" audit-corpus --input lit_clustered.json --mode emergent_basins
   ```
2. **Focused Full-Text Digests (1–2 `FULL_TEXT_DIGEST_READER`s) → Two Clean Files:** Deep-read the 4–8 highest-signal multi-era papers/critiques/blogs into `full_text_digests.md` and write:
   - **`problem_brief_blinded.md` *(Citation-Free Inline Brief for Tool-Less `ml-blinded-ideator`)*:** (1) Historical & Active **Grand Objectives** of the field, (2) **Taste Anchors** (what makes a great paper in this field feel *"anyone could have done it, yet hard"*), (3) Core Problem Physics & hard bottlenecks (zero recent-paper method names), (4) `user_resources` & hard constraints, and (5) any Day-1 trace probe findings.
   - **`emergent_basins.md` *(Corpus-Grounded Map)*:** `| Emergent Basin | Grand Objective Served | Closest Prior Attempts & Limits | Simplest 5-Line Baseline | Active Contradictions |`
   *(Optional: run 1 unchained `BRIDGE_DONOR_SCOUT` ONLY if a core physics bottleneck genuinely invites a distant-field transfer—zero mandatory bridge quota!)*
   **Pause for human steering on the Grand Objectives & emergent basins before Stage 3.**

### Stage 3 — Tool-Less Method-Blinded + SOTA/Basin Ideation & Taste Compression (3–4 Ideators)
1. **Parallel Isolated Fan-Out (Zero Sibling Visibility):**
   - **1–2 Tool-Less `ml-blinded-ideator` (`tools: []`):** Paste ONLY `problem_brief_blinded.md` inline (no files, no forced corpus-basin tag) to derive clean first-principles ideas calibrated to `taste_anchors`.
   - **1–2 Corpus-Grounded `ml-basin-ideator`s:** Grounded in `emergent_basins.md` & Grand Objectives—including **`SOTA_BREAKTHROUGH_SYNTHESIS`** (*unique idea aiming to be the best on a hard task serving an active Grand Objective!*), `ORTHOGONAL_BASIN_SYNTHESIS`, optional `CROSS_DOMAIN_BRIDGE_SYNTHESIS`, or `CONSENSUS_INVERSION_SYNTHESIS`.
   - **1 `MUNDANE_CONFOUNDER_DESIGNER`:** Sharpest matched-cost mundane explanation (`is_mundane_baseline: true`) + simplest 5-line unsexy baseline.
   Allow honest `ABSTAIN`.
2. **Strip-to-the-Bone Taste Compression, 4-Line Oral Poster Cards & Human Pick:** Before locking `candidates.json`, compress every surviving non-mundane candidate into a **4-Line Oral Poster Card**: **(1) `distilled_title` (`<=8`w ideal, `<=10` max)**, **(2) `whiteboard_explanation` (`<=3` plain sentences / `<=65`w passing *"anyone could have done it!"*)**, **(3) `killer_figure_sketch` (the 1 plot an attendee stops to photograph)**, and **(4) `why_hard_despite_simplicity` + `grand_objective_link`**. Validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input candidates.json
   ```
   **Do not force a winner**—present the 4-Line Oral Poster Cards neutrally and ask the researcher: *"Which of these makes you excited enough to bet 2 weeks of your life—and what could we delete to make it even simpler or bolder?"* (or run **Drift Recovery**).

### Stage 4 — Reality/Dead-End Anvil, Power/Proxy Check, 1–2 DA Kill-Shot Memos & Human Decision Gate (2–4 Calls)
1. **Scoop, Historical Dead-End & Live Execution Grounding (1–2 `SCOOP_AND_GROUNDING_SCOUT`s):** Check recent scoops + SOTA leaderboards + simplest 5-line baselines + **5–10 yr historical dead ends** (`"since_year": null` or axis `scoop:dead_end` / `probe:trajectory` inside `scoop_queries.json` so global `--since-year` is auto-bypassed!) + live dataset splits/columns, repo commits, pinned snapshots, and API pricing:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
   *(Omit `--extra-sources` if 0 grey-lit hits; if offline, log user-supplied hits via `audit-corpus --input lit_scoop_check.json --mode scoop_check --markdown-out lit_scoop_check.md` before setting `scoop_check_done: true`.)*
2. **Draft Lean `spec.json` + Pre-Run Power/MDE Check:** Conform to [spec-schema.json](./references/spec-schema.json) with `problem_grounding` (incl. `grand_objectives`), `grand_objective_link`, chosen `experiment_template` (`paired_benchmark_ab | scaling_extrapolation | pareto_efficiency_tost | mechanistic_intervention`), **`proxy_validity_check`**, **`power_analysis`**, disjoint `evaluation_split_id`, `Stage A + Stage B <= user_resources`, and `lit_review_audit`. Verify power upfront:
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --power-check --power-unit paired_binary --sample-size 250 --expected-effect 0.14 --baseline-rate 0.6 --num-arms 2
   ```
   Fix any `<70%` power or `MDE > expected_effect` flaw *before* DA review (e.g., switch from noisy `n=3` seeds to paired items `--item-col` or increase `N`).
3. **1–2 Fresh Parallel DA Kill-Shot Memos (`ml-devils-advocate`, `PRE_RUN_KILL_SHOT`):** Pass ONLY neutral raw files (`spec.json`, `problem_brief_blinded.md`, `emergent_basins.md`, `hypothesis_ledger.md`, `lit_scoop_check.json`/`md`, `full_text_digests.md`) to:
   - **DA 1 (`CONFOUNDER_BASELINE_AND_STATS`):** 5-line/SOTA baseline, confounders, Power/MDE, proxy validity, template fit, budget parity.
   - **DA 2 (`SCOOP_DEADEND_AND_NOVELTY`):** Scoops, 5–10 yr historical dead-ends, **"Boring Even If True"** taste kill test, **"Simple-Yet-Hard vs. Simple-And-Trivial"** check, 5-paper mashup test, Grand Objective significance, honest scaling sensitivity.
4. **Human Decision Gate (Replaces Correlated LLM-SAC Veto!) & Lock:** Present the grounded `spec.json`, Power/MDE report, and both **DA Kill-Shot Memos** side-by-side to the researcher for an explicit decision: **`Approve`**, **`Revise`** (patch & re-run fresh DA on changed parts), or **`Kill`** (retire & run Drift Recovery or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET`). Once approved, record `devils_advocate_audit` + `human_decision_gate` (`decision: "approved"`), validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
   ```
   Resolve all `[ERROR]`s and address every `[WARN]`, update `hypothesis_ledger.md`, and hand `spec.json` to the researcher.

### On-Demand Drift / Mashup Recovery (~4–5 Calls)
1. Spawn **1–2 fresh `ml-devils-advocate` (`DRIFT_AUTOPSY`)** on neutral raw artifacts (`candidates.json`, `problem_brief_blinded.md`, `emergent_basins.md`, `hypothesis_ledger.md`) to expose 5-paper mashup drift, disconnection from Grand Objectives, or a shared `A_hidden`.
2. Retire the dead basin (`abandoned_basins`) AND dead `concept_primitive` (`abandoned_concept_primitives`), sharpen `problem_brief_blinded.md`'s Grand Objectives, run 1 jump scout (`--mode basin_jump`) + 2–3 fresh ideators (`ml-blinded-ideator` + `SOTA_BREAKTHROUGH_SYNTHESIS` / `ORTHOGONAL_BASIN_SYNTHESIS` + `MUNDANE_CONFOUNDER_DESIGNER`), and re-enter **Stage 4** (or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET`).
