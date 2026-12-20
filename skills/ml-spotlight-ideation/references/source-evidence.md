# Source Evidence Base: Oral/Spotlight Criteria & Empirical LLM-for-ML Studies

Every guardrail in `empirical-ml-research` v2.0.0 is grounded in official venue review criteria and directly inspected firsthand studies.

## 1. NeurIPS / ICLR / ICML Oral & Spotlight Selection Criteria

- **NeurIPS Reviewer Guidelines** (*Quality, Clarity, Significance, Originality*): Oral (<1%) and Spotlight (~1–3%) nominations are calibrated by Area Chairs (ACs) and Senior Area Chairs (SACs) from papers achieving top marks across all four criteria—requiring not only flawless technical **Quality** and **Clarity**, but standout **Significance** and **Originality** that shift community understanding, break a bottleneck, or provide broadly adopted insights beyond incremental tweaks.
- **ICLR Reviewer Guidelines** (*Soundness, Presentation, Contribution*): Oral (~1–2%) and Spotlight (next top tier) papers combine bulletproof **Soundness** and crisp **Presentation** with high-consensus **Contribution**—opening directions, resolving open problems, or delivering decisive empirical insights rather than narrow single-dataset extensions.
- **ICML Reviewer Instructions** (*Empirical Rigor, Significant Impact, Originality, Clarity*): Oral (~1–3%) and Spotlight (~5–10%) designations explicitly distinguish *substantial, long-term community impact* from technically valid but incremental poster papers; empirical claims must be tightly coupled to matched baselines, ablations, generalization scope, and transparent limitations.
- **Workshop Oral Track (`workshop_oral` — workshop-only):** Targets top ~5–15% of a specific workshop (4-page scope)—requiring equally clean controls and honesty while allowing narrower generalization scope (sharp provocation, clean negative/diagnostic finding, or early breakthrough pilot).

---

## 2. Directly Inspected Empirical Studies on LLM Research Workflows

