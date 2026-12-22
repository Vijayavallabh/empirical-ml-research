# Copy-Paste Anti-Drift Hypothesis Templates (Turns 0–6)

Start here when you have **no initial hypothesis and no initial code**—only broad interest areas and your stated ground-truth resources.

Placeholders:
- `[TARGET_TRACK]` — `main_spotlight_oral` (default: NeurIPS/ICLR/ICML Main-Track Spotlight/Oral) OR `workshop_oral` (ONLY if explicitly targeting a workshop).
- `[WORKSHOP_JUSTIFICATION]` — Required ONLY if `[TARGET_TRACK]` is `workshop_oral` (else write `N/A — main track`).
- `[INTEREST_AREAS]` — Broad ML/AI-agent topics, themes, or curiosities (+ optional liked papers).
- `[USER_RESOURCES]` — Your ground-truth GPUs/VRAM, GPU-hours, disk space (GB), API keys & USD cap, `model_access` (`black-box` / `open-weights` / `hybrid`), and `timeline_days`.

---

## Turn 0: Intake, Ledger Init, Resource Reality Check & Unanchored 4-Axis Harvest (Point 1 Lit)

```text
I am starting an empirical ML / AI-agent research project with NO initial hypothesis and NO initial code. Treat my stated resources as ground truth—never profile hardware, inspect .env, write experiment code, or draft paper prose.

Context:
- Target track: [TARGET_TRACK] (Workshop justification if applicable: [WORKSHOP_JUSTIFICATION])
- Broad interest areas: [INTEREST_AREAS]
- Ground-truth resources: [USER_RESOURCES]

Anti-Drift & Brutal Honesty Rules: If any critical limit in [USER_RESOURCES] is missing, pause and ask first—never guess. Do NOT brainstorm "top 5 debates" from pretraining memory BEFORE harvesting real papers, do NOT shrink question importance to fit my resources (shrink only the apparatus), and be brutally honest if my preferred sub-problem is dead-on-arrival.

Execute in order:
1. Initialize hypothesis_ledger.md (Project & Ground-Truth Context, Budget Ledger at $0/0h spent, empty Abandoned Basins, Atomic Assumption Tracker, Verified Lit Registry).
2. First-Principles Bottleneck & Brutal Resource Reality Check: Decompose [INTEREST_AREAS] from first principles into its fundamental causal constraints (information, optimization, data/environment, inference/compute, measurement) rather than surface buzzwords, and state bluntly which sub-problems are dead-on-arrival on [USER_RESOURCES] vs. which Spotlight/Oral archetypes fit cleanly.
3. Decompose [INTEREST_AREAS] into first-principles `concept_primitive` mechanisms and testable `target_assumption` hypotheses FIRST (do NOT search solely by trendy method acronyms!). Build queries.json as structured objects ([{"axis": "<basin>[:critique|:synonym]", "concept_primitive": "...", "target_assumption": "...", "query": "..."}], 9–12 queries targeting 40–80 unique papers) across ALL 4 diversity axes:
   - >=3 orthogonal problem basins DERIVED SPECIFICALLY FROM causal levers in [INTEREST_AREAS] (NOT a fixed global menu) querying underlying concept primitives + broad landscape surveys
   - 3–4 "<basin>:critique" assumption-falsification queries explicitly attacking inherited assumptions ("fails", "rethinking", "illusion", "bias", "matched compute")
   - Bleeding-edge preprints (0–1 yr) + accepted venue papers (1–3 yrs) + foundational classics (via --snowball-top >= number of basins)
   - Concept-space synonyms translating each concept_primitive across adjacent communities (statistics, control, systems, theory, sciences). (OpenReview/repos are supplementary web checks; targeted distant-field bridge:* queries run in Turn 2 once linchpin assumptions are grounded.)

Run via `lit_harvest.py search --queries-file queries.json --snowball-top 4 --mode wide_scan` now if online (adapting --arxiv-cats to [INTEREST_AREAS]); otherwise stop and ask me for papers. Never fabricate citations.
```

---

## Turn 1: Evidence-Driven Debate Clustering, Compact Full-Text Funnel & `frontier_map.md`

