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

## First-Principles Atomic Assumption Tracker (Unified Lifecycle)
| ID | Atomic Assumption | Lifecycle (`invariant \| verified \| untested_linchpin \| fragile_convention \| falsified \| deleted`) | If False / Spotlight Gap Implication |
| :---: | :--- | :---: | :--- |
| A1 | Preference-trained judges favor longer answers at equal correctness | `verified` | Grounded in prior work + R2 error slices |
| A2 | Equalizing token length at fixed facts removes spurious rank inversions | `untested_linchpin` | Core Stage-A kill test (Round 3 `target_assumption_ids`) |
| A3 | Position swapping alone debiases pairwise LLM judges | `fragile_convention` | Directly falsified if H1 beats position-swapped baseline |
| A0 | Unverified peer deliberation extracts independent error cancellation | `falsified` | Ruled out in R1–R2 (DO NOT re-assume) |

## Budget Ledger (Ground-Truth Remaining Resources)
| Resource | Initial Ground-Truth | Cumulative Spent (Incl. Crashes/Discards) | Remaining |
| :--- | :---: | :---: | :---: |
| GPU-Hours | 0 | 0 | 0 |
| Disk Space (GB) | 40 | 5 | 35 |
| API Budget (USD) | $200.00 | $50.00 | $150.00 |
| Timeline (Days) | 14 | 4 | 10 |
| Available APIs | OPENAI_API_KEY, ANTHROPIC_API_KEY | — | OPENAI_API_KEY, ANTHROPIC_API_KEY |

## Abandoned Basins & Concept Primitives (DO NOT RE-ENTER)
- **Basin:** `agent_coordination` — Retired after R2: two consecutive non-confirmed unverified debate rounds failed to beat dollar-matched best-of-N (Welch p=0.61, p=0.44).
- **Concept Primitive:** `unverified peer deliberation across identical replicas` — Retired after R2 (prevent basin-slug laundering).

## Verified Literature & Provenance Registry
- **Grounding Mode:** `full_text` | **Basins Covered:** `agent_coordination`, `inference_scaling`, `evaluation_validity` | **Critical/Negative:** `7` | **Grey-Lit Sources Checked (blogs/reports/OpenReview/repos):** `8`
- **Concept Primitives Searched:** `nuisance-covariate confounding in pairwise ordinal evaluation`; `differential item functioning response verbosity rank reversal`; `length-controlled counterfactual preference calibration`
- **Artifacts:** `lit_wide_scan.json` (62 unique sources: 54 papers + 8 blogs/reports/OpenReview; 14 full-text reads in `full_text_digests.md`), `lit_scoop_check.json` (22 targeted sources), `lit_round_check.json` (18 sources)
- **Key Full-Text Reads:** [Paper A (2025, FULL TEXT)], [Lab Technical Report B (2025, REPORT)], [Researcher Post-Mortem C (2025, BLOG / NON-PEER-REVIEWED)]

