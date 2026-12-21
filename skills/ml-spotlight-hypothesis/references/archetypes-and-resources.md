# Anti-Drift Guide: Macro Questions vs. Niche Local Minima (By Resource Tier)

Treat whatever the researcher states about compute, disk space, API keys/dollar budget, and timeline as **ground truth**.

## 1. Spotting AI-Agent Niche Drift in 3 Seconds

The #1 mistake LLM agents make under tight resources is shrinking **question importance** instead of shrinking **experimental apparatus**:

| Suboptimal AI Niche Drift (Human Spots Instantly & Rejects) | Field-Wide Spotlight / Oral Question (Same Exact Resources!) | Why Humans Care |
| :--- | :--- | :--- |
| *"Adaptive frequency-isolated gradient clipping for bottom-10% rare tokens in 125M LMs"* | *"Does post-training RLVR discover genuinely new reasoning solutions or only sharpen pass@1 inside the base model's existing pass@k support?"* | Changes how every post-training lab interprets RL gains |
| *"Dual-stage entropy-gated prompt reranking for multi-hop medical QA"* | *"At equal API dollars, does multi-agent debate ever beat single-agent best-of-N sampling without an external verifier?"* | Challenges hundreds of multi-agent papers using a $150 API budget |
| *"Hybrid layer-norm cosine temperature scheduling for ViT-Tiny on CIFAR-100"* | *"Do published LLM-as-a-judge leaderboards flip rankings solely due to verbosity and self-preference bias—and does pairwise calibration eliminate it?"* | Exposes an evaluation flaw affecting the entire field |
| *"Dynamic memory pruning with semantic decay for 8k-context dialogue"* | *"Does test-time scaling obey a clean compute-optimal split between parallel sampling and sequential revision across difficulty regimes?"* | Yields a general allocation law anyone can apply tomorrow |

## 2. Open, Domain-Adaptive Orthogonal Basins & The Six Spotlight/Oral Archetypes

To stop agents from generating 4 variations of one micro-corner, **diverge across >=3 empirically orthogonal basins FIRST** (distinct causal levers + low paper-set overlap `< 0.7` in `lit_harvest.py`). Use any relevant **starter lenses** below **or define custom domain-specific orthogonal basins** (do not force non-LLM fields into LLM labels):

- **`training_and_objectives`:** Optimization dynamics, loss functions, RL/post-training, alignment objectives, regularization.
- **`data_and_distribution`:** Data mixtures, synthetic data collapse, curriculum, OOD shift, contamination, scaling data quality.
- **`architecture_and_representation`:** Inductive biases, attention/SSM/diffusion/graph design, internal representations, interpretability.
- **`inference_and_scaling`:** Test-time compute, decoding, search, verification, compute-optimal allocation trade-offs.
- **`evaluation_and_benchmarks`:** Metric/leaderboard validity, judge bias, benchmark leakage, harness confounds, measurement science.
- **`systems_and_efficiency`:** Quantization, sparsity, memory/IO bottlenecks, distributed training, hardware-algorithm co-design.
- **`safety_and_robustness`:** Adversarial failure, reward hacking, jailbreaks, privacy, unlearning, calibration, uncertainty.
- **`agents_and_interaction`:** Memory, tool use, verification, multi-agent coordination, human-AI decision systems.
- **`domain_and_multimodal`:** Vision, embodied/robotics control, scientific ML (bio/physics/chem), multimodal fusion.
*(Custom concise tags like `offline_rl_exploration` or `protein_folding_dynamics` are welcome whenever they better capture distinct levers in your field.)*

| Archetype Key | What Wins SAC Champions (Top ~1–5%) | Fits Tight Resources? | Typical Failure Mode to Block |
| :--- | :--- | :--- | :--- |
| `consensus_refutation` | Clean controlled test falsifying a widely held training, prompting, scaling, or agent belief | Yes (CPU/API or 1 small GPU) | Attacking a strawman or untuned baseline |
| `evaluation_expose` | Proves an influential benchmark, leaderboard, or judge metric is confounded + validates a clean fix | Yes (CPU/API or 1 small GPU) | Complaining without counterfactual proof & fix |
| `agentic_systems_principle` | Model-agnostic control, memory, verification, or budget-allocation law across >=2 model families | Yes (API keys + USD cap) | Unmatched API spend vs. best-of-N baseline |
| `minimal_mechanism` | Shockingly simple, drop-in change yielding large gains across regimes at matched compute | Medium (1 consumer/datacenter GPU) | Qualifier-stacked multi-term hack on 1 dataset |
| `scaling_or_structural_law` | Predictable quantitative trade-off/phase transition altering practitioner allocation | Small-to-Large (clean multi-scale sweep) | Noisy fit on <4 scale points |
| `cross_paradigm_unification` | Proves two separate subfields/failure modes stem from one mechanism with unified cross-domain predictions | Medium-to-Large | Verbal analogy without quantitative predictions |

## 3. Adapting Apparatus (NOT Ambition!) to Researcher-Stated Constraints

- **CPU / API-only (`gpu_count = 0` + API keys):** Keep the question field-wide (`consensus_refutation`, `evaluation_expose`, `agentic_systems_principle`, inference-compute laws); forbid local weight/gradient interventions; verify `num_agents * turns * avg_tokens * num_tasks * num_seeds * 1.4_retry * price <= api_budget_usd`.
- **Entry GPU (`<=8 GB VRAM`):** Test macro questions via controlled compact scales (`<=100M–350M`), sharp synthetic/tabular/vision scaling laws, evaluation audits, or API-hybrid agent experiments; forbid `>1B` local fine-tuning or `>3B` unquantized inference.
- **Single Consumer GPU (`12–24 GB VRAM`):** Clean mechanistic/scaling sweeps (`10M–350M` from scratch, `<=1B` full fine-tune, `<=7B` QLoRA/4-bit) answering field-wide questions.
- **Datacenter / Multi-GPU (`>=40 GB VRAM` or multi-GPU):** All 6 archetypes unlocked across larger scales.
- **Tight Disk Space (`<50 GB` usable):** Stream datasets, retain single-best weights-only checkpoints (`fp16 ~ 2 GB/1B`, `AdamW ~ 16 GB/1B`), avoid raw activation dumps.

## 4. Main Spotlight/Oral vs. Explicit Workshop Oral

| Dimension | `main_spotlight_oral` (Default) | `workshop_oral` (Strictly Workshop-Only) |
| :--- | :--- | :--- |
| **Activation** | Always default | **ONLY** when researcher explicitly targets a workshop |
| **Target tier** | Top ~1–5% NeurIPS/ICLR/ICML Main Track | Top ~5–15% target workshop (Oral talk) |
| **Anti-niche bar** | Must matter beyond a narrow sub-niche + Stage B multi-regime generalization & failure boundary | Must spark real workshop-room debate—still never a fiddly obvious micro-tweak |
