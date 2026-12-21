# Anti-Tunneling Iteration Playbooks, Persistent Ledger & Prompts

Grounded in `POPPER` (ICML 2025 `failed_falsification_test` memory), `HypoRefine` (ACL 2025 error-slice revision with explicit permission to abandon framing), `RE-Bench` (ICML 2025 Spotlight anti-local-optima & 30-min context resets), `Sakana v1/v2` (local-basin lock-in), and `Karpathy autoresearch` (simplicity criterion).

## 1. Persistent Basin- & Budget-Aware Hypothesis Ledger (`hypothesis_ledger.md`)

Initialize this file at **Turn 0** of `ml-spotlight-hypothesis` and carry it across every fresh-session reset and iteration round so budget spend, retired basins, and paper provenance never evaporate:

```markdown
# Hypothesis Ledger — [PROJECT_TOPIC] ([TARGET_TRACK])

## Budget Ledger (Ground-Truth Remaining Resources)
| Resource | Initial Ground-Truth | Cumulative Spent (Incl. Crashes/Discards) | Remaining |
| :--- | :---: | :---: | :---: |
| GPU-Hours | 0 | 0 | 0 |
| Disk Space (GB) | 40 | 5 | 35 |
| API Budget (USD) | $200.00 | $50.00 | $150.00 |
| Available APIs | OPENAI_API_KEY, ANTHROPIC_API_KEY | — | OPENAI_API_KEY, ANTHROPIC_API_KEY |

## Abandoned Local-Minimum Basins (DO NOT RE-ENTER)
- `agent_coordination` — Retired after R2: two consecutive unverified debate rounds failed to beat dollar-matched best-of-N (Welch p=0.61, p=0.44).

## Verified Literature & Provenance Registry
- `lit_wide_scan.json` (54 unique papers across 3 basins; 12 full-text reads)
- `lit_scoop_check.json` (22 targeted papers; 3 direct + synonym queries)
- Key full-text reads: [Paper A (2025, FULL TEXT)], [Paper B (2024, FULL TEXT)]

## Round History
| Round | Basin | Consec. Same-Basin | Split Used (Disjoint?) | Hypothesis (<=20-Word Hallway Claim) | Audited Result (Mean ± SE, n, Welch df & p, Completion %, Guardrail & Spend) | Ledger Status | What We Learned / Ruled Out |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | `stage_a_v1` | Debate beats dollar-matched best-of-N without verifier | Debate 0.61 vs. Best-of-N 0.62 (df=4, p=0.61, comp=100%, $0.03/task) | FALSIFIED | Unverified peer debate adds zero gain at matched API dollars. |
| R2 | `agent_coordination` | 2 | `stage_a_v2` | Persona-tuned debate beats best-of-N | Persona 0.63 vs. Best-of-N 0.62 (df=4, p=0.44, comp=96%, $0.03/task) | FALSIFIED | Retiring `agent_coordination`; error slices exposed judge verbosity bias. |
```

**Markdown Ledger Status Tags (human-readable table):** `CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE`.

---

## 2. `iteration_context` JSON Schema Reference (For `next_round_spec.json`)

See [next-round-spec-schema.json](./next-round-spec-schema.json) for a complete standalone Round `>=2` JSON example.

**Strict `iteration_context.observed_outcome` enum values** (validated by `validate_hypothesis_spec.py` — do NOT put Markdown Ledger tags like `"falsified"` or `"confirmed"` here!):
- `"strong_support"`
- `"partial_or_regime_specific"`
- `"null_or_negative"`
- `"inconclusive_low_power"`
- `"guardrail_or_cost_regression"`

```json
"iteration_context": {
  "round": 3,
  "parent_hypothesis": "Prompt-tuned debate personas outperform best-of-N",
  "parent_basin": "agent_coordination",
  "consecutive_same_basin_rounds": 2,
  "observed_outcome": "null_or_negative",
  "consensus_refutation_pivot": false,
  "key_lesson": "Two consecutive unverified debate rounds failed to beat matched-dollar best-of-N (p=0.61, p=0.44); retiring agent_coordination.",
  "falsified_hypotheses": [
    "Unverified 3-agent debate beats matched-budget best-of-N",
    "Prompt-tuned debate personas outperform best-of-N"
  ],
  "abandoned_basins": [
    "agent_coordination"
  ]
}
```

