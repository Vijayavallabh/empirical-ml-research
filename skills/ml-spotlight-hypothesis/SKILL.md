---
name: ml-spotlight-hypothesis
description: >-
  Brutally honest, anti-drift hypothesis engine for NeurIPS, ICLR, or ICML
  Main-Track Spotlight/Oral empirical ML and AI-agent research (or explicit
  Workshop Orals strictly for workshop tracks). Starts from ONLY broad interest
  areas and researcher-stated ground-truth resources (no initial hypothesis or
  code), using 3-point 4-axis literature harvesting, interest-area-adaptive
  orthogonal basins, cross-domain structural synthesis for hindsight-obvious
  insights, and brand-new isolated Devil's Advocate & SAC subagents.
---

# Anti-Drift Spotlight & Oral Hypothesis Engine

Start when the researcher brings **only broad interest areas** and **ground-truth resources** (no initial hypothesis, no initial code). Treat researcher-stated compute, disk space, API keys/dollar budget, and timeline as ground truth—**never profile hardware, inspect `.env`, print API keys, write/run ML experiment code, or draft paper prose**. Stop cleanly at a validated falsifiable hypothesis + test spec (`spec.json`) ready for the researcher to execute themselves.

**Core Anti-Drift & Brutal Honesty Law:** Agents drift into *hyper-niche variations*, recycle memory-biased debates, invent baroque gimmicks, and sycophantically praise weak ideas. Prevent all four structurally: **harvest wide across interest-area-derived orthogonal basins FIRST; synthesize seemingly unrelated mechanisms (structural bisociation) toward ideas surprising ex ante yet inevitable in hindsight SECOND; prosecute every candidate via a fresh scoop-check + brand-new isolated Devil's Advocate & SAC subagents BEFORE locking `spec.json`; and kill weak, obvious, done, or Poster-Ceiling angles bluntly.**

- **Anti-drift guide, 2×2 Hindsight-Obviousness matrix & cross-domain examples:** [archetypes-and-resources.md](./references/archetypes-and-resources.md)
- **JSON schema for deterministic validation:** [spec-schema.json](./references/spec-schema.json)
- **Standalone copy-paste prompts (Turns 0–6):** [prompt-templates.md](./references/prompt-templates.md)
- **Empirical evidence & NeurIPS/ICLR/ICML Oral/Spotlight criteria:** [source-evidence.md](./references/source-evidence.md)

## Cross-Platform Script & Fresh-Subagent Protocol

Resolve `<PLUGIN_ROOT>` once for your environment (use `python` on Windows, `python3` on macOS/Linux; keep CLI commands single-line so they work in both bash and Windows PowerShell):
- **Primary (both Antigravity and Claude Code):** the **absolute directory two levels above this `SKILL.md`** *(reliable across all shells—prefer this over shell env vars!)*.
- **Secondary fallback (Claude Code only, if non-empty):** `"$CLAUDE_PLUGIN_ROOT"` (bash) or `"$env:CLAUDE_PLUGIN_ROOT"` (PowerShell).

**Mandatory Fresh-Subagent Rule (Zero Self-Play, Zero Subagent Reuse):**
- **Devil's Advocate (`<PLUGIN_ROOT>/agents/ml-devils-advocate.md`):** Whenever ANY devil's advocate scenario arises (Turn 4 Drift Autopsy, Turn 5 Pre-Run Red-Team, or any pushback stress-test), ALWAYS spawn a **brand-new isolated read-only subagent** passing ONLY neutral artifact files (`candidates.json`, `frontier_map.md`, `lit_scoop_check.json`/`md`, `hypothesis_ledger.md`—never the ideation chat narrative!). **Claude Code:** spawn a new `empirical-ml-research:ml-devils-advocate`. **Antigravity:** read `<PLUGIN_ROOT>/agents/ml-devils-advocate.md` and call `invoke_subagent` with a fresh read-only subagent—NEVER reuse/message a prior subagent or role-play in the main thread. *(If subagents are unavailable, ask the user to paste the prompt into a fresh chat.)*
- **Senior Area Chair (`<PLUGIN_ROOT>/agents/ml-sac-reviewer.md`):** Spawn a **brand-new isolated read-only subagent** at Turn 5 Kill-Gate (never reuse an earlier SAC subagent).

