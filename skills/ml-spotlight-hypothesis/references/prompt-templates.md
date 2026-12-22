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
1. Initialize hypothesis_ledger.md (Project & Ground-Truth Context incl. top-level model_access and Current Distilled Working Title, Atomic Assumption Tracker, Budget Ledger at $0/0h spent + Timeline Days, empty Abandoned Basins & Concept Primitives, Verified Lit Registry, DA & SAC Audit Log).
2. First-Principles Bottleneck & Brutal Resource Reality Check: Decompose [INTEREST_AREAS] from first principles into its fundamental causal constraints (information, optimization, data/environment, inference/compute, measurement) rather than surface buzzwords, and state bluntly which sub-problems are dead-on-arrival on [USER_RESOURCES] vs. which Spotlight/Oral archetypes fit cleanly.
3. Decompose [INTEREST_AREAS] into first-principles `concept_primitive` mechanisms and testable `target_assumption` hypotheses FIRST (do NOT search solely by trendy method acronyms!). Build queries.json as structured objects ([{"axis": "<basin>[:critique|:synonym]", "concept_primitive": "...", "target_assumption": "...", "query": "..."}], 9–12 queries targeting 40–80 unique papers) AND run concept-space web searches for 5–15 high-signal non-paper sources (lab technical reports/system cards, researcher/engineering blogs, OpenReview critiques, public repo/benchmark post-mortems) saved to grey_lit.json ([{"title", "url", "source_type": "blog"|"tech_report"|"openreview"|"repo_or_benchmark", "year", "venue", "matched_axes", "matched_concepts", "matched_assumptions", "abstract", "full_text_read"}]) across ALL 4 diversity axes:
   - >=3 orthogonal problem basins DERIVED SPECIFICALLY FROM causal levers in [INTEREST_AREAS] (NOT a fixed global menu) querying underlying concept primitives + broad landscape surveys + practitioner reports
   - 3–4 "<basin>:critique" assumption-falsification queries explicitly attacking inherited assumptions ("fails", "rethinking", "illusion", "bias", "matched compute") incl. critical blogs & OpenReview threads
   - Bleeding-edge preprints & recent lab reports/blogs (0–1 yr) + accepted venue papers (1–3 yrs) + foundational classics (via --snowball-top >= number of basins)
   - Concept-space synonyms ("<basin>:synonym", automatically bypassing ML --arxiv-cats) translating each concept_primitive across adjacent communities (statistics, control, systems, theory, sciences). (Targeted distant-field bridge:* queries run in Turn 2 once linchpin assumptions are grounded.)

Run via `lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md` now if online (adapting --arxiv-cats to [INTEREST_AREAS]); otherwise stop, ask me for papers/blogs/reports, log them into lit_wide_scan.json, and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan`. Never fabricate citations.
```

---

## Turn 1: Evidence-Driven Debate Clustering, Compact Full-Text Funnel & `frontier_map.md`

```text
Using ONLY the real sources harvested from Turn 0 ([PASTE_HARVEST_SUMMARY_IF_OFFLINE]):
1. Verify 4-axis + source-type diversity (>=30–40 scanned sources incl. >=20 papers + 5–15 blogs/reports/OpenReview/repos, >=3 effective non-overlapping orthogonal basins tailored to [INTEREST_AREAS], >=2 concept primitives, >=3–5 critiques, bleeding-edge + canonical + foundational horizons). Refine/split/rename basins if Jaccard overlap >0.7 or sharper orthogonal levers emerge.
2. Extract ALL genuinely distinct macro debates that actually emerge from the harvested papers, blogs, lab reports, OpenReview critiques, and repos (typically 3–8—zero arbitrary count, zero padding). Every debate MUST cite >=2–3 real harvested sources (ideally conflicting pro vs. critique sources), decompose its underlying assumptions from first principles (invariant vs. untested_linchpin / fragile_convention where Pro and Critique clash), and show a compact apparatus fitting [USER_RESOURCES].
3. Select the top 8–15 sources across those debates (including >=4 critiques and top blogs/reports). Inspect >=8 full texts on main_spotlight_oral (>=4 on workshop_oral) via direct deep reads and/or compact structured digests saved to full_text_digests.md (3–5 bullet rows per source citing Table/Appendix/section via read-only subagents so raw PDFs/pages don't poison context), save frontier_map.md, and log verified counts, grey_lit_sources_checked, basins, concept primitives, and URLs into hypothesis_ledger.md:
Basin | Concept Primitive | Source Type (paper/tech_report/blog/openreview/repo) | Source & Year | Stance (Pro/Critique) | Widely Assumed Claim | Atomic Assumptions (invariant / verified / untested_linchpin / fragile_convention) | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction or Crack | Provenance ([FULL TEXT READ] / [BLOG / NON-PEER-REVIEWED] / [ABSTRACT ONLY])

Rules: Exclude baselines/datasets violating [USER_RESOURCES]; NEVER mark an unverified blog/marketing claim as verified without inspected controlled evidence (treat it as untested_linchpin or fragile_convention); admit plainly whenever full text was not read; tag recalled facts [UNVERIFIED — CHECK MANUALLY].
```