**Validator hard errors:**
- Repeating (exact or high token-overlap) any entry in `falsified_hypotheses` → `[ERROR]`
- Missing `parent_basin` or `consecutive_same_basin_rounds` on `round >= 3` → `[ERROR]`
- Re-entering any basin in `abandoned_basins`, OR staying in `parent_basin` after `consecutive_same_basin_rounds >= 2` without `strong_support` → `[ERROR]` *(exception: strictly when `consensus_refutation_pivot: true` on `observed_outcome == "null_or_negative"` AND the hypothesis uses `archetype: "consensus_refutation"` or `"evaluation_expose"`)*

---

## 3. Copy-Paste Anti-Tunneling Iteration Prompts

### Prompt A — Learning From a Null / Weak Result (Brutally Honest, Hard Basin Jump, Fresh Session)
```text
Round [K] returned a NULL / WEAK result. Be brutally honest: do NOT call p >= 0.05 noise, survivorship-biased drops, or tiny margins an "encouraging directional trend," do NOT rationalize it into a win, and do NOT propose micro-patches, extra gating networks, or narrow subgroup carve-outs.

Target track: [TARGET_TRACK]
Persistent Hypothesis Ledger (with Remaining Budget): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report (Welch df & p, Holm-adjusted p, completion %, spend) & raw error slices: [PASTE_AUDIT_AND_ERROR_SLICES]
Bug-vs-null diagnostic confirmation: [PASTE_DIAGNOSTIC]

Execute in order:
1. Causal Post-Mortem & Tunneling Check: State what is RULED OUT. If consecutive_same_basin_rounds >= 2 without strong_support—or if rescuing it requires >=2 special-case patches—RETIRE parent_basin into abandoned_basins.
2. Consensus-Refutation Opportunity & Novelty Check: Run a 10–20 paper targeted search (lit_harvest.py --sort recent --mode scoop_check) to verify whether this clean null/failure slice is already published; if novel and supported by equivalence/power (TOST), pitch a <=20-word hallway claim with consensus_refutation_pivot=true.
3. Mandatory Orthogonal Basin Jump / Cross-Domain Bridge: Ignoring the old mechanism completely, inspect the raw error slices, run a 15–25 paper mini-harvest (--mode basin_jump) on an UNTOUCHED orthogonal basin derived specifically from [INTEREST_AREAS], and propose 2–3 bold, hindsight-obvious hypotheses fitting remaining resources—including >=1 Cross-Domain Structural Bridge importing a clean principle from a seemingly unrelated field (plus 1 mundane confounder)—tested on a DISJOINT fresh evaluation split.
4. Spawn a BRAND-NEW Devil's Advocate subagent (ml-devils-advocate in PRE_RUN_RED_TEAM mode—never in-thread or reusing an older subagent!) to attack the new candidate's strongest mundane confounder before locking Round [K+1].
5. Output a Same-Test Prediction Matrix + updated Hypothesis Ledger row + full next_round_spec.json (including devils_advocate_audit) conforming to next-round-spec-schema.json.
```