## DA & SAC Audit Log
- **R1 Pre-Run DA + SAC:** DA flagged reflection-turn confound → added dummy reflection control; SAC `OVERRULED` → `SPOTLIGHT/ORAL CONTENDER — READY TO TEST`.
- **R2 Post-Result DA + R3 Pre-Run DA + SAC:** DA flagged rewrite-artifact confound on length matching → added same-length paraphrase control; SAC `OVERRULED` → `SPOTLIGHT/ORAL CONTENDER — READY TO TEST`.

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
- `"strong_support_equivalence"`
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
  "used_splits": ["turn2_discovery_probe_50", "stage_a_v1", "stage_a_v2"],
  "key_lesson": "Two consecutive unverified debate rounds failed to beat matched-dollar best-of-N (p=0.61, p=0.44); retiring agent_coordination.",
  "falsified_hypotheses": [
    "Unverified 3-agent debate beats matched-budget best-of-N",
    "Prompt-tuned debate personas outperform best-of-N without external tools"
  ],
  "abandoned_basins": [
    "agent_coordination"
  ],
  "abandoned_concept_primitives": [
    "unverified peer deliberation across identical replicas"
  ],
  "falsified_assumptions": [
    "Unverified peer deliberation extracts independent error cancellation beyond matched-dollar sampling"
  ]
}
```

**Validator hard errors:**
- Repeating (exact or high token-overlap) any entry in `falsified_hypotheses` across `name`, `distilled_title`, `hallway_pitch`, or `one_sentence_hypothesis` → `[ERROR]` *(except verified polarity-inverted `consensus_refutation_pivot`)*
- Re-entering `abandoned_concept_primitives` or re-assuming `falsified_assumptions` as `invariant`/`verified` → `[ERROR]`
- Missing `parent_basin` or `used_splits` on `round >= 2`, missing `consecutive_non_confirmed_same_basin_rounds` on `round >= 3`, or setting `consec == 0` on a non-confirmed outcome → `[ERROR]`
- Re-entering any basin in `abandoned_basins` (slug-normalized), OR staying in `parent_basin` after `consecutive_non_confirmed_same_basin_rounds >= 2` without `strong_support` / `strong_support_equivalence` → `[ERROR]` *(exception: strictly once at `consec == 2` on `parent_basin` when `consensus_refutation_pivot: true` on `observed_outcome == "null_or_negative"` with `archetype: "consensus_refutation"` or `"evaluation_expose"`)*
- Omitting `evaluation_split_id`, reusing any split ID listed in `used_splits` / `previously_used_splits`, or omitting `first_experiment.target_assumption_ids`, `devils_advocate_audit`, or `sac_review_audit` → `[ERROR]`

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
1. First-Principles Assumption Post-Mortem, Fresh DA & Tunneling Brake: Spawn a BRAND-NEW `ml-devils-advocate` (`POST_RESULT_SKEPTIC`) on the raw audit report, error slices, and ledger to pinpoint WHICH exact atomic assumption (`A_k`) broke and mark it `falsified`. If `consecutive_non_confirmed_same_basin_rounds >= 2` without confirmed support—or rescuing it requires >=2 special-case patches—RETIRE `parent_basin` into `abandoned_basins` AND its dead `concept_primitive` into `abandoned_concept_primitives`.
2. Consensus-Refutation Opportunity & Concept-Space Novelty Check: Strip the broken assumption into domain-neutral {axis, concept_primitive, target_assumption, query} entries in `round_queries.json`, check recent blogs/lab reports/OpenReview/repos into `round_grey_lit.json`, and run `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --since-year <YYYY-1> --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md` (across >=2 axes incl. brand-free + inverse queries); if novel and backed by TOST equivalence/non-superiority (`audit_results_log.py --expected-outcome equivalence|non_superiority --equivalence-margin <delta>`), pitch a crisp <=12-word distilled_title with consensus_refutation_pivot=true (strictly once at consec == 2).
3. Mandatory Orthogonal Basin Jump / Cross-Domain Bridge: Ignoring the old mechanism completely, inspect the raw error slices, decompose the exposed bottleneck into concept primitives in `round_queries.json` (+ web grey-lit check into `round_grey_lit.json`), run `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md` on an UNTOUCHED orthogonal basin & new `concept_primitive` derived from [INTEREST_AREAS], and propose 2–3 bold, hindsight-obvious hypotheses (each with distilled_title <=12 words, 2–5 atomic first_principles_assumptions, and optional verified cross_domain_bridge with donor_implied_prediction + 1 mundane confounder) tested on a DISJOINT fresh evaluation_split_id.
4. Draft next_round_spec.json conforming 1:1 to next-round-spec-schema.json (with full iteration_context, lit_review_audit, target_assumption_ids, and disjoint evaluation_split_id) and spawn a BRAND-NEW `ml-devils-advocate` (`PRE_RUN_RED_TEAM`) on drafted next_round_spec.json + lit_round_check.json/md + hypothesis_ledger.md.
5. Spawn a BRAND-NEW `ml-sac-reviewer` subagent BEFORE handoff, record devils_advocate_audit (round=[K+1]) and sac_review_audit (round=[K+1]), validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

### Prompt B — Elevating a Confirmed Stage-A Win (`STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`) Toward Spotlight / Oral
```text
Round [K] produced STRONG SUPPORT (or STRONG_SUPPORT_EQUIVALENCE) passing exact Welch p < 0.05 (and Holm-Bonferroni p_adj_holm < 0.05 across all attempted arms), negative controls, completion parity, guardrails, and <=10% active + amortized spend parity.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report & raw error/edge-case slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. FIRST spawn a BRAND-NEW Devil's Advocate subagent (ml-devils-advocate in POST_RESULT_SKEPTIC mode—passing ONLY the raw audit report, error slices, and ledger, never your rationale!) to expose which remaining untested_linchpin assumptions still cap this Stage-A win as a Poster, check if distilled_title overclaims, and prosecute up to 3 concrete confound/mirage risks.
2. Strip the confirmed mechanism into domain-neutral concept primitives in `round_queries.json`, check newest lab blogs/reports/GitHub baselines into `round_grey_lit.json`, and run a 10–15 source bleeding-edge check via `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 6 --sort relevance --since-year <YYYY-1> --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md` for newest baselines or concurrent preprints/reports released since Turn 1.
3. Propose BOTH (a) First-Principles Stage-B Elevations (experiment_stage="stage_b" on DISJOINT Stage B splits—OMIT stale stage_b_spotlight_plan when setting experiment_stage="stage_b"!) AND (b) a Cross-Domain Unification check within remaining resources:
   - First-Principles Simplification & Title Distillation: Which fragile_convention or knob can we DELETE so the core mechanism becomes inevitable ("of course!"), compressing distilled_title to an even simpler, clearer <=12-word Spotlight/Oral title?
   - Close Remaining Untested Linchpin Gaps: Bind first_experiment.target_assumption_ids to the remaining untested_linchpin ID(s) on a 2nd pinned model family, scale, or benchmark.
   - Failure-Boundary Prediction (Oral Signature): One concrete regime where our first-principles assumption breaks and the effect MUST disappear or reverse (verified via TOST equivalence/non-superiority).
   - Cross-Domain Unification Check: Does this confirmed first-principles mechanism connect to a seemingly unrelated field's invariant or reveal a broader law?
