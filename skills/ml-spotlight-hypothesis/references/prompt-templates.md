# Copy-Paste Anti-Drift Hypothesis Templates (Turns 0–6)

Start here when you have **no initial hypothesis and no initial code**—only broad interest areas and your stated ground-truth resources. Every turn deploys **parallel read-only subagent swarms** (`ml-frontier-scout`, strictly isolated `ml-basin-ideator`, 2–4 single-mission `ml-devils-advocate` panels, and 2-chair unanimous `ml-sac-reviewer` panels) and weaves **papers + technical blogs, lab reports/system cards, OpenReview critiques, and public repos** into every stage.

Placeholders:
- `[TARGET_TRACK]` — `main_spotlight_oral` (default: NeurIPS/ICLR/ICML Main-Track Spotlight/Oral) OR `workshop_oral` (ONLY if explicitly targeting a workshop).
- `[WORKSHOP_JUSTIFICATION]` — Required ONLY if `[TARGET_TRACK]` is `workshop_oral` (else write `N/A — main track`).
- `[INTEREST_AREAS]` — Broad ML/AI-agent topics, themes, or curiosities (+ optional liked papers).
- `[USER_RESOURCES]` — Your ground-truth GPUs/VRAM, GPU-hours, disk space (GB), API keys & USD cap, `model_access` (`black-box` / `open-weights` / `hybrid`), and `timeline_days`.

---

## Turn 0: Intake, Ledger Init, Resource Check & Unanchored Multi-Lens Harvest (ZERO Pre-Baked Basins!)

```text
I am starting an empirical ML / AI-agent research project with NO initial hypothesis, NO initial code, and NO pre-baked basin taxonomy. Treat my stated resources as ground truth—never profile hardware, inspect .env, write experiment code, or draft paper prose.

Context:
- Target track: [TARGET_TRACK] (Workshop justification if applicable: [WORKSHOP_JUSTIFICATION])
- Broad interest areas: [INTEREST_AREAS]
- Ground-truth resources: [USER_RESOURCES]

Anti-Drift, Dynamic Discovery & Brutal Honesty Rules: If any critical limit in [USER_RESOURCES] is missing, pause and ask first—never guess. NEVER guess "top 5 debates" OR invent/pre-split orthogonal basin names from pretraining memory BEFORE harvesting real sources! Do NOT pretend wide coverage in a single thread, do NOT shrink question importance to fit my resources (shrink only the apparatus), and be brutally honest if my preferred sub-problem is dead-on-arrival.

Execute in order:
1. Initialize hypothesis_ledger.md (Project & Ground-Truth Context incl. top-level model_access and Current Distilled Working Title, Atomic Assumption Tracker, Budget Ledger at $0/0h spent + Timeline Days, Emergent Basins set to [PENDING TURN-1 CORPUS CLUSTERING], empty Abandoned Basins & Concept Primitives, Verified Literature & Grey-Lit Registry, Subagent Fan-Out Log, DA & SAC Audit Log).
2. Brutal Resource & Access Reality Check: Strictly from [USER_RESOURCES] and model_access, state bluntly which experimental scales/interventions are dead-on-arrival vs. feasible (without pre-slicing [INTEREST_AREAS] into static subfield buckets!).
3. Strip [INTEREST_AREAS] into domain-neutral concept_primitive + target_assumption probes and SPAWN PARALLEL ml-frontier-scout subagents (EXPLORATORY_LENS_SCOUT mode) IN ONE TURN partitioned strictly by EVIDENCE / RETRIEVAL LENS (ZERO pre-invented basin buckets!):
   - Scout 1 (probe:landscape): Broad surveys, position papers & high-citation anchors
   - Scout 2 (probe:bleeding_edge): Newest 0–1 yr preprints & recent venue Orals/Spotlights
   - Scout 3 (probe:critique): Failures, pitfalls, "rethinking", negative results & assumption critiques
   - Scout 4 (probe:synonym): Domain-neutral concept-primitive synonyms across adjacent communities (auto-bypassing --arxiv-cats)
   - Scout 5 (probe:reports_blogs): Active frontier lab technical reports, model/system cards & domain engineering blogs
   - Scout 6 (probe:openreview_repos): OpenReview meta-reviews/rebuttals (or domain-equivalent forums) & GitHub/benchmark issue trackers
   (Plus dynamic seed:<user_phrase> scouts if [INTEREST_AREAS] contains multiple distinct interest phrases.)
4. Consolidate scout outputs into structured queries.json (40–80 papers using probe:*/seed:* axes + concept_primitive + target_assumption) AND grey_lit.json (10–20 non-paper frontier sources with explicit source_type: "blog"|"tech_report"|"openreview"|"repo_or_benchmark").

Run unchained via `lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md` now if online (omit --arxiv-cats unless homonym noise requires filtering); otherwise stop, ask me for papers/blogs/reports, log them into lit_wide_scan.json, and run `lit_harvest.py audit-corpus --input lit_wide_scan.json --mode wide_scan`. Never fabricate citations.
```

