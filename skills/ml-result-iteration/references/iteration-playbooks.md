# Anti-Tunneling Iteration Playbooks, Persistent Ledger & Prompts (A–D)

Grounded in `POPPER` (ICML 2025 `failed_falsification_test` memory), `HypoRefine` (ACL 2025 error-slice revision with explicit permission to abandon framing), `RE-Bench` (ICML 2025 Spotlight anti-local-optima & 30-min context wipes), `Sakana v1/v2` (local-basin lock-in), and `Karpathy autoresearch` (simplicity criterion).

## 1. Persistent Basin- & Budget-Aware Hypothesis Ledger (`hypothesis_ledger.md`)

Initialize this file at **Turn 0** of `ml-spotlight-hypothesis` and carry it across every fresh-subagent check and iteration round so ground-truth constraints, remaining budget, used splits, retired basins, and paper provenance never evaporate:

```markdown
# Hypothesis Ledger — [PROJECT_TOPIC] ([TARGET_TRACK])

## Project & Ground-Truth Context
- **Target Track:** `main_spotlight_oral` *(Workshop Justification: N/A)*
- **Current Distilled Working Title (`<=12` words):** `Controlling Response Length Flips LLM-Judge Leaderboards`
- **Broad Interest Areas:** `multi-agent LLM reasoning`, `LLM evaluation reliability`, `test-time compute allocation`
- **Model Access:** `black-box` | **GPUs / VRAM:** `0 / 0 GB` | **Timeline:** `14 days`
- **Used Discovery & Evaluation Splits (DO NOT REUSE):** `turn2_discovery_probe_50`, `stage_a_v1`, `stage_a_v2`

## First-Principles Atomic Assumption Tracker
| ID | Atomic Assumption | Kind | Status (`CONFIRMED | FALSIFIED | UNTESTED_GAP | DELETED_UNNECESSARY`) | Spotlight/Oral Gap Implication |
| :---: | :--- | :--- | :---: | :--- |
| A1 | RLHF judges inherit length-correlated preference gradients | `verified` | `CONFIRMED` | Grounded in prior work + R2 error slices |
| A2 | Equalizing token length at fixed facts flips >=10% win rates & +0.08 tau | `untested_linchpin` | `UNTESTED_GAP` | Core Stage-A kill test (Round 3) |
| A3 | Position swapping alone debiases pairwise LLM judges | `fragile_convention` | `UNTESTED_GAP` | Directly falsified if H1 beats position-swapped baseline |

## Budget Ledger (Ground-Truth Remaining Resources)
| Resource | Initial Ground-Truth | Cumulative Spent (Incl. Crashes/Discards) | Remaining |
| :--- | :---: | :---: | :---: |
| GPU-Hours | 0 | 0 | 0 |
| Disk Space (GB) | 40 | 5 | 35 |
| API Budget (USD) | $200.00 | $50.00 | $150.00 |
| Available APIs | OPENAI_API_KEY, ANTHROPIC_API_KEY | — | OPENAI_API_KEY, ANTHROPIC_API_KEY |

## Abandoned Local-Minimum Basins (DO NOT RE-ENTER)
- `agent_coordination` — Retired after R2: two consecutive non-confirmed unverified debate rounds failed to beat dollar-matched best-of-N (Welch p=0.61, p=0.44).

## Verified Literature & Provenance Registry
- `lit_wide_scan.json` (54 unique papers across 3 basins; 12 full-text reads)
- `lit_scoop_check.json` (22 targeted papers; 4 direct + synonym queries)
- Key full-text reads: [Paper A (2025, FULL TEXT)], [Paper B (2024, FULL TEXT)]

## Round History
| Round | Basin | Non-Conf. Streak | Split Used (Disjoint?) | Hypothesis (<=20-Word Hallway Claim) | Audited Result (Mean ± SE, n, Welch df & p, p_holm, Comp %, Spend) | Ledger Status | What We Learned / Ruled Out |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | `stage_a_v1` | Debate beats dollar-matched best-of-N without verifier | Debate 0.61 vs. Best-of-N 0.62 (df=4, p=0.61, comp=100%, $0.03/task) | FALSIFIED | Unverified peer debate adds zero gain at matched API dollars. |
| R2 | `agent_coordination` | 2 | `stage_a_v2` | Prompt-tuned debate personas outperform best-of-N without external tools | Persona 0.63 vs. Best-of-N 0.62 (df=4, p=0.44, comp=96%, $0.03/task) | FALSIFIED | Retiring `agent_coordination`; error slices exposed judge verbosity bias. |
```

