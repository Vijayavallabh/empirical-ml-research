---
name: ml-stage-playbooks
description: >-
  Operational 7-stage playbook for using LLMs across empirical machine learning
  research: literature search and synthesis, gap finding, hypothesis generation,
  experiment design, implementation and debugging, interpreting results, and
  paper writing or revision. Use when choosing what inputs to give an LLM at a
  specific research stage, checking whether the model understood the task,
  confirming real tool execution, or guarding against stage-specific failure
  modes.
---

# Empirical ML 7-Stage Research Playbooks

Use this playbook when operating at a specific research stage so you supply the right inputs, detect silent task substitution early, and apply the right human verification checks before advancing.

For verbatim prompts, failure transcripts, and source citations per stage, read [stage-prompts-and-failures.md](./references/stage-prompts-and-failures.md).

## Compact Stage Matrix

| Stage | Give the AI | Core Task | Expected Artifact | Mandatory Human Check |
| :--- | :--- | :--- | :--- | :--- |
| **1. Lit Search & Synthesis** | Topic/seed IDs + full text/tables (not abstracts only) | Expand queries across terminology/citations; extract targeted findings | Ranked paper bank + claim-to-paper table | Verify papers exist; read full-text experiment tables & limitations of top 5–10 papers |
| **2. Gap Finding** | Full-text failure tables, conflicting numbers, or pilot error slices | Pinpoint falsifiable tensions or broken assumptions | Documented-vs-speculative gap list | Check full-text Related Work/Appendices & fresh arXiv search so gap isn't already closed |
| **3. Hypothesis Generation** | Verified gap + error examples + resource constraints | Generate competing mechanistic explanations before methods | Same-Test Prediction Matrix (no forced winner) | Enforce Same-Test Prediction Rule; reject buzzword novelty; keep final selection human-led |
| **4. Experiment Design** | Surviving hypothesis + dataset schemas + compute/access limits | Specify matched baselines, controls, guardrails, kill test | Pre-registered protocol + Popperian implication check | Verify dataset columns exist, baseline parity (FLOPs/tokens), access consistency, split hygiene |
| **5. Implementation & Debugging** | Repo files, explicit read-only vs. mutable boundary, stack traces | Reproduce unmodified baseline first; make minimal logged edits | Clean git diff, runnable `reproduce.sh`, raw logs | Inspect raw command stdout/stderr (not "tests pass"); audit diff for stubs/mocks/eval tampering |
| **6. Interpreting Results** | Raw `results.tsv`/JSON logs, multi-seed outputs, rendered plots | Reconcile observed numbers vs. predictions; report nulls honestly | Evidence-grounded claim table + keep/discard/ablate call | Cross-check magnitudes & metric definitions; rerun top winners on fresh seeds; compute stats in code |
| **7. Writing & Revision** | Verified experiment logs, `.bib`, `.png` directory, venue rubric | Tighten section drafts; audit citations/LaTeX; run harsh AC review | Compilable LaTeX, verified citations, substance-only critique | Verify every citation attribution & table number against primary PDFs and raw logs |

## Stage-Specific Operating Rules

### 1. Literature Search & Synthesis
- Never treat abstract-only retrieval as reading papers. Require the model to label every cited paper `[FULL TEXT READ]` vs. `[ABSTRACT ONLY]` vs. `[UNVERIFIED MEMORY]`.
- Use question-focused extraction ("extract ONLY empirical failure modes / baseline numbers relevant to Q") rather than generic paper summaries.

### 2. Gap Finding
- Prefer **empirical error slices** or **two conflicting published results** over abstract-only synthesis.
- Reject `"combine X with Y"` gaps unless both have documented failure modes on the same regime.

### 3. Hypothesis Generation
- Route deep ideation and weak-batch recovery to the `ml-hypothesis-workflow` skill.
- Never use LLM pairwise scores or self-ratings as the final decision gate (empirically near chance on proposal selection).

### 4. Experiment Design
- Always include concrete failure/success input-output test cases and verify the proposed method's test case does not leak the ground-truth label.
- Enforce Popperian implication validity: *if the main hypothesis is false, this test must not look positive*.

### 5. Implementation & Debugging
- Lock evaluation harnesses, tokenizers, splits, and scoring scripts as **read-only** before allowing code edits.
- Run and record the **unmodified baseline** first.
- Redirect verbose training logs to files (`> run.log 2>&1`) and extract only summary metrics or tail tracebacks on crash so logs do not poison context.
- Reset context (or branch cleanly via git) when debugging loops stall; long polluted threads accumulate false assumptions.
- Enforce zero-exception rules (no editing eval files, running smoke tests before finishing) via scripts/hooks rather than relying solely on prose instructions.

### 6. Interpreting Results
- Compute all summary statistics, confidence intervals, and p-values in deterministic Python code—never ask an LLM to compare magnitudes or aggregate tables in prose.
- Explicitly prompt for null-first reporting: if the experiment fails to reject the null, state `False / Null` regardless of prior expectation.
- Rerun noisy best candidates across independent seeds before trusting an uplift; weigh marginal gains against code complexity (simplicity criterion).

### 7. Writing & Revision
- Explicitly forbid inventing unobserved ablations, confidence intervals, or hardware specs.
- When running simulated peer review or spec-vs-diff review, explicitly instruct **"report gaps that affect correctness and skip style"** so the reviewer targets substantive flaws instead of inventing bloat.
- Check every citation key against `.bib` and manually confirm seminal attributions (do not trust AI-generated author/year pairings).
