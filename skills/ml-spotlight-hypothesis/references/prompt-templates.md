# Copy-Paste Anti-Drift Hypothesis Templates (Turns 0–6)

Start here when you have **no initial hypothesis and no initial code**—only broad interest areas and your stated ground-truth resources.

Placeholders:
- `[TARGET_TRACK]` — `main_spotlight_oral` (default: NeurIPS/ICLR/ICML Main-Track Spotlight/Oral) OR `workshop_oral` (ONLY if explicitly targeting a workshop).
- `[INTEREST_AREAS]` — Broad ML/AI-agent topics, themes, or curiosities (+ optional liked papers or deadline).
- `[USER_RESOURCES]` — Your ground-truth GPUs/VRAM, compute hours, disk space (GB), available API keys & USD cap, model access, and timeline.

---

## Turn 0: Unanchored 4-Axis Wide Harvest & Resource Reality Check (Point 1 Lit Review)

```text
I am starting an empirical ML / AI-agent research project with NO initial hypothesis and NO initial code. Treat my stated resources as ground truth.

Context:
- Target track: [TARGET_TRACK] (never silently downgrade main_spotlight_oral to workshop_oral)
- Broad interest areas: [INTEREST_AREAS]
- Ground-truth resources: [USER_RESOURCES]

Anti-Drift & Brutal Honesty Rules: Do NOT brainstorm "top 5 debates" from stale pretraining memory BEFORE harvesting real papers, do NOT shrink question importance to fit my resources (shrink only the apparatus), and be brutally honest if my preferred sub-problem is dead-on-arrival on [USER_RESOURCES].

Output ONLY:
1. Brutal Resource Reality Check: Name which sub-problems inside [INTEREST_AREAS] are dead-on-arrival on [USER_RESOURCES] vs. which high-leverage Spotlight/Oral archetypes fit cleanly.
2. 9–12 unanchored search queries (ready for queries.json) targeting a 40–80 paper wide scan across ALL 4 diversity axes:
   - >=3 orthogonal problem basins DERIVED SPECIFICALLY FROM [INTEREST_AREAS] (NOT copied from a fixed global menu—each basin must vary a distinct causal lever and falsify independently within [INTEREST_AREAS]; include broad landscape + survey/position queries so emergent debates surface organically)
   - 3–4 explicit negative-result / critique / failure-analysis queries ("fails", "rethinking", "illusion", "bias", "matched compute")
   - Bleeding-edge preprints (last 6–12 months) + accepted NeurIPS/ICLR/ICML + foundational classics
   - Adjacent-subfield synonyms + **2–3 distant-field structural analogy queries** from *seemingly unrelated disciplines* solving an isomorphic bottleneck (e.g., OS/compiler systems, control theory, psychometrics/IRT, mechanism design, statistical physics, causal inference, signal processing, evolutionary biology, HCI) + OpenReview critiques + public repos.

Run these queries via lit_harvest.py now if online; otherwise stop and ask me for papers. Never fabricate citations from memory.
```

---

## Turn 1: Evidence-Driven Debate Clustering & 2-Tier Funnel (40–80 Scan → 10–15 Deep Reads)

```text
Using ONLY the real papers/repos harvested from Turn 0 ([PASTE_HARVEST_SUMMARY_IF_OFFLINE]):
1. Verify 4-axis diversity (>=30–40 scanned papers, >=3 low-overlap orthogonal basins tailored to [INTEREST_AREAS], >=3–5 critical/negative papers, bleeding-edge + canonical + foundational coverage). If two initial basins overlap >0.7 or the corpus reveals a sharper orthogonal lever inside [INTEREST_AREAS], refine/split/rename basins now.
2. Extract ALL genuinely distinct macro debates / unresolved tensions that actually emerge from the harvested papers (typically 3–8—zero arbitrary fixed count, zero filler padding). Every debate MUST cite >=2–3 real harvested papers (ideally conflicting pro vs. critique papers) and show a compact test apparatus fitting [USER_RESOURCES].
3. Select the top 10–15 papers across those emergent debates (including >=4 critical/negative papers) for FULL-TEXT inspection (Methods, Tables, Limitations, Appendices) and build a Multi-Basin Frontier Map:
Basin | Paper & Year | Stance (Pro/Critique) | Widely Assumed Claim | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction or Crack | Distant Structural Bridge (if any) | Provenance ([FULL TEXT READ] vs [ABSTRACT ONLY])

Rules:
- Exclude baselines/datasets violating [USER_RESOURCES].
- Admit plainly whenever full text was not read; tag recalled facts [UNVERIFIED — CHECK MANUALLY].
```

---

## Turn 2: Anti-Niche & Hindsight-Obviousness Gap Filter + Optional Micro-Probe

