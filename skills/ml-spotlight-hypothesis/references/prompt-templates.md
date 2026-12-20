# Copy-Paste Zero-Hypothesis Prompt Templates (Turns 0–6)

Start here when you have **no initial hypothesis and no initial code**—only your broad interest areas and your stated ground-truth resources.

Placeholders:
- `[TARGET_TRACK]` — `main_spotlight_oral` (default: NeurIPS/ICLR/ICML Main-Track Spotlight/Oral) OR `workshop_oral` (ONLY if explicitly targeting a workshop).
- `[INTEREST_AREAS]` — Broad ML/AI-agent topics, themes, or curiosities (+ optional liked papers or deadline).
- `[USER_RESOURCES]` — Your ground-truth GPUs/VRAM, compute hours, disk space (GB), available API keys & USD cap, model access, and timeline.

---

## Turn 0: Interest-to-Territory Framing & Search Plan (Zero Hypothesis)

```text
I am starting an empirical ML / AI-agent research project with NO initial hypothesis and NO initial code. Treat my stated resources below as ground truth.

Context:
- Target track: [TARGET_TRACK] (never silently downgrade main_spotlight_oral to workshop_oral)
- Broad interest areas & related notes: [INTEREST_AREAS]
- Ground-truth resources (compute, disk space, API keys/budget, timeline): [USER_RESOURCES]

Do NOT invent papers, datasets, or a final hypothesis yet. Output ONLY:
1. Feasible Spotlight/Oral archetypes inside [INTEREST_AREAS] that fit [USER_RESOURCES], plus specific resource traps to avoid.
2. Three orthogonal frontier angles (Angle A: dominant consensus/recipe; Angle B: benchmark/evaluation crack; Angle C: scaling/systems bottleneck).
3. 6–9 concrete search queries (arXiv, OpenReview NeurIPS/ICLR/ICML, OpenAlex/Semantic Scholar, GitHub) spanning primary and adjacent-subfield terminology.

If you have live search tools, run these queries now; otherwise stop and wait for me to paste papers/links. Never fabricate citations from memory.
```

---

## Turn 1: Frontier Harvest & Feasible Baseline/Dataset Audit

```text
Using ONLY the real papers/repos retrieved from Turn 0 ([PASTE_PAPERS_OR_REPOS_IF_OFFLINE]), build a grounded Frontier Map:
Paper | Core Claim | Strongest Public Baseline | Public Dataset & Est. Disk GB | Documented Failure or Contradiction | Provenance ([FULL TEXT READ] vs [ABSTRACT ONLY])

Rules:
- Exclude baselines/datasets violating [USER_RESOURCES] (VRAM, disk GB, or API keys).
- Tag any fact recalled from outside inspected texts as [UNVERIFIED — CHECK MANUALLY].
- Name the 2–3 papers whose full-text tables/Limitations we must inspect before mining gaps.
```

---

## Turn 2: Field-Leverage Gap Mining + Optional Micro-Probe

```text
Analyze ONLY our verified Frontier Map from Turn 1 to extract 3–5 high-leverage empirical gaps capable of supporting [TARGET_TRACK] within [USER_RESOURCES]. Do NOT propose solutions yet.

For each gap:
- Gap Name (plain technical label, no buzzwords).
- Gap Type: [Consensus contradiction | Unexplained failure mode | Untested foundational assumption | Confounded benchmark/metric | Resource-to-performance bottleneck].
- Documented Evidence (strictly from inspected papers; else write "NOT DOCUMENTED IN INPUTS").
- Spotlight/Oral Leverage: What widely held belief, baseline, or practitioner workflow changes if this gap is real?

Rules:
- Reject "combine X + Y" or narrow single-dataset tweaks.
- If papers alone do not expose a sharp mechanistic anomaly, suggest ONE tiny zero-hypothesis diagnostic probe (50–200 examples on one public baseline) I can run to gather real failure slices before Turn 3.
```

---

## Turn 3: Competing Spotlight Hypotheses + Same-Test Matrix

