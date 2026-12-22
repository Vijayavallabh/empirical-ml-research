---
name: ml-spotlight-hypothesis
description: >-
  Brutally honest, anti-drift hypothesis engine for NeurIPS, ICLR, or ICML
  Main-Track Spotlight/Oral empirical ML and AI-agent research (or explicit
  Workshop Orals strictly for workshop tracks). Starts from ONLY broad interest
  areas and researcher-stated ground-truth resources (no initial hypothesis or
  code), using first-principles assumption decomposition at every turn to
  distill simpler, clearer Spotlight/Oral titles and expose high-leverage gaps,
  paired with 3-point 4-axis literature harvesting, interest-area-adaptive
  orthogonal basins, cross-domain synthesis, and fresh Devil's Advocate & SAC
  subagents.
---

# Anti-Drift Spotlight & Oral Hypothesis Engine

Start when the researcher brings **only broad interest areas** and **ground-truth resources** (no initial hypothesis, no initial code). Treat researcher-stated compute, disk space, API keys/dollar budget, and timeline as ground truth—**never profile hardware, inspect `.env`, print API keys, write/run ML experiment code, or draft paper prose**. Stop cleanly at a validated falsifiable hypothesis + test spec (`spec.json`) ready for the researcher to execute themselves.

**Core Anti-Drift & First-Principles Law:** Agents drift into *hyper-niche variations*, recycle inherited conventions, invent baroque gimmicks, and sycophantically praise weak ideas. Prevent all four structurally: **reason from first principles at EVERY turn—decomposing every debate, gap, and hypothesis into atomic assumptions (`invariant | verified | untested_linchpin | fragile_convention`) so you expose the exact load-bearing gaps that win Spotlights/Orals and distill the strongest mechanism into a simple, memorable `<=12`-word title; harvest wide across interest-area orthogonal basins FIRST; synthesize seemingly unrelated mechanisms toward hindsight-obvious clarity; and prosecute every surviving candidate with fresh scoop-checks and brand-new isolated Devil's Advocate & SAC subagents.**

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
| Broad interest areas + stated resources (no papers/hypothesis yet) | **Turn 0** (Intake, First-Principles Lever Scoping, Ledger Init & 4-Axis Harvest) |
| Harvested corpus (`lit_wide_scan.json`) ready to cluster & triage | **Turn 1** (Emergent Debates + Assumption Decomposition → `frontier_map.md`) |
| Grounded Frontier Map (no chosen gap yet) | **Turn 2** (First-Principles Linchpin Gaps, 2×2 Hindsight Filter & Bridge Harvest) |
| Verified macro gaps / failure slices across basins | **Turn 3** (Multi-Basin & Cross-Domain Portfolio: Atomic Assumptions + Distilled Titles → `candidates.json`) |
| Niche, variation-locked, contrived, or **Poster-Ceiling** batch | **Turn 4** (Fresh DA Assumption Autopsy & 3 First-Principles Escape Jumps A/B/C) |
| 1–3 surviving candidates ready for scoop-check & kill-gate | **Turn 5** (Adversarial Scoop-Check + Brand-New DA & SAC Assumption/Title Kill-Gate) |
| SAC-cleared contender ready for falsifiable test design | **Turn 6** (Assumption-Mapped Stage A + B `spec.json`, Distilled Title, Ledger & Validation) |

## Interactive Anti-Drift Procedure (Turns 0–6)

Execute **one turn at a time**, pause for human taste/steering, and enforce `<PLUGIN_ROOT>/rules/AGENTS.md` (and all inline rules above) strictly.

