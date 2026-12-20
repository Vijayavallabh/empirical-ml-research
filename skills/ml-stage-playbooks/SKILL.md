---
name: ml-stage-playbooks
description: >-
  Stage-by-stage input contracts, understanding-check gates, concrete
  deliverable schemas, and failure traps across the 7 empirical ML research
  stages (literature synthesis, gap finding, hypothesis generation, experiment
  design, implementation/debugging, result interpretation, and writing). Use
  when entering a specific research stage and deciding what artifacts to supply,
  what format to require, and how to verify the LLM did real work.
---

# Empirical ML 7-Stage Playbooks

Use this skill to enforce the **input contract**, **understanding check**, and **deliverable schema** for the specific stage you are in. Route multi-turn hypothesis generation/recovery to `ml-hypothesis-workflow` and pre-flight/diff/log/LaTeX audits to `ml-experiment-audit`.

For exact verbatim prompt excerpts (`[Verbatim]`) and documented failure modes (`[Described]`) from primary sources, read [stage-prompts-and-failures.md](./references/stage-prompts-and-failures.md).

## Stage Contracts & Deliverable Schemas

### Stage 1: Literature Search & Synthesis
- **Required input:** Seed paper full-text methods/tables/limitations (warn loudly if abstract-only) + explicit method-class filter (e.g., prompting vs. fine-tuning vs. architecture).
- **Understanding check:** Require a table listing *only* papers seen in context/tool output, tagged `[FULL TEXT READ]` vs. `[ABSTRACT ONLY]`, plus missing baseline families to search next.
- **Deliverable:** `Paper | Problem/Regime | Core Mechanism | Strongest Baseline & Metric | Documented Failure/Limit | Provenance`.
- **Trap to block:** Treating abstract retrieval or pretraining recall as having read the paper's experiment tables.

### Stage 2: Finding Research Gaps
- **Required input:** Full-text failure tables, two papers with conflicting empirical claims, or raw error slices from a pilot run.
- **Understanding check:** Separate `Documented Evidence (exact quote/table)` from `Speculative/Unverified` and state one quick search/check that would disprove the gap.
- **Deliverable:** Ranked list of falsifiable gaps (`tension | failure mode | shared assumption | confounded baseline`). Reject `"combine X with Y"` unless both fail on a shared regime.
- **Trap to block:** Stale 2021–2023 gaps or already-solved toy benchmarks.

### Stage 3: Generating Hypotheses
- **Action:** Hand off directly to `ml-hypothesis-workflow` (Turns 3–5).
- **Minimum gate:** Plain-English mechanistic explanations + Same-Test Prediction Matrix (`up | down | flat` across identical tests) + human-led selection (never trust LLM self-ranking).

### Stage 4: Designing Experiments
- **Required input:** Surviving hypothesis + exact dataset schemas/columns + compute/API access limits + locked baseline definition.
- **Understanding check:** Fill an **Assumptions & Access Audit** (`Dataset & columns | Open vs. closed model | Compute-matched baseline | Popperian check: if H is false, can this test still look positive?`).
- **Deliverable:** Executable Turn 6 JSON pre-registration spec (see `ml-hypothesis-workflow/references/spec-schema.json`) validated with `validate_hypothesis_spec.py` + worked baseline-fail / treatment-succeed test cases checked for label leakage.
- **Trap to block:** White-box ops under black-box APIs, hallucinated datasets/columns, infeasible human-annotation studies, or weak baselines.

### Stage 5: Implementation & Debugging
- **Required input:** Explicit **read-only files** (eval harness, splits, tokenizer) vs. **mutable files**, unmodified baseline command, wall-clock/VRAM budget, and raw tracebacks on failure.
- **Understanding check:** Require a short diff plan listing files to touch, files untouched, and exact smoke-test command before editing.
- **Deliverable:** Unmodified baseline run logged first → minimal git commit per change → redirected logs (`> run.log 2>&1`) with grepped summary metrics → raw stdout/stderr + git diff handed to `ml-experiment-audit` (Mode B).
- **Trap to block:** Silent task scoping-down ("partial reproduction"), mocks/stubs, editing timeouts/eval scripts, or debugging inside a long polluted chat thread (reset context cleanly when stuck).

### Stage 6: Interpreting Results
- **Required input:** Raw `results.tsv`/CSV/JSON logs across seeds, rendered plots (when available), and exact baseline vs. treatment commands confirming identical eval/loss definitions.
- **Understanding check:** Quote exact raw numbers with units, metric direction, and seed counts; list ≥2 mundane/bug explanations *before* attributing gains to the hypothesis.
- **Deliverable:** Deterministic audit via `ml-experiment-audit` (Mode C, `audit_results_log.py`) + explicit `[SUPPORT | NULL/NEGATIVE | INCONCLUSIVE — NEED RERUN]` verdict weighing gain against code complexity (simplicity criterion).
- **Trap to block:** Miscomparing magnitudes in prose, ignoring loss-function changes, cherry-picking 1-seed lucky runs, or rationalizing null results.

### Stage 7: Writing & Revision
- **Required input:** Verified experiment logs/tables, `.tex` draft, `.bib` file, generated figure directory, and target venue rubric.
- **Understanding check:** Build a **Claim-to-Provenance Map** pairing every quantitative claim and citation in the revised section with its exact log line or `.bib` key (`[UNSUPPORTED]` if missing).
- **Deliverable:** Compilable LaTeX audited via `ml-experiment-audit` (Mode C, `audit_latex_grounding.py`) + fresh-context substance-only critique from `ml-area-chair` (skip style nitpicks).
- **Trap to block:** Hallucinated ablation tables/hardware specs (triggered by prompting "always include ablations/CIs") and misattributed seminal citations.