---

## Turn 2: 2×2 Hindsight-Obvious & Anti-Niche Gap Filter + Targeted Distant-Field Bridge Harvest

```text
From frontier_map.md, reason from first principles to break each candidate gap into atomic assumptions (invariant | verified | untested_linchpin | fragile_convention)—verifying zero invariant/verified premises are already falsified by a critique paper in frontier_map.md—and extract 3–5 macro gaps spanning >=2 distinct basins where testing ONE untested_linchpin or deleting ONE fragile_convention yields a standout Spotlight/Oral paper within [USER_RESOURCES]. Do NOT propose methods yet.

Before keeping ANY gap, apply the 4 Spotlight/Oral Filters (for BOTH main_spotlight_oral and workshop_oral) and DELETE failures immediately:
1. <=12-Word Title / <=20-Word Hallway Filter: Can the core insight distill into a crisp <=12-word paper title and <=20-word hallway pitch without jargon stacks?
2. Surprising Ex Ante, Inevitable in Hindsight (2x2 Test): Hard to see BEFORE someone proves it (kills boring ex-ante truisms & variations), YET feels natural and forehead-slappingly clean IN HINDSIGHT once stated (kills baroque Rube Goldberg gimmicks)?
3. Anti-Variation / Anti-Patchwork Filter: Reject same-subfield variations, 4-adjective stacks, micro-percentile subsets, and lazy same-subfield "bolt X + Y" mashups—while welcoming structural cross-domain bridges that DELETE complexity.
4. High-Stakes Filter: Does it change how practitioners train, prompt, evaluate, or spend compute/API dollars?

NEXT, strip all ML/model brand names from each surviving untested_linchpin down to its pure domain-neutral concept_primitive, write bridge_queries.json ([{"axis": "bridge:<donor_concept>", "concept_primitive": "...", "target_assumption": "...", "query": "..."}]), and run `lit_harvest.py search --queries-file bridge_queries.json --per-query 6 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md` (automatically unchained from ML --arxiv-cats) probing SEEMINGLY UNRELATED disciplines living in the same concept space—append verified bridges to frontier_map.md.

If literature alone is thin, suggest ONE tiny exploratory probe (50–200 examples on a dedicated discovery split logged in hypothesis_ledger.md—NEVER the final evaluation split!) that I can run before Turn 3.
```

---

## Turn 3: Multi-Basin & Cross-Domain Synthesis Portfolio (`candidates.json`)

```text
Generate a portfolio of 3–4 Spotlight-caliber hypotheses spanning >=2–3 DISTINCT BASINS derived from [INTEREST_AREAS] using our surviving macro gaps ([PASTE_GAPS_OR_PROBE_SLICES]), paired with >=1 mundane/confounder baseline (is_mundane_baseline=true). Do NOT produce minor variations of existing methods.

Earned Cross-Domain Synthesis (No Metaphor Laundering): Include 1–2 candidates importing a verified Turn-2 distant-field mechanism via structured cross_domain_bridge ({donor_field, imported_invariant, deleted_complexity, donor_implied_prediction}) passing the Metaphor-Strip, Complexity-Reduction, and Non-Obvious Prediction checks—ONLY if a genuine structural bridge survived Turn 2 (never invent decorative analogies).

Include top-level target_track ([TARGET_TRACK]), optional workshop_justification, interest_areas ([INTEREST_AREAS]), model_access, and user_resources ([USER_RESOURCES]) in candidates.json.

For each non-mundane hypothesis include:
1. id, distilled_title (<=12 plain words, zero stacked qualifiers; optional name), basin, concept_primitive, archetype, and optional cross_domain_bridge. (If consensus_refutation, cite >=2 consensus papers + faithful baseline parity.)
2. first_principles_assumptions (2–5 atomic items: {id, assumption, kind: invariant | verified | untested_linchpin | fragile_convention, if_false}—untested_linchpin must be an atomic causal premise, NEVER a compound % restatement of H1; fragile_convention must state the field's inherited default with exact if_false polarity).
3. hallway_pitch (<=20 plain words) + 1-line Hindsight-Inevitability Check (why hard to see ex ante, yet natural once shown).
4. sac_significance_pitch (1 sentence) & plain 1–2 sentence mechanism.
5. resource_estimate fitting [USER_RESOURCES] (verify arithmetic with 1.3x retry buffer).
6. predictions: Same-Test Prediction Matrix ({up, down, flat}) across >=2 shared tests mapped directly to the untested_linchpin.

Save candidates.json, validate it with `validate_hypothesis_spec.py --input candidates.json`, and do NOT force a winner yet—trigger Turn 4 automatically on any drift/collapse validator warning or let me kill weak bets first.
```