### Turn 0 — Intake, Persistent Ledger Init, Resource Check & Unanchored 4-Axis Harvest (Point 1 Lit)
1. **Complete Ground-Truth Intake FIRST (Pause if Missing):** Collect `interest_areas`, `target_track` (`main_spotlight_oral` default; `workshop_oral` *only* when explicitly targeting a workshop—require `workshop_justification`), and `user_resources` (`gpu_count`, `max_vram_gb`, `gpu_hours_budget`, `disk_budget_gb`, `api_budget_usd`, `available_apis`, `model_access`, `timeline_days`). **If critical resource limits are missing, pause and ask—never guess hardware or budgets.**
2. **Initialize `hypothesis_ledger.md`:** Record the **Project & Ground-Truth Context** block (all fields above + `used_discovery_splits`), **Budget Ledger** (`cumulative_spent_incl_crashes = 0`), empty **Abandoned Basins**, and **Verified Literature Registry**.
3. **First-Principles Bottleneck & Brutal Resource Reality Check:** Before picking keywords, decompose `interest_areas` from first principles into its **fundamental causal constraints** (information, optimization, data/environment, inference/compute, evaluation/measurement) rather than surface buzzwords. State bluntly which sub-problems are dead-on-arrival on `user_resources` vs. which Spotlight/Oral archetypes fit cleanly (shrinking only *apparatus*, never *question importance*).
4. **Unanchored Concept-Space 4-Axis Harvest FIRST (Search in First-Principles Concept & Assumption Space, NOT Surface Buzzwords!):** Do NOT guess "top 5 debates" from memory, and do NOT search solely by trendy method/model acronyms (which trap retrieval inside existing variations!). **Before writing any query, strip `interest_areas` down into domain-neutral `concept_primitive` mechanisms and testable `target_assumption` hypotheses.** Build `queries.json` as structured objects (`[{"axis": "<basin>[:critique|:synonym]", "concept_primitive": "...", "target_assumption": "...", "query": "..."}]`) targeting **40–80 unique papers across 9–12 queries** so `lit_harvest.py` tracks `matched_concepts` across every paper, counts only true problem basins toward `distinct_basins`, and auto-bypasses global `--arxiv-cats` on `bridge:*` keys:
   - **Axis 1 — Interest-Area-Derived Orthogonal Basins (Dynamic — No Fixed Global Menu):** Derive **>=3 (typically 3–6) orthogonal basins directly from first-principles causal levers inside `interest_areas`** (distinct levers, independent falsification, `< 0.7` Jaccard overlap; see [archetypes-and-resources.md](./references/archetypes-and-resources.md)). Query the underlying **concept primitives** (e.g., *support reweighting vs. novelty generation*, *correlated error amplification*) alongside landscape surveys so emergent debates surface organically.
   - **Axis 2 — Assumption-Falsification / Contra Stance:** >=3–4 `"<basin>:critique"` queries explicitly attacking inherited assumptions (`target_assumption` inversions + `"fails"`, `"rethinking"`, `"illusion"`, `"bias"`, `"matched compute"`).
   - **Axis 3 — Time Horizon:** Bleeding-edge preprints (0–1 yr) + accepted venue papers (1–3 yrs) + foundational classics (4+ yrs via `--snowball-top` >= number of basins).
   - **Axis 4 — Concept-Space Synonyms Across Communities:** Translate each `concept_primitive` into domain-neutral terminology used by adjacent fields (statistics, control, systems, theory, sciences) so retrieval escapes acronym silos. *(Note: `lit_harvest.py` queries arXiv + OpenAlex; OpenReview critiques and GitHub repos are supplementary web lookups. Targeted distant-field `bridge:*` searches run at Turn 2 once concrete linchpin assumptions are grounded.)*
5. **Execute deterministically when online** (adjust `--arxiv-cats` to `interest_areas`, e.g. `cs.LG,cs.CL,cs.AI,stat.ML`, `cs.CV,cs.RO`, `q-bio.BM,cs.LG`, or omit for multidisciplinary fields; set `--snowball-top` >= number of basins):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, emit the exact queries and ask the user for papers—never fabricate citations or memory-guessed debates.)*

### Turn 1 — Evidence-Driven Debate Discovery, Compact Full-Text Funnel & `frontier_map.md`
1. Inspect `lit_wide_scan.md` and `diversity_report` (fix warnings: `<30` unique papers, `<3` effective non-overlapping basins, `<3` critical/negative papers, Jaccard `>0.7`, or missing bleeding-edge/foundational horizons). Merge/split/rename basins if the corpus reveals cleaner orthogonal axes.
2. **Extract Emergent Macro Debates & Decompose Underlying Assumptions FROM the Corpus (Zero Arbitrary Count, Zero Padding):** Cluster harvested papers into **all genuinely distinct, high-stakes tensions supported by the corpus** (typically 3–8; each MUST cite **>=2–3 real harvested papers**, ideally pro vs. critique). For each debate, reason from first principles to separate **hard invariants** (math/physics/compute limits) from **untested linchpins / inherited conventions** where Pro and Critique papers actually clash, and map it to a compact apparatus fitting `user_resources`.
3. **Context-Safe Full-Text Funnel:** Select the **8–15 highest-signal papers** across emergent debates (including **>=4 critiques** and strongest baselines). To prevent context poisoning, read **5–8 top papers deeply** or extract compact structured digests (Methods, Tables, Limitations, Appendices) via read-only subagents rather than dumping raw PDFs into the main thread. Set `grounding_mode: "full_text"` ONLY when full texts were inspected; otherwise set `"abstract_only"` and label entries `[ABSTRACT ONLY]`.
4. **Save `frontier_map.md`** (and log key papers/URLs in `hypothesis_ledger.md`) so isolated subagents read a neutral file directly:
   `Basin | Paper & Year | Stance (Pro/Critique) | Widely Assumed Claim | Underlying Assumptions (Invariant vs. Unverified Convention) | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction/Crack | Provenance`.
   Exclude datasets/baselines violating `user_resources`; tag recalled facts `[UNVERIFIED — CHECK MANUALLY]`.