---

## Turn 1: Bottom-Up Emergent Basin Discovery (From Corpus!), Parallel Digest Funnel & `frontier_map.md`

```text
Using ONLY the real sources harvested from Turn 0 ([PASTE_HARVEST_SUMMARY_IF_OFFLINE]):
1. Verify Turn-0 retrieval diversity (>=30–40 scanned sources incl. >=20 papers + 10–20 blogs/reports/OpenReview/repos, >=3 non-overlapping retrieval probes, >=2 concept primitives, >=3–5 critiques, bleeding-edge + canonical + foundational horizons).
2. Discover Orthogonal Basins STRICTLY BOTTOM-UP From the Harvested Corpus (ZERO Pre-Baked Menu, ZERO Fixed Count!): Cluster the actual Turn-0 papers, lab reports, blogs, OpenReview critiques, and repos around the real empirical fault lines, citation neighborhoods, competing causal levers, and Pro-vs-Critique clashes observed in the corpus. Let BOTH the basin names and the number of basins emerge purely from the data! Tag each source's corpus-derived "emergent_basins" in lit_clustered.json and run `lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins` to verify empirical separation (Jaccard < 0.7; merge overlapping clusters, or run missing synonym/critique probes if <2 orthogonal clusters emerge).
3. Extract ALL genuinely distinct macro debates supported by >=2–3 real harvested sources (ideally pro vs. critique), decompose underlying assumptions from first principles (invariant vs. untested_linchpin / fragile_convention), and map each debate to a compact apparatus fitting [USER_RESOURCES].
4. Select the highest-signal sources spanning all emergent debates (including >=4 critiques AND top lab reports, blogs, OpenReview threads, and repo post-mortems). SPAWN 1 PARALLEL ml-frontier-scout (FULL_TEXT_DIGEST_READER) PER 2–3 ASSIGNED SOURCES IN ONE TURN so each genuinely reads full tables, appendices, blog post-mortems, and OpenReview rebuttals! Merge verified digests into full_text_digests.md (>=8 full texts on main_spotlight_oral, >=4 on workshop_oral), save frontier_map.md, and update hypothesis_ledger.md:
Emergent Basin | Concept Primitive | Source Type (paper/tech_report/blog/openreview/repo) | Source & Year | Stance (Pro/Critique) | Widely Assumed Claim | Atomic Assumptions (invariant / verified / untested_linchpin / fragile_convention) | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction or Crack | Provenance ([FULL TEXT READ] / [BLOG / NON-PEER-REVIEWED] / [ABSTRACT ONLY])

Rules: Exclude baselines/datasets violating [USER_RESOURCES]; NEVER mark an unverified blog/marketing claim as verified without inspected controlled evidence (treat it as untested_linchpin or fragile_convention); admit plainly whenever full text was not read; tag recalled facts [UNVERIFIED — CHECK MANUALLY].
```

---

## Turn 2: 2×2 Hindsight-Obvious Gap Filter + Dynamic Unchained Donor-Field & Grey-Lit Scouts