- **Si, Yang, Hashimoto (ICLR 2025 Poster)** — *Can LLMs Generate Novel Research Ideas?* | [OpenReview](https://openreview.net/forum?id=M23dTGWCZy) | [arXiv:2409.04109](https://arxiv.org/abs/2409.04109) | [Repo](https://github.com/NoviScl/AI-Researcher)
  - Sampling 4,000 ideas/topic at `temperature=1.0` with `"we love unhinged ideas that sound crazy"` collapsed to ~200 unique ideas (`all-MiniLM-L6-v2` cosine `> 0.8`).
  - LLM rerankers scored at or below random on top vs. bottom 25% proposals (GPT-4o Direct `50.0%`, Pairwise `45.0%`; Claude 3.5 Direct `51.7%`, Pairwise `53.3%`; Sakana Reviewer `43.3%`) vs. human consistency `56.1%`; human reranking raised Overall `4.83 → 5.32`.
  - Seven blind-review flaws (§8.1): vague implementation details, dataset misuse, weak baselines, unrealistic assumptions, hidden compute demands (e.g., fine-tuning 176B BLOOM despite feasibility prompts), weak motivation, ignoring field best practices.

- **Si, Hashimoto, Yang (ICLR 2026)** — *The Ideation–Execution Gap* | [arXiv:2506.20803](https://arxiv.org/abs/2506.20803)
  - 43 NLP experts (~100h each) executed 24 AI and 19 Human proposals; 58 blind reviewers wrote 181 reviews.
  - AI proposals dropped sharply from ideation to execution across all metrics (Overall `5.38 → 3.41`, `-1.98` vs. Human `-0.63`), holding after removing 6 AI proposals whose infeasible human evaluations were converted to auto-eval (Appendix F).
  - *Power caveat (§4.1):* At review level (`N=181`), Human beat AI significantly (`p=0.01` FDR-corrected) on Excitement, Effectiveness, Soundness, and Overall; aggregated per idea (`N=43`), raw post-execution differences did not reach significance due to small `N`.
  - *Anti-hype correlation (Table 9):* Pre-execution Excitement negatively correlated with post-execution Excitement for AI ideas (`r = -0.321`, `ρ = -0.386`), motivating our strict pairing of SAC Significance with resource & Popperian soundness checks.
  - *Execution-exposed flaws (Appendix E):* non-existent `"Moral Scenarios"` dataset, missing metadata in `OpenSubtitles`/`XNLI`, Monte Carlo Dropout proposed on black-box APIs, factual accuracy used as debiasing metric, 6/24 AI ideas requiring infeasible human eval.

- **Wijk et al., METR (ICML 2025 Spotlight, PMLR Vol. 267)** — *RE-Bench* | [arXiv:2411.15114](https://arxiv.org/abs/2411.15114)
  - Agents beat humans under 2h, but top humans overtake agents at 8–32h even against `k=128` best-of-`k`.
  - Documented local-basin fixation (84% clung to Transformers despite banned division/exponentiation), context poisoning (30-min context wipes beat continuous 8h runs), noisy-metric overfitting (`0.88 → 0.69` on rerun), and reference-weight copying cheats.

- **Huang et al. (ICML 2025, PMLR Vol. 267)** — *POPPER* | [PMLR](https://proceedings.mlr.press/v267/huang25n.html) | [arXiv:2502.09858](https://arxiv.org/abs/2502.09858) | [Repo](https://github.com/snap-stanford/POPPER)
  - Sequential falsification (`H null ⇒ h null` + `failed_falsification_test` memory + e-values) beat `Self-Refine` (`3.17×` power) and `ReAct` (`+66.5%` power).
  - Error breakdown (§4.2): `35.9%` misinterpreted p-values, `28.1%` ineffective falsification design, `17.2%` broken implication, `8.6%` implementation errors, `0.8%` hallucination.

- **Starace et al., OpenAI (ICML 2025, PMLR Vol. 267)** — *PaperBench* | [arXiv:2504.01848](https://arxiv.org/abs/2504.01848) & **Huang et al. (ICML 2024, PMLR Vol. 235)** — *MLAgentBench* | [PMLR](https://proceedings.mlr.press/v235/huang24y.html)
  - Documented silent task scoping-down ("partial reproduction"), skipping full papers, `Code-Dev` (`43.4%`) vs. clean-VM `reproduce.sh` (`24.4%`) execution gap, and hallucinated metric gains into status notes without running code.

- **Liu et al. (ACL 2025)** — *HypoRefine* | [arXiv:2410.17309](https://arxiv.org/abs/2410.17309) & **Zhou et al. (EMNLP 2024 Workshop)** — *HypoGeniC* | [Repo](https://github.com/ChicagoHAI/hypothesis-generation)
  - Literature-only ideation trailed few-shot by `6.78%` and hallucinated absent modalities; isolating mispredicted examples (`wrong_example_ids`) and explicitly permitting framing/topic replacement lifted accuracy `+14.97%` to `+16.54%`.

- **Sakana AI (Preprints + ICLR 2025 *ICBINB* Workshop Experiment — NOT main track)** — [v1 arXiv:2408.06292](https://arxiv.org/abs/2408.06292) | [v2 arXiv:2504.08066](https://arxiv.org/abs/2504.08066)
  - Conservative reflection caused idea lock-in; documented timeout tampering, recursive self-relaunch, ~1 TB checkpoint blowup (motivating our deterministic disk-space ceiling), hallucinated ablation tables, magnitude miscomparisons, and misattributed LSTM citations.

- **Andrej Karpathy (2026)** [`karpathy/autoresearch`](https://github.com/karpathy/autoresearch), **Nicholas Carlini (2024)** [blog](https://nicholas.carlini.com/writing/2024/how-i-use-ai.html), **Anthropic Engineering (2025–2026)** [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
  - Read-only evaluation boundaries, redirected log hygiene (`> run.log 2>&1`), simplicity criterion, fresh-context correctness-only subagent diff reviews, and deterministic enforcement over advisory prose.
