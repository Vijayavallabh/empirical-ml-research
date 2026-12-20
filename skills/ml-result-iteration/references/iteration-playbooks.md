# Post-Result Iteration Playbooks, Hypothesis Ledger & Prompts

Grounded in `POPPER` (ICML 2025 `failed_falsification_test` memory), `HypoRefine` (ACL 2025 error-slice hypothesis revision with explicit permission to abandon framing), `RE-Bench` (ICML 2025 Spotlight anti-noise-overfitting & context resets), `Sakana v1/v2` (anti-rationalization), and `Karpathy autoresearch` (simplicity criterion).

## 1. Persistent Hypothesis Ledger Template (`hypothesis_ledger.md`)

Maintain this table across rounds so neither human nor model loops back to dead hypotheses:

```markdown
# Hypothesis Ledger — [PROJECT_TOPIC] ([TARGET_TRACK])

| Round | Hypothesis (ID & Plain Claim) | Archetype | Pre-Registered Prediction | Observed Result (Mean ± SE, n, Welch t, Guardrail & Cost) | Status | What We Learned / Ruled Out |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| R1 | H1: ... | minimal_mechanism | Tail val_bpb down >=0.015; Head flat | Tail -0.002 (t=0.41, n=3); Cost matched | FALSIFIED | Rare-token gradient clipping alone does not move tail loss at 125M scale; ruled out pure gradient-spike cause. |
| R2 | H2a: ... | consensus_refutation | ... | ... | CONFIRMED | ... |
```

Allowed Status Tags: `CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE`.

---

## 2. Iteration JSON Context Block (`iteration_context`)

Include this block in `next_round_spec.json` so `scripts/validate_hypothesis_spec.py` verifies you are not repeating falsified ideas:

```json
"iteration_context": {
  "round": 2,
  "parent_hypothesis": "Frequency-isolated gradient clipping eliminates tail-token instability",
  "observed_outcome": "null_or_negative",
  "key_lesson": "Per-token clipping matched global clipping within SE_diff (t=0.41), ruling out attention gradient spikes; failure slices cluster exclusively on multi-hop co-occurrence tokens.",
  "falsified_hypotheses": [
    "Frequency-isolated gradient clipping eliminates tail-token instability"
  ]
}
```

Valid `observed_outcome` values: `strong_support`, `partial_or_regime_specific`, `null_or_negative`, `inconclusive_low_power`, `guardrail_or_cost_regression`.

---

## 3. Copy-Paste Post-Result Iteration Prompts

### Prompt A — Learning From a Null / Falsified Result (Prefer Fresh Context)
```text
Round [K] tested this hypothesis and returned a NULL / NEGATIVE result. Do NOT rationalize it into a win or suggest minor hyperparameter tuning.

Target track: [TARGET_TRACK]
Remaining ground-truth resources: [REMAINING_USER_RESOURCES]
Hypothesis Ledger so far: [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] results & raw error slices / trajectories: [PASTE_AUDIT_AND_ERROR_SLICES]
Bug-vs-null diagnostic outcome: [PASTE_DIAGNOSTIC_CONFIRMATION]

Execute in order:
1. Causal Post-Mortem: State clearly which mechanism/assumption is now RULED OUT and quote the exact numbers/error slices proving it.
2. Consensus-Refutation Opportunity Check: Does this clean null contradict a widely trusted recipe, paper claim, or benchmark assumption? If yes, propose 1 Spotlight-caliber consensus_refutation or evaluation_expose hypothesis.
3. Error-Slice Reframing (explicit permission to abandon the Round [K] framing completely): Inspect ONLY the raw mispredicted examples/failure slices above, negate the failed shared assumption, and propose 3 genuinely new competing hypotheses (including 1 mundane confounder) that fit [REMAINING_USER_RESOURCES].
4. Output a Same-Test Prediction Matrix + updated Hypothesis Ledger row + next-round spec.json with iteration_context.
```

### Prompt B — Elevating a Confirmed Stage-A Win Toward Spotlight / Oral
```text
Round [K] produced STRONG SUPPORT for our core hypothesis, passing our falsification threshold and guardrails. Do NOT stop at a single-regime Poster-Ceiling win.

Target track: [TARGET_TRACK]
Remaining ground-truth resources: [REMAINING_USER_RESOURCES]
Hypothesis Ledger so far: [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] results (with Welch t, guardrails, and spend parity): [PASTE_AUDIT_REPORT]

Propose the 3 highest-leverage Round [K+1] Spotlight/Oral Elevation Hypotheses & Improvements fitting [REMAINING_USER_RESOURCES]:
1. Mechanism Simplification (Simplicity Criterion): Can we delete or simplify part of the mechanism and predict equal or better gain—separating what is truly necessary from dead weight?
2. Cross-Regime / Scaling Generalization Prediction: What exact quantitative prediction does our confirmed mechanism make on a distinct 2nd model family, scale, or domain?
3. Failure-Boundary Prediction (Oral Signature): Name ONE concrete regime where our causal explanation predicts the effect MUST disappear or reverse—and design the clean test to prove it.

Put these into a Same-Test Prediction Matrix + next-round spec.json with iteration_context.
```

### Prompt C — Exploiting a Partial / Subgroup Split or Guardrail Regression
```text
Round [K] produced a MIXED outcome (worked on some conditions/subgroups, failed on others, OR improved the primary metric while regressing a guardrail/API cost).

Target track: [TARGET_TRACK]
Remaining ground-truth resources: [REMAINING_USER_RESOURCES]
Hypothesis Ledger so far: [PASTE_HYPOTHESIS_LEDGER]
Per-condition audit & winning-vs-failing slice comparison: [PASTE_AUDIT_AND_SLICES]

Execute in order:
1. Exact Contrast Analysis: List the exact observables separating the winning slices/conditions from the failing or high-cost ones.
2. Competing Explanations (3 hypotheses, including 1 mundane/budget-asymmetry confounder): Explain WHY the split or guardrail regression happens and propose a targeted improvement (e.g., adaptive triggering, cost-matched redesign, or regime-boundary law) predicting restored guardrails/cost parity.
3. Output a Same-Test Prediction Matrix + next-round spec.json with iteration_context.
```

---

## 4. Documented Iteration Failure Modes to Avoid

- **Conservative local-basin anchoring (`Sakana v1/v2`):** Prompting `"Stick to the spirit of the original idea"` keeps generating trivial variants of a dead hypothesis—always grant explicit permission to drop the framing after a null (`HypoRefine`).
- **Context poisoning across failed rounds (`RE-Bench`, Fig. 14):** When pivoting after 2+ failed iterations, open a **fresh session** carrying only `hypothesis_ledger.md`, `user_resources`, and raw error slices.
- **Chasing 1-seed luck (`RE-Bench`, Fig. 21):** Top GPT-2 QA run dropped from `0.88` to `0.69` on rerun—never iterate on single-seed fluctuations below `SE_diff` (`Welch t < 1.96`).
- **Rationalizing nulls (`POPPER`):** Outputting `False` when an experiment fails to reject the null prevents sunk-cost traps and unlocks genuine refutation discoveries.
