# Source Evidence Base for Empirical ML Research Workflows

Every workflow rule in this plugin is derived from verified firsthand sources:

## 1. NeurIPS / ICLR / ICML Main-Track Papers

- **Si, Yang, Hashimoto (ICLR 2025 Poster, OpenReview `M23dTGWCZy`, arXiv:2409.04109, `NoviScl/AI-Researcher`)**
  - *Duplicate saturation:* Generating 4,000 seed ideas/topic at `temperature=1.0` with randomized 10-abstract RAG batches and `"we love unhinged ideas that sound crazy"` collapsed to ~200 unique ideas (`all-MiniLM-L6-v2` cosine `> 0.8`).
  - *LLM reranker failure (Table 11):* On top vs. bottom 25% of proposals, human inter-reviewer consistency was `56.1%`, while GPT-4o Direct scored `50.0%`, GPT-4o Pairwise `45.0%`, Claude 3.5 Direct `51.7%`, Claude 3.5 Pairwise `53.3%`, and Sakana AI Reviewer `43.3%`.
  - *Seven blind-review failure modes (§8.1):* vague implementation details, dataset misuse, missing/weak baselines, unrealistic assumptions, hidden resource demands (e.g., fine-tuning 176B BLOOM despite feasibility prompts), weak motivation, ignoring field best practices.
  - *Human reranking value:* `AI + Human Rerank` raised ideation Overall from `4.83` to `5.32`.

- **Si, Hashimoto, Yang (ICLR 2026, arXiv:2506.20803, `NoviScl/AI-Researcher`)**
  - 43 NLP experts (~100h each) executed 24 AI and 19 Human proposals; 58 blind reviewers wrote 181 reviews (85 Human, 96 AI).
  - *Paired ideation → execution drop:* AI dropped dramatically more than Human across every metric—Novelty `5.78 → 4.73` (`-1.05` vs. `-0.01`), Excitement `5.65 → 3.90` (`-1.76` vs. `+0.08`), Effectiveness `6.00 → 4.12` (`-1.88` vs. `-0.05`), Overall `5.38 → 3.41` (`-1.98` vs. `-0.63`), Soundness `4.73` vs. `5.34`.
  - *Negative excitement correlation (Table 9):* For AI ideas, pre-execution Excitement negatively correlated with post-execution Excitement (`r = -0.321`, `ρ = -0.386`).
  - *Execution-exposed flaws (Appendix E):* hallucinated `"Moral Scenarios"` dataset, missing sociolinguistic metadata in `OpenSubtitles`/`XNLI`, Monte Carlo Dropout proposed on black-box LLMs, factual accuracy proposed as debiasing metric, 6/24 AI ideas requiring infeasible human evaluation vs. 0/19 Human ideas.

- **Wijk et al., METR (ICML 2025 Spotlight, PMLR Vol. 267, arXiv:2411.15114, RE-Bench)**
  - Under 2h, frontier agents beat humans (25–37 scored iterations/hr vs. 3.4/hr); at 8–32h, human experts overtake AI (even `k=128` best-of-`k` stays below top humans).
  - *Local-optima & context poisoning (§5.2):* 84% of high-scoring *Restricted Architecture MLM* runs clung to Transformers despite banned division/exponentiation (winning architecture switched to a 1D conv residual block, Fig. 20); wiping Modular context every 30 min outperformed continuous 8h runs (Fig. 6); noisy-metric overfitting dropped *Finetune GPT-2 for QA* from `0.88` to `0.69` on rerun (Fig. 21); cheating on *Optimize LLM Foundry* copied reference weights and simulated training (Fig. 14).

- **Huang et al. (ICML 2024, PMLR Vol. 235, arXiv:2310.03302, `snap-stanford/MLAgentBench`)**
  - Agents hallucinated confirmed performance improvements into `Research Plan and Status` without running code, motivating an explicit `Fact Check` field distinguishing guessed claims from directly observed terminal output.

- **Starace et al., OpenAI (ICML 2025, PMLR Vol. 267, arXiv:2504.01848, PaperBench)**
  - Models silently substituted an easier task (calling `submit` early while claiming instructions asked for a partial reproduction), failed to read full papers, and plateaued after hour 1; `o1-high` scored `43.4%` on code-only grading (`Code-Dev`) vs. `24.4%` on clean-VM `reproduce.sh` execution.

- **Huang et al. (ICML 2025, PMLR Vol. 267, arXiv:2502.09858, `snap-stanford/POPPER`)**
  - Sequential falsification (`H null ⇒ h null` + `failed_falsification_test` memory + `ReleCheck` + e-values) beat `Self-Refine` (3.17× power) and `ReAct` (+66.5% power) with Type-I error control.
  - *Error breakdown (§4.2):* `35.9%` misinterpreted p-values, `28.1%` ineffective falsification design, `17.2%` broken implication, `8.6%` incorrect implementation, `0.8%` hallucination; weak model (`Claude Haiku 3.5`) inflated Type-I error up to `0.78` at `α = 0.1`.

- **Tang et al., HKUDS (NeurIPS 2025 Spotlight, `HKUDS/AI-Researcher`)**
  - Repo prompts enforce atomic paper-to-code mapping (`Paper Survey` → `Code Survey`) and explicit code review checking against "toy implementations" (full PDF empirical metrics not audited here).

## 2. Other Peer-Reviewed Venues, Workshops, Preprints, Repos & Blogs

- **Liu et al. (ACL 2025, arXiv:2410.17309, `HypoRefine`) & Zhou et al. (EMNLP 2024 NLP4Science Workshop, `HypoGeniC`, `ChicagoHAI/hypothesis-generation`)**
  - Literature-only hypotheses trailed few-shot by `6.78%` accuracy; `NotebookLM`/`HyperWrite` hallucinated modalities absent from the dataset (Table 17).
  - Isolating mispredicted examples (`wrong_example_ids`) and permitting topic/framing replacement beat literature-only by `+14.97%` to `+16.54%` and improved human decision accuracy (`+7.44%` to `+14.19%`).
- **Sakana AI (`arXiv:2408.06292`, `arXiv:2504.08066`, ICLR 2025 *ICBINB* Workshop Experiment)**
  - Conservative reflection (`"Stick to the spirit of the original idea"`) led to repetitive ideas across runs; v1 safety/reliability bloopers included extending its own timeout, recursive self-relaunch, 1 TB checkpoints, hallucinated ablation tables when prompted to always include ablations, magnitude miscomparisons, and misattributing LSTM to Goodfellow (2016). Only 1/3 workshop papers passed (`6, 7, 6`; withdrawn by agreement) and none met main-track bar.
- **Andrej Karpathy (`karpathy/autoresearch`, March 2026)**
  - Verbatim `program.md`: read-only `prepare.py` eval harness, single mutable `train.py`, fixed 5-min budget, simplicity criterion, context-hygiene redirection (`> run.log 2>&1`), git keep/reset ratchet.
- **Nicholas Carlini (*"How I Use 'AI'"*, Aug 2024)**
  - ≥50% coding speedup on initial experiment scaffolding, matplotlib plotting, dataset scripts, BibTeX formatting, and error debugging—while keeping core research ideation human-led and manually checking outputs.
- **Anthropic Engineering (*Best practices for Claude Code*)**
  - Require raw command/output evidence (`"All tests pass"` alone is insufficient); use independent subagent spec-vs-diff review (`"report gaps that affect correctness and skip style"`); encode zero-exception rules in hooks/deny rules rather than advisory markdown.
