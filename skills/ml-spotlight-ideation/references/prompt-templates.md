# Copy-Paste 6-Turn Spotlight / Oral Prompt Templates

Placeholders used across turns:
- `[TARGET_TRACK]` — `main_spotlight_oral` (default: NeurIPS/ICLR/ICML Main-Track Spotlight/Oral) OR `workshop_oral` (ONLY if explicitly targeting a workshop).
- `[RESOURCE_PROFILE]` — Output of `scripts/profile_environment.py` (GPUs/VRAM, GPU-hours, 75% safe free disk GB, present API keys, USD budget, timeline, recommended archetypes).
- `[RESEARCH_QUESTION]` — Empirical ML or AI-agent question (models, data, training, agents, or evaluation).
- `[SEED_PAPERS]` — Full-text excerpts, key experiment tables, setups, and reported limitations from 3–8 core papers.
- `[PRELIMINARY_OBSERVATIONS]` — Concrete pilot logs, failure slices, or contradicting paper numbers (or `None yet — literature only`).
- `[AVAILABLE_DATASETS]` — Exact dataset names, splits, sizes (GB), and available columns/tools.

---

## Turn 1: Scope, Track & Resource Lock

```text
Act as a critical empirical ML research collaborator targeting [TARGET_TRACK]. Do NOT propose methods or hypotheses yet.

Context:
- Target track: [TARGET_TRACK] (never silently downgrade main_spotlight_oral to workshop_oral)
- Verified resource profile (compute, disk space, API keys & budget): [RESOURCE_PROFILE]
- Research question: [RESEARCH_QUESTION]
- Seed papers (tables/methods/limitations): [SEED_PAPERS]
- Preliminary observations / pilot logs: [PRELIMINARY_OBSERVATIONS]
- Available datasets & environments: [AVAILABLE_DATASETS]

Output ONLY these four items and stop:
1. 3–4 sentence empirical goal preserving target track, compute/VRAM, disk-space ceiling, and API/agent budget.
2. Evidence vs. Assumptions table splitting [PASTED] facts from outside background assumptions.
3. Resource & Archetype Boundaries: List which Spotlight/Oral archetypes fit this (compute, disk, API) profile and what is strictly OUT OF SCOPE.
4. Top 3–5 missing high-leverage facts, full-text tables, or pilot diagnostics that could change the direction.
```

---

## Turn 2: Field-Leverage Gap & Anomaly Mining

```text
Confirmed (updates: [INSERT_UPDATES_OR_NONE]).

Analyze ONLY the pasted seed papers and observations to identify 3–5 high-leverage empirical gaps capable of supporting [TARGET_TRACK]. Do NOT propose solutions yet.

For each gap:
- Gap Name: concise, non-buzzword label.
- Gap Type: [Consensus contradiction | Unexplained failure mode | Untested foundational assumption | Confounded benchmark/metric | Resource-to-performance bottleneck].
- Documented Evidence (strictly from pasted inputs): Exact table, quote, or error slice (or write "NOT DOCUMENTED IN INPUTS").
- Speculative Part & Refutation Check: What is unverified and what single search or pilot would disprove it.
- Spotlight/Oral Leverage: What widely held belief, baseline, or practitioner workflow changes if this gap is real?

Rules:
- Reject "combine X + Y" or incremental single-dataset tweaks.
- List 5 concrete arXiv / Semantic Scholar queries (including adjacent-subfield terminology) to verify the gap is open.
```

---

## Turn 3: Competing Spotlight-Caliber Hypotheses + Same-Test Matrix

```text
Focus exclusively on this verified gap: [PASTE_SELECTED_GAP].
Target track: [TARGET_TRACK]. Resource profile: [RESOURCE_PROFILE].

Generate 4 genuinely competing empirical explanations (H1–H4) BEFORE ranking them. Include at least one mundane/confounder baseline (LR/tuning mismatch, prompt/token asymmetry, data artifact, or metric flaw).

For each hypothesis:
1. Archetype (non-mundane): [consensus_refutation | minimal_mechanism | scaling_or_structural_law | evaluation_expose | cross_paradigm_unification | agentic_systems_principle] matching [RESOURCE_PROFILE].
2. 1-Sentence SAC Significance Pitch: Plain technical pitch of why a Senior Area Chair outside this narrow sub-niche would champion it for [TARGET_TRACK].
3. Mechanistic Explanation (1–2 plain sentences; no metaphor-salad buzzwords).
4. Resource Footprint Estimate: min_vram_gb, gpu_hours, disk_gb (weights + data + checkpoints), api_cost_usd, required_apis (must fit [RESOURCE_PROFILE]).
5. Same-Test Prediction Matrix: Directional outcomes (up | down | flat) across the EXACT same 2–3 shared diagnostic tests.

Merge or replace any pair with identical rows. Do NOT rank them yet.
```

---

## Turn 4: Weak-Batch & Poster-Ceiling Recovery (Prefer Fresh Session)