```text
From frontier_map.md and full_text_digests.md, reason from first principles to break each candidate gap into atomic assumptions (invariant | verified | untested_linchpin | fragile_convention)—verifying zero invariant/verified premises are already falsified in frontier_map.md—and extract macro gaps spanning >=2 corpus-emergent basins where testing ONE untested_linchpin or deleting ONE fragile_convention yields a standout Spotlight/Oral paper within [USER_RESOURCES]. Do NOT propose methods yet.

Before keeping ANY gap, apply the 4 Spotlight/Oral Filters (for BOTH main_spotlight_oral and workshop_oral) and DELETE failures immediately:
1. <=12-Word Title / <=20-Word Hallway Filter: Can the core insight distill into a crisp <=12-word paper title and <=20-word hallway pitch without jargon stacks?
2. Surprising Ex Ante, Inevitable in Hindsight (2x2 Test): Hard to see BEFORE someone proves it (kills boring ex-ante truisms & variations), YET feels natural and forehead-slappingly clean IN HINDSIGHT once stated (kills baroque Rube Goldberg gimmicks)?
3. Anti-Variation / Anti-Patchwork Filter: Reject same-subfield variations, 4-adjective stacks, micro-percentile subsets, and lazy same-subfield "bolt X + Y" mashups—while welcoming structural cross-domain bridges that DELETE complexity.
4. High-Stakes Filter: Does it change how practitioners train, prompt, evaluate, or spend compute/API dollars?

NEXT, strip all domain/model brand names from each surviving untested_linchpin down to its pure domain-neutral concept_primitive, run an UNCHAINED cross-field probe (zero category filter) to discover dynamically WHICH unrelated disciplines actually publish on that exact primitive (ZERO preset donor-field menu!), and SPAWN PARALLEL ml-frontier-scout subagents IN ONE TURN:
- 1 BRIDGE_DONOR_SCOUT per dynamically discovered unrelated discipline (hunting donor papers AND seminal engineering write-ups/repos)
- 1–2 grey-lit reality-check scouts checking whether any surviving untested_linchpin is already answered or debunked in active lab blogs, system cards, OpenReview critiques, or GitHub issue trackers!
Merge into bridge_queries.json + bridge_grey_lit.json and run `lit_harvest.py search --queries-file bridge_queries.json --extra-sources bridge_grey_lit.json --per-query 6 --mode bridge --output lit_bridges.json --markdown-out lit_bridges.md` (append verified bridges & grey-lit checks to frontier_map.md).

If literature + grey-lit are thin, suggest ONE tiny exploratory probe (50–200 examples on a dedicated discovery split logged in hypothesis_ledger.md—NEVER the final evaluation split!) that I can run before Turn 3.
```

---

## Turn 3: Dynamic Strictly Isolated Parallel Basin/Bridge Ideation (`ml-basin-ideator`s → `candidates.json`)

```text
Do NOT brainstorm competing hypotheses sequentially in one thread! SPAWN STRICTLY ISOLATED ml-basin-ideator subagents IN PARALLEL IN ONE TURN scaled dynamically to Turn 1 & Turn 2 (zero visibility into sibling ideators!) using our surviving macro gaps ([PASTE_GAPS_OR_PROBE_SLICES]):
- 1 ORTHOGONAL_BASIN_SYNTHESIS ideator per surviving corpus-emergent basin from Turn 1 (receiving ONLY its assigned basin's slice of frontier_map.md + full_text_digests.md incl. relevant blogs/reports/OpenReview critiques)
- 1 CROSS_DOMAIN_BRIDGE_SYNTHESIS ideator per verified Turn-2 dynamically discovered donor field (ONLY if genuine structural bridges survived Turn 2; zero decorative analogies!)
- 1 MUNDANE_CONFOUNDER_DESIGNER ideator designing the sharpest matched-cost mundane baseline (is_mundane_baseline=true) & negative control!
(Allow any ideator to emit an honest ABSTAIN if its basin/bridge cannot clear Spotlight/Oral hindsight-obviousness.)

Assemble the non-overlapping winners into candidates.json (3–4 non-mundane hypotheses spanning >=2–3 distinct basins + >=1 mundane baseline) with top-level target_track ([TARGET_TRACK]), optional workshop_justification, interest_areas ([INTEREST_AREAS]), model_access, and user_resources ([USER_RESOURCES]). For each non-mundane hypothesis include:
1. id, distilled_title (<=12 plain words, zero stacked qualifiers; optional name), basin, concept_primitive, archetype, and optional earned cross_domain_bridge ({donor_field, imported_invariant, deleted_complexity, donor_implied_prediction}).
2. first_principles_assumptions (2–5 atomic items: {id, assumption, kind: invariant | verified | untested_linchpin | fragile_convention, if_false}—untested_linchpin must be an atomic causal premise, NEVER a % restatement of H1).
3. hallway_pitch (<=20 plain words) + 1-line Hindsight-Inevitability Check.
4. sac_significance_pitch (1 sentence) & plain 1–2 sentence mechanism.
5. resource_estimate fitting [USER_RESOURCES] (1.3x retry buffer).
6. predictions: Same-Test Prediction Matrix ({up, down, flat}) across >=2 shared tests mapped directly to the untested_linchpin.

Validate with `validate_hypothesis_spec.py --input candidates.json`, log ideator count in hypothesis_ledger.md, and do NOT force a winner yet—trigger Turn 4 automatically on any drift/collapse warning or let me kill weak bets first.
```

