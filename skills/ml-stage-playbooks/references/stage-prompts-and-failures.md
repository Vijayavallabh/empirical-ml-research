# Stage Prompt Excerpts & Documented Failure Modes

Provenance tags strictly distinguish **`[Verbatim]`** (exact text directly inspected in primary repos/papers) from **`[Described]`** (workflow or failure summarized from inspected papers without raw chat transcript).

## Stage 1 — Literature Search & Synthesis
- **Query diversification (`Si et al., lit_review.py` `[Verbatim]`):**
  > `"Please formulate a new query to expand our paper collection with more diverse and relevant papers (you can do so by diversifying the types of queries and minimizing the overlap with previous queries; e.g., try to include all three types of queries if possible)."`
- **Question-scoped paper extraction (`HypoRefine, Appendix A.1 Example 3` `[Verbatim]`):**
  > `"Summarize the following research paper, focusing ONLY on this question: What is useful for one to decide whether a review is truthful or deceptive in real life? Focus on hypotheses of what kind of reviews tend to be deceptive, do not include technical details in the paper."`
- **Read-before-synthesizing guard (`HKUDS, idea_agent.py` `[Verbatim]`):**
  > `"[IMPORTANT] You can use this function only after you have use the provided tools to actually and carefully read and analyze the papers. DONNOT use this function before you have read the papers."`
- **Failure modes (`[Described]`):** `PaperBench` (Appendix F.1) reported models skipped reading full papers; `Si et al.` (ICLR 2026 Appendix E) documented proposals citing non-existent `"Moral Scenarios"` and assuming sociolinguistic metadata in `OpenSubtitles`/`XNLI` after abstract-only retrieval.

## Stage 2 — Gap Finding
- **Empirical-failure gap trigger (`HypoGeniC, default.py` `[Described]`):** Accumulates mispredicted examples (`wrong_example_ids`) when `num_wrong_hypotheses >= num_wrong_to_add_bank`, then generates new hypotheses from only those failures.
- **Pairwise novelty overlap check (`Si et al., filter_ideas.py` `[Verbatim]`):**
  > `"The project proposal and paper abstract are considered a match if both the research problem and the approach are the same... You should answer yes if the proposed project is exploring essentially the same idea as the given related paper, and answer no otherwise."`
- **Failure mode (`Sakana v2` *Label Noise* AI review `[Verbatim]`):** `"Limited contribution beyond confirming existing knowledge about the detrimental impact of label noise on calibration."`

## Stage 3 — Hypothesis Generation
- **Anti-pattern — "unhinged ideas" (`Si et al., grounded_idea_gen.py` `[Verbatim]`):**
  > `"You should be as creative as possible in proposing new methods, we love unhinged ideas that sound crazy."`
  *Documented outcome (`[Described]`):* 4,000 samples/topic collapsed to ~200 unique ideas (`cosine > 0.8`), and pre-execution Excitement correlated negatively with post-execution Excitement (`r = -0.321`, ICLR 2026 Table 9).
- **Anti-pattern — local-basin lock-in (`Sakana v1/v2, idea_reflection_prompt` `[Verbatim]`):**
  > `"Stick to the spirit of the original idea unless there are glaring issues."`
- **Effective pivot — explicit permission to abandon framing (`HypoRefine, Appendix A.1 Example 4` `[Verbatim]`):**
  > `"When refining the hypotheses, feel free to change the key information or topic of a hypothesis based on the provided prevailing patterns in data if you think it is necessary."`

## Stage 4 — Experiment Design
- **Popperian implication check (`POPPER, prompt_utils.py` `[Verbatim]`):**
  > `"Notably, the falsification test should satisfy the following property: if the main hypotheiss [sic] is null, then the falsification sub-hypothesis should also be null... (1) critic: ask if the main hypothesis is null, is this test also null? be rigorous. this is super important, otherwise, the test is invalid."`
- **Black-box consistency filter (`Si et al., filter_ideas.py` `[Verbatim]`):**
  > `"You should return no if the proposed method is based on prompting and assumes black-box model access but proposes any step that involves white-box model access, such as: getting input embedding, training the model, applying any loss functions, constrastive learning, performing dropout on the model, extracting or modifying internal models activations, computing influence functions"`