```text
Using ONLY the real papers harvested from Turn 0 ([PASTE_HARVEST_SUMMARY_IF_OFFLINE]):
1. Verify 4-axis diversity (>=30–40 scanned papers, >=3 effective non-overlapping orthogonal basins tailored to [INTEREST_AREAS], >=3–5 critiques, bleeding-edge + canonical + foundational horizons). Refine/split/rename basins if Jaccard overlap >0.7 or sharper orthogonal levers emerge.
2. Extract ALL genuinely distinct macro debates that actually emerge from the harvested papers (typically 3–8—zero arbitrary count, zero padding). Every debate MUST cite >=2–3 real harvested papers (ideally conflicting pro vs. critique papers), decompose its underlying assumptions from first principles (hard invariants vs. unverified conventions where Pro and Critique clash), and show a compact apparatus fitting [USER_RESOURCES].
3. Select the top 8–15 papers across those debates (including >=4 critiques). Inspect 5–8 top papers deeply (or extract compact structured digests via read-only subagents so raw PDFs don't poison context), save frontier_map.md, and log verified papers/URLs into hypothesis_ledger.md:
Basin | Paper & Year | Stance (Pro/Critique) | Widely Assumed Claim | Underlying Assumptions (Invariant vs. Unverified Convention) | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction or Crack | Provenance ([FULL TEXT READ] vs [ABSTRACT ONLY])

Rules: Exclude baselines/datasets violating [USER_RESOURCES]; admit plainly whenever full text was not read; tag recalled facts [UNVERIFIED — CHECK MANUALLY].
```

---

## Turn 2: 2×2 Hindsight-Obvious & Anti-Niche Gap Filter + Targeted Distant-Field Bridge Harvest

```text
From frontier_map.md, reason from first principles to break each candidate gap into atomic assumptions (invariant | verified | untested_linchpin | fragile_convention), and extract 3–5 macro gaps spanning >=2 distinct basins where testing ONE untested_linchpin or deleting ONE fragile_convention yields a standout Spotlight/Oral paper within [USER_RESOURCES]. Do NOT propose methods yet.

Before keeping ANY gap, apply the 4 Spotlight/Oral Filters (for BOTH main_spotlight_oral and workshop_oral) and DELETE failures immediately:
1. <=12-Word Title / <=20-Word Hallway Filter: Can the core insight distill into a crisp <=12-word paper title and <=20-word hallway pitch without jargon stacks?
2. Surprising Ex Ante, Inevitable in Hindsight (2x2 Test): Hard to see BEFORE someone proves it (kills boring ex-ante truisms & variations), YET feels natural and forehead-slappingly clean IN HINDSIGHT once stated (kills baroque Rube Goldberg gimmicks)?
3. Anti-Variation / Anti-Patchwork Filter: Reject same-subfield variations, 4-adjective stacks, micro-percentile subsets, and lazy same-subfield "bolt X + Y" mashups—while welcoming structural cross-domain bridges that DELETE complexity.
4. High-Stakes Filter: Does it change how practitioners train, prompt, evaluate, or spend compute/API dollars?

NEXT, strip all ML/model brand names from each surviving untested_linchpin down to its pure domain-neutral concept_primitive, and run 2–3 targeted "bridge:<concept>" queries ({axis, concept_primitive, target_assumption, query}) via `lit_harvest.py search` (automatically unchained from ML --arxiv-cats) probing SEEMINGLY UNRELATED disciplines living in the same concept space—append verified bridges to frontier_map.md.

If literature alone is thin, suggest ONE tiny exploratory probe (50–200 examples on a dedicated discovery split logged in hypothesis_ledger.md—NEVER the final evaluation split!) that I can run before Turn 3.
```

---

## Turn 3: Multi-Basin & Cross-Domain Synthesis Portfolio (`candidates.json`)