---

## Turn 4: Parallel DA Autopsy (4a) & Parallel Multi-Agent Escape Jumps (4b)

**Step 4a — Spawn 2–3 PARALLEL isolated `ml-devils-advocate` subagents (`DRIFT_AUTOPSY` mode across orthogonal lenses) with raw files ONLY:**
```text
You are a read-only Devil's Advocate panel member (DRIFT_AUTOPSY mode, assigned lens: [ASSUMPTION_AND_HINDSIGHT | CONFOUNDER_AND_BASELINE | SCOOP_AND_GREY_LIT]). Rely ONLY on the raw artifacts below—zero ideation chat history!
- Target track: [TARGET_TRACK] | Interest areas: [INTEREST_AREAS]
- Persistent Hypothesis Ledger: [PASTE_OR_LINK_HYPOTHESIS_LEDGER]
- Raw Harvest, Full-Text Digests & Frontier Map: [PASTE_OR_LINK_LIT_WIDE_SCAN_MD] | [PASTE_OR_LINK_FULL_TEXT_DIGESTS] | [PASTE_OR_LINK_FRONTIER_MAP]
- Drifted batch (candidates.json): [PASTE_OR_LINK_CANDIDATES]

Expose: (1) the unlisted hidden assumption (A_hidden) or inherited fragile_convention shared by ALL candidates' assumption trees, (2) why a sharp human rejects this batch in 3 seconds (variation lock-in, 5-line baseline beats it, blog/OpenReview critique already discredits it, bloated title, ex-ante truism, or hindsight-unnatural Rube Goldberg contrivance), and (3) which convention to invert/delete from first principles plus 1–2 untouched orthogonal [INTEREST_AREAS] basins or distant-field structural bridges to escape to.
```

**Step 4b — Retire dead basin & concept primitive, then launch 2–3 Jump Scouts + 3–5 Isolated Escape Ideators:**
```text
Using the parallel Devil's Advocate autopsy panel above, update hypothesis_ledger.md to RETIRE both the drifted basin (abandoned_basins) AND its dead concept_primitive (abandoned_concept_primitives), then:
1. Spawn 2–3 PARALLEL ml-frontier-scout subagents scanning the untouched jump basin, distant-field donor literature, AND relevant blogs/lab reports/OpenReview critiques into jump_queries.json + jump_grey_lit.json, and run `lit_harvest.py search --queries-file jump_queries.json --extra-sources jump_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_jump.json --markdown-out lit_jump.md`.
2. Spawn 3–5 STRICTLY ISOLATED ml-basin-ideator subagents IN PARALLEL (zero sibling visibility):
   - Jump A (CONSENSUS_INVERSION_SYNTHESIS): Negate a major belief in [INTEREST_AREAS] into a bold, simple hypothesis.
   - Jump B (ORTHOGONAL_BASIN_SYNTHESIS): Untouched corpus-emergent basin (or freshly discovered lever from unanchored scouting) AND distinct concept_primitive.
   - Jump C (CROSS_DOMAIN_BRIDGE_SYNTHESIS): Clean, proven invariant from a SEEMINGLY UNRELATED discipline that deletes complexity so the idea feels surprising ex ante yet inevitable in hindsight.
   - Mundane Designer (MUNDANE_CONFOUNDER_DESIGNER): Sharpest matched-cost mundane baseline.
Verify distinct {up, down, flat} Same-Test predictions and save updated candidates.json. Honesty Gate: if nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and stop.
```