### Turn 2 — First-Principles Linchpin Gap Extraction, 2×2 Hindsight Filter & Targeted Bridge Search
1. **Reason From First Principles to Surface Spotlight/Oral Gaps:** From `frontier_map.md`, decompose each candidate gap into its atomic assumptions (`invariant`, `verified`, `untested_linchpin`, `fragile_convention`) and extract 3–5 macro gaps spanning **>=2 distinct basins** where **testing or inverting ONE `untested_linchpin` or deleting ONE `fragile_convention`** shifts the field's understanding (anchored strictly to `frontier_map.md`, else `"NOT DOCUMENTED IN INPUTS"`). Before keeping ANY gap, run the **4 Spotlight/Oral Filters** (applies to **BOTH `main_spotlight_oral` AND `workshop_oral`**) and DELETE failures:
   - **<=12-Word Title / <=20-Word Hallway Filter:** Can the gap's core insight eventually distill into a crisp, jargon-free `<=12`-word paper title and `<=20`-word hallway claim?
   - **Surprising Ex Ante, Inevitable in Hindsight (2×2 Test):** Hard to see *before* shown (kills boring ex-ante truisms & local variations), YET natural and forehead-slappingly clean *in hindsight* (kills contrived, baroque Rube Goldberg tricks)?
   - **Anti-Variation / Anti-Patchwork Filter (Bisociation ≠ Frankenstein):** Reject same-subfield variations, micro-percentile subsets, 4-adjective stacks, and lazy same-subfield `"bolt trick X + trick Y"` mashups—while welcoming structural cross-domain bridges that *delete* complexity.
   - **High-Stakes Filter:** Does resolving this `untested_linchpin` change how practitioners train, prompt, evaluate, or spend compute/API dollars?
2. **Targeted Concept-Space Distant-Field Bridge Harvest (Strip ML Jargon → Search Isomorphic Concepts!):** Take each surviving `untested_linchpin` assumption, strip all ML/model brand names down to its **pure domain-neutral `concept_primitive`** (e.g., *optimal stopping under unknown difficulty*, *correlated replica fault tolerance*, *measurement invariance under nuisance covariates*, *non-contiguous memory fragmentation*), and run 2–3 structured `"bridge:<concept>"` queries (`{axis, concept_primitive, target_assumption, query}`) via `lit_harvest.py search` (automatically unchained from ML `--arxiv-cats`!) to harvest papers from *seemingly unrelated disciplines* living in the same concept space—append verified bridges to `frontier_map.md`.
3. *Optional Zero-Hypothesis Micro-Probe:* If papers alone are thin, suggest ONE tiny diagnostic (50–200 examples on a dedicated discovery split logged in `hypothesis_ledger.md`—never the final evaluation split!) to test the single most uncertain linchpin before Turn 3.