```text
Generate a portfolio of 3–4 Spotlight-caliber hypotheses spanning >=2–3 DISTINCT BASINS derived from [INTEREST_AREAS] using our surviving macro gaps ([PASTE_GAPS_OR_PROBE_SLICES]), paired with >=1 mundane/confounder baseline (is_mundane_baseline=true). Do NOT produce minor variations of existing methods.

Diversity Mandate: At least 1–2 candidates MUST bring together SEEMINGLY UNRELATED ideas/disciplines via structured cross_domain_bridge ({donor_field, imported_invariant, deleted_complexity}) passing the Metaphor-Strip, Complexity-Reduction, and Non-Obvious Prediction checks—NOT same-subfield Frankenstein patchwork.

Target track: [TARGET_TRACK]. Ground-truth resources: [USER_RESOURCES].

For each hypothesis:
1. Distilled Title (<=12 plain words, zero stacked qualifiers—stripped to the first-principles core) & Basin / Archetype matching [USER_RESOURCES] + optional structured cross_domain_bridge. (If consensus_refutation, cite >=2 consensus papers + faithful baseline parity.)
2. First-Principles Assumptions (>=2 atomic items: {id, assumption, kind: invariant | verified | untested_linchpin | fragile_convention, if_false}—explicitly flagging the single load-bearing untested_linchpin!).
3. Hallway Pitch (<=20 plain words) + 1-line Hindsight-Inevitability Check (why hard to see ex ante, yet natural once shown).
4. 1-Sentence SAC Significance Pitch & plain 1–2 sentence Mechanism.
5. Resource Footprint Estimate fitting [USER_RESOURCES] (verify arithmetic with 1.3x retry buffer).
6. Same-Test Prediction Matrix ({up, down, flat}) across >=2 shared tests mapped directly to the untested_linchpin.

Save candidates.json, validate it with `validate_hypothesis_spec.py --input candidates.json`, and do NOT force a winner yet—let me kill any variations, gimmicks, or weak bets first.
```

---

## Turn 4: Fresh-Subagent Devil's Advocate Autopsy (4a) & 3 Hard Escape Jumps (4b)

**Step 4a — Run inside a BRAND-NEW isolated `ml-devils-advocate` subagent (`DRIFT_AUTOPSY` mode; or a fresh chat if subagents are unavailable) with raw files ONLY:**
```text
You are a read-only Devil's Advocate (DRIFT_AUTOPSY mode). Rely ONLY on the raw artifacts below—zero ideation chat history!
- Target track: [TARGET_TRACK] | Interest areas: [INTEREST_AREAS]
- Persistent Hypothesis Ledger: [PASTE_OR_LINK_HYPOTHESIS_LEDGER]
- Frontier Map: [PASTE_OR_LINK_FRONTIER_MAP]
- Drifted batch (candidates.json): [PASTE_OR_LINK_CANDIDATES]

Expose: (1) the unlisted hidden assumption (A_hidden) or inherited fragile_convention shared by ALL candidates' assumption trees, (2) why a sharp human rejects this batch in 3 seconds (variation lock-in, bloated title, ex-ante truism, or hindsight-unnatural Rube Goldberg contrivance), and (3) which convention to invert/delete from first principles plus 1–2 untouched orthogonal [INTEREST_AREAS] basins or distant-field structural bridges to escape to.
```

**Step 4b — Main Orchestrator retires dead basin in `hypothesis_ledger.md` and executes 3 Hard Escape Jumps:**
```text
Using the fresh Devil's Advocate autopsy above, update hypothesis_ledger.md to RETIRE the drifted basin into abandoned_basins, then execute 3 Hard Escape Jumps (discarding the old framing completely):
- Jump A (Invert Field Consensus): Negate a major belief in [INTEREST_AREAS] and derive 2 bold, simple hypotheses.
- Jump B (Untouched Interest-Area Basin): Jump to an untouched orthogonal basin derived from [INTEREST_AREAS].
- Jump C (Cross-Domain Structural Bridge): Import a clean, proven invariant from a SEEMINGLY UNRELATED discipline that deletes complexity so the idea feels surprising ex ante yet inevitable in hindsight.

Run `lit_harvest.py search --sort relevance --snowball-top 2 --mode basin_jump` on any unharvested basin/bridge, verify distinct {up, down, flat} Same-Test predictions, and save updated candidates.json. Honesty Gate: if nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and stop.
```

---

## Turn 5: Adversarial Scoop-Check (Point 2 Lit) + Brand-New DA & SAC Kill-Gate

