# Grand Objectives, Scientific Taste, Compute-Moat & Templates (v6.1.0)

Treat user-stated compute, disk, API keys/USD caps, and timeline as ground truth. Shrink only the **apparatus**, never **question importance**.

## 1. Scientific Taste — "Anyone Could Have Done It, Yet It Was Hard"

Legendary Orals (*LoRA, DPO, FlashAttention, Grokking, Chinchilla, Reversal Curse, Speculative Decoding, Muon*) feel effortlessly simple at a whiteboard (*"anyone could have done that!"*), yet rest on a **genuinely hard** conceptual, diagnostic, or stabilization barrier:

| | **Easy / Trivial to Discover & Isolate** | **Genuinely Hard to Discover, Isolate, or Stabilize** |
| :--- | :--- | :--- |
| **Simple to Explain (`<=8`w title, 30s whiteboard, 1 killer plot)** | Trivial / obvious — **KILL** | **SPOTLIGHT / ORAL SWEET SPOT** |
| **Complex to Explain (4-module pipeline, jargon shield)** | Patchwork gimmick — **KILL** | Heroic engineering (**Poster ceiling** unless massive scale) |

**5 Taste Heuristics (Calibrated by Dedicated `ml-taste-curator`):** (1) Run **`ml-taste-curator`** (standalone or Stage 1/Mode B) to perform a 7-axis forensic autopsy of verified Spotlight/Oral/Best-Paper/high-citation papers + OpenReview meta-reviews + Poster anti-patterns into `taste_brief.md` (Section A case studies + `taste_anchors`; Section B citation-free taste laws for `problem_brief_blinded.md`); (2) Favor **subtraction over addition**; (3) Compress to a **4-Line Oral Poster Card** (`<=8`w `distilled_title`, `<=65`w `whiteboard_explanation`, 1 `killer_figure_sketch`, `why_hard_despite_simplicity`); (4) Maximize transfer radius beyond one benchmark; (5) Pass the **"Boring Even If True"** kill test (benchmarked against `taste_brief.md`) AND `ml-theory-auditor`'s 2-variable analytical toy-model check!

## 2. Compute-Moat Alignment (`compute_moat_rationale`) & Scale-Transfer Bridge

Never design a miniature, under-scaled clone of a frontier-lab training paper! Route ideation toward problem geometries where your exact compute tier holds an **unfair structural advantage**:

| Compute-Moat Regime | Ground-Truth Resources | Unfair Structural Advantage (Target These!) | Dead-on-Arrival (Avoid!) |
| :--- | :--- | :--- | :--- |
| **`zero_gpu_api_only`** | `gpu_count = 0` + API budget | Cross-family black-box inference laws, counterfactual evaluation exposes, verifier-guided agent control, black-box consensus refutations | Weight/gradient/activation methods, local training |
| **`entry_consumer_gpu`** | `1` GPU, `<=24 GB` VRAM | Mechanistic circuits / toy-model phase transitions (`mechanistic_intervention`), controlled multi-scale laws `<=350M` (`scaling_extrapolation`), lossless kernel/PEFT/inference Pareto laws (`pareto_efficiency_tost`) | `>=7B` full-parameter pretraining or RL races |
| **`mid_multi_gpu`** | `2–8` GPUs or `40–80 GB` datacenter | Clean `1B–7B` architecture/optimizer/RLVR simplifications, SOTA task breakthroughs on hard reasoning/multimodal/control tasks, high-precision scaling extrapolations | 100k-H100 raw pretraining scaling races |
| **`frontier_cluster`** | `>8` GPUs / `>=500` GPU-hours | Bold pretraining/RL scaling breakthroughs, cross-paradigm architectural unifications, large-scale SOTA task breakthroughs inaccessible to small labs | Narrow single-dataset tweaks |

- **5–10% Scale-Transfer Bridge Probe (`scale_transfer_bridge`):** Whenever Stage B jumps `>=5x` in scale from Stage A (or consumes `>=50%` of remaining budget), pre-register a `5–10%` intermediate-scale transfer check (e.g., `100M -> 500M` or `gpt-4o-mini -> 60–100 items on one frontier snapshot`) with an explicit kill threshold (`if gain shrinks >50% or flips sign, abort full Stage B!`).

## 3. Grand Objectives & Contribution Archetypes

