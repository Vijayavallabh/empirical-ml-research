# Copy-Paste Zero-Hypothesis Greenfield Prompt Templates (Turns 0–6)

Start here when you have **NO initial hypothesis and NO initial codebase**—only broad interest areas and your verified resource profile.

Placeholders used across turns:
- `[TARGET_TRACK]` — `main_spotlight_oral` (default: NeurIPS/ICLR/ICML Main-Track Spotlight/Oral) OR `workshop_oral` (ONLY if explicitly targeting a workshop).
- `[RESOURCE_PROFILE]` — Output of `scripts/profile_environment.py` (GPUs/VRAM, GPU-hours, 75% safe free disk GB, present API keys, USD budget, timeline, recommended archetypes).
- `[INTEREST_AREAS]` — Broad ML or AI-agent topics, themes, or curiosities (plus optional liked papers, keywords, or deadline—no hypothesis required).

---

## Turn 0: Interest-to-Territory Framing & Live Literature Plan (Zero Hypothesis)

```text
I am starting a greenfield empirical ML / AI-agent research project with NO initial hypothesis and NO initial codebase.

Context:
- Target track: [TARGET_TRACK] (never silently downgrade main_spotlight_oral to workshop_oral)
- Broad interest areas & related notes: [INTEREST_AREAS]
- Verified resource profile (compute, disk space, API keys & budget): [RESOURCE_PROFILE]

Do NOT invent papers, datasets, or a final hypothesis yet. Output ONLY:
1. Three orthogonal frontier research angles inside [INTEREST_AREAS] that fit [RESOURCE_PROFILE] (Angle A: dominant consensus/recipe; Angle B: benchmark/evaluation crack; Angle C: scaling/systems bottleneck), explicitly naming which Spotlight/Oral archetype each angle targets.
2. Resource traps to avoid inside [INTEREST_AREAS] given my exact VRAM, 75% free disk GB, and API budget.
3. 6–9 concrete search queries (arXiv, OpenReview NeurIPS/ICLR/ICML, OpenAlex/Semantic Scholar, GitHub) covering primary and adjacent-subfield terminology.

If you have live search tools, run these queries now to fetch real recent papers and public repos; otherwise stop and wait for me to supply links/PDFs. Never fabricate citations from memory.
```

---

## Turn 1: Frontier Harvest & Public Baseline/Dataset Audit

```text
Using ONLY the real papers, links, and repos retrieved from Turn 0 (paste here if offline: [PASTE_RETRIEVED_PAPERS_OR_REPOS]), build a grounded Frontier Map.

For each paper/repo, output a table row:
Paper | Core Claim | Official Code / Runnable Baseline? | Public Dataset & Est. Disk GB | Documented Failure or Contradiction | Provenance ([FULL TEXT READ] vs [ABSTRACT ONLY])

Rules:
- Exclude any baseline or dataset that violates [RESOURCE_PROFILE] (VRAM, 75% free disk GB, or missing API keys).
- Tag every fact recalled from outside these inspected texts as [UNVERIFIED — CHECK MANUALLY].
- Flag which 2–3 papers we MUST inspect in full-text (experiment tables + Limitations + Appendices) before mining gaps.
```

---

## Turn 2: Field-Leverage Gap Mining + Optional Zero-Hypothesis Micro-Probe

```text
Analyze ONLY our verified Frontier Map from Turn 1 to extract 3–5 high-leverage empirical gaps capable of supporting [TARGET_TRACK] within [RESOURCE_PROFILE]. Do NOT propose solutions yet.

For each gap:
- Gap Name (plain technical label, no buzzwords).
- Gap Type: [Consensus contradiction | Unexplained failure mode | Untested foundational assumption | Confounded benchmark/metric | Resource-to-performance bottleneck].
- Documented Evidence (strictly from inspected papers): Exact table, quote, or contradiction (else write "NOT DOCUMENTED IN INPUTS").
- Spotlight/Oral Leverage: What widely held belief, baseline, or practitioner workflow changes if this gap is real?

Zero-Hypothesis Micro-Probe Rule:
- Reject "combine X + Y" or narrow single-dataset tweaks.
- If the papers alone do not expose a sharp mechanistic anomaly, design ONE 1–2 hour, <=5%-budget Zero-Hypothesis Exploratory Probe (running ONE public baseline/model from scratch on 50–200 examples) to harvest real empirical error slices before Turn 3.
```

---

## Turn 3: Autonomous Competing Spotlight Hypotheses + Same-Test Matrix

```text
Focus exclusively on this verified gap and/or micro-probe failure slice: [PASTE_GAP_AND_PROBE_SLICES].
Target track: [TARGET_TRACK]. Resource profile: [RESOURCE_PROFILE].

Generate 4 genuinely competing empirical explanations (H1–H4) BEFORE ranking them. Include at least one mundane/confounder baseline (LR/tuning mismatch, prompt/token asymmetry, data artifact, or metric flaw).

For each hypothesis:
1. Archetype (non-mundane): [consensus_refutation | minimal_mechanism | scaling_or_structural_law | evaluation_expose | cross_paradigm_unification | agentic_systems_principle] matching [RESOURCE_PROFILE].
2. 1-Sentence SAC Significance Pitch: Plain technical pitch of why a Senior Area Chair outside this narrow sub-niche would champion it for [TARGET_TRACK].
3. Mechanistic Explanation (1–2 plain sentences; zero metaphor-salad buzzwords).
4. Greenfield Resource & Bootstrap Estimate: min_vram_gb, gpu_hours, disk_gb, api_cost_usd, required_apis, PLUS the exact public dataset and baseline we will build from scratch.
5. Same-Test Prediction Matrix: Directional outcomes (up | down | flat) across the EXACT same 2–3 shared diagnostic tests.

Merge or replace any pair with identical rows. Do NOT rank them yet.
```