```text
1. FIRST run a concept-space adversarial 15–30 paper scoop-check via `lit_harvest.py search --queries-file scoop_queries.json --per-query 8 --mode scoop_check`: strip each candidate of its own method buzzwords and decompose its untested_linchpin into 4–6 domain-neutral {axis, concept_primitive, target_assumption, query} entries across >=2 terminology axes (direct mechanism + concept primitives + adjacent-field synonyms; omit ML --arxiv-cats for cross-field checks). Inspect the FULL TEXT / ablation appendices of the top 2–3 closest scoop hits. (If offline, STOP and ask me for search results—never set scoop_check_done=true from memory!)

2. SECOND spawn a BRAND-NEW isolated Devil's Advocate subagent (ml-devils-advocate in PRE_RUN_RED_TEAM mode—never in-thread and never reusing an earlier subagent!) passing ONLY candidates.json, hypothesis_ledger.md, frontier_map.md, and lit_scoop_check.json/md to prosecute:
   - Missing hidden assumptions (A_hidden) omitted from first_principles_assumptions, whether distilled_title is crisp (<=12 words) without overclaiming, variation lock-in, hindsight-naturalness, and 3-part Cross-Domain Transfer check (Metaphor-Strip, Complexity-Reduction, Non-Obvious Prediction)
   - Strongest mundane confounder, dataset/column execution-gap risks, Popperian loopholes, and blind spots in queries_executed (run any missing synonym queries it catches before Step 3!).

3. THIRD spawn a BRAND-NEW isolated Senior Area Chair subagent (ml-sac-reviewer) weighing the raw artifacts AND the DA prosecution report. Require explicit SUSTAINED / OVERRULED adjudication of DA's strongest kill-argument, 3-second sniff + 2x2 hindsight-obviousness diagnosis, blunt 3/10 rejection meta-review, and resource math check.

Gate Rule: ONLY a CONTENDER verdict may proceed to Turn 6. REVISE SPECIFIC FLAW requires fixing the flaw + a fresh SAC re-audit. REJECT / NICHE-LOCAL-MINIMUM retires dead basins in hypothesis_ledger.md and loops back to Turn 4. Any user pushback must survive BOTH a brand-new PUSHBACK_STRESS_TEST DA subagent AND a brand-new SAC re-verdict.
```

---

## Turn 6: Falsifiable Test Spec (`spec.json`), Ledger Update & Deterministic Validation

```text
Design the cleanest falsifiable test contract for [TARGET_TRACK] within [USER_RESOURCES] so I can run the experiment myself.

Inputs:
- Target track & interest areas: [TARGET_TRACK] | [INTEREST_AREAS] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Model access & ground-truth resources: [USER_RESOURCES]
- SAC-cleared hypothesis + competing/mundane baseline (from candidates.json): [PASTE_SURVIVING_CANDIDATES]
- Hypothesis Ledger, Scoop-Check & Fresh DA findings: [PASTE_LEDGER_SCOOP_AND_DA]

Output spec.json conforming 1:1 to spec-schema.json including target_track, interest_areas, model_access, grounding_mode ("full_text" or "abstract_only"), optional workshop_justification, user_resources (with timeline_days), lit_review_audit (scoop_check_done=true, >=2 distinct scoop_check_queries, >=2 concept_primitives_searched), devils_advocate_audit (fresh_subagent_used=true, strongest_kill_argument, how_addressed), and hypotheses (each non-mundane hypothesis with distilled_title <=12 words, >=2 structured first_principles_assumptions incl. >=1 untested_linchpin/fragile_convention, optional structured cross_domain_bridge, plus mundane baseline and >=2 shared {up, down, flat} tests):
1. Stage A (first_experiment with experiment_stage="stage_a", <=10–15% of budget with 1.3x retry buffer):
   evaluation_split_id (disjoint from previously_used_splits), one_sentence_hypothesis, exact named datasets/columns & pinned snapshots, conditions & num_seeds/deterministic_eval, strongest matched baseline (compute/API/tuning/harness parity), primary + guardrail metrics, key control + Popperian implication check, numerical falsification bar using exact Welch 2 <= df <= 4 (t_crit 2.78–4.30 for n=3) + Holm-Bonferroni p_adj_holm < 0.05 across arms + paired item-level CI, asymmetric null-result plan + bug-vs-null diagnostic, Stage A resource_estimate, AND anti_niche_audit (who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, why_not_narrow_patch).
2. Stage B (stage_b_spotlight_plan — unlocked ONLY if Stage A passes; required for main_spotlight_oral):
   generalization_axes (>=2 pinned model families/scales/domains on disjoint Stage B splits), key_ablations, failure_boundary_test, and Stage B resource_estimate (verifying Stage A + Stage B <= total [USER_RESOURCES]).

Validate with `validate_hypothesis_spec.py --input spec.json`, update hypothesis_ledger.md with the locked Round-1 test contract, and stop so I can run the experiment.
```