4. Draft next_round_spec.json conforming 1:1 to next-round-spec-schema.json (using observed_outcome="strong_support" or "strong_support_equivalence", resetting consecutive_non_confirmed_same_basin_rounds=0, full lit_review_audit, target_assumption_ids), run fresh PRE_RUN_RED_TEAM DA + fresh `ml-sac-reviewer` gate BEFORE handoff, record devils_advocate_audit (round=[K+1]) and sac_review_audit (round=[K+1]), validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

### Prompt C — Resolving `PARTIAL_OR_REGIME_SPECIFIC` or `GUARDRAIL_OR_COST_REGRESSION` Without Patchwork Drift
```text
Round [K] produced a MIXED outcome (PARTIAL_OR_REGIME_SPECIFIC across Holm-adjusted subgroups, OR GUARDRAIL_OR_COST_REGRESSION). Do NOT invent a hacky 3-condition patch to salvage a tiny niche.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Per-condition & per-subgroup audit + winning-vs-failing slice comparison: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. Tunneling Brake Check FIRST: Because this outcome is non-confirmed, increment consecutive_non_confirmed_same_basin_rounds. If the streak is now >= 2, FORBID Track 1 in-basin redesign—retire parent_basin & dead concept_primitive immediately and execute Track 2!
2. Fresh Devil's Advocate Assumption-Split Check: Spawn a BRAND-NEW ml-devils-advocate subagent (POST_RESULT_SKEPTIC mode) on the raw audit & slices to identify the exact hidden assumption holding on the winning subgroup and breaking on the losing subgroup—testing whether the winning slice is an unimportant micro-corner (retire basin!) or exposes a clean first-principles regime-boundary / Pareto trade-off law.
3. Dual-Track Proposals (tested on a DISJOINT fresh evaluation_split_id, with crisp <=12-word distilled_title, 2–5 atomic first_principles_assumptions, and target_assumption_ids):
   - Track 1 (Clean Law / Simpler Cost-Matched Redesign — ONLY if streak < 2): 2 competing hypotheses explaining the split or restoring <=10% spend & guardrail parity with a simpler principle (plus 1 mundane confounder).
   - Track 2 (Escape Hatch): 1 orthogonal macro hypothesis derived from [INTEREST_AREAS] (or verified cross-domain bridge; run `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md` if entering a new basin) turning the failing slice into a consensus_refutation or evaluation_expose.
4. Draft next_round_spec.json conforming 1:1 to next-round-spec-schema.json (full iteration_context, lit_review_audit, target_assumption_ids), spawn a BRAND-NEW `ml-devils-advocate` (`PRE_RUN_RED_TEAM`) AND a BRAND-NEW `ml-sac-reviewer` BEFORE handoff, record devils_advocate_audit (round=[K+1]) & sac_review_audit (round=[K+1]), validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

### Prompt D — Fixing `INCONCLUSIVE_LOW_POWER` (Survivorship, Zero Variance, or Underpowered Seeds)
```text
Round [K] returned INCONCLUSIVE_LOW_POWER (p >= 0.05 at exact Welch df, Holm p_adj_holm >= 0.05, survivorship-biased crash drops, zero variance across seeds, missing paired CI on --deterministic-eval, or effect below --min-effect). Do NOT call this an "encouraging trend" and do NOT tweak hyperparameters to chase noise!

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report & crash/error slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. Tunneling Brake Check FIRST: Increment consecutive_non_confirmed_same_basin_rounds. If streak >= 2, FORBID another in-basin rerun—retire parent_basin & dead concept_primitive immediately and switch to Prompt A!
2. Diagnose Root Cause & Spawn Fresh Devil's Advocate (`POST_RESULT_SKEPTIC`): Distinguish (a) survivorship bias (re-run `audit_results_log.py` with direction-appropriate `--fail-value`), (b) broken RNG / zero-variance seeds (`std=0`), (c) missing paired item-level CI (`--item-col`), (d) genuinely tiny effect size (< --min-effect) that will never clear Spotlight/Oral, vs. (e) clean signal lacking seed/item power. Spawn a BRAND-NEW `ml-devils-advocate` (`POST_RESULT_SKEPTIC`) on the raw audit report, crash slices, and ledger to judge bluntly whether a rerun is justified or this basin must die now.
3. Kill-or-Fix Gate:
   - If intent-to-treat `--fail-value` flips negative, DA finds a kill-shot, OR optimistic effect size is Poster-Ceiling/tiny -> KILL NOW, retire parent_basin & concept_primitive in hypothesis_ledger.md, and switch to Prompt A.
   - ONLY if streak < 2 AND fresh DA clears one clean bug/seed/paired-CI verification rerun within remaining budget -> draft next_round_spec.json conforming 1:1 to next-round-spec-schema.json on a DISJOINT evaluation_split_id (with full iteration_context, lit_review_audit, target_assumption_ids, devils_advocate_audit round=[K+1]), run a BRAND-NEW `ml-sac-reviewer` gate & record sac_review_audit, validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

---

## 4. Documented Local-Minimum & Statistical Failure Modes

- **Small-sample Welch `df` & winner's curse:** Using `z = 1.96` on `n = 3` seeds (`2 <= Welch df <= 4`, true `t_0.05` = `2.78–4.30`) or picking the best of `K` attempted arms without Holm-Bonferroni correction across ALL attempted arms (including `n=1`/crashed arms) inflates false positives to 30–90%.
- **Survivorship bias & guardrail pollution:** Silently dropping crashed/timed-out agent trajectories manufactures fake wins, while averaging `0.0` crash latencies fakes faster guardrails; always audit per-condition `completion_rate` on both baseline and treatment and score failures with `--fail-value`.
- **Error-slice data snooping:** Re-testing a Round `k+1` hypothesis on the same tasks whose errors inspired it guarantees overfitting; always enforce a disjoint `evaluation_split_id` not in `used_splits`.
- **Local-basin lock-in & context poisoning (`Sakana v1/v2`; `RE-Bench`):** 84% of *Restricted MLM* runs clung to Transformers, and 30-min context wipes beat 8h continuous threads—always audit with brand-new isolated subagents carrying only `hypothesis_ledger.md` and raw artifact files.
