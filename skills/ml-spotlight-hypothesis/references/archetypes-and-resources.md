# Anti-Drift, First-Principles & Resource Reference Guide

Treat user-stated compute, disk, API keys/USD caps, and timeline as ground truth. Shrink only the **apparatus**, never **question importance**.

## 1. The 2×2 Hindsight-Obviousness Bar (Main & Workshop Orals)

| | **Unnatural / Contrived in Hindsight** | **Natural & Inevitable in Hindsight (*"Of course!"*)** |
| :--- | :--- | :--- |
| **Obvious Ex Ante** | Boring patchwork — **KILL** | Trivial truism / local variation — **KILL** |
| **Hard to See Ex Ante** | Baroque Rube Goldberg gimmick — **POSTER / KILL** | **SPOTLIGHT / ORAL SWEET SPOT** |

- **Bisociation ≠ Frankenstein:** Reject same-subfield `"bolt X + Y"` remixes, 4-adjective stacks (`X-aware Y-gated Z`), and micro-percentile slices. Welcome structural bridges from unrelated fields that **delete** complexity (e.g., OS virtual-memory paging → PagedAttention; Psychometrics IRT → benchmark calibration; Control Lyapunov stability → generative policy rollouts).
- **Niche Drift vs. Macro Question (Same Resources):** Don't tune *"entropy-gated reranking on bottom-10% medical QA"* when the same $150 API budget can test *"At equal API dollars, does multi-agent debate ever beat single-agent best-of-N without external verification?"*—or on a single 24 GB GPU, don't stack *"dual-stage cosine-weighted augmentation on one robotics sim"* when the same budget can test *"Does domain randomization fail strictly when contact dynamics cross a rigid-body friction discontinuity?"*

## 2. Longitudinal Field Model (`field_model.md` vs `emergent_basins.md`), First-Principles & Concept-Space Search

Papers and blogs are **(1) instruments to reconstruct the field's deep physics and multi-era trajectory** and **(2) post-ideation reality, scoop, and historical dead-end anvils**—never raw ingredients to stitch into a 5-paper mashup. Before ideating, build two physically separate files across eras (`probe:trajectory`, `era_span >= 4` yrs): **`field_model.md`** (4 stripped conceptual layers ONLY — zero recent-paper citations or baselines) and **`emergent_basins.md`** (Emergent Basins & Citations/Baselines Table):
1. **Core Problem Physics:** The domain-free mathematical/computational/physical object the field actually solves and its hard invariants/trade-offs.
2. **Paradigm Arc (`Era 1 → Era 2 → Present`):** What wall broke each past paradigm, what crutch replaced it, and what is saturating/cracking now.
3. **Scale & Bitter-Lesson Survival Ledger:** Which engineered heuristics died under 10× compute/data scaling vs. which general principles compounded.
4. **Unspoken Era-1 Axioms:** Bedrock inherited premises so old that recent papers rarely state or question them.

Classify every non-mundane hypothesis by its **`evolutionary_role`** (never a recent-paper remix):
- **`natural_progression`:** Inevitable next structural step along the trajectory, or complete deletion of an obsolete Era-1/Era-2 crutch.
- **`paradigm_shift`:** Breaks or reformulates an **`unspoken_era_axiom`** using first principles and a deep structural isomorphism from a completely unrelated discipline.
- **`foundational_diagnostic`:** Decisive empirical falsification or measurement expose overturning a widely accepted consensus belief or benchmark foundation.

Decompose field physics, debates, hypotheses, and results into **2–5 atomic assumptions** (`untested_linchpin` / `unspoken_era_axiom` must be atomic causal premises, never a `%` restatement of `H1`; `fragile_convention` states the inherited default with exact `if_false` polarity):
- **`invariant`:** Hard math, physics, information-theoretic, or resource constraint.
- **`verified`:** Directly backed by inspected full-text tables or audited runs.
- **`untested_linchpin`:** Load-bearing premise in current debates whose test separates Spotlight/Oral from Poster.
- **`fragile_convention`:** Inherited default/knob to **delete or invert**.
- **`unspoken_era_axiom`:** Bedrock Era-1 premise taken for granted across recent papers—primary fuel for genuine paradigm shifts.

**Title Distillation (`<=12` plain words):** Strip every `fragile_convention` and qualifier until only the core mechanism remains (e.g., *"Adaptive Multi-Persona Deliberation with Cost-Aware Reranking..."* → *"Multi-Agent Debate Fails Without External Verification"*; *"Hierarchical Physics-Aware Equivariant Graph Preconditioning..."* → *"Symmetry Constraints Hurt Surrogates Near Phase Boundaries"*).

**Search in Concept Space, Not Buzzwords:** Strip method acronyms into domain-neutral `concept_primitive` + `target_assumption` probes before querying (e.g., `"offline RL conservative Q-learning"` → `out-of-support value extrapolation error under stationary behavioral coverage`, or `"multi-agent LLM debate"` → `correlated replica error amplification without external oracle`, catching both ML nulls and classical systems/control/statistics theorems).

## 3. Multi-Source Grey-Lit Epistemic Guard (`--extra-sources`)