---

## Turn 5: Parallel Scoop Scouts (3–5), Draft `spec.json`, Parallel DA Panel (3–4) & 2-Chair Unanimous SAC Gate

```text
1. FIRST spawn 3–5 PARALLEL ml-frontier-scout subagents (SCOOP_AND_BASELINE_SCOUT + FULL_TEXT_DIGEST_READER) IN ONE TURN:
   - Scout 1: Brand-free domain-neutral (zero ML/model acronyms) + inverse/assumption-falsification academic queries across >=2 axes (scoop_queries.json; omit ML --arxiv-cats for cross-field checks)
   - Scout 2: Recent frontier lab blogs, technical reports & model/system cards (last 0–18 months)
   - Scout 3: OpenReview submissions, rebuttals & rejected papers testing the same untested_linchpin
   - Scout 4: GitHub repos, benchmark leaderboards & 5-line unsexy community baselines
   Merge grey-lit hits into scoop_grey_lit.json and run `lit_harvest.py search --queries-file scoop_queries.json --extra-sources scoop_grey_lit.json --per-query 8 --sort relevance --since-year <YYYY-1> --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md`. Spawn 1–2 parallel FULL_TEXT_DIGEST_READER scouts on the top 2–3 closest scoop hits (papers or reports/blogs) and append digests to full_text_digests.md. (If offline, STOP, ask me for search results, log into lit_scoop_check.json, and run audit-corpus—never set scoop_check_done=true from memory!)

2. SECOND draft the FULL spec.json conforming to spec-schema.json (including hypotheses, first_experiment with target_assumption_ids & disjoint evaluation_split_id, stage_b_spotlight_plan, and full lit_review_audit) BEFORE spawning the DA & SAC panels!

3. THIRD spawn a PARALLEL 3–4 SINGLE-MISSION ml-devils-advocate PANEL (PRE_RUN_RED_TEAM mode—never in-thread and never reusing earlier subagents!) IN ONE TURN passing ONLY neutral raw files (drafted spec.json, hypothesis_ledger.md, lit_wide_scan.md, lit_bridges.md, full_text_digests.md, frontier_map.md, lit_scoop_check.json/md):
   - DA 1 (CONFOUNDER_AND_BASELINE): Simplest 5-line unsexy baseline, harness parity, Popperian loopholes, dataset/column execution-gap risks
   - DA 2 (SCOOP_AND_GREY_LIT): Prior work across arXiv, lab blogs, OpenReview, GitHub repos + queries_executed blind spots (run any missing queries before Step 4!)
   - DA 3 (ASSUMPTION_AND_HINDSIGHT): Missing A_hidden, assumption theater, target_assumption_ids, distilled_title (<=12w), 2x2 hindsight-naturalness, 3-part Cross-Domain Transfer audit
   - DA 4 (RESOURCE_AND_STATS): Stage A+B math (1.3x buffer), VRAM/disk/timeline, exact Welch df, Holm multiplicity, split hygiene

4. FOURTH spawn a PARALLEL 2-CHAIR ml-sac-reviewer PANEL IN ONE TURN weighing the raw artifacts AND ALL DA panel reports:
   - Chair A: Novelty, First-Principles Distillation, 2x2 Hindsight-Obviousness & Cross-Domain Scope
   - Chair B: Empirical Rigor, 5-Line Baselines, Stats, Split Hygiene & Stage A+B Resource Realism
   Require explicit SUSTAINED / OVERRULED adjudication of DA kill-arguments, 3-second sniff, 3/10 rejection meta-review, and calibrated verdict from BOTH chairs.

Unanimous Gate Rule (Stricter Chair Verdict Governs): ONLY if BOTH chairs rule SPOTLIGHT/ORAL CONTENDER — READY TO TEST (or WORKSHOP ORAL CONTENDER — READY TO TEST) (unanimous_contender=true) proceed to Turn 6. REVISE SPECIFIC FLAW requires fixing + fresh 2-chair SAC re-audit. POSTER-CEILING requires elevating/simplifying (or jumping via Turn 4) + fresh DA & SAC panels. REJECT / NICHE-LOCAL-MINIMUM retires dead basins & concept primitives in hypothesis_ledger.md and loops to Turn 4. Any user pushback must clear BOTH a fresh 2-DA PUSHBACK_STRESS_TEST panel AND a fresh 2-chair SAC confirmation.
```