**Markdown Ledger Status Tags (human-readable table):** `CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE`. *(Note: `Non-Conf. Streak` resets to `0` on `CONFIRMED` / `STRONG_SUPPORT`, so a confirmed Stage-A winner is never falsely killed by a single Stage-B snag.)*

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
  "parent_hypothesis": "Prompt-tuned debate personas outperform best-of-N without external tools",
  "parent_basin": "agent_coordination",
  "consecutive_non_confirmed_same_basin_rounds": 2,
  "observed_outcome": "null_or_negative",
  "consensus_refutation_pivot": false,
  "used_splits": ["stage_a_v1", "stage_a_v2"],
  "key_lesson": "Two consecutive unverified debate rounds failed to beat matched-dollar best-of-N (p=0.61, p=0.44); retiring agent_coordination.",
  "falsified_hypotheses": [
    "Unverified 3-agent debate beats matched-budget best-of-N",
    "Prompt-tuned debate personas outperform best-of-N without external tools"
  ],
  "abandoned_basins": [
    "agent_coordination"
  ]
}
```

**Validator hard errors:**
- Repeating (exact or high token-overlap) any entry in `falsified_hypotheses` across `name`, `hallway_pitch`, or `one_sentence_hypothesis` → `[ERROR]`
- Missing `parent_basin` on `round >= 2` or `consecutive_non_confirmed_same_basin_rounds` on `round >= 3` → `[ERROR]`
- Re-entering any basin in `abandoned_basins` (slug-normalized), OR staying in `parent_basin` after `consecutive_non_confirmed_same_basin_rounds >= 2` without `strong_support` → `[ERROR]` *(exception: strictly on `parent_basin` when `consensus_refutation_pivot: true` on `observed_outcome == "null_or_negative"` with `archetype: "consensus_refutation"` or `"evaluation_expose"`)*
- Reusing any split ID listed in `used_splits` / `previously_used_splits` → `[ERROR]`

---

## 3. Copy-Paste Anti-Tunneling Iteration Prompts (A–D)

**Placeholders:**
- `[K]` — Completed round integer (e.g., `1`, `2`).
- `[TARGET_TRACK]` — `main_spotlight_oral` or explicit `workshop_oral`.
- `[INTEREST_AREAS]` — Broad research interest areas (also stored in `hypothesis_ledger.md`).
- `[PASTE_HYPOTHESIS_LEDGER]` — Current `hypothesis_ledger.md` with remaining budget, used splits, and abandoned basins.
- `[PASTE_AUDIT_REPORT]` / `[PASTE_ERROR_SLICES]` — Output of `audit_results_log.py` and raw failing/winning examples.

### Prompt A — Learning From a `NULL_OR_NEGATIVE` Result (Hard Basin Jump / Cross-Domain Bridge)
```text
Round [K] returned a NULL / NEGATIVE result. Be brutally honest: do NOT call p >= 0.05 noise, survivorship-biased drops, or tiny margins an "encouraging directional trend," do NOT rationalize it into a win, and do NOT propose micro-patches, extra gating networks, or narrow subgroup carve-outs.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report (Welch df & p, p_adj_holm, completion %, spend) & raw error slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]
Bug-vs-null diagnostic confirmation: [PASTE_DIAGNOSTIC]

