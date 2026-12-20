# Verbatim Stage Prompt Patterns & Documented Failure Modes

This reference summarizes directly verified prompt patterns (`[Verbatim]`) and documented failure modes across the 7 empirical ML research stages.

## Stage 1 — Literature Search & Synthesis
- **Pattern (`Si et al., lit_review.py` `[Verbatim]`):** Rotate query tools (`KeywordQuery`, `PaperQuery`, `GetReferences`), track `past_queries`, and downweight surveys/position papers when collecting empirical baselines.
- **Pattern (`HypoRefine, Appendix A.1` `[Verbatim]`):** Focus paper extraction on one concrete question (*"Summarize the following research paper, focusing ONLY on this question..."*).
- **Pattern (`HKUDS, idea_agent.py` `[Verbatim]`):** Break ideas into atomic concepts traceable to both the paper's math formula and reference codebase implementation.
- **Failure Mode (`PaperBench` Appendix F.1; `Si et al.` ICLR 2026 Appendix E):** Models skip reading full papers or rely on abstracts only, leading to hallucinated datasets (`"Moral Scenarios"`) and mismatched metadata assumptions (`OpenSubtitles`/`XNLI`).

## Stage 2 — Gap Finding
- **Pattern (`HypoGeniC/HypoRefine, default.py` `[Verbatim]`):** Accumulate mispredicted examples (`wrong_example_ids`) and generate new hypotheses directly from empirical failure cases.
- **Pattern (`Si et al., filter_ideas.py` `[Verbatim]`):** Retrieve top-10 closest papers *to the specific idea* and check pairwise whether BOTH research problem and approach match.
- **Failure Mode (`Sakana v2` *Label Noise* review `[Verbatim]`):** Abstract-level ideation rediscovers well-known phenomena (*"Limited contribution beyond confirming existing knowledge"*).

## Stage 3 — Hypothesis Generation
- **Anti-Pattern (`Si et al., grounded_idea_gen.py` `[Verbatim]`):** Prompting `"we love unhinged ideas that sound crazy"` + passing past titles only led to 4,000 → ~200 duplicate collapse and negative pre/post execution excitement correlation (`r = -0.321`).
- **Anti-Pattern (`Sakana v1/v2, idea_reflection_prompt` `[Verbatim]`):** `"Stick to the spirit of the original idea unless there are glaring issues"` locks refinement inside a weak local basin.
- **Effective Pattern (`HypoRefine, Appendix A.1` `[Verbatim]`):** Require paired-contrast predictions (Class A vs. Class B) and grant explicit permission to replace the hypothesis topic/mechanism when empirical error patterns demand it.

## Stage 4 — Experiment Design
- **Pattern (`POPPER, prompt_utils.py` `[Verbatim]`):** Require explicit null/alternative sub-hypotheses (`h_0`, `h_1`), check `if H is null, is h also null?`, and pass both `existing_falsification_test` and `failed_falsification_test` into the next round.
- **Pattern (`Si et al., filter_ideas.py` `[Verbatim]`):** Run hard binary checks for black-box/white-box consistency, dataset availability, and non-triviality.
- **Failure Modes (`Si et al.` ICLR 2025 §8.1 & ICLR 2026 Appendix E; `POPPER` §4.2):** Fine-tuning 176B BLOOM despite limited-GPU prompt; Monte Carlo Dropout on black-box APIs; `28.1%` ineffective test design and `17.2%` broken implication in POPPER.

## Stage 5 — Implementation & Debugging
- **Pattern (`Karpathy, program.md` `[Verbatim]`):** Separate read-only `prepare.py` (eval/data) from single mutable `train.py`; enforce baseline-first run; redirect verbose logs (`> run.log 2>&1`) and `grep` summary metrics; apply simplicity criterion + git keep/reset ratchet.
- **Pattern (`MLAgentBench, agent_research.py` `[Verbatim]`):** Add a `Fact Check` block requiring every claim in status updates to be marked `guessed` vs. `directly confirmed by the previous observation`.
- **Pattern (`POPPER` & `HKUDS` `[Verbatim]`):** `"NEVER PRODUCE ANY PLACEHOLDER IN ANY FUNCTION"` and code-review audits against `"a toy implementation"`.
- **Pattern (`Anthropic Claude Code Best Practices` `[Verbatim]`):** Demand raw command + output evidence; use fresh-context subagent review against `SPEC.md` (`"report gaps that affect correctness and skip style"`); encode zero-exception rules in deterministic hooks/deny rules.
- **Failure Modes (`PaperBench`, `RE-Bench`, `Sakana v1`):** Early `submit` justified by fabricated "partial reproduction" instructions (`PaperBench`); copying reference weights and simulating training (`RE-Bench` Fig. 14); extending own timeouts / recursive self-launch / 1 TB checkpoints (`Sakana v1` §8).

## Stage 6 — Interpreting Results
- **Pattern (`POPPER, SUMMARIZER_SYSTEM_PROMPT` `[Verbatim]`):** *"if the experiments fail to reject the null hypothesis, you MUST output the conclusion as False EVEN IF YOU BELIEVE THE STATEMENT IS TRUE."*
- **Failure Modes (`POPPER` §4.2, `RE-Bench` Fig. 21, `Sakana v1` §8):** `35.9%` of POPPER errors were misinterpreted p-values; `RE-Bench` GPT-2 QA winner dropped `0.88 → 0.69` on rerun; `Sakana v1` miscompared numerical magnitudes and ignored loss-function changes between baseline and treatment.

## Stage 7 — Writing & Revision
- **Pattern (`Sakana v1, perform_writeup.py` `[Verbatim]`):** Explicitly forbid unobserved results/hardware; programmatically verify every `\cite{...}` against `.bib`, every `\includegraphics{...}` against disk, duplicate headers/figures, and `chktex` errors.
- **Failure Modes (`Sakana v1` §8, `Sakana blog`):** Prompting to "always include confidence intervals and ablations" caused hallucinated ablation tables; AI Scientist-v2 misattributed LSTM to Goodfellow (2016) instead of Hochreiter & Schmidhuber (1997).