```text
From our Multi-Basin Frontier Map, extract 3–5 macro gaps spanning >=2 distinct basins capable of supporting [TARGET_TRACK] within [USER_RESOURCES]. Do NOT propose methods yet.

Before listing ANY gap, apply the 4 Spotlight/Oral Filters (for BOTH main_spotlight_oral and workshop_oral) and DELETE failures immediately:
1. <=20-Word Hallway Filter: Plain-English pitch understandable outside the sub-sub-field?
2. Surprising Ex Ante, Inevitable in Hindsight Filter (2x2 Test): Hard to see BEFORE someone proves it (kills boring ex-ante truisms & variations), YET feels natural and forehead-slappingly clean IN HINDSIGHT once stated (kills baroque Rube Goldberg gimmicks)?
3. Anti-Variation / Anti-Patchwork Filter: Reject same-subfield variations, 4-adjective stacks, micro-percentile subsets, and lazy same-subfield "bolt X + Y" mashups—while welcoming structural cross-domain bridges that simplify a core bottleneck.
4. High-Stakes Filter: Does it change how practitioners train, prompt, evaluate, or spend compute/API dollars?

For each surviving gap, cite exact inspected evidence (else "NOT DOCUMENTED IN INPUTS"). If literature alone is thin, suggest ONE tiny exploratory probe (50–200 examples on one public baseline) I can run before Turn 3.
```

---

## Turn 3: Multi-Basin & Cross-Domain Synthesis Portfolio (Diverge First!)

```text
Generate a portfolio of 3–4 Spotlight-caliber hypotheses spanning AT LEAST 2–3 DISTINCT BASINS derived from [INTEREST_AREAS] using our surviving macro gaps ([PASTE_GAPS_OR_PROBE_SLICES]), paired with a mundane/confounder baseline. Do NOT produce minor variations of existing methods.

Diversity Mandate: At least 1–2 candidates MUST bring together SEEMINGLY UNRELATED ideas/disciplines (structural cross-domain bisociation where importing a clean outside mechanism simplifies the bottleneck and feels obvious in hindsight once seen—NOT same-subfield Frankenstein patchwork).

Target track: [TARGET_TRACK]. Ground-truth resources: [USER_RESOURCES].

For each hypothesis:
1. Basin, Archetype matching [USER_RESOURCES], and optional Cross-Domain Bridge (donor discipline/principle + isomorphic bottleneck).
2. Hallway Pitch (<=20 plain words, zero jargon) + 1-line Hindsight-Inevitability Check (why hard to see ex ante, yet natural once shown).
3. 1-Sentence SAC Significance Pitch & plain 1–2 sentence Mechanism.
4. Resource Footprint Estimate (min_vram_gb, gpu_hours, disk_gb, api_cost_usd, required_apis) fitting [USER_RESOURCES].
5. Same-Test Prediction Matrix (up | down | flat) showing how competing explanations inside each test predict DIFFERENT outcomes under the same controlled experiment.

Do not force a winner yet—let me kill any variations, gimmicks, or weak bets first.
```

---

## Turn 4: Fresh-Subagent Devil's Advocate Autopsy & Hard Basin / Cross-Domain Jump (ALWAYS Use a New Subagent / Fresh Chat)

```text
Spawn a BRAND-NEW isolated Devil's Advocate subagent (ml-devils-advocate; or paste into a completely fresh chat if subagents are unavailable) passing ONLY the raw artifacts below—never the ideation chat history!

The candidate batch below drifted into a too-niche variation, ex-ante truism, contrived Rube Goldberg trick, or Poster-Ceiling local minimum. Do NOT polish wording or add more qualifiers.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Ground-truth resources: [USER_RESOURCES]
Drifted batch: [PASTE_DRIFTED_BATCH]
Frontier evidence / failure slices: [PASTE_EVIDENCE_OR_NONE]

Execute in order:
1. Fresh Devil's Advocate Drift Autopsy: Expose the hidden unstated assumption shared by ALL candidates, diagnose variation lock-in or hindsight-unnatural contrivance, and explicitly RETIRE the drifted basin into abandoned_basins.
2. Three Hard Escape Jumps (explicit permission to discard the entire old framing):
   - Jump A (Invert Field Consensus): Negate a major belief held across [INTEREST_AREAS] and derive 2 bold, simple hypotheses that hold only if it is false.
   - Jump B (Untouched Interest-Area Orthogonal Basin): Jump to an untouched orthogonal basin derived specifically from [INTEREST_AREAS] (distinct causal lever + independent falsification) testable cleanly within [USER_RESOURCES].
   - Jump C (Cross-Domain Structural Bridge): Bring together two SEEMINGLY UNRELATED ideas by importing a clean, proven principle from a distant discipline (e.g., OS/systems, control theory, psychometrics, mechanism design, thermodynamics, causal inference) that simplifies the bottleneck so it feels surprising ex ante yet inevitable in hindsight.
3. Same-Test Prediction Matrix verifying distinct predictions (up | down | flat).
4. Honesty Gate: If nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and name the cheapest diagnostic next. Never silently downgrade main_spotlight_oral to workshop_oral.
```

