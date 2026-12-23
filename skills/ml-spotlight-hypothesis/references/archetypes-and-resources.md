# Grand Objectives, SOTA Breakthroughs, Experiment Templates & Resources (v5.0.0)

Treat user-stated compute, disk, API keys/USD caps, and timeline as ground truth. Shrink only the **apparatus**, never **question importance**.

## 1. Grand Objectives Framework (Carried Across Every Stage, Turn & Basin)

Before proposing any hypothesis, dynamically reconstruct (never pull from a preset menu!) the **glorious Grand Objectives** of the user's `interest_areas` and each emergent basin:
- **`grand_objectives.historical_tried`:** The major north-star goals the field historically tried to achieve—what succeeded and compounded, and what hit a fundamental barrier or dead end.
- **`grand_objectives.active_frontier`:** The ambitious north-star goals and SOTA ceilings researchers are trying to achieve *right now* (e.g., unbounded reliable test-time scaling, sub-quadratic long-context memory without accuracy loss, sample-efficient generalist control, gaming-proof evaluation, zero-shot physical generalization).
- **Per-Basin & Per-Hypothesis Binding:** Every row of `emergent_basins.md` states which Grand Objective it serves, and every non-mundane hypothesis states `grand_objective_link`. If winning a test wouldn't matter to any Grand Objective of the field, kill it early!

## 2. The 2×2 Hindsight-Obviousness Bar (Main & Workshop Orals)

| | **Unnatural / Contrived in Hindsight** | **Natural & Inevitable in Hindsight (*"Of course!"*)** |
| :--- | :--- | :--- |
| **Obvious Ex Ante** | Boring patchwork — **KILL** | Trivial truism / local variation — **KILL** |
| **Hard to See Ex Ante** | Baroque Rube Goldberg gimmick — **POSTER / KILL** | **SPOTLIGHT / ORAL SWEET SPOT** |

- **No Bitter-Lesson Dogmatism:** Practical systems, architecture, optimization, and alignment breakthroughs (e.g., FlashAttention, LoRA, DPO, RoPE, CFG, Speculative Decoding, GQA, Muon) ARE top-tier NeurIPS/ICLR/ICML Orals. Record **`scaling_sensitivity_risk`** honestly rather than auto-killing every non-scale-only idea!
- **Optional Cross-Disciplinary Bridges (Zero Quota):** Import distant-field invariants ONLY when they delete complexity or unlock a new capability (passing Metaphor-Strip, Complexity-Reduction/Unlock, and `donor_implied_prediction`). Never force decorative analogies to satisfy a checklist.

## 3. Contribution Archetypes (Including Unique SOTA Task Breakthroughs)

| Archetype | Spotlight/Oral Signal | Fits Tight Budget? | Key Trap to Block |
| :--- | :--- | :--- | :--- |
| **`sota_task_breakthrough`** | **Unique, clean capability setting SOTA on an important hard task serving a Grand Objective** | Small–Large | 5-paper patchwork, unmatched compute/data, or black-box number with no causal ablation |
| `minimal_mechanism` | Drop-in simplification yielding large matched-compute gains | Medium (1 GPU) | Qualifier-stacked patchwork on 1 split |
| `scaling_or_structural_law` | Predictable out-of-range quantitative scaling law / phase transition | Small–Large | Fitting `<4` scale points or skipping held-out extrapolation |
| `consensus_refutation` | Controlled falsification of a widely cited belief (incl. TOST nulls) | Yes (CPU/API/1 GPU) | Untuned strawman baseline |
| `evaluation_expose` | Counterfactual proof of metric/benchmark bias + validated fix | Yes (CPU/API/1 GPU) | Complaining without a clean fix |
| `cross_paradigm_unification` | One mechanism unifying separate subfields with concrete predictions | Medium–Large | Verbal metaphor without predictions |
| `agentic_systems_principle` | Model-agnostic control/memory/budget law (`>=2` families) | Yes (API budget) | Unmatched API spend vs. best-of-N |

## 4. Four Native ML Experiment Templates (`experiment_template`)

Pick the template that naturally fits the scientific claim (don't force scaling laws or systems speedups into an A/B accuracy mold!):

| Template | When to Use | Required Spec Fields | Auditor Command (`audit_results_log.py`) |
| :--- | :--- | :--- | :--- |
| **`paired_benchmark_ab`** | SOTA task breakthroughs, agent loops, refutations, eval exposes | `strongest_baseline`, `key_control`, `popperian_implication_check`, `power_analysis` | Default (`--item-col`, `--control-labels`, `--equivalence-margin`) |
| **`pareto_efficiency_tost`** | Systems/efficiency/inference speed/VRAM/cost breakthroughs (FlashAttention/LoRA/quantization) | `efficiency_metric`, `quality_guardrail_metric`, `non_inferiority_margin` | `--template pareto_efficiency_tost --metric <speed/cost> --direction lower --quality-col <acc> --non-inferiority-margin <m>` |
| **`scaling_extrapolation`** | Scaling laws, compute-optimal frontiers, structural laws | `scale_points` (`>=4`), `extrapolation_target`, `extrapolation_error_bound` | `--template scaling_extrapolation --scale-col <N> --pred-col <pred> --holdout-scale <H> --max-extrap-error <e>` |
| **`mechanistic_intervention`** | Toy-model causal circuits, activation patching, Grokking/Superposition | `causal_intervention`, `negative_control_intervention`, `dose_response_prediction` | `--template mechanistic_intervention --dose-col <alpha> --expected-monotonicity <inc/dec> --control-labels <ctrl>` |

## 5. Pre-Run Power/MDE, Stage-A Proxy Validity & Resource Tiers

- **Pre-Run Power / MDE (`power_analysis`):** Always check `audit_results_log.py --power-check` before running! `n = 3` stochastic training seeds with `m >= 2` arms (`Holm alpha = 0.025`, `Welch df = 2..4`) requires `t >= 3.5–6.2`, yielding `<30%` power for real `+2–4%` gains. Prefer **paired item-level designs (`--item-col`, `N >= 150–400`)** whenever evaluating benchmarks/agents, or increase seed count / target effect size until `estimated_power >= 70–80%`.
- **Stage-A Proxy Validity (`proxy_validity_check`):** Explicitly justify why a mini-model (`gpt-4o-mini`, `100M` transformer) or subset won't trigger a false negative (emergence threshold not yet reached) or false positive (small-model quirk absent at frontier scale).
- **Resource Tiers (Ground Truth):**
  - **CPU / API-only (`gpu_count=0`):** Forbid weight/gradient ops; check `arms * items * seeds * 1.3_retry * price <= api_budget_usd`.
  - **Entry GPU (`<=8 GB`):** Compact scales (`<=100–350M`), scaling laws, eval audits, mechanistic toy models; forbid `>1B` FT.
  - **Consumer GPU (`12–24 GB`):** `10M–350M` from scratch, `<=1B` full FT, `<=7B` QLoRA.
  - **Datacenter (`>=40 GB` / multi-GPU):** All archetypes & templates unlocked. **Tight disk (`<50 GB`):** stream datasets, keep single weights-only checkpoints (`fp16 ~2 GB/1B`, `AdamW ~16 GB/1B`).
  - **Track Bar:** `main_spotlight_oral` (default, top ~1–5% main track) vs. `workshop_oral` (opt-in only with `workshop_justification`, top ~5–15% workshop).