| `source_type` | Scope (Domain-Agnostic — Active in User's `interest_areas`) | Epistemic Rule |
| :--- | :--- | :--- |
| `paper` | Venue proceedings, arXiv/preprints, cross-field classics | Mark `verified` only after reading full tables/limitations (`[FULL TEXT READ]`). |
| `tech_report` | Frontier lab technical reports, model/system cards, institutional write-ups | Tag `[REPORT]`; mark `verified` only if methodology/splits are transparent, else `untested_linchpin`. |
| `blog` | Researcher essays, engineering post-mortems, practitioner blogs | Tag `[BLOG / NON-PEER-REVIEWED]`; **NEVER mark `verified`** without independent empirical proof. |
| `openreview` | OpenReview (or domain-equivalent review forums): reviews, rebuttals, rejected critiques, meta-reviews | Tag `[OPENREVIEW]`; prime fuel for critique balance and reviewer-objection anticipation. |
| `repo_or_benchmark` | GitHub repos, benchmark issue trackers, contamination audits | Tag `[REPO]`; verify live commits, splits, and column schemas before locking `spec.json`. |

## 4. Dynamic Bottom-Up Emergent Basins & Method-Blinded Ideation (Zero Static Taxonomies)

**Never pre-invent basins or pull from preset domain tables before reading.**
1. **Stage 1 (Longitudinal Unanchored Harvest):** Fan out parallel `FIELD_EVOLUTION_HISTORIAN` (`probe:trajectory`, `era_span >= 4` yrs) + `EXPLORATORY_LENS_SCOUT`s strictly by evidence lens (`probe:landscape`, `probe:bleeding_edge`, `probe:critique`, `probe:synonym`, `probe:reports_blogs`, `probe:openreview_repos`, plus `seed:<user_phrase>`).
2. **Stage 2 (Bottom-Up Clustering + `field_model.md`):** Group the harvested corpus around empirical citation clusters, competing causal levers, and Pro-vs-Critique fault lines—situating each basin on the multi-era Paradigm Arc. Let **names and count emerge from the corpus**, tagging `"emergent_basins": [...]` on `>=70%` of sources (multi-label allowed) and verifying via `lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins`: **(1)** Distinct Causal Lever, **(2)** Independent Falsification, **(3)** Empirical Separation (`Jaccard < 0.7`, merge above `0.7`).
3. **Stage 3 (Physical Method-Blinded Firewall):** Give `TRAJECTORY_EXTRAPOLATION_SYNTHESIS` and `PARADIGM_SHIFT_SYNTHESIS` ideators **ONLY stripped `field_model.md` (Layers 1–4) + verified distant-field invariants + `user_resources`**, physically withholding `emergent_basins.md`, `full_text_digests.md`, `lit_*.md`, and recent-paper method recipes so ideation cannot collapse into a 5-paper mashup.

## 5. Contribution Archetypes, Resource Tiers & Track Bar

Five universal claim shapes plus an optional agentic-systems archetype:

| Archetype (Claim Shape) | Spotlight/Oral Signal | Fits Tight Budget? | Key Trap to Block |
| :--- | :--- | :--- | :--- |
| `consensus_refutation` | Controlled falsification of a widely cited belief | Yes (CPU/API/1 GPU) | Untuned strawman baseline |
| `evaluation_expose` | Counterfactual proof of metric/benchmark bias + fix | Yes (CPU/API/1 GPU) | Complaining without a validated fix |
| `minimal_mechanism` | Drop-in simplification yielding large matched-compute gains | Medium (1 GPU) | Qualifier-stacked patchwork on 1 split |
| `scaling_or_structural_law` | Predictable quantitative trade-off/phase transition | Small–Large | Noisy fit on `<4` scale points |
| `cross_paradigm_unification` | One mechanism unifying separate subfields with predictions | Medium–Large | Verbal metaphor without predictions |
| `agentic_systems_principle` *(optional — AI agents)* | Model-agnostic control/memory/budget law (`>=2` families) | Yes (API budget) | Unmatched API spend vs. best-of-N |

- **CPU / API-only (`gpu_count=0`):** Forbid weight/gradient ops; check `arms * turns * tokens * tasks * seeds * 1.3_retry * price <= api_budget_usd`.
- **Entry GPU (`<=8 GB`):** Compact scales (`<=100–350M`), scaling laws, eval audits, API-hybrids; forbid `>1B` fine-tuning or `>3B` unquantized inference.
- **Consumer GPU (`12–24 GB`):** `10M–350M` from scratch, `<=1B` full FT, `<=7B` QLoRA.
- **Datacenter (`>=40 GB` / multi-GPU):** All archetypes unlocked. **Tight disk (`<50 GB`):** stream datasets, keep single weights-only checkpoints (`fp16 ~2 GB/1B`, `AdamW ~16 GB/1B`).
- **Track Bar:** `main_spotlight_oral` (default, top ~1–5% main track, full Stage-B generalization & failure boundaries) vs. `workshop_oral` (ONLY when explicitly targeting a workshop with `workshop_justification`, top ~5–15% workshop, same hindsight-obvious rigor).