Execute in order:
1. First-Principles Assumption Post-Mortem & Tunneling Brake: Map the outcome back to each atomic assumption (A1, A2...)—state WHICH exact assumption broke and what is RULED OUT. If consecutive_non_confirmed_same_basin_rounds >= 2 without strong_support—or rescuing it requires >=2 special-case patches—RETIRE parent_basin into abandoned_basins.
2. Consensus-Refutation Opportunity & Concept-Space Novelty Check: Strip the broken assumption into domain-neutral {axis, concept_primitive, target_assumption, query} entries and run a 10–20 paper search via `lit_harvest.py search --mode scoop_check` (keyed across >=2 synonym axes) to check if inverting that assumption is already published under another name; if novel and backed by TOST equivalence (`--expected-outcome equivalence`), pitch a crisp <=12-word distilled_title with consensus_refutation_pivot=true (prosecuted by a brand-new POST_RESULT_SKEPTIC DA).
3. Mandatory Orthogonal Basin Jump / Cross-Domain Bridge: Ignoring the old mechanism completely, inspect the raw error slices, decompose the exposed bottleneck into concept primitives, run a 15–25 paper concept-space harvest via `lit_harvest.py search --sort relevance --snowball-top 2 --mode basin_jump` on an UNTOUCHED orthogonal basin derived from [INTEREST_AREAS], and propose 2–3 bold, hindsight-obvious hypotheses (each with distilled_title <=12 words and >=2 structured first_principles_assumptions)—including >=1 structured cross_domain_bridge replacing the broken assumption (plus 1 mundane confounder)—tested on a DISJOINT fresh evaluation_split_id.
4. Spawn a BRAND-NEW Devil's Advocate subagent (ml-devils-advocate in PRE_RUN_RED_TEAM mode—never in-thread or reused!) to attack the new candidate's confounders & scoop blind spots.
5. Output a Same-Test Prediction Matrix + updated Hypothesis Ledger row + next_round_spec.json (with devils_advocate_audit and updated lit_review_audit), validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and run a BRAND-NEW `ml-sac-reviewer` subagent BEFORE handoff.
```

### Prompt B — Elevating a Confirmed Stage-A Win (`STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`) Toward Spotlight / Oral
```text
Round [K] produced STRONG SUPPORT passing exact Welch p < 0.05 (and Holm-Bonferroni p_adj_holm < 0.05 across all attempted arms), negative controls, completion parity, guardrails, and <=10% spend parity.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report & raw error/edge-case slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. FIRST spawn a BRAND-NEW Devil's Advocate subagent (ml-devils-advocate in POST_RESULT_SKEPTIC mode—passing ONLY the raw audit report, error slices, and ledger, never your rationale!) to expose which remaining untested assumptions (A_untested) still cap this Stage-A win as a Poster, check if distilled_title overclaims, and prosecute up to 3 concrete confound/mirage risks.
2. Strip the confirmed mechanism into domain-neutral concept primitives and run a 10–15 paper bleeding-edge check via `lit_harvest.py search --sort recent --mode scoop_check` for newest baselines or concurrent preprints released since Turn 1.
3. Propose BOTH (a) First-Principles Stage-B Elevations (experiment_stage="stage_b" on DISJOINT Stage B splits—OMIT stale stage_b_spotlight_plan when setting experiment_stage="stage_b"!) AND (b) a Cross-Domain Unification check within remaining resources:
   - First-Principles Simplification & Title Distillation: Which fragile_convention or knob can we DELETE so the core mechanism becomes inevitable ("of course!"), compressing distilled_title to an even simpler, clearer <=12-word Spotlight/Oral title?
   - Close Remaining Untested Linchpin Gaps: Exact quantitative prediction on a 2nd pinned model family, scale, or benchmark directly testing the remaining UNTESTED_GAP assumptions.
   - Failure-Boundary Prediction (Oral Signature): One concrete regime where our first-principles assumption breaks and the effect MUST disappear or reverse (verified via TOST equivalence).
   - Cross-Domain Unification Check: Does this confirmed first-principles mechanism connect to a seemingly unrelated field's invariant or reveal a broader law?
