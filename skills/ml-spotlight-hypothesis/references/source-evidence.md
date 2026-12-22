# Evidence Base: Venue Criteria & Empirical LLM-for-ML Studies

Every guardrail in `empirical-ml-research` is grounded in official venue rubrics and firsthand empirical studies:

## 1. Venue Oral / Spotlight Bars
- **NeurIPS** (*Quality, Clarity, Significance, Originality*): Oral (<1%) & Spotlight (~1–3%) require technical soundness paired with standout significance shifting field understanding beyond incremental tweaks.
- **ICLR** (*Soundness, Presentation, Contribution*): Oral (~1–2%) & Spotlight combine bulletproof soundness with high-consensus contribution opening directions or resolving major empirical questions.
- **ICML** (*Empirical Rigor, Significant Impact, Originality, Clarity*): Oral (~1–3%) & Spotlight (~5–10%) require matched baselines, ablations, generalization scope, and clear failure boundaries.
- **`workshop_oral` (workshop-only):** Top ~5–15% of an explicit workshop—same hindsight-obvious clarity and statistical rigor, allowing narrower pilot/diagnostic scope.

## 2. Empirical Studies Grounding Anti-Drift Safeguards
- **Si, Yang, Hashimoto (ICLR 2025)** — *Can LLMs Generate Novel Research Ideas?* ([arXiv:2409.04109](https://arxiv.org/abs/2409.04109) | [OpenReview](https://openreview.net/forum?id=M23dTGWCZy) | [Repo](https://github.com/NoviScl/AI-Researcher)): 4,000 ideas/topic collapsed to ~200 unique (`cosine > 0.8`); LLM rerankers scored at/below chance (43.3–53.3% vs. human 56.1%); blind review flagged vague specs, dataset misuse, weak baselines, and hidden compute (176B BLOOM).
- **Si, Hashimoto, Yang (ICLR 2026)** — *The Ideation–Execution Gap* ([arXiv:2506.20803](https://arxiv.org/abs/2506.20803)): 43 experts executed 24 AI vs. 19 Human proposals (181 reviews). AI Overall dropped `-1.98` (`5.38 → 3.41`) vs. Human `-0.63` (review-level `p=0.01` FDR; small per-idea `N=43` caveat); pre-execution Excitement correlated negatively with post-execution Excitement (`r = -0.321`); Appendix E caught nonexistent datasets, missing columns, and Monte Carlo Dropout proposed on black-box APIs.
- **Liu et al. (ACL 2025)** — *HypoRefine* ([arXiv:2410.17309](https://arxiv.org/abs/2410.17309)) & **Zhou et al. (EMNLP 2024 Workshop)** — *HypoGeniC* ([Repo](https://github.com/ChicagoHAI/hypothesis-generation)): Isolating mispredicted slices (`wrong_example_ids`) and permitting framing replacement lifted accuracy `+14.97%` to `+16.54%`.
- **Huang et al. (ICML 2025)** — *POPPER* ([arXiv:2502.09858](https://arxiv.org/abs/2502.09858) | [PMLR](https://proceedings.mlr.press/v267/huang25n.html)): Sequential falsification memory (`failed_falsification_test`) beat `Self-Refine` (`3.17×`) and `ReAct` (`+66.5%`); §4.2 logged `35.9%` p-value errors, `28.1%` weak tests, `17.2%` broken implications.
- **Wijk et al., METR (ICML 2025 Spotlight)** — *RE-Bench* ([arXiv:2411.15114](https://arxiv.org/abs/2411.15114)): Documented local-basin lock-in (84% clung to Transformers), context poisoning (30-min wipes beat 8h threads—motivating fresh isolated subagents), and noisy-metric overfitting (`0.88 → 0.69`).
- **Sakana AI (ICLR 2025 *ICBINB* Workshop)** ([v1 arXiv:2408.06292](https://arxiv.org/abs/2408.06292) | [v2 arXiv:2504.08066](https://arxiv.org/abs/2504.08066)): Conservative reflection caused local-minima loops and baseline/loss miscomparisons.
- **Karpathy (2026)** ([`karpathy/autoresearch`](https://github.com/karpathy/autoresearch)): Simplicity criterion—reject complexity that buys marginal noise; prize simplifications that preserve or increase gains.
