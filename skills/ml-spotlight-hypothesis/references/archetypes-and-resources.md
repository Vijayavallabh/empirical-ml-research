# Spotlight/Oral Archetypes × Researcher-Stated Resources

Treat whatever the researcher states about GPUs/VRAM, compute hours, disk space (GB), API keys, dollar budget, and timeline as **ground truth**. Low compute, tight disk, or API-only access does **not** prevent a NeurIPS, ICLR, or ICML Spotlight/Oral paper—picking a resource-mismatched archetype does.

## 1. The Six Spotlight / Oral Empirical Archetypes

| Archetype Key | What Wins SAC Champions (Top ~1–5%) | Fits Tight Resources? | Typical Failure Mode to Block |
| :--- | :--- | :--- | :--- |
| `consensus_refutation` | Clean controlled test falsifying a widely used training trick, prompting heuristic, scaling assumption, or agent recipe | Yes (CPU/API or 1 small GPU) | Attacking a strawman or untuned baseline |
| `evaluation_expose` | Proves an influential benchmark, leaderboard, or judge metric is confounded (leakage, harness artifacts, reward hacking) + validates a clean fix | Yes (CPU/API or 1 small GPU) | Complaining without controlled counterfactual proof & reproducible replacement |
| `agentic_systems_principle` | Model-agnostic control, memory, verification, tool-use, or multi-agent budget law transferring across >=2 model families | Yes (API keys + dollar cap, or local vLLM/Ollama) | Unmatched token/API spend vs. dollar-matched best-of-N baseline |
| `minimal_mechanism` | Remarkably simple, drop-in algorithmic, data, or optimization change yielding large, robust gains across regimes at matched compute | Medium (1 consumer/datacenter GPU) | Hacky multi-term method that fails matched-compute tuning or 2nd domain |
| `scaling_or_structural_law` | Predictable quantitative relationship (phase transition, inference-vs-train trade-off, data scaling law) altering practitioner allocation | Small-to-Large (clean multi-scale sweep) | Fitting noisy curves to <4 points or untested extrapolation |
| `cross_paradigm_unification` | Proves two separate subfields/failure modes stem from one mechanism and confirms unified predictions across >=2 domains | Medium-to-Large | Verbal analogy without quantitative cross-domain predictions |

## 2. Adapting Hypotheses to Researcher-Stated Constraints

- **CPU / API-only (`gpu_count = 0` + API keys):**
  - *Best Spotlight/Oral bets:* `evaluation_expose`, `consensus_refutation`, `agentic_systems_principle`, inference-time scaling/verification laws, or classical/tabular/synthetic diagnostics.
  - *Forbidden:* From-scratch LLM pretraining, local weight fine-tuning, white-box gradient/hidden-state interventions on closed APIs.
  - *AI-agent budget rule:* Estimate `num_agents * turns * avg_tokens * num_tasks * num_seeds * 1.4_retry_factor * price_per_token <= api_budget_usd`; cap Stage A kill test to `<=10–15%` of total USD budget.
- **Entry GPU (`<=8 GB VRAM`, e.g., 4–8 GB laptop GPU):**
  - *Best Spotlight/Oral bets:* Small controlled architectures (`<=100M–350M`), vision/tabular/synthetic scaling laws, `consensus_refutation`, `evaluation_expose`, or hybrid local-analysis + API-agent studies.
  - *Forbidden:* Local fine-tuning `>1B`, unquantized local LLM inference `>3B`, multi-billion pretraining.
- **Single Consumer GPU (`12–24 GB VRAM`):**
  - *Best Spotlight/Oral bets:* Clean mechanistic/scaling studies (`10M–350M` from scratch, `<=1B` full fine-tune, `<=7B` QLoRA/4-bit), `minimal_mechanism`, `consensus_refutation`, `cross_paradigm_unification`.
  - *Forbidden:* Multi-billion pretraining, full fp32 fine-tuning `>7B`.
- **Datacenter / Multi-GPU (`>=40 GB VRAM` or multi-GPU):** All 6 archetypes unlocked, including multi-scale pretraining/post-training and RLVR dynamics.
- **Tight Disk Space (`<50 GB` usable):**
  - Prefer streaming datasets, compact/synthetic/API benchmarks, single-best rolling weights-only checkpoints (`fp16 weights ~ 2 GB/1B params`; `full AdamW checkpoint ~ 16 GB/1B params`), and scalar diagnostics over dumping raw activation tensors.

## 3. Main Spotlight/Oral vs. Explicit Workshop Oral

| Dimension | `main_spotlight_oral` (Default) | `workshop_oral` (Strictly Workshop-Only) |
| :--- | :--- | :--- |
| **Activation** | Always default | **ONLY** when researcher explicitly targets a workshop |
| **Target tier** | Top ~1–5% NeurIPS/ICLR/ICML Main Track | Top ~5–15% target workshop (Oral talk) |
| **Evidence breadth** | Stage A kill test + Stage B generalization (`>=2` model families/scales/domains, ablations, failure boundary) | Stage A kill test + crisp focused ablations (narrower scope) |
| **Soundness bar** | Bulletproof: strongest matched baseline, multi-seed SE/CI, Popperian control | Equally strict soundness—never sloppy baselines or hand-waved claims |