### Turn 3 — Multi-Basin & Cross-Domain Portfolio Synthesis (`candidates.json`)
Generate **3–4 Spotlight-caliber hypotheses spanning >=2–3 interest-area orthogonal basins**, paired with `>=1` mundane/confounder baseline (`is_mundane_baseline: true`). **Anti-Variation Diversity Mandate:** At least **1–2 candidates MUST bring together seemingly unrelated ideas/fields** via structured `cross_domain_bridge` (`{donor_field, imported_invariant, deleted_complexity}` — passing the Metaphor-Strip, Complexity-Reduction, and Non-Obvious Prediction checks):
1. **`distilled_title` (`<=12` plain words, zero jargon stacks):** Distill the hypothesis from first principles into the simplest, clearest Spotlight/Oral paper title it could earn—if it takes 3 modifiers to state, simplify the hypothesis itself!
2. **`first_principles_assumptions` (`>=2` atomic assumptions, MUST include >=1 `untested_linchpin` or `fragile_convention`):** List `{id, assumption, kind: "invariant" | "verified" | "untested_linchpin" | "fragile_convention", if_false}` explicitly naming the **single load-bearing linchpin** whose test makes or breaks the paper.
3. **`basin`** (interest-area orthogonal slug), **`archetype`**, and optional **`cross_domain_bridge`**. (If `consensus_refutation`, cite >=2 consensus papers + faithful baseline parity.)
4. **`hallway_pitch`** (<=20 plain words) + **1-line Hindsight-Inevitability Check** (*why surprising ex ante yet natural once seen*).
5. **`sac_significance_pitch`** (1-sentence community impact) & plain 1–2 sentence **`mechanism`**.
6. **Resource Footprint Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb`, `api_cost_usd`, `required_apis` fitting `user_resources` (verify arithmetic with `1.3x` retry buffer: `arms * tasks * seeds * unit_cost * 1.3`).
7. **Same-Test Prediction Matrix:** Strict `{up, down, flat}` directions across **>=2 shared tests** (including >=1 control/ablation mapped directly to the `untested_linchpin`).
8. **Persist `candidates.json`** and run `validate_hypothesis_spec.py --input candidates.json` (activates Turn-3 assumption decomposition, title clarity, basin-collapse, cross-domain diversity, and Same-Test checks) before pausing for human steering. Do not force a winner.

### Turn 4 — Fresh-Subagent Devil's Advocate Assumption Autopsy & 3 First-Principles Escape Jumps
Whenever `candidates.json` smells **niche, variation-locked, bloated-title, contrived/baroque, or Poster-Ceiling**, DO NOT self-critique in the contaminated ideation thread:
1. **Spawn a Brand-New `ml-devils-advocate` Subagent (`DRIFT_AUTOPSY` mode):** Pass ONLY file paths `hypothesis_ledger.md`, `frontier_map.md`, and `candidates.json` (never main-thread rationalizations!). Have it dissect the `first_principles_assumptions` trees to expose the **shared unlisted hidden assumption (`A_hidden`)** or inherited `fragile_convention`, diagnose variation lock-in or Rube Goldberg contrivance, and identify untouched interest-area basins / distant-field bridges.
2. **Main Agent Retires Basin:** Update `hypothesis_ledger.md`'s **Abandoned Basins** with the retired drifted basin *(the read-only DA subagent cannot write files)*.
3. **Three First-Principles Escape Jumps (Rebuild Simpler + Sharper Title):** **(A)** Invert a field-wide `fragile_convention` / consensus belief from first principles; **(B)** Leap to an untouched interest-area orthogonal basin; **(C) Cross-Domain Structural Bridge** importing a clean invariant from a *seemingly unrelated discipline* that deletes complexity and yields a crisp `<=12`-word `distilled_title`. Run `lit_harvest.py search --sort relevance --snowball-top 2 --mode basin_jump` on any unharvested basin/bridge before Turn 5!
4. **Honesty Gate:** If nothing clears the bar, say plainly **"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"** (or **"NO WORKSHOP-ORAL HYPOTHESIS YET"**) and stop cleanly. Never silently downgrade `main_spotlight_oral` to `workshop_oral`.

### Turn 5 — Mandatory Adversarial Scoop-Check (Point 2 Lit) + Brand-New DA & SAC Kill-Gate
**Never skip the fresh scoop-check—and if offline, STOP and ask the user for search results (never set `scoop_check_done: true` from recalled memory)!**
1. Run a **Concept-Space Adversarial Scoop-Check (15–30 papers across 4–6 queries):** Strip each surviving hypothesis of its own buzzwords/method name and decompose its `untested_linchpin` into **domain-neutral `concept_primitive` + `target_assumption` queries** inside `scoop_queries.json` keyed across `>=2` terminology axes (`direct_mechanism`, `concept_primitive_a`, `adjacent_synonym_b`—omit ML `--arxiv-cats` for cross-field checks so scoops published under different names are caught!):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --per-query 8 --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
   **Inspect full texts / ablation appendices of the top 2–3 closest scoop hits** (where most real ML scoops live!).
2. **Spawn a Brand-New `ml-devils-advocate` Subagent (`PRE_RUN_RED_TEAM` mode):** Pass ONLY `candidates.json`, `hypothesis_ledger.md`, `frontier_map.md`, and `lit_scoop_check.json`/`md` to prosecute **missing hidden assumptions (`A_hidden`)**, whether `distilled_title` overclaims or stays bloated, mundane confounders, cross-domain analogy theater, execution-gap dataset/column risks, Popperian loopholes, and `queries_executed` blind spots. *(Run any missing synonym scoop queries it catches before proceeding!)*
3. **Spawn a Brand-New `ml-sac-reviewer` Subagent (Calibrated SAC Kill-Gate):** Pass the raw artifacts above PLUS the fresh `ml-devils-advocate` prosecution report. Require explicit **`SUSTAINED` / `OVERRULED` adjudication** of DA's strongest kill-argument, **Title Distillation + First-Principles Linchpin Gap audit**, 3-second sniff + 2×2 hindsight-obviousness check, 3/10 rejection meta-review, and resource arithmetic check.
4. **Mandatory Turn-5 Gate Rule:**
   - **`SPOTLIGHT/ORAL CONTENDER` (or `WORKSHOP ORAL CONTENDER`)** → proceed to Turn 6.
   - **`REVISE SPECIFIC FLAW`** → fix the specific flaw in `candidates.json` / scoop queries and run a **brand-new** `ml-sac-reviewer` check on the revision before Turn 6.
   - **`REJECT` / `NICHE-LOCAL-MINIMUM` / `POSTER-CEILING`** on all candidates → retire dead basins in `hypothesis_ledger.md` and route to Turn 4 (or clean Honesty Stop). If the researcher pushes back, spawn a **brand-new** `ml-devils-advocate` (`PUSHBACK_STRESS_TEST`); even if DA finds no kill-shot, a **brand-new** `ml-sac-reviewer` must confirm the updated verdict before proceeding.

### Turn 6 — Assumption-Mapped Falsifiable Test Design (`spec.json`), Ledger Update & Validation
Serialize `spec.json` conforming 1:1 to [spec-schema.json](./references/spec-schema.json):
- **Top-level:** `target_track`, `interest_areas`, `model_access`, `grounding_mode` (`full_text | abstract_only`), `workshop_justification` (required if `workshop_oral`), `user_resources` (including `timeline_days`), `lit_review_audit` (`scoop_check_done: true`, `scoop_check_queries`, `concept_primitives_searched`), and `devils_advocate_audit` (`fresh_subagent_used: true`, `strongest_kill_argument`, `how_addressed`).
- **`hypotheses`:** Winning hypothesis with crisp **`distilled_title`** (`<=12` plain words), **`first_principles_assumptions`** (`>=2` structured `{id, assumption, kind, if_false}` items identifying the load-bearing `untested_linchpin`), optional structured `cross_domain_bridge`, competing/mundane baseline (`is_mundane_baseline: true`), and strict `{up, down, flat}` predictions across `>=2` shared tests.
- **`first_experiment`:** `experiment_stage: "stage_a"` (`<=10–15%` kill test with `1.3x` retry math), `evaluation_split_id` + `previously_used_splits` (strictly disjoint), exact named datasets/columns & pinned snapshots, tuning/harness parity, controls mapped directly to testing the `untested_linchpin` assumption(s), `df`-aware Welch `p < 0.05` (`2 <= df <= 4`, `t_crit` 2.78–4.30 at `n=3`) + Holm-Bonferroni `p_adj_holm < 0.05` + paired item-level CI bar, `num_seeds`/`deterministic_eval`, and `anti_niche_audit` (`who_cares_outside_subniche`, `why_not_obvious_to_human`, `why_natural_in_hindsight`, `why_not_narrow_patch`).
- **`stage_b_spotlight_plan`:** Required for `main_spotlight_oral` (`Stage A + Stage B <= total user_resources` & `timeline_days`), explicitly mapping Stage-B generalization axes, ablations, and failure-boundary tests to the remaining untested assumptions separating a Poster from a Spotlight/Oral.

Validate deterministically (single-line command):
```text
python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
```
Resolve every `[ERROR]` and inspect every `[WARN]`. Update `hypothesis_ledger.md` with the locked Round-1 `distilled_title`, atomic `first_principles_assumptions` tracker, Turn-5 scoop check, `evaluation_split_id`, and DA/SAC audit, then hand `spec.json` to the researcher to execute. When they return with raw results, switch to **`ml-result-iteration`**.
