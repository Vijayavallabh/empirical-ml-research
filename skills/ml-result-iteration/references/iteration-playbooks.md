# Anti-Tunneling Iteration Playbooks, Basin-Aware Ledger & Prompts

Grounded in `POPPER` (ICML 2025 `failed_falsification_test` memory), `HypoRefine` (ACL 2025 error-slice revision with explicit permission to abandon framing), `RE-Bench` (ICML 2025 Spotlight anti-local-optima & 30-min context resets), `Sakana v1/v2` (local-basin lock-in), and `Karpathy autoresearch` (simplicity criterion).

## 1. Basin-Aware Hypothesis Ledger Template (`hypothesis_ledger.md`)

Track **both** tested hypotheses and **retired local-minimum basins** so neither human nor agent drifts back into a dead corner:

```markdown
# Hypothesis Ledger — [PROJECT_TOPIC] ([TARGET_TRACK])

## Abandoned Local-Minimum Basins (DO NOT RE-ENTER)
- `training_micro_clipping` — Retired after R2: two consecutive null/tiny-effect rounds; niche scope fail on 3-second human sniff test.

## Round History
| Round | Basin | Consec. Same-Basin | Hypothesis (Plain Hallway Claim) | Observed Result (Mean ± SE, n, Welch t, Guardrail & Cost) | Status | What We Learned / Ruled Out |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | Debate beats dollar-matched best-of-N without verifier | Debate 0.61 vs. Best-of-N 0.62 (t=-0.38, n=3, matched $0.15/task) | FALSIFIED | Unverified peer debate adds zero gain at equal API dollars; opens strong `consensus_refutation` angle. |
| R2 | `agent_coordination` | 2 | External execution verifier beats best-of-N at equal API dollars | Verified 0.73 vs. Best-of-N 0.62 (t=6.4, n=3, matched $0.15/task) | CONFIRMED | External verification—not peer discussion—drives matched-budget gains. Ready for Stage B scaling & failure-boundary test. |
```

Allowed Status Tags: `CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE`.

---

## 2. Anti-Tunneling `iteration_context` Block (`next_round_spec.json`)

Include this block in `next_round_spec.json` so `scripts/validate_hypothesis_spec.py` enforces anti-tunneling deterministically:

```json
"iteration_context": {
  "round": 3,
  "parent_hypothesis": "Old micro-tweak hypothesis",
  "parent_basin": "training_micro_clipping",
  "consecutive_same_basin_rounds": 2,
  "observed_outcome": "null_or_negative",
  "key_lesson": "Two consecutive clipping variants failed to move loss beyond SE_diff (t=0.35); retiring clipping basin completely.",
  "falsified_hypotheses": [
    "Old micro-tweak hypothesis"
  ],
  "abandoned_basins": [
    "training_micro_clipping"
  ]
}
```

Validator hard errors:
- Repeating any name in `falsified_hypotheses` → `[ERROR]`
- Any new non-mundane hypothesis using a basin in `abandoned_basins` → `[ERROR]`
- `consecutive_same_basin_rounds >= 2` with `observed_outcome != "strong_support"` while staying in `parent_basin` → `[ERROR]`

---

## 3. Copy-Paste Anti-Tunneling Iteration Prompts

### Prompt A — Learning From a Null / Weak Result (Brutally Honest, Hard Basin-Jump Option, Prefer Fresh Context)
```text
Round [K] returned a NULL / WEAK result. Be brutally honest: do NOT call noise or tiny margins an "encouraging directional trend," do NOT rationalize it into a win, and do NOT propose micro-patches, extra gating networks, or narrow subgroup carve-outs.

Target track: [TARGET_TRACK]
Remaining ground-truth resources: [REMAINING_USER_RESOURCES]
Basin-Aware Hypothesis Ledger: [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] results & raw error slices: [PASTE_AUDIT_AND_ERROR_SLICES]
Bug-vs-null diagnostic confirmation: [PASTE_DIAGNOSTIC]

Execute in order:
1. Causal Post-Mortem & Tunneling Check: State what is now RULED OUT. If this is the 2nd consecutive non-confirmed round in the same basin—or if rescuing it needs >=2 special-case patches—EXPLICITLY RETIRE this basin into abandoned_basins.
2. Consensus-Refutation Opportunity & Novelty Check: Run a quick 10–20 paper targeted search (via lit_harvest.py --mode scoop_check) to verify whether this exact null/failure slice is already published; if genuinely novel and it disproves a widely trusted belief, pitch a crisp <=20-word hallway claim for a consensus_refutation or evaluation_expose paper.
3. Mandatory Orthogonal Basin Jump: Ignoring the old mechanism completely, inspect the raw failure slices, run a 15–25 paper mini-harvest (--mode basin_jump) on an UNTOUCHED macro basin, and propose 2–3 bold, simple hypotheses fitting [REMAINING_USER_RESOURCES] (plus 1 mundane confounder). Every candidate must pass the 3-second human sniff test.
4. Output a Same-Test Prediction Matrix + updated Hypothesis Ledger row + next_round_spec.json with iteration_context.
```