```text
The candidate batch below is either homogeneous, incremental (Poster-Ceiling), or mismatched to my verified resources. Do NOT polish wording or invent "crazy/unhinged" buzzwords.

Target track: [TARGET_TRACK]
Resource profile: [RESOURCE_PROFILE]
Weak / Poster-Ceiling batch: [PASTE_WEAK_BATCH]
New anomalies / failure slices / counterexamples: [PASTE_NEW_EVIDENCE_OR_NONE]

Execute in order:
1. Diagnosis: List 3–5 unstated assumptions shared by all candidates AND explain why an SAC would cap them as Poster-Ceiling or resource-infeasible.
2. Two Structural Pivots (permission to abandon original framing completely):
   - Pivot A (Negate shared assumption / Invert consensus): Negate the biggest shared assumption and derive 2 hypotheses that hold only if it is false.
   - Pivot B (Higher-leverage resource-matched archetype): Shift archetype (e.g., consensus_refutation, evaluation_expose, scaling_or_structural_law, or agentic_systems_principle) grounded in anomalies/failures that strictly fit [RESOURCE_PROFILE].
3. Same-Test Prediction Matrix comparing new candidates against the strongest old candidate (every new candidate must predict a distinct outcome).
4. Honesty Gate: If no candidate clears [TARGET_TRACK] + [RESOURCE_PROFILE], output "NO SPOTLIGHT-CALIBER HYPOTHESIS YET" (or "NO WORKSHOP-ORAL HYPOTHESIS YET") and name the single cheapest 1-day diagnostic needed next. Never silently downgrade main_spotlight_oral to workshop_oral.
```

---

## Turn 5: Senior Area Chair (SAC) Kill-Gate

```text
Act as a skeptical NeurIPS/ICLR/ICML Senior Area Chair on the Oral & Spotlight Selection Committee. Attack substance, tier-worthiness, and resource feasibility only; skip style nitpicks.

Target track: [TARGET_TRACK]
Resource profile: [RESOURCE_PROFILE]
Candidates: [PASTE_TOP_1_TO_3_HYPOTHESES]
Closest retrieved prior papers: [PASTE_PRIOR_PAPERS_AND_BASELINES]

Audit EACH candidate:
1. Prior-work overlap (one-by-one vs. pasted papers; tag recalled work [UNVERIFIED — CHECK MANUALLY]).
2. Spotlight/Oral vs. Poster-Ceiling diagnosis: Why would top reviewers give Contribution 4/4 vs. "solid but incremental"?
3. Strongest compute/token/API-cost-matched simpler baseline.
4. Resource feasibility audit: Verify VRAM, GPU-hours, 75% free disk GB, API keys, and multi-turn agent cost blowup against [RESOURCE_PROFILE].
5. Metric/dataset/Popperian loopholes (can the test still look positive if H is false?).
6. Verdict: [REJECT | POSTER-CEILING (NEEDS ELEVATION) | REVISE SPECIFIC FLAW | SPOTLIGHT/ORAL CONTENDER] (for workshop_oral: WORKSHOP ORAL CONTENDER). "DROP ALL" is valid.
```

---

## Turn 6: Two-Stage Pre-Registration (Stage A Kill Test + Stage B Spotlight Plan)

```text
Design an executable two-stage pre-registration spec for [TARGET_TRACK] within [RESOURCE_PROFILE].

Surviving hypothesis: [PASTE_SURVIVING_HYPOTHESIS]
Datasets / environments: [AVAILABLE_DATASETS]
Existing codebase / eval harness: [PASTE_OR_NONE]

Output BOTH stages (ready to serialize to spec-schema.json):
Stage A — Minimal Falsification Kill Test (<=10–15% of total GPU-hours and API USD budget):
1. One-Sentence Hypothesis (plain English).
2. Experimental Conditions, split, sample size, and seed count (or deterministic_eval=true).
3. Strongest Compute/API-Cost-Matched Baseline + explicit parity proof.
4. Primary Metric (with direction) + Guardrail Metric (cost, latency, memory, or utility).
5. Key Control + Popperian Implication Check (why a false H cannot look positive).
6. Read-only eval harness lock + sanity checks (unmodified baseline first, single-batch overfit / deterministic API cache).
7. Concrete Numerical Falsification Criterion (exact threshold + Welch t / CI bar).
8. Asymmetric Null-Result Interpretation (what null rules out vs. does not rule out + bug-vs-null diagnostic) + Stage A resource_estimate.

Stage B — Spotlight/Oral Evidence Matrix (unlocked ONLY if Stage A passes; lean/optional if workshop_oral):
9. Generalization Axes (>=2 model families, scales, or domains fitting remaining budget).
10. Key Ablations isolating mechanism necessity/sufficiency.
11. Failure Boundary Test (regime where H is predicted to break).
12. Stage B resource_estimate (VRAM, GPU-hours, disk_gb, api_cost_usd, required_apis) fitting remaining [RESOURCE_PROFILE].

Stop after the spec so I can validate it with validate_hypothesis_spec.py before coding.
```