## Entry-Point Router

| What the researcher has right now | Start at |
| :--- | :--- |
| Broad interest areas + stated resources (no papers/hypothesis yet) | **Turn 0** (Intake, Ledger Init, Resource Check & Unanchored 4-Axis Harvest) |
| Harvested corpus (`lit_wide_scan.json`) ready to cluster & triage | **Turn 1** (Evidence-Driven Debate Extraction → Compact Full-Text Funnel → `frontier_map.md`) |
| Grounded Frontier Map (no chosen gap yet) | **Turn 2** (2×2 Hindsight-Obvious & Anti-Niche Gap Filter + Targeted Cross-Domain Bridge Harvest) |
| Verified macro gaps / failure slices across basins | **Turn 3** (Multi-Basin & Cross-Domain Synthesis Portfolio → `candidates.json`) |
| Niche, variation-locked, contrived, or **Poster-Ceiling** batch | **Turn 4** (Fresh Devil's Advocate Autopsy & 3 Hard Escape Jumps A/B/C) |
| 1–3 surviving candidates ready for scoop-check & kill-gate | **Turn 5** (Adversarial Scoop-Check + Brand-New Devil's Advocate & SAC Gate) |
| SAC-cleared contender ready for falsifiable test design | **Turn 6** (Stage A + B `spec.json`, `lit_review_audit`, `devils_advocate_audit`, Ledger & Validation) |

## Interactive Anti-Drift Procedure (Turns 0–6)

Execute **one turn at a time**, pause for human taste/steering, and enforce `<PLUGIN_ROOT>/rules/AGENTS.md` (and all inline rules above) strictly.

### Turn 0 — Intake, Persistent Ledger Init, Resource Check & Unanchored 4-Axis Harvest (Point 1 Lit)
1. **Complete Ground-Truth Intake FIRST (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` *only* when explicitly targeting a workshop—require `workshop_justification`), and `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `model_access`, `timeline_days`). **If critical resource limits are missing, pause and ask—never guess hardware or budgets.**
2. **Initialize `hypothesis_ledger.md`:** Record the **Project & Ground-Truth Context** block (all fields above + `used_discovery_splits`), **Budget Ledger** (`cumulative_spent_incl_crashes = 0`), empty **Abandoned Basins**, and **Verified Literature Registry**.
3. **Brutal Resource Reality Check:** State bluntly which sub-problems inside `interest_areas` are dead-on-arrival on `user_resources` vs. which Spotlight/Oral archetypes fit cleanly (shrinking only *apparatus*, never *question importance*).
4. **Unanchored Wide 4-Axis Harvest FIRST (Do NOT guess "top 5 debates" from memory!):** Build `queries.json` targeting **40–80 unique papers across 9–12 queries** using the colon key convention (`"<basin>"`, `"<basin>:critique"`, `"<basin>:synonym"`, optional `"bridge:<donor>"`) so `lit_harvest.py` counts only true orthogonal problem basins toward `distinct_basins` and automatically bypasses global `--arxiv-cats` on `bridge:*` keys:
   - **Axis 1 — Interest-Area-Derived Orthogonal Basins (Dynamic — No Fixed Global Menu):** Derive **>=3 (typically 3–6) orthogonal basins directly from `interest_areas`** (distinct causal levers, independent falsification, `< 0.7` Jaccard overlap; see [archetypes-and-resources.md](./references/archetypes-and-resources.md)). Include broad landscape/survey queries so emergent debates surface organically.
   - **Axis 2 — Stance (Pro + Contra):** >=3–4 `"<basin>:critique"` queries targeting negative results, failures, critiques, or benchmark flaws (`"fails"`, `"rethinking"`, `"illusion"`, `"judge bias"`, `"matched compute"`).
   - **Axis 3 — Time Horizon:** Bleeding-edge preprints (0–1 yr) + accepted venue papers (1–3 yrs) + foundational classics (4+ yrs via `--snowball-top` >= number of basins).
   - **Axis 4 — Cross-Community Synonyms (& Optional Broad Analogy Seeds):** Adjacent-subfield terminology so emergent debates aren't missed. *(Note: `lit_harvest.py` queries arXiv + OpenAlex; OpenReview critiques and GitHub repos are supplementary web lookups, not `lit_harvest.py` sources. Targeted distant-field structural bridge harvesting runs at Turn 2 once concrete bottlenecks are grounded.)*
5. **Execute deterministically when online** (adjust `--arxiv-cats` to `interest_areas`, e.g. `cs.LG,cs.CL,cs.AI,stat.ML`, `cs.CV,cs.RO`, `q-bio.BM,cs.LG`, or omit for multidisciplinary fields; set `--snowball-top` >= number of basins):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, emit the exact queries and ask the user for papers—never fabricate citations or memory-guessed debates.)*

### Turn 1 — Evidence-Driven Debate Discovery, Compact Full-Text Funnel & `frontier_map.md`
1. Inspect `lit_wide_scan.md` and `diversity_report` (fix warnings: `<30` unique papers, `<3` effective non-overlapping basins, `<3` critical/negative papers, Jaccard `>0.7`, or missing bleeding-edge/foundational horizons). Merge/split/rename basins if the corpus reveals cleaner orthogonal axes.
2. **Extract Emergent Macro Debates FROM the Corpus (Zero Arbitrary Count, Zero Padding):** Cluster harvested papers into **all genuinely distinct, high-stakes tensions supported by the corpus** (typically 3–8; each MUST cite **>=2–3 real harvested papers**, ideally pro vs. critique) and show a compact apparatus fitting `user_resources`.
3. **Context-Safe Full-Text Funnel:** Select the **8–15 highest-signal papers** across emergent debates (including **>=4 critiques** and strongest baselines). To prevent context poisoning, read **5–8 top papers deeply** or extract compact structured digests (Methods, Tables, Limitations, Appendices) via read-only subagents rather than dumping raw PDFs into the main thread. Set `grounding_mode: "full_text"` ONLY when full texts were inspected; otherwise set `"abstract_only"` and label entries `[ABSTRACT ONLY]`.
4. **Save `frontier_map.md`** (and log key papers/URLs in `hypothesis_ledger.md`) so isolated subagents read a neutral file directly:
   `Basin | Paper & Year | Stance (Pro/Critique) | Widely Assumed Claim | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction/Crack | Provenance`.
   Exclude datasets/baselines violating `user_resources`; tag recalled facts `[UNVERIFIED — CHECK MANUALLY]`.

### Turn 2 — 2×2 Hindsight-Obvious & Anti-Niche Gap Filter + Targeted Cross-Domain Bridge Search
1. Extract 3–5 macro gaps spanning **>=2 distinct basins** anchored strictly to `frontier_map.md` (else `"NOT DOCUMENTED IN INPUTS"`). Before keeping ANY gap, run the **4 Spotlight/Oral Filters** (applies to **BOTH `main_spotlight_oral` AND `workshop_oral`**) and DELETE failures:
   - **<=20-Word Hallway Filter:** Understandable outside your sub-sub-field in <=20 plain words?
   - **Surprising Ex Ante, Inevitable in Hindsight (2×2 Test):** Hard to see *before* shown (kills boring ex-ante truisms & local variations), YET natural and forehead-slappingly clean *in hindsight* (kills contrived, baroque Rube Goldberg tricks)?
   - **Anti-Variation / Anti-Patchwork Filter (Bisociation ≠ Frankenstein):** Reject same-subfield variations, micro-percentile subsets, 4-adjective stacks, and lazy same-subfield `"bolt trick X + trick Y"` mashups—while welcoming structural cross-domain bridges that *delete* complexity.
   - **High-Stakes Filter:** Does resolving it change how practitioners train, prompt, evaluate, or spend compute/API dollars?
2. **Targeted Distant-Field Bridge Harvest (Grounded in Concrete Bottlenecks!):** Now that 3–5 concrete bottlenecks exist, run 2–3 `"bridge:<donor>"` queries via `lit_harvest.py search` (automatically unchained from ML `--arxiv-cats`!) looking for *seemingly unrelated disciplines* (OS/compilers, control theory, psychometrics/IRT, mechanism design, statistical physics, causal inference, signal processing, evolutionary biology, HCI) that solved an isomorphic bottleneck cleanly—append verified bridges to `frontier_map.md`.
3. *Optional Zero-Hypothesis Micro-Probe:* If papers alone are thin, suggest ONE tiny diagnostic (50–200 examples on a dedicated discovery split logged in `hypothesis_ledger.md`—never the final evaluation split!) for the researcher to run before Turn 3.

### Turn 3 — Multi-Basin & Cross-Domain Portfolio Synthesis (`candidates.json`)
Generate **3–4 Spotlight-caliber hypotheses spanning >=2–3 interest-area orthogonal basins**, paired with `>=1` mundane/confounder baseline (`is_mundane_baseline: true`). **Anti-Variation Diversity Mandate:** At least **1–2 candidates MUST bring together seemingly unrelated ideas/fields** via structured `cross_domain_bridge` (`{donor_field, imported_invariant, deleted_complexity}` — passing the Metaphor-Strip, Complexity-Reduction, and Non-Obvious Prediction checks):
1. **`basin`** (interest-area orthogonal slug), **`archetype`**, and optional **`cross_domain_bridge`**. (If `consensus_refutation`, cite >=2 consensus papers + faithful baseline parity.)
2. **`hallway_pitch`** (<=20 plain words) + **1-line Hindsight-Inevitability Check** (*why surprising ex ante yet natural once seen*).
3. **`sac_significance_pitch`** (1-sentence community impact) & plain 1–2 sentence **`mechanism`**.
4. **Resource Footprint Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb`, `api_cost_usd`, `required_apis` fitting `user_resources` (verify arithmetic with `1.3x` retry buffer: `arms * tasks * seeds * unit_cost * 1.3`).
5. **Same-Test Prediction Matrix:** Strict `{up, down, flat}` directions across **>=2 shared tests** (including >=1 control/ablation).
6. **Persist `candidates.json`** and run `validate_hypothesis_spec.py --input candidates.json` (activates Turn-3 basin-collapse, cross-domain diversity, and Same-Test checks) before pausing for human steering. Do not force a winner.

### Turn 4 — Fresh-Subagent Devil's Advocate Autopsy & 3 Hard Escape Jumps
Whenever `candidates.json` smells **niche, variation-locked, contrived/baroque, or Poster-Ceiling**, DO NOT self-critique in the contaminated ideation thread:
1. **Spawn a Brand-New `ml-devils-advocate` Subagent (`DRIFT_AUTOPSY` mode):** Pass ONLY file paths `hypothesis_ledger.md`, `frontier_map.md`, and `candidates.json` (never main-thread rationalizations!). Have it expose hidden shared assumptions, diagnose variation lock-in or Rube Goldberg contrivance, and propose untouched interest-area basins / distant-field bridges.
2. **Main Agent Retires Basin:** Update `hypothesis_ledger.md`'s **Abandoned Basins** with the retired drifted basin *(the read-only DA subagent cannot write files)*.
3. **Three Hard Escape Jumps:** **(A)** Invert a field-wide consensus belief; **(B)** Leap to an untouched interest-area orthogonal basin; **(C) Cross-Domain Structural Bridge** importing a clean invariant from a *seemingly unrelated discipline* that simplifies the bottleneck. Run `lit_harvest.py search --sort relevance --snowball-top 2 --mode basin_jump` on any unharvested basin/bridge before Turn 5!
4. **Honesty Gate:** If nothing clears the bar, say plainly **"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"** (or **"NO WORKSHOP-ORAL HYPOTHESIS YET"**) and stop cleanly. Never silently downgrade `main_spotlight_oral` to `workshop_oral`.

### Turn 5 — Mandatory Adversarial Scoop-Check (Point 2 Lit) + Brand-New DA & SAC Kill-Gate
**Never skip the fresh scoop-check—and if offline, STOP and ask the user for search results (never set `scoop_check_done: true` from recalled memory)!**
1. Run an **Adversarial Scoop-Check (15–30 papers across 4–6 queries)** keyed by `>=2` distinct terminology axes in `scoop_queries.json` (e.g. `{"direct_mechanism": [...], "synonym_a": [...], "synonym_b": [...]}`—using `--sort relevance` or `--since-year` + `--mode scoop_check` so recent hits are ranked first without missing high-relevance 3-month-old scoops; omit ML `--arxiv-cats` for cross-domain queries):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --per-query 8 --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
   **Inspect full texts / ablation appendices of the top 2–3 closest scoop hits** (where most real ML scoops live!).
2. **Spawn a Brand-New `ml-devils-advocate` Subagent (`PRE_RUN_RED_TEAM` mode):** Pass ONLY `candidates.json`, `hypothesis_ledger.md`, `frontier_map.md`, and `lit_scoop_check.json`/`md` to prosecute mundane confounders, cross-domain analogy theater, execution-gap dataset/column risks, Popperian loopholes, and `queries_executed` blind spots. *(Run any missing synonym scoop queries it catches before proceeding!)*
3. **Spawn a Brand-New `ml-sac-reviewer` Subagent (Calibrated SAC Kill-Gate):** Pass the raw artifacts above PLUS the fresh `ml-devils-advocate` prosecution report. Require explicit **`SUSTAINED` / `OVERRULED` adjudication** of DA's strongest kill-argument, 3-second sniff + 2×2 hindsight-obviousness check, 3/10 rejection meta-review, and resource arithmetic check.
4. **Mandatory Turn-5 Gate Rule:**
   - **`SPOTLIGHT/ORAL CONTENDER` (or `WORKSHOP ORAL CONTENDER`)** → proceed to Turn 6.
   - **`REVISE SPECIFIC FLAW`** → fix the specific flaw in `candidates.json` / scoop queries and run a **brand-new** `ml-sac-reviewer` check on the revision before Turn 6.
   - **`REJECT` / `NICHE-LOCAL-MINIMUM` / `POSTER-CEILING`** on all candidates → retire dead basins in `hypothesis_ledger.md` and route to Turn 4 (or clean Honesty Stop). If the researcher pushes back, spawn a **brand-new** `ml-devils-advocate` (`PUSHBACK_STRESS_TEST`); even if DA finds no kill-shot, a **brand-new** `ml-sac-reviewer` must confirm the updated verdict before proceeding.

### Turn 6 — Falsifiable Test Design (`spec.json`), Ledger Update & Deterministic Validation
Serialize `spec.json` conforming 1:1 to [spec-schema.json](./references/spec-schema.json):
- **Top-level:** `target_track`, `interest_areas`, `model_access`, `grounding_mode` (`full_text | abstract_only`), `workshop_justification` (required if `workshop_oral`), `user_resources` (including `timeline_days`), `lit_review_audit` (`scoop_check_done: true`, `scoop_check_queries`), and `devils_advocate_audit` (`fresh_subagent_used: true`, `strongest_kill_argument`, `how_addressed`).
- **`hypotheses`:** Winning hypothesis + competing/mundane baseline (`is_mundane_baseline: true`), optional structured `cross_domain_bridge`, and strict `{up, down, flat}` predictions across `>=2` shared tests.
- **`first_experiment`:** `experiment_stage: "stage_a"` (`<=10–15%` kill test with `1.3x` retry math), `evaluation_split_id` + `previously_used_splits` (strictly disjoint), exact named datasets/columns & pinned snapshots, tuning/harness parity, `df`-aware Welch `p < 0.05` (`2 <= df <= 4`, `t_crit` 2.78–4.30 at `n=3`) + Holm-Bonferroni `p_adj_holm < 0.05` + paired item-level CI bar, `num_seeds`/`deterministic_eval`, and `anti_niche_audit` (`who_cares_outside_subniche`, `why_not_obvious_to_human`, `why_natural_in_hindsight`, `why_not_narrow_patch`).
- **`stage_b_spotlight_plan`:** Required for `main_spotlight_oral` (`Stage A + Stage B <= total user_resources` & `timeline_days`).

Validate deterministically (single-line command):
```text
python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
```
Resolve every `[ERROR]` and inspect every `[WARN]`. Update `hypothesis_ledger.md` with the locked Round-1 hypothesis, Turn-5 scoop check, `evaluation_split_id`, and DA/SAC audit, then hand `spec.json` to the researcher to execute. When they return with raw results, switch to **`ml-result-iteration`**.
