# Grand Objectives, Scientific Taste, SOTA Breakthroughs & Templates (v5.1.0)

Treat user-stated compute, disk, API keys/USD caps, and timeline as ground truth. Shrink only the **apparatus**, never **question importance**.

## 1. Scientific Taste — "Anyone Could Have Done It, Yet It Was Hard"

Rigor prevents bad papers; **scientific taste** produces NeurIPS/ICLR/ICML Spotlights & Orals. Notice why legendary Orals (*LoRA, DPO, FlashAttention, Grokking, Chinchilla, Reversal Curse, Speculative Decoding, Muon*) stick in your head years later: their **core hypothesis** sounds effortlessly simple at a whiteboard (*"wait, anyone could have done that — why didn't I?!"*), yet rests on a **genuinely hard** barrier beneath the surface:

| | **Easy / Trivial to Discover & Isolate** | **Genuinely Hard to Discover, Isolate, or Stabilize** |
| :--- | :--- | :--- |
| **Simple to Explain (`<=8`w title, 30s whiteboard, 1 killer plot)** | Trivial / already obvious — **KILL** | **SPOTLIGHT / ORAL SWEET SPOT** (*"Anyone could have done it, yet hard!"*) |
| **Complex to Explain (4-module pipeline, jargon shield)** | Patchwork gimmick — **KILL** | Heroic engineering (**Poster ceiling** unless massive scale) |

Operationalize taste across every stage via **5 Taste Heuristics**:
1. **Taste Anchors (`taste_anchors`):** Anchor Stage 1 & ideation to 2–3 real Orals the researcher admires (*why did THIS paper hit so hard?*) plus anti-taste examples.
2. **Subtraction Over Addition:** Prefer hypotheses that *delete* complexity, collapse messy heuristics into one principle, or expose one decisive variable (add a mechanism ONLY when 1 clean idea unlocks a major `sota_task_breakthrough`).
3. **4-Line Oral Poster Card Compression:** Every candidate must compress to: (a) **`distilled_title` (`<=8` plain words ideal, `<=10` max)**, (b) **30-second `whiteboard_explanation` (`<=3` sentences, `<=65` words)**, (c) **ONE unforgettable `killer_figure_sketch`** an attendee would photograph, and (d) **`why_hard_despite_simplicity`** (naming the exact conceptual, diagnostic, or stabilization barrier).
4. **Transfer Radius & Boldness:** Favor lessons that change how people *outside* one benchmark think or build—reject timid hedged claims.
5. **"Boring Even If True" Kill Test:** Assume `p < 0.001`—would a busy Oral attendee stop at the poster and tell their labmates at dinner, or walk past in 4 seconds?

## 2. Grand Objectives Framework (Carried Across Every Stage, Turn & Basin)

Before proposing any hypothesis, dynamically reconstruct (never pull from a preset menu!) the **glorious Grand Objectives** of the user's `interest_areas` and each emergent basin:
- **`grand_objectives.historical_tried`:** The major north-star goals the field historically tried to achieve—what succeeded and compounded, and what hit a fundamental barrier or dead end.
- **`grand_objectives.active_frontier`:** The ambitious north-star goals and SOTA ceilings researchers are trying to achieve *right now* (e.g., unbounded reliable test-time scaling, sub-quadratic long-context memory without accuracy loss, sample-efficient generalist control, gaming-proof evaluation, zero-shot physical generalization).
- **Per-Basin & Per-Hypothesis Binding:** Every row of `emergent_basins.md` states which Grand Objective it serves, and every non-mundane hypothesis states `grand_objective_link`. If winning a test wouldn't matter to any Grand Objective of the field, kill it early!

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
