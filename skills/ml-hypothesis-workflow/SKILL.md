---
name: ml-hypothesis-workflow
description: >-
  Guides empirical machine learning researchers through a source-backed 6-turn
  workflow to develop falsifiable hypotheses and first kill-test experiments for
  NeurIPS, ICLR, or ICML main-track submissions. Use when refining a research
  question, finding empirical gaps, generating competing mechanistic
  explanations, recovering from weak or homogeneous first LLM ideas, challenging
  strongest candidates against prior work and baselines, or pre-registering a
  minimal informative pilot. Do not use for pure mathematical conjectures or
  formal proof plans.
---

# Empirical ML Hypothesis Workflow

Run this 6-turn sequence to develop testable empirical ML hypotheses (about models, data, training, or evaluation) while guarding against the documented failure modes of LLM ideation: duplicate collapse, buzzword novelty without empirical plausibility, weak baselines, black-box/white-box contradictions, and confirmation bias.

For the full empirical evidence base behind every guardrail (Si et al. ICLR 2025/2026, RE-Bench ICML 2025, POPPER ICML 2025, HypoRefine ACL 2025, PaperBench ICML 2025, MLAgentBench ICML 2024, Sakana AI Scientist v1/v2, Karpathy `autoresearch`, Carlini, Anthropic), read [source-evidence.md](./references/source-evidence.md).
For exact copy-paste prompts and recovery follow-ups for every turn, read [prompt-templates.md](./references/prompt-templates.md).

## Required Inputs

Collect (or ask the user to supply) before starting Turn 1:
- `research_question`: Specific empirical question about models, data, training, or evaluation.
- `seed_papers`: Full-text excerpts, key tables, baselines, and limitations from 3–8 core papers (warn if abstract-only).
- `preliminary_observations`: Concrete pilot numbers, error slices, or conflicting paper findings (or `None yet — literature only`).
- `available_datasets`: Exact dataset names, splits, and available columns/modalities.
- `compute_budget`: GPUs/hours, API limits, and open-weight vs. closed-API model access.
- `timeline`: Hard deadline or researcher-weeks.

If the user has not supplied a topic, provide the reusable workflow without inventing a topic or simulated results.

## The 6-Turn Procedure

Execute one turn at a time and pause for human verification at each gate. Never skip directly from a research question to a method pitch.

1. **Turn 1 — Check Task Understanding (Pre-Flight Gate)**
   - Restate the exact empirical goal and deliverable in 3–4 sentences preserving all constraints.
   - Separate `[PASTED]` facts from outside assumptions/memory in an explicit table.
   - Enumerate out-of-scope actions (e.g., white-box edits on closed APIs, manual dataset creation, excessive GPU scale).
   - Flag the 3–5 missing facts that would materially change the analysis. Stop and confirm.
   - *Rule:* A correct restatement confirms framing alignment only—not downstream constraint compliance.

2. **Turn 2 — Identify a Grounded Empirical Gap**
   - Propose 3–5 gaps classified as `[Unresolved empirical tension | Unexplained failure mode | Untested shared assumption | Flawed/confounded baseline or metric]`.
   - Anchor each gap to an exact pasted table/quote/error slice—or explicitly label `"NOT DOCUMENTED IN INPUTS"`.
   - Reject `"X has not been combined with Y"` gaps unless both fail on a documented regime.
   - Provide concrete search queries for the user to check whether recent literature already closed the gap.

3. **Turn 3 — Generate Competing Explanations (Before Methods or Ranking)**
   - Produce 4 plain-language mechanistic explanations (`H1`–`H4`), including at least one mundane/simpler explanation (data artifact, optimization mismatch, weak baseline, metric flaw).
   - Build a **Same-Test Prediction Matrix** across 2–3 feasible shared diagnostic tests.
   - **Same-Test Prediction Rule:** If two candidates predict the same outcome across every shared test, merge them as variants of one hypothesis or replace one. Do not count terminology/method swaps as distinct hypotheses.
   - Do not rank or declare a winner yet.

4. **Turn 4 — Recover from a Weak or Homogeneous Batch**
   - Trigger whenever Turn 3 produces obvious ideas, template variations, or a narrow local cluster. Never recover by asking the model to "try harder" or "be more creative."
   - Prefer a **fresh context reset** carrying only verified facts + the weak batch (long polluted threads degrade reasoning).
   - Extract 3–5 unstated assumptions shared by *all* candidates in the weak batch.
   - Pivot via two routes: (A) negate the most consequential shared assumption; (B) anchor strictly on empirical anomalies/mispredicted examples or conflicting paper numbers. Explicitly allow abandoning the initial framing.
   - **No Forced Winner:** If no candidate survives, output `"NO TEST-WORTHY HYPOTHESIS YET"` and name the single cheapest 1-day pilot diagnostic or missing paper table required next.

5. **Turn 5 — Adversarial Area Chair Challenge**
   - Attack the top 1–3 survivors on substance only (skip style/tone):
     1. One-by-one prior-work overlap (mark memory-recalled work `[UNVERIFIED — CHECK MANUALLY]`).
     2. Strongest simpler baseline (compute/token/API-matched).
     3. Hidden compute, model-access, or dataset-metadata contradictions.
     4. Metric leakage, judge bias, or seed-variance risk.
     5. Buzzword/unsupported novelty audit.
   - Issue `[DROP | REVISE SPECIFIC FLAW | ADVANCE TO PILOT]` per candidate (`DROP ALL` is valid). Keep final selection human-led.

6. **Turn 6 — Pre-Register the First Kill-Test Experiment**
   - Specify: (1) One-sentence hypothesis, (2) Conditions & seed count, (3) Strongest feasible matched baseline, (4) Primary + guardrail metrics, (5) Key control + Popperian implication check (`if H is false, could this test still look positive?`), (6) Smallest 1-day pilot kill test + read-only eval harness check, (7) Numerical falsification criterion, (8) Asymmetric null-result interpretation (what a null result *does* and *does not* tell you, plus the diagnostic log separating bugs from a false hypothesis).

## Automated Validation Gate

Before finalizing Turn 3/4/6 artifacts saved as JSON or YAML-like structured specs, run the deterministic validator:

```bash
python scripts/validate_hypothesis_spec.py --input <path/to/spec.json>
```

Check that:
- Zero pairs of hypotheses share identical prediction vectors on the same tests.
- All required Turn 6 pre-registration fields (matched baseline, guardrail metric, Popperian implication check, falsification criterion, null-result interpretation) are populated without placeholders.
- No black-box/white-box access contradiction or buzzword-only title warning triggers unresolved.