---

## Turn 5: Adversarial Scoop-Check (Point 2 Lit Review) + Brand-New Devil's Advocate & SAC Subagents

```text
FIRST run an adversarial 15–30 paper scoop-check search (via lit_harvest.py --mode scoop_check or live search) across 4–6 targeted queries deliberately trying to KILL/SCOOP each surviving candidate—using exact mechanism keywords, last-6-month arXiv preprints, 2–3 adjacent-subfield synonym translations, and specific ablation/baseline terms.

SECOND spawn a BRAND-NEW isolated Devil's Advocate subagent (ml-devils-advocate in PRE_RUN_RED_TEAM mode—never in the main thread and never reusing an earlier subagent!) passing ONLY the raw artifacts below to prosecute hidden assumptions, the strongest mundane confounder, Popperian loopholes, and blind spots in queries_executed.

THIRD spawn a BRAND-NEW isolated Senior Area Chair subagent (ml-sac-reviewer) weighing the raw artifacts AND the Devil's Advocate prosecution. Zero sycophancy—do NOT call weak ideas "promising" or "intriguing," and do NOT invent fake nitpicks if a candidate genuinely passes.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Ground-truth resources: [USER_RESOURCES]
Candidates: [PASTE_TOP_1_TO_3_HYPOTHESES]
Harvested Frontier Map + Scoop-Check Results: [PASTE_FRONTIER_AND_SCOOP_RESULTS]

Audit EACH candidate on:
1. 3-Second Human Sniff & 2x2 Hindsight-Obviousness Diagnosis (1 brutally honest sentence: surprising ex ante yet natural in hindsight, OR mere variation / contrived Rube Goldberg gimmick?).
2. Strongest Devil's Advocate Kill-Argument & Mundane Confounder (and whether it breaks the hypothesis).
3. Likely 3/10 Rejection Meta-Review (2–3 blunt sentences on why this gets rejected as-is—or, if genuinely strong, the single biggest empirical kill-risk remaining).
4. Adversarial Scoop-Check & Prior-Work Overlap (quote exact closest papers/appendices found; tag recalled work [UNVERIFIED — CHECK MANUALLY]; admit plainly if full text was not read).
5. Spotlight/Oral vs. Poster-Ceiling vs. Niche-Local-Minimum verdict ("DROP ALL" is valid—do not soften it).
6. Strongest compute/token/API-cost-matched simpler baseline + Popperian implication check + hard resource feasibility against [USER_RESOURCES].
```

---

## Turn 6: Falsifiable Test Spec (`spec.json`) + `lit_review_audit`, `devils_advocate_audit` & `anti_niche_audit`

```text
Design the cleanest falsifiable test contract for [TARGET_TRACK] within [USER_RESOURCES] so I can run the experiment myself.

Surviving hypothesis: [PASTE_SURVIVING_HYPOTHESIS]

Output JSON conforming to spec-schema.json including user_resources, grounding_mode ("full_text" or "abstract_only"), optional workshop_justification (if workshop_oral), lit_review_audit (wide_scan_papers, full_text_papers_read, basins_covered, critical_negative_papers, scoop_check_done=true, scoop_check_queries), and devils_advocate_audit (fresh_subagent_used=true, strongest_kill_argument, how_addressed):
1. Stage A (first_experiment with experiment_stage="stage_a", <=10–15% of stated compute/API budget):
   One-sentence hypothesis, exact named datasets & disjoint splits, pinned model snapshots, conditions & seeds, strongest matched baseline (compute/API/tuning/harness parity), primary + guardrail metrics, key control + Popperian implication check, numerical falsification bar using df-aware two-sided Welch p < 0.05 (e.g., t >= 2.78 at df=4 for n=3 seeds, plus paired item-level CI on fixed benchmarks), asymmetric null-result plan + bug-vs-null diagnostic, Stage A resource_estimate (verifying arithmetic), AND anti_niche_audit (who_cares_outside_subniche, why_not_obvious_to_human, why_natural_in_hindsight, why_not_narrow_patch).
2. Stage B (stage_b_spotlight_plan — unlocked ONLY if Stage A passes; optional/lean if workshop_oral):
   generalization_axes (>=2 pinned model families/scales/domains on disjoint Stage B splits), key_ablations, failure_boundary_test, and Stage B resource_estimate (verifying Stage A + Stage B <= total [USER_RESOURCES]).

Stop after generating spec.json so we can validate it with validate_hypothesis_spec.py before I run the test.
```