---

## Turn 4: Weak-Batch & Poster-Ceiling Recovery (Prefer Fresh Session)

```text
The candidate batch below is homogeneous, incremental (Poster-Ceiling), or mismatched to my verified resources. Do NOT polish wording or invent "unhinged" buzzwords.

Target track: [TARGET_TRACK]
Resource profile: [RESOURCE_PROFILE]
Weak / Poster-Ceiling batch: [PASTE_WEAK_BATCH]
Frontier evidence / micro-probe failure slices: [PASTE_EVIDENCE_OR_NONE]

Execute in order:
1. Diagnosis: List 3–5 unstated assumptions shared by all candidates AND explain why an SAC would cap them as Poster-Ceiling or resource-infeasible.
2. Two Structural Pivots (explicit permission to abandon original framing):
   - Pivot A (Negate shared consensus assumption): Invert the largest shared assumption and derive 2 hypotheses that hold only if it is false.
   - Pivot B (Higher-leverage resource-matched archetype): Shift archetype (e.g., consensus_refutation, evaluation_expose, scaling_or_structural_law, or agentic_systems_principle) grounded in real failures that fit [RESOURCE_PROFILE].
3. Same-Test Prediction Matrix against the strongest old candidate (every new candidate must predict a distinct outcome).
4. Honesty Gate: If nothing clears [TARGET_TRACK] + [RESOURCE_PROFILE], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and prescribe the cheapest 1–2h exploratory probe needed next. Never silently downgrade main_spotlight_oral to workshop_oral.
```

---

## Turn 5: Senior Area Chair (SAC) Kill-Gate

```text
Act as a skeptical NeurIPS/ICLR/ICML Senior Area Chair on the Oral & Spotlight Selection Committee. Attack substance, tier-worthiness, greenfield reproducibility, and resource feasibility only; skip style nitpicks.

Target track: [TARGET_TRACK]
Resource profile: [RESOURCE_PROFILE]
Candidates: [PASTE_TOP_1_TO_3_HYPOTHESES]
Harvested Frontier Map: [PASTE_FRONTIER_MAP]

Audit EACH candidate:
1. Prior-work overlap (one-by-one vs. harvested papers; tag recalled work [UNVERIFIED — CHECK MANUALLY]).
2. Spotlight/Oral vs. Poster-Ceiling diagnosis: Why would top reviewers give Contribution 4/4 vs. "solid but incremental"?
3. Strongest compute/token/API-cost-matched simpler baseline + greenfield baseline/dataset authenticity (can we genuinely build and reproduce this from scratch without toy stubs?).
4. Hard resource audit: VRAM, GPU-hours, 75% free disk GB, API keys, and multi-turn agent cost blowup vs. [RESOURCE_PROFILE].
5. Metric/dataset/Popperian loopholes (can the test still look positive if H is false?).
6. Verdict: [REJECT | POSTER-CEILING (NEEDS ELEVATION) | REVISE SPECIFIC FLAW | SPOTLIGHT/ORAL CONTENDER] (for workshop_oral: WORKSHOP ORAL CONTENDER). "DROP ALL" is valid.
```

---

## Turn 6: Greenfield Two-Stage Pre-Registration (`spec.json`)

```text
Design an executable greenfield pre-registration spec (starting from ZERO initial code) for [TARGET_TRACK] within [RESOURCE_PROFILE].

Surviving hypothesis: [PASTE_SURVIVING_HYPOTHESIS]

Output JSON matching spec-schema.json (starting_codebase="none"):
1. Greenfield bootstrap_plan:
   - dataset_source (exact public benchmark/HF repo/splits/columns & GB size)
   - baseline_source (exact official repo or clean algorithm to build & reproduce FIRST)
   - eval_harness_plan (standalone eval/ scorer + SHA-256 split manifest locked read-only at git tag baseline-verified)
   - api_cache_and_cap_plan (mandatory if api_cost_usd > 0: deterministic SQLite/JSONL prompt cache + hard dollar circuit-breaker)
2. Stage A (first_experiment — <=10–15% total GPU-hours & API USD):
   One-sentence hypothesis, conditions & seeds, strongest matched baseline & compute/API parity, primary + guardrail metrics, key control + Popperian implication check, concrete numerical falsification criterion, asymmetric null-result plan + bug-vs-null diagnostic, and Stage A resource_estimate.
3. Stage B (stage_b_spotlight_plan — unlocked ONLY if Stage A passes; lean/optional if workshop_oral):
   generalization_axes (>=2 model families/scales/domains), key_ablations, failure_boundary_test, and Stage B resource_estimate fitting remaining [RESOURCE_PROFILE].

Stop after generating spec.json so I can validate it with validate_hypothesis_spec.py --env-profile resource_profile.json before writing any experiment code.
```