```text
Focus exclusively on this verified gap and/or diagnostic failure slice: [PASTE_GAP_AND_SLICES].
Target track: [TARGET_TRACK]. Ground-truth resources: [USER_RESOURCES].

Generate 4 genuinely competing empirical explanations (H1–H4) BEFORE ranking them. Include at least one mundane/confounder baseline (LR/tuning mismatch, prompt/token asymmetry, data artifact, or metric flaw).

For each hypothesis:
1. Archetype (non-mundane): [consensus_refutation | minimal_mechanism | scaling_or_structural_law | evaluation_expose | cross_paradigm_unification | agentic_systems_principle] fitting [USER_RESOURCES].
2. 1-Sentence SAC Significance Pitch: Plain technical pitch of why a Senior Area Chair outside this narrow sub-niche would champion it for [TARGET_TRACK].
3. Mechanistic Explanation (1–2 plain sentences; zero metaphor-salad buzzwords).
4. Resource Footprint Estimate: min_vram_gb, gpu_hours, disk_gb, api_cost_usd, required_apis (must fit [USER_RESOURCES]).
5. Same-Test Prediction Matrix: Directional outcomes (up | down | flat) across the EXACT same 2–3 shared diagnostic tests.

Merge or replace any pair with identical rows. Do NOT rank them yet.
```

---

## Turn 4: Weak-Batch & Poster-Ceiling Recovery (Prefer Fresh Session)

```text
The candidate batch below is homogeneous, incremental (Poster-Ceiling), or mismatched to my stated resources. Do NOT polish wording or invent "unhinged" buzzwords.

Target track: [TARGET_TRACK]
Ground-truth resources: [USER_RESOURCES]
Weak / Poster-Ceiling batch: [PASTE_WEAK_BATCH]
Frontier evidence / failure slices: [PASTE_EVIDENCE_OR_NONE]

Execute in order:
1. Diagnosis: List 3–5 unstated assumptions shared by all candidates AND explain why an SAC would cap them as Poster-Ceiling or resource-infeasible.
2. Two Structural Pivots (explicit permission to abandon original framing):
   - Pivot A (Negate shared consensus assumption): Invert the largest shared assumption and derive 2 hypotheses that hold only if it is false.
   - Pivot B (Higher-leverage resource-matched archetype): Shift archetype grounded in real anomalies that strictly fit [USER_RESOURCES].
3. Same-Test Prediction Matrix comparing new candidates against the strongest old candidate (every new candidate must predict a distinct outcome).
4. Honesty Gate: If nothing clears [TARGET_TRACK] + [USER_RESOURCES], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and name the cheapest diagnostic needed next. Never silently downgrade main_spotlight_oral to workshop_oral.
```

---

## Turn 5: Senior Area Chair (SAC) Kill-Gate

```text
Act as a skeptical NeurIPS/ICLR/ICML Senior Area Chair on the Oral & Spotlight Selection Committee. Attack substance, tier-worthiness, and stated resource feasibility only; skip style nitpicks.

Target track: [TARGET_TRACK]
Ground-truth resources: [USER_RESOURCES]
Candidates: [PASTE_TOP_1_TO_3_HYPOTHESES]
Harvested Frontier Map: [PASTE_FRONTIER_MAP]

Audit EACH candidate:
1. Prior-work overlap (one-by-one vs. harvested papers; tag recalled work [UNVERIFIED — CHECK MANUALLY]).
2. Spotlight/Oral vs. Poster-Ceiling diagnosis (Contribution 4/4 vs. "solid but incremental").
3. Strongest compute/token/API-cost-matched simpler baseline.
4. Resource feasibility audit against [USER_RESOURCES] (VRAM, GPU-hours, disk GB, API keys, agent multi-turn token amplification).
5. Metric/dataset/Popperian loopholes (can the test still look positive if H is false?).
6. Verdict: [REJECT | POSTER-CEILING (NEEDS ELEVATION) | REVISE SPECIFIC FLAW | SPOTLIGHT/ORAL CONTENDER] (or WORKSHOP ORAL CONTENDER on workshop_oral). "DROP ALL" is valid.
```

---

## Turn 6: Falsifiable Test Design Spec (`spec.json`)

```text
Design the cleanest falsifiable test contract for [TARGET_TRACK] within [USER_RESOURCES] so I can run the experiment myself.

Surviving hypothesis: [PASTE_SURVIVING_HYPOTHESIS]

Output JSON conforming to spec-schema.json including user_resources:
1. Stage A (first_experiment — <=10–15% of stated compute/API budget):
   One-sentence hypothesis, exact conditions & seeds, strongest matched baseline & compute/API parity, primary + guardrail metrics, key control + Popperian implication check, concrete numerical falsification threshold, asymmetric null-result interpretation + bug-vs-null diagnostic, and Stage A resource_estimate.
2. Stage B (stage_b_spotlight_plan — unlocked ONLY if Stage A passes; optional/lean if workshop_oral):
   generalization_axes (>=2 model families/scales/domains), key_ablations, failure_boundary_test (where H must break), and Stage B resource_estimate fitting remaining [USER_RESOURCES].

Stop after generating spec.json so we can validate it with validate_hypothesis_spec.py before I run the test.
```