Dynamically reconstruct `grand_objectives.historical_tried` & `active_frontier` (zero preset menus!) and bind every basin & hypothesis (`grand_objective_link`). No Bitter-Lesson dogmatism—systems/architecture/optimization/alignment wins (FlashAttention, LoRA, DPO, Speculative Decoding, Muon) ARE Oral caliber when `scaling_sensitivity_risk` is stated honestly. Optional `cross_domain_bridge` has zero mandatory quota.

| Archetype | Spotlight/Oral Signal | Fits Tight Budget? | Key Trap to Block |
| :--- | :--- | :--- | :--- |
| **`sota_task_breakthrough`** | Clean capability setting SOTA on an important hard task | Small–Large | 5-paper patchwork, unmatched compute/data, missing causal ablation |
| `minimal_mechanism` | Drop-in simplification with large matched-compute gains | Medium (1 GPU) | Qualifier-stacked patchwork on 1 split |
| `scaling_or_structural_law` | Predictable out-of-range scaling law / phase transition | Small–Large | `<4` fit scales or missing competing baseline law |
| `consensus_refutation` | Controlled falsification of a widely cited belief (incl. TOST) | Yes (CPU/API/1 GPU) | Untuned strawman baseline |
| `evaluation_expose` | Counterfactual proof of metric/benchmark bias + validated fix | Yes (CPU/API/1 GPU) | Complaining without a clean fix |
| `cross_paradigm_unification` | One mechanism unifying separate subfields with predictions | Medium–Large | Verbal metaphor without predictions |
| `agentic_systems_principle` | Model-agnostic control/memory/budget law (`>=2` families) | Yes (API budget) | Unmatched API spend vs. best-of-N |

## 4. Four Native ML Experiment Templates (`experiment_template`)

| Template | When to Use | Required Spec Fields | Auditor Command (`audit_results_log.py`) |
| :--- | :--- | :--- | :--- |
| **`paired_benchmark_ab`** | SOTA breakthroughs, agent loops, refutations, eval exposes | `strongest_baseline`, `key_control`, `popperian_implication_check`, `power_analysis` | `--input <log> --metric <m> --direction <lower\|higher> [--item-col <id> --deterministic-eval --control-labels <c> --equivalence-margin <e> --expected-outcome <equivalence\|non_superiority>] --json` |
| **`pareto_efficiency_tost`** | Speed/VRAM/cost breakthroughs with quality non-inferiority | `efficiency_metric`, `quality_guardrail_metric`, `non_inferiority_margin` | `--template pareto_efficiency_tost --input <log> --metric <speed/cost> --direction lower --quality-col <acc> --quality-direction <higher\|lower> --non-inferiority-margin <m> [--quality-deterministic --subgroup-col <sg>] --json` |
| **`scaling_extrapolation`** | Scaling laws, compute-optimal frontiers, structural laws | `scale_points` (`>=4`), `extrapolation_target`, `extrapolation_error_bound` | `--template scaling_extrapolation --input <log> --metric <loss> --scale-col <N> --pred-col <pred> [--baseline-pred-col <base_pred>] --holdout-scale <H> --max-extrap-error <e> --json` |
| **`mechanistic_intervention`** | Causal circuits, activation patching, Grokking/Superposition | `causal_intervention`, `negative_control_intervention`, `dose_response_prediction` | `--template mechanistic_intervention --input <log> --metric <m> --dose-col <alpha> --expected-monotonicity <increasing\|decreasing> --control-labels <ctrl> [--min-effect <e>] --json` |

## 5. Exact Noncentral-$t$ Power/MDE, Proxy Validity & Track Bar

- **Exact Pre-Run Power / MDE:** Run `audit_results_log.py --power-check` (exact Simpson noncentral-$t$ quadrature + reachable `paired_binary` variance). Target `estimated_power >= 80%`. Prefer paired item-level designs (`--item-col`, `N >= 150–400`) over noisy `n=3` stochastic seeds.
- **Stage-A Proxy Validity (`proxy_validity_check`):** Justify why proxy scale/model avoids false negatives (emergence threshold not yet reached) or false positives (small-model quirks).
- **Tight Disk (`<50 GB`):** Stream datasets; keep single weights-only checkpoints (`fp16 ~2 GB/1B`, `AdamW ~16 GB/1B`). **Track Bar:** `main_spotlight_oral` (default, top ~1–5% main track) vs. `workshop_oral` (opt-in only with `workshop_justification`).
