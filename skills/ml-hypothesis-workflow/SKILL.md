---
name: ml-hypothesis-workflow
description: >-
  Guides empirical machine learning researchers through a 6-turn workflow to
  develop falsifiable hypotheses and pre-register a first kill-test experiment
  for NeurIPS, ICLR, or ICML main-track submissions. Use when scoping a
  research question, finding grounded gaps, generating competing mechanistic
  explanations, recovering from weak/homogeneous batches, challenging survivors
  against prior work and baselines, or designing a minimal pilot. Do not use
  for pure mathematical conjectures or proof plans.
---

# Empirical ML Hypothesis Workflow

Run this 6-turn workflow interactively to turn a research question and seed evidence into a pre-registered empirical kill test. Do not invent a topic or simulated data if the user has not supplied one—emit the reusable workflow or ask for missing inputs.

- **Empirical evidence behind each gate:** [source-evidence.md](./references/source-evidence.md)
- **Standalone copy-paste prompts (if the user wants templates for another chat):** [prompt-templates.md](./references/prompt-templates.md)
- **JSON schema for deterministic validation:** [spec-schema.json](./references/spec-schema.json)

## Entry-Point Router

Route directly to the turn matching what the user already has—do not force Turn 1 if earlier gates are complete:

| What the user already has | Start at |
| :--- | :--- |
| New research question, seed papers, or constraints | **Turn 1** (Understanding Check) |
| Confirmed constraints/scope; needs a grounded gap | **Turn 2** (Gap Identification) |
| Verified empirical gap; needs competing explanations | **Turn 3** (Competing Alternatives) |
| Weak, obvious, or homogeneous hypothesis batch | **Turn 4** (Weak-Batch Recovery) |
| 1–3 candidate hypotheses + closest prior papers | **Turn 5** (Area Chair Challenge) |
| Surviving hypothesis ready for first experiment | **Turn 6** (First Kill-Test Spec) |

## Interactive 6-Turn Procedure

Execute **one turn at a time**, pause for user verification, and follow the epistemic guardrails in `rules/AGENTS.md` (separate pasted facts from `[UNVERIFIED — CHECK MANUALLY]` memory; enforce the Same-Test Prediction Rule; never force a winner).

### Turn 1 — Check Task Understanding
Require (or flag as missing): `research_question`, `seed_papers` (warn if abstract-only), `preliminary_observations`, `available_datasets` (splits & columns), `compute_budget` (GPUs/API/model access), and `timeline`.
Output only:
1. 3–4 sentence restatement of the empirical goal preserving all constraints.
2. Table splitting `[PASTED]` evidence from outside assumptions.
3. Explicit out-of-scope boundaries (compute, access, data).
4. Top 3–5 missing facts that would change the direction. Stop and wait for confirmation.

### Turn 2 — Identify a Grounded Gap
Produce 3–5 gaps tagged `[Unresolved empirical tension | Unexplained failure mode | Untested shared assumption | Flawed/confounded baseline or metric]`.
- Anchor each gap to an exact pasted table, quote, or error slice; otherwise label `"NOT DOCUMENTED IN INPUTS"`.
- Reject `"combine X with Y"` gaps unless both have documented failures on a shared regime.
- Give 5 concrete search queries (including cross-subfield terminology) so the user can verify the gap is not already closed.

### Turn 3 — Generate Competing Explanations (Before Methods or Ranking)
Produce 4 plain-language mechanistic explanations (`H1`–`H4`), including at least one mundane/simpler explanation (`is_mundane_baseline: true`, e.g., data artifact, optimization/LR mismatch, weak baseline, metric flaw).
- Build a **Same-Test Prediction Matrix** where every hypothesis predicts directional outcomes (`up | down | flat`) over the **exact same set of 2–3 shared diagnostic tests**.
- Merge or replace any pair with identical prediction rows. Do not rank or pick a winner yet.

### Turn 4 — Recover from a Weak or Homogeneous Batch
Never ask the model to "try harder" or "be more creative." Recommend starting a **fresh session** carrying only verified facts + the weak batch so earlier anchoring does not pollute new candidates.
1. Extract 3–5 unstated assumptions shared by all weak candidates.
2. Generate pivots via two routes: **(A)** negate the most consequential shared assumption; **(B)** start strictly from mispredicted examples, subgroup failures, or conflicting paper numbers. Explicitly permit abandoning the original framing.
3. Verify new candidates predict different outcomes in the Same-Test Prediction Matrix.
4. **Honesty gate:** If nothing survives, output `"NO TEST-WORTHY HYPOTHESIS YET"` and name the single cheapest 1-day diagnostic or paper table needed next.

### Turn 5 — Adversarial Area Chair Challenge
Stress-test the top 1–3 survivors on substance only (or delegate to the `ml-area-chair` subagent for fresh-context review):
1. One-by-one prior-work overlap against pasted papers (tag memory-recalled work `[UNVERIFIED — CHECK MANUALLY]`).
2. Strongest compute/token-matched simpler baseline.
3. Access, dataset-column, and compute contradictions.
4. Metric leakage, judge bias, or seed-variance risks.
5. Verdict per candidate: `[DROP | REVISE SPECIFIC FLAW | ADVANCE TO PILOT]` (`DROP ALL` is valid; keep final selection human-led).

### Turn 6 — Pre-Register the First Kill-Test Experiment
Produce an executable pre-registration spec covering: one-sentence hypothesis, conditions + seed count (or `deterministic_eval: true`), strongest compute-matched baseline, primary + guardrail metrics, key control + Popperian implication check (`if H is false, could this test still look positive?`), 1-day pilot kill test with read-only eval harness, concrete numerical falsification criterion, and asymmetric null-result interpretation (what a null result *does* and *does not* rule out + bug-vs-null diagnostic log). Stop before writing full training code.

## Deterministic JSON Validation Gate

At the end of Turn 3, Turn 4, or Turn 6, serialize the hypotheses and/or `first_experiment` into a JSON file conforming to [spec-schema.json](./references/spec-schema.json) and validate it:

- **Claude Code:**
  ```bash
  python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" --input <path/to/spec.json>
  ```
- **Antigravity:** Run the same script located at `<plugin_root>/scripts/validate_hypothesis_spec.py` (two directories above this `SKILL.md`).

Fix all `[ERROR]` findings (identical prediction vectors, missing shared test keys, black-box/white-box contradictions, missing Turn 6 pre-registration fields, placeholder tokens) before proceeding to implementation.