---

## Turn 6: Parallel Live Grounding (1–2 Scouts), Finalize & Validate `spec.json`, Lock Ledger

```text
Finalize the unanimously SAC-cleared spec.json for [TARGET_TRACK] within [USER_RESOURCES] so I can run the experiment myself.

Inputs:
- Target track & interest areas: [TARGET_TRACK] | [INTEREST_AREAS] (Workshop justification: [WORKSHOP_JUSTIFICATION])
- Model access & ground-truth resources: [USER_RESOURCES]
- Drafted SAC-cleared spec.json + DA/SAC panel reports: [PASTE_DRAFT_SPEC_AND_AUDITS]

Execute in order:
1. Spawn 1–2 PARALLEL ml-frontier-scout (EXECUTION_GROUNDING_VERIFIER) subagents to verify live public dataset cards, exact split names & column schemas, baseline GitHub repo URLs/commits, pinned API model snapshots, and current API pricing docs so zero hallucinated splits or outdated prices remain.
2. Ensure spec.json conforms 1:1 to spec-schema.json including ALL required fields:
   - Top-level: target_track, interest_areas, model_access, grounding_mode ("full_text" or "abstract_only"), optional workshop_justification, user_resources (with timeline_days), lit_review_audit (wide_scan_papers, full_text_papers_read, basins_covered, critical_negative_papers, grey_lit_sources_checked, scoop_check_done=true, >=2 distinct scoop_check_queries, >=2 concept_primitives_searched), devils_advocate_audit (round=1, fresh_subagent_used=true, panel_size, strongest_kill_argument, how_addressed), sac_review_audit (round=1, fresh_subagent_used=true, panel_size=2, unanimous_contender=true, verdict, da_adjudication), and subagent_coverage_audit (parallel_scouts_spawned, parallel_ideators_spawned, parallel_da_panel_size, parallel_sac_panel_size, subagent_roles_summary).
   - hypotheses: winning hypothesis (id, distilled_title <=12 words, optional name, basin, concept_primitive, archetype, 2–5 atomic first_principles_assumptions incl. >=1 untested_linchpin/fragile_convention, optional cross_domain_bridge with donor_implied_prediction, hallway_pitch, sac_significance_pitch, mechanism, resource_estimate, predictions) + mundane baseline (is_mundane_baseline=true, mechanism, predictions) across >=2 shared {up, down, flat} tests.
   - first_experiment (experiment_stage="stage_a", <=10–15% of budget with 1.3x retry buffer): target_assumption_ids, disjoint evaluation_split_id + previously_used_splits, one_sentence_hypothesis, conditions, strongest_baseline, baseline_compute_parity, primary_metric, guardrail_metric, key_control, popperian_implication_check, pilot_kill_test, falsification_criterion (exact Welch 2 <= df <= 4, t_crit 2.78–4.30 for n=3, Holm p_adj_holm < 0.05, paired item-level bootstrap CI if deterministic), null_result_rules_out, null_result_does_not_rule_out, bug_vs_null_diagnostic, num_seeds, deterministic_eval, resource_estimate, and anti_niche_audit (who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, why_not_narrow_patch).
   - stage_b_spotlight_plan (required for main_spotlight_oral): generalization_axes (>=2 pinned model families/scales/domains on disjoint Stage B splits), key_ablations, failure_boundary_test, and resource_estimate (Stage A + Stage B <= total [USER_RESOURCES]).
3. Validate with `validate_hypothesis_spec.py --input spec.json` (0 errors), update hypothesis_ledger.md with the locked Round-1 test contract, Subagent Fan-Out Log, and DA/SAC panel audit log, and stop so I can run the experiment.
```