4. Output a Same-Test Prediction Matrix + updated Hypothesis Ledger (updating Atomic Assumption statuses, distilled_title, and resetting Non-Conf. Streak to 0) + next_round_spec.json (with updated first_principles_assumptions, distilled_title, and devils_advocate_audit), validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and run a BRAND-NEW `ml-sac-reviewer` subagent BEFORE handoff.
```

### Prompt C — Resolving `PARTIAL_OR_REGIME_SPECIFIC` or `GUARDRAIL_OR_COST_REGRESSION` Without Patchwork Drift
```text
Round [K] produced a MIXED outcome (PARTIAL_OR_REGIME_SPECIFIC across Holm-adjusted subgroups, OR GUARDRAIL_OR_COST_REGRESSION). Do NOT invent a hacky 3-condition patch to salvage a tiny niche.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Per-condition & per-subgroup audit + winning-vs-failing slice comparison: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. Fresh Devil's Advocate Assumption-Split Check: Spawn a BRAND-NEW ml-devils-advocate subagent (POST_RESULT_SKEPTIC mode) on the raw audit & slices to identify the exact hidden assumption holding on the winning subgroup and breaking on the losing subgroup—testing whether the winning slice is an unimportant micro-corner (retire basin!) or exposes a clean first-principles regime-boundary / Pareto trade-off law.
2. Dual-Track Proposals (tested on a DISJOINT fresh evaluation_split_id, with crisp <=12-word distilled_title and updated first_principles_assumptions):
   - Track 1 (Clean Law / Simpler Cost-Matched Redesign): 2 competing hypotheses explaining the split or restoring <=10% spend & guardrail parity with a simpler principle (plus 1 mundane confounder).
   - Track 2 (Escape Hatch): 1 orthogonal macro hypothesis derived from [INTEREST_AREAS] (or cross-domain bridge; run `lit_harvest.py search --sort relevance --snowball-top 2 --mode basin_jump` if entering a new basin) turning the failing slice into a consensus_refutation or evaluation_expose.
3. If introducing a new hypothesis/basin, spawn a BRAND-NEW `ml-devils-advocate` (PRE_RUN_RED_TEAM). Output a Same-Test Prediction Matrix + updated Hypothesis Ledger row + next_round_spec.json (with devils_advocate_audit), validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and run a BRAND-NEW `ml-sac-reviewer` gate on any basin jump or refutation pivot BEFORE handoff.
```

### Prompt D — Fixing `INCONCLUSIVE_LOW_POWER` (Survivorship, Zero Variance, or Underpowered Seeds)
```text
Round [K] returned INCONCLUSIVE_LOW_POWER (p >= 0.05 at exact Welch df, Holm p_adj_holm >= 0.05, survivorship-biased crash drops, zero variance across seeds, or effect below --min-effect). Do NOT call this an "encouraging trend" and do NOT tweak hyperparameters to chase noise!

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report & crash/error slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. Diagnose Root Cause Strictly: Distinguish (a) survivorship bias from dropped crashes/timeouts (re-run `audit_results_log.py` with `--fail-value 0.0` intent-to-treat scoring), (b) broken RNG / zero-variance seeds (`std=0`), (c) genuinely tiny effect size (< --min-effect) that will never clear Spotlight/Oral even at higher N, vs. (d) clean directional signal that only lacked seed/item power.
2. Kill-or-Fix Gate:
   - If intent-to-treat `--fail-value` flips it negative OR even optimistic effect size is Poster-Ceiling/tiny -> KILL NOW, retire the basin into abandoned_basins, and switch to Prompt A for a Hard Basin Jump / Cross-Domain Bridge.
   - ONLY if a clean bug/seed fix or tighter paired item-level design justifies one verification rerun within remaining budget -> design the minimal clean rerun on a DISJOINT evaluation_split_id (updating Hypothesis Ledger, validating next_round_spec.json with `validate_hypothesis_spec.py`, and checking remaining cumulative spend).
```

---

## 4. Documented Local-Minimum & Statistical Failure Modes

- **Small-sample Welch `df` & winner's curse:** Using `z = 1.96` on `n = 3` seeds (`2 <= Welch df <= 4`, true `t_0.05` = `2.78–4.30`) or picking the best of `K` attempted arms without Holm-Bonferroni correction across ALL attempted arms (including `n=1`/crashed arms) inflates false positives to 30–90%.
- **Survivorship bias & guardrail pollution:** Silently dropping crashed/timed-out agent trajectories manufactures fake wins, while averaging `0.0` crash latencies fakes faster guardrails; always audit per-condition `completion_rate` on both baseline and treatment and score failures with `--fail-value`.
- **Error-slice data snooping:** Re-testing a Round `k+1` hypothesis on the same tasks whose errors inspired it guarantees overfitting; always enforce a disjoint `evaluation_split_id` not in `used_splits`.
- **Local-basin lock-in & context poisoning (`Sakana v1/v2`; `RE-Bench`):** 84% of *Restricted MLM* runs clung to Transformers, and 30-min context wipes beat 8h continuous threads—always audit with brand-new isolated subagents carrying only `hypothesis_ledger.md` and raw artifact files.
