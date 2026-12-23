# Grand Objectives, Scientific Taste, SOTA Breakthroughs & Templates (v5.2.0)

Treat user-stated compute, disk, API keys/USD caps, and timeline as ground truth. Shrink only the **apparatus**, never **question importance**.

## 1. Scientific Taste — "Anyone Could Have Done It, Yet It Was Hard"

Legendary Orals (*LoRA, DPO, FlashAttention, Grokking, Chinchilla, Reversal Curse, Speculative Decoding, Muon*) feel effortlessly simple at a whiteboard (*"anyone could have done that!"*), yet rest on a **genuinely hard** conceptual, diagnostic, or stabilization barrier:

| | **Easy / Trivial to Discover & Isolate** | **Genuinely Hard to Discover, Isolate, or Stabilize** |
| :--- | :--- | :--- |
| **Simple to Explain (`<=8`w title, 30s whiteboard, 1 killer plot)** | Trivial / obvious — **KILL** | **SPOTLIGHT / ORAL SWEET SPOT** |
| **Complex to Explain (4-module pipeline, jargon shield)** | Patchwork gimmick — **KILL** | Heroic engineering (**Poster ceiling** unless massive scale) |

**5 Taste Heuristics:** (1) Anchor to `taste_anchors` (2–3 admired Orals); (2) Favor **subtraction over addition**; (3) Compress to a **4-Line Oral Poster Card** (`<=8`w `distilled_title`, `<=65`w `whiteboard_explanation`, 1 `killer_figure_sketch`, `why_hard_despite_simplicity`); (4) Maximize transfer radius beyond one benchmark; (5) Pass the **"Boring Even If True"** kill test at `p < 0.001`.

## 2. Grand Objectives Framework

Dynamically reconstruct (zero preset menus!) for the user's `interest_areas`:
- **`grand_objectives.historical_tried`:** Glorious north-star goals pursued historically—what compounded vs. hit walls/dead ends.
- **`grand_objectives.active_frontier`:** North-star goals & SOTA ceilings researchers chase right now.
- **Per-Basin & Per-Hypothesis Binding:** Every row of `emergent_basins.md` names the Grand Objective served, and every hypothesis declares `grand_objective_link`.
- **No Bitter-Lesson Dogmatism:** Practical systems/architecture/optimization/alignment breakthroughs (FlashAttention, LoRA, DPO, RoPE, Speculative Decoding, Muon) ARE Oral caliber—state `scaling_sensitivity_risk` honestly.
- **Optional Cross-Disciplinary Bridges (Zero Quota):** Include `cross_domain_bridge` ONLY when it deletes complexity or unlocks a capability with a concrete `donor_implied_prediction`.

## 3. Contribution Archetypes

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

## 5. Exact Noncentral-$t$ Power/MDE, Proxy Validity & Resource Tiers

- **Exact Pre-Run Power / MDE:** Run `audit_results_log.py --power-check` (exact noncentral-$t$ quadrature + conservative `paired_binary` variance). Target `estimated_power >= 80%`. Prefer paired item-level designs (`--item-col`, `N >= 150–400`) over noisy `n=3` stochastic seeds (`Holm m>=2` gives `<30%` power for `+2–4%` gains).
- **Stage-A Proxy Validity (`proxy_validity_check`):** Justify why proxy scale/model avoids false negatives (emergence threshold not yet reached) or false positives (small-model quirks).
- **Resource Tiers (Ground Truth):**
  - **CPU / API-only (`gpu_count=0`):** Forbid weight/gradient/activation ops; verify `arms * items * seeds * 1.3_retry * price <= api_budget_usd`.
  - **Entry GPU (`<=8 GB`):** `<=100–350M`, scaling laws, eval audits, mechanistic toy models; forbid `>1B` FT.
  - **Consumer GPU (`12–24 GB`):** `10M–350M` from scratch, `<=1B` full FT, `<=7B` QLoRA.
  - **Datacenter (`>=40 GB` / multi-GPU):** All archetypes & templates unlocked. Tight disk (`<50 GB`): stream datasets, single weights-only checkpoints (`fp16 ~2 GB/1B`, `AdamW ~16 GB/1B`).
  - **Track Bar:** `main_spotlight_oral` (default, top ~1–5% main track) vs. `workshop_oral` (opt-in only with `workshop_justification`).