### Prompt B — Elevating a Confirmed Win Past Poster-Ceiling Toward Spotlight / Oral
```text
Round [K] produced STRONG SUPPORT passing our falsification bar, guardrails, and spend parity. Be brutally honest first: state plainly why this single-regime win is STILL only Poster-level as-is and what top reviewers will attack—then do NOT add unnecessary complexity.

Target track: [TARGET_TRACK]
Remaining ground-truth resources: [REMAINING_USER_RESOURCES]
Basin-Aware Hypothesis Ledger: [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] results: [PASTE_AUDIT_REPORT]

Propose BOTH (a) Spotlight/Oral Elevations AND (b) a Macro Unification check within [REMAINING_USER_RESOURCES]:
1. Simplification (Simplicity Criterion): What component can we DELETE to make the mechanism even cleaner while preserving or increasing the gain?
2. Cross-Regime / Scaling Prediction: Exact quantitative prediction on a 2nd distinct model family, scale, or benchmark.
3. Failure-Boundary Prediction (Oral Signature): One concrete regime where our causal explanation predicts the effect MUST disappear or reverse.
4. Macro Unification Check: Does this confirmed result reveal a larger field-wide law or benchmark flaw beyond our original framing?

Output a Same-Test Prediction Matrix + next_round_spec.json with iteration_context.
```

### Prompt C — Resolving a Partial Split or Guardrail Regression Without Patchwork Drift
```text
Round [K] produced a MIXED outcome (won on some slices/conditions, lost on others, OR regressed a guardrail / API budget). Do NOT invent a hacky 3-condition patch to salvage a tiny niche.

Target track: [TARGET_TRACK]
Remaining ground-truth resources: [REMAINING_USER_RESOURCES]
Basin-Aware Hypothesis Ledger: [PASTE_HYPOTHESIS_LEDGER]
Per-condition audit & winning-vs-failing slice comparison: [PASTE_AUDIT_AND_SLICES]

Execute in order:
1. Niche-vs-Law Check: Is the winning slice an unimportant micro-corner (abandon basin!), or does the winning-vs-failing split expose a clean, general regime boundary / Pareto trade-off law?
2. Dual-Track Proposals:
   - Track 1 (Clean Law / Simpler Cost-Matched Redesign): 2 competing hypotheses explaining the split or restoring spend/guardrail parity with a *simpler* general principle (plus 1 mundane confounder).
   - Track 2 (Escape Hatch): 1 orthogonal macro hypothesis turning the failing slice itself into a consensus_refutation or evaluation_expose.
3. Output a Same-Test Prediction Matrix + next_round_spec.json with iteration_context.
```

---

## 4. Documented Local-Minimum & Tunneling Failure Modes

- **First-paper & local-basin lock-in (`Sakana v1/v2`; `RE-Bench`):** 84% of high-scoring *Restricted MLM* runs clung to Transformers despite banned division/exponentiation, and `"Stick to the spirit of the original idea"` trapped models in endless micro-variants.
- **Context poisoning across failed iterations (`RE-Bench`, Fig. 14):** Wiping context every 30 min outperformed continuous 8h runs—always jump basins in a **fresh session** carrying only `hypothesis_ledger.md`, remaining `user_resources`, and raw error slices.
- **Chasing 1-seed noise (`RE-Bench`, Fig. 21):** Top GPT-2 QA run fell from `0.88` to `0.69` on rerun—never iterate on sub-`SE_diff` fluctuations.