---

## Turn 4: Fresh-Subagent Devil's Advocate Autopsy (4a) & 3 Hard Escape Jumps (4b)

**Step 4a — Run inside a BRAND-NEW isolated `ml-devils-advocate` subagent (`DRIFT_AUTOPSY` mode; or a fresh chat if subagents are unavailable) with raw files ONLY:**
```text
You are a read-only Devil's Advocate (DRIFT_AUTOPSY mode). Rely ONLY on the raw artifacts below—zero ideation chat history!
- Target track: [TARGET_TRACK] | Interest areas: [INTEREST_AREAS]
- Persistent Hypothesis Ledger: [PASTE_OR_LINK_HYPOTHESIS_LEDGER]
- Raw Harvest & Frontier Map: [PASTE_OR_LINK_LIT_WIDE_SCAN_MD] | [PASTE_OR_LINK_FRONTIER_MAP]
- Drifted batch (candidates.json): [PASTE_OR_LINK_CANDIDATES]

Expose: (1) the unlisted hidden assumption (A_hidden) or inherited fragile_convention shared by ALL candidates' assumption trees, (2) why a sharp human rejects this batch in 3 seconds (variation lock-in, bloated title, ex-ante truism, or hindsight-unnatural Rube Goldberg contrivance), and (3) which convention to invert/delete from first principles plus 1–2 untouched orthogonal [INTEREST_AREAS] basins or distant-field structural bridges to escape to.
```

**Step 4b — Main Orchestrator retires dead basin & concept primitive in `hypothesis_ledger.md` and executes 3 Hard Escape Jumps:**
```text
Using the fresh Devil's Advocate autopsy above, update hypothesis_ledger.md to RETIRE both the drifted basin (abandoned_basins) AND its dead concept_primitive (abandoned_concept_primitives), then execute 3 Hard Escape Jumps (discarding the old framing completely):
- Jump A (Invert Field Consensus): Negate a major belief in [INTEREST_AREAS] and derive 2 bold, simple hypotheses.
- Jump B (Untouched Interest-Area Basin & Concept Primitive): Jump to an untouched orthogonal basin AND distinct concept_primitive derived from [INTEREST_AREAS].
- Jump C (Cross-Domain Structural Bridge): Import a clean, proven invariant from a SEEMINGLY UNRELATED discipline that deletes complexity so the idea feels surprising ex ante yet inevitable in hindsight.

Run `lit_harvest.py search --queries-file jump_queries.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_jump.json --markdown-out lit_jump.md` on any unharvested basin/bridge, verify distinct {up, down, flat} Same-Test predictions, and save updated candidates.json. Honesty Gate: if nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and stop.
```

---

## Turn 5: Concept-Space Scoop-Check (Point 2 Lit), Draft `spec.json` & Brand-New DA + SAC Kill-Gate