### Prompt B — Elevating a Confirmed Stage-A Win Past Poster-Ceiling Toward Spotlight / Oral
```text
Round [K] produced STRONG SUPPORT passing df-aware two-sided Welch p < 0.05 (and Holm-adjusted p < 0.05 across arms), negative controls, completion parity, guardrails, and <=10% spend parity. Be brutally honest first: state plainly why this single-regime win is STILL only Poster-level as-is and what top reviewers will attack—then do NOT add unnecessary complexity.

Target track: [TARGET_TRACK]
Persistent Hypothesis Ledger (with Remaining Budget): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report: [PASTE_AUDIT_REPORT]

First spawn a BRAND-NEW Devil's Advocate subagent (ml-devils-advocate in POST_RESULT_SKEPTIC mode—passing ONLY the raw audit report, error slices, and ledger, never your rationale!) to prosecute the 3 sharpest reasons this Stage-A win could still be a confound, survivorship/split-snooping artifact, or Poster-Ceiling mirage.

Next run a 10–15 paper bleeding-edge check (lit_harvest.py --sort recent) for newest baselines/preprints since Turn 1. Then propose BOTH (a) Spotlight/Oral Elevations (tested on DISJOINT Stage B splits, experiment_stage="stage_b") AND (b) a Macro Unification check within remaining resources:
1. Hindsight-Obvious Simplification (Simplicity Criterion): What component or knob can we DELETE so the core mechanism becomes so clean and natural in hindsight that reviewers say "of course!" while preserving or increasing gain?
2. Cross-Regime / Scaling Prediction: Exact quantitative prediction on a 2nd pinned model family, scale, or benchmark.
3. Failure-Boundary Prediction (Oral Signature): One concrete regime where our causal explanation predicts the effect MUST disappear or reverse (verified via TOST equivalence).
4. Cross-Domain Unification Check: Does this confirmed result connect to a seemingly unrelated field's principle or reveal a larger field-wide law beyond our original framing?

Output a Same-Test Prediction Matrix + full next_round_spec.json (including devils_advocate_audit) conforming to next-round-spec-schema.json.
```

### Prompt C — Resolving a Partial Split or Guardrail Regression Without Patchwork Drift
```text
Round [K] produced a MIXED outcome (PARTIAL_OR_REGIME_SPECIFIC across subgroups, OR GUARDRAIL_OR_COST_REGRESSION). Do NOT invent a hacky 3-condition patch to salvage a tiny niche.

Target track: [TARGET_TRACK]
Persistent Hypothesis Ledger (with Remaining Budget): [PASTE_HYPOTHESIS_LEDGER]
Per-condition & per-subgroup audit + winning-vs-failing slice comparison: [PASTE_AUDIT_AND_SLICES]

Execute in order:
1. Fresh Devil's Advocate Niche-vs-Law Check: Spawn a BRAND-NEW ml-devils-advocate subagent (POST_RESULT_SKEPTIC mode) on the raw subgroup audit & slices to test whether the winning subgroup is an unimportant micro-corner (retire basin!) or exposes a clean, general regime-boundary / Pareto trade-off law.
2. Dual-Track Proposals (tested on a DISJOINT fresh split):
   - Track 1 (Clean Law / Simpler Cost-Matched Redesign): 2 competing hypotheses explaining the split or restoring <=10% spend & guardrail parity with a simpler principle (plus 1 mundane confounder).
   - Track 2 (Escape Hatch): 1 orthogonal macro hypothesis derived from [INTEREST_AREAS] turning the failing slice into a consensus_refutation or evaluation_expose.
3. Output a Same-Test Prediction Matrix + full next_round_spec.json (including devils_advocate_audit) conforming to next-round-spec-schema.json.
```

---

## 4. Documented Local-Minimum & Statistical Failure Modes

- **Small-sample `t` & winner's curse:** Using `z = 1.96` on `n = 3` seeds (`df <= 4`, true `t_0.05 >= 2.776`) or picking the best of `K` arms without Holm-Bonferroni correction inflates false positives to 30–90%.
- **Survivorship bias:** Silently dropping crashed/timed-out agent trajectories manufactures fake wins; always audit per-condition `completion_rate` and score failures with `--fail-value`.
- **Error-slice data snooping:** Re-testing a Round `k+1` hypothesis on the same 50 tasks whose errors inspired it guarantees overfitting; always evaluate on a disjoint split.
- **Local-basin lock-in & context poisoning (`Sakana v1/v2`; `RE-Bench`):** 84% of *Restricted MLM* runs clung to Transformers, and 30-min context wipes beat 8h continuous threads—always jump basins in a **fresh session** carrying only `hypothesis_ledger.md` and raw error slices.
