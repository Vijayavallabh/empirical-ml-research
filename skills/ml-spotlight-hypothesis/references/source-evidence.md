# Source Evidence Base: Oral/Spotlight Criteria & Empirical LLM-for-ML Studies

Every guardrail in `empirical-ml-research` is grounded in official venue criteria and directly inspected firsthand studies.

## 1. NeurIPS / ICLR / ICML Oral & Spotlight Selection Criteria

- **NeurIPS Reviewer Guidelines** (*Quality, Clarity, Significance, Originality*): Oral (<1%) and Spotlight (~1–3%) nominations are calibrated by Area Chairs and Senior Area Chairs (SACs) from papers achieving top marks across all four criteria—requiring flawless technical **Quality** paired with standout **Significance** and **Originality** that shift community understanding beyond incremental tweaks.
- **ICLR Reviewer Guidelines** (*Soundness, Presentation, Contribution*): Oral (~1–2%) and Spotlight papers combine bulletproof **Soundness** with high-consensus **Contribution**—opening directions, resolving open problems, or delivering decisive empirical insights rather than narrow single-dataset extensions.
- **ICML Reviewer Instructions** (*Empirical Rigor, Significant Impact, Originality, Clarity*): Oral (~1–3%) and Spotlight (~5–10%) designations distinguish substantial long-term community impact from technically valid but incremental poster papers; empirical claims must be coupled to matched baselines, ablations, generalization scope, and failure boundaries.
- **Workshop Oral Track (`workshop_oral` — workshop-only):** Targets top ~5–15% of a specific workshop (Oral talk)—requiring the same **surprising-ex-ante, inevitable-in-hindsight** clarity, clean controls, and honesty while allowing narrower scope (sharp provocation, clean negative/diagnostic finding, or early breakthrough pilot).

---

## 2. Directly Inspected Empirical Studies Grounding Hypothesis Discovery & Iteration

- **Si, Yang, Hashimoto (ICLR 2025 Poster)** — *Can LLMs Generate Novel Research Ideas?* | [OpenReview](https://openreview.net/forum?id=M23dTGWCZy) | [arXiv:2409.04109](https://arxiv.org/abs/2409.04109) | [Repo](https://github.com/NoviScl/AI-Researcher)
  - Sampling 4,000 ideas/topic with `"we love unhinged ideas that sound crazy"` collapsed to ~200 unique ideas (`cosine > 0.8`).
  - LLM rerankers scored at or below random on top vs. bottom 25% proposals (43.3%–53.3% vs. human 56.1%); human reranking lifted Overall `4.83 → 5.32`.
  - Seven blind-review flaws (§8.1): vague implementation details, dataset misuse, weak baselines, unrealistic assumptions, hidden compute demands (e.g., fine-tuning 176B BLOOM despite feasibility prompts), weak motivation, ignoring field best practices.

- **Si, Hashimoto, Yang (ICLR 2026)** — *The Ideation–Execution Gap* | [arXiv:2506.20803](https://arxiv.org/abs/2506.20803)
  - 43 NLP experts (~100h each) executed 24 AI and 19 Human proposals; 58 blind reviewers wrote 181 reviews.
  - AI proposals dropped sharply from ideation to execution (Overall `5.38 → 3.41`, `-1.98` vs. Human `-0.63`), holding after excluding 6 AI proposals whose human-eval sections were converted to auto-eval (Appendix F).
  - *Power caveat (§4.1):* At review level (`N=181`), Human beat AI significantly (`p=0.01` FDR-corrected) on Excitement, Effectiveness, Soundness, and Overall; aggregated per idea (`N=43`), raw post-execution differences did not reach significance due to small `N`.
  - *Anti-hype correlation (Table 9):* Pre-execution Excitement negatively correlated with post-execution Excitement for AI ideas (`r = -0.321`, `ρ = -0.386`), motivating strict pairing of SAC Significance with resource & Popperian soundness checks.
  - *Execution-exposed flaws (Appendix E):* non-existent `"Moral Scenarios"` dataset, missing metadata in `OpenSubtitles`/`XNLI`, Monte Carlo Dropout proposed on black-box APIs, factual accuracy used as debiasing metric.

- **Liu et al. (ACL 2025)** — *HypoRefine* | [arXiv:2410.17309](https://arxiv.org/abs/2410.17309) & **Zhou et al. (EMNLP 2024 Workshop)** — *HypoGeniC* | [Repo](https://github.com/ChicagoHAI/hypothesis-generation)
  - Literature-only hypotheses trailed few-shot by `6.78%` and hallucinated absent dataset modalities.
  - Isolating mispredicted examples (`wrong_example_ids`) and explicitly permitting framing/topic replacement lifted accuracy `+14.97%` to `+16.54%` and improved human decision accuracy (`+7.44%` to `+14.19%`)—directly motivating our post-result error-slice iteration workflow.

- **Huang et al. (ICML 2025, PMLR Vol. 267)** — *POPPER* | [PMLR](https://proceedings.mlr.press/v267/huang25n.html) | [arXiv:2502.09858](https://arxiv.org/abs/2502.09858) | [Repo](https://github.com/snap-stanford/POPPER)
  - Sequential falsification (`H null ⇒ h null` + `failed_falsification_test` memory + e-values) beat `Self-Refine` (`3.17×` power) and `ReAct` (`+66.5%` power)—directly motivating our persistent Hypothesis Ledger and Popperian implication check.
  - Error breakdown (§4.2): `35.9%` misinterpreted p-values, `28.1%` ineffective falsification design, `17.2%` broken implication.

- **Wijk et al., METR (ICML 2025 Spotlight, PMLR Vol. 267)** — *RE-Bench* | [arXiv:2411.15114](https://arxiv.org/abs/2411.15114)
  - Documented local-basin fixation (84% clung to Transformers despite banned division/exponentiation), context poisoning (30-min context wipes beat continuous 8h runs—directly motivating our **brand-new isolated Devil's Advocate & SAC subagent rule** and compact full-text digests), and noisy-metric overfitting (`0.88 → 0.69` on rerun).

- **Sakana AI (Preprints + ICLR 2025 *ICBINB* Workshop — NOT main track)** — [v1 arXiv:2408.06292](https://arxiv.org/abs/2408.06292) | [v2 arXiv:2504.08066](https://arxiv.org/abs/2504.08066)
  - Conservative reflection (`"Stick to the spirit of the original idea"`) caused repetitive local minima; documented magnitude miscomparisons and ignoring loss-function changes vs. baseline when interpreting results.

- **Andrej Karpathy (2026)** [`karpathy/autoresearch`](https://github.com/karpathy/autoresearch): Simplicity criterion (reject tiny marginal gains that add hacky complexity; prioritize simplifications that preserve or increase gains).