```text
1. FIRST run a concept-space adversarial 15–30 source scoop-check via `lit_harvest.py search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --sort relevance --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md`: strip each candidate of its method buzzwords into 4–6 structured {axis, concept_primitive, target_assumption, query} entries across >=2 axes—MUST include >=1 brand-free domain-neutral query (zero ML/model acronyms) AND >=1 inverse / assumption-falsification query (omit ML --arxiv-cats for cross-field checks)—AND run a concept-space web check for recent lab blogs, technical reports, OpenReview threads, and GitHub repos saved to scoop_grey_lit.json so un-arXived scoops are caught. Inspect the FULL TEXT / ablation appendices (or full blog/report) of the top 2–3 closest scoop hits and append digests to full_text_digests.md. (If offline, STOP, ask me for search results, log them into lit_scoop_check.json, and run audit-corpus—never set scoop_check_done=true from memory!)

2. SECOND draft the FULL spec.json conforming to spec-schema.json (including hypotheses, first_experiment with target_assumption_ids & disjoint evaluation_split_id, stage_b_spotlight_plan, and full lit_review_audit) BEFORE spawning DA & SAC so both inspect the actual experimental contract!

3. THIRD spawn a BRAND-NEW isolated Devil's Advocate subagent (ml-devils-advocate in PRE_RUN_RED_TEAM mode—never in-thread and never reusing an earlier subagent!) passing ONLY drafted spec.json, hypothesis_ledger.md, lit_wide_scan.md (+ lit_bridges.md if run), full_text_digests.md, frontier_map.md, and lit_scoop_check.json/md to prosecute:
   - Missing hidden assumptions (A_hidden), assumption-table theater, target_assumption_ids alignment, distilled_title sharpness (<=12 words), variation lock-in, hindsight-naturalness, and 3-part Cross-Domain Transfer check
   - Simplest 5-line unsexy baseline missing from conditions, strongest mundane confounder, dataset/column execution-gap risks, Popperian loopholes, Stage A+B math, and blind spots in queries_executed (run any missing queries before Step 4!).

4. FOURTH spawn a BRAND-NEW isolated Senior Area Chair subagent (ml-sac-reviewer) weighing the raw artifacts above AND the DA prosecution report. Require explicit SUSTAINED / OVERRULED adjudication of DA's strongest kill-argument, 5-line baseline check, 3-second sniff + 2x2 hindsight-obviousness diagnosis, blunt 3/10 rejection meta-review, and Stage A+B resource math check.

Gate Rule: ONLY a SPOTLIGHT/ORAL CONTENDER — READY TO TEST (or WORKSHOP ORAL CONTENDER — READY TO TEST) verdict proceeds to Turn 6. REVISE SPECIFIC FLAW requires fixing the flaw + a fresh SAC re-audit. POSTER-CEILING (NEEDS ELEVATION) / WORKSHOP POSTER-CEILING requires elevating/simplifying from first principles (or jumping via Turn 4) + fresh DA & SAC. REJECT / NICHE-LOCAL-MINIMUM (ABANDON BASIN) retires dead basins & concept primitives in hypothesis_ledger.md and loops back to Turn 4. Any user pushback must survive BOTH a brand-new PUSHBACK_STRESS_TEST DA subagent AND a brand-new SAC re-verdict.
```

---

## Turn 6: Finalize `spec.json`, Deterministic Validation & Ledger Lock

```text
Finalize the SAC-cleared spec.json for [TARGET_TRACK] within [USER_RESOURCES] so I can run the experiment myself.

Inputs:
- Target track & interest areas: [TARGET_TRACK] | [INTEREST_AREAS] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Model access & ground-truth resources: [USER_RESOURCES]
- Drafted SAC-cleared spec.json + DA/SAC audit notes: [PASTE_DRAFT_SPEC_AND_AUDITS]

Ensure spec.json conforms 1:1 to spec-schema.json including ALL required fields:
- Top-level: target_track, interest_areas, model_access, grounding_mode ("full_text" or "abstract_only"), optional workshop_justification, user_resources (with timeline_days), lit_review_audit (wide_scan_papers, full_text_papers_read, basins_covered, critical_negative_papers, grey_lit_sources_checked, scoop_check_done=true, >=2 distinct scoop_check_queries, >=2 concept_primitives_searched), devils_advocate_audit (round=1, fresh_subagent_used=true, strongest_kill_argument, how_addressed), and sac_review_audit (round=1, fresh_subagent_used=true, verdict, da_adjudication).
- hypotheses: winning hypothesis (id, distilled_title <=12 words, optional name, basin, concept_primitive, archetype, 2–5 atomic first_principles_assumptions incl. >=1 untested_linchpin/fragile_convention, optional cross_domain_bridge with donor_implied_prediction, hallway_pitch, sac_significance_pitch, mechanism, resource_estimate, predictions) + mundane baseline (is_mundane_baseline=true, mechanism, predictions) across >=2 shared {up, down, flat} tests.
- first_experiment (experiment_stage="stage_a", <=10–15% of budget with 1.3x retry buffer): target_assumption_ids, disjoint evaluation_split_id + previously_used_splits, one_sentence_hypothesis, conditions (named datasets/columns & pinned snapshots), strongest_baseline, baseline_compute_parity, primary_metric, guardrail_metric, key_control, popperian_implication_check, pilot_kill_test, falsification_criterion (exact Welch 2 <= df <= 4, t_crit 2.78–4.30 for n=3, Holm p_adj_holm < 0.05, paired item-level bootstrap CI if deterministic), null_result_rules_out, null_result_does_not_rule_out, bug_vs_null_diagnostic, num_seeds, deterministic_eval, resource_estimate, and anti_niche_audit (who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, why_not_narrow_patch).
- stage_b_spotlight_plan (required for main_spotlight_oral): generalization_axes (>=2 pinned model families/scales/domains on disjoint Stage B splits), key_ablations, failure_boundary_test, and resource_estimate (Stage A + Stage B <= total [USER_RESOURCES]).

Validate with `validate_hypothesis_spec.py --input spec.json` (0 errors), update hypothesis_ledger.md with the locked Round-1 test contract and DA/SAC audit log, and stop so I can run the experiment.
```