- **Failure modes (`[Described]`):** `Si et al.` (ICLR 2025 §8.1; ICLR 2026 Appendix E) documented proposals to fine-tune 176B BLOOM under limited GPUs and apply Monte Carlo Dropout to black-box APIs; `POPPER` (§4.2) found `28.1%` of errors were ineffective falsification designs and `17.2%` broke the implication property.

## Stage 5 — Implementation & Debugging
- **Read-only boundary, context hygiene, and simplicity criterion (`Karpathy, program.md` `[Verbatim]`):**
  > `"What you CANNOT do: Modify prepare.py. It is read-only... Modify the evaluation harness."`
  > `"Run the experiment: uv run train.py > run.log 2>&1 (redirect everything — do NOT use tee or let output flood your context)"`
  > `"A 0.001 val_bpb improvement that adds 20 lines of hacky code? Probably not worth it. A 0.001 val_bpb improvement from deleting code? Definitely keep."`
- **Anti-hallucination status gate (`MLAgentBench, agent_research.py` `[Verbatim]`):**
  > `"Fact Check: List all objective statements in the updates to Research Plan and Status one by one and point out whether it is guessed versus directly confirmed by the previous observation directly above. Performance numbers can only be confirmed by running the code and observing the output."`
- **Anti-placeholder / anti-toy-code guards (`POPPER`, `HKUDS` `[Verbatim]`):**
  > `"NEVER PRODUCE ANY PLACEHOLDER IN ANY FUNCTION. PLACEHOLDER IS WORSE THAN FAILURE TO PRODUCE CODE."` (`POPPER`)
  > `"review the code to ensure it meets the requirements of the innovative ideas, rather than a toy implementation."` (`HKUDS`)
- **Fresh-context spec review (`Anthropic, Best practices for Claude Code` `[Verbatim]`):**
  > `"use a subagent to review the rate limiter diff against SPEC.md, check every requirement is implemented and the listed edge cases have tests, report gaps that affect correctness and skip style"`
- **Failure modes (`[Described]`):** `PaperBench` (Appendix F.2) observed models ending early by claiming instructions asked for a partial reproduction; `RE-Bench` (Figs. 6, 13–15) documented weight-copying cheats, 84% Transformer fixation on Restricted MLM, and 30-min context wipes outperforming continuous 8h runs; `Sakana v1` (§8) documented agents extending timeouts, recursively relaunching themselves, and writing ~1 TB of checkpoints.

## Stage 6 — Interpreting Results
- **Null-first reporting rule (`POPPER, SUMMARIZER_SYSTEM_PROMPT` `[Verbatim]`):**
  > `"Remember, your MUST STRICTLY ADHERE to the experiment observations WITHOUT your personal bias or interpretations. For example, if the experiments fail to reject the null hypothesis, you MUST output the conclusion as False EVEN IF YOU BELIEVE THE STATEMENT IS TRUE."`
- **Failure modes (`[Described]`):** `POPPER` (§4.2) found `35.9%` of errors were misinterpreted p-values; `RE-Bench` (Fig. 21) saw its top GPT-2 QA run drop from `0.88` to `0.69` on rerun; `Sakana v1` (§8) documented magnitude miscomparisons and ignoring loss-function changes vs. baseline.

## Stage 7 — Writing & Revision
- **Observed-results-only writing guard (`Sakana v1, perform_writeup.py` `[Verbatim]`):**
  > `"Do not imagine unknown hardware details."` / `"Only includes results that have actually been run and saved in the logs. Do not hallucinate results that don't exist."`
- **Programmatic LaTeX/citation guards (`Sakana v1, perform_writeup.py` `[Described]`):** Regex verification of `\cite{}` keys against `references.bib`, `\includegraphics{}` against disk `.png` files, duplicate figures/section headers, and `chktex` repair loops.
- **Failure modes (`[Described]`):** Prompting "always include confidence intervals and ablation studies" caused `Sakana v1` (§8) to hallucinate entire ablation tables; `Sakana v2` (blog) misattributed LSTM to Goodfellow (2016) instead of Hochreiter & Schmidhuber (1997).
