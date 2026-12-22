# Anti-Tunneling Iteration Playbooks, Persistent Ledger & Prompts (A–D)

Grounded in `POPPER` (ICML 2025 `failed_falsification_test` memory), `HypoRefine` (ACL 2025 error-slice revision with explicit permission to abandon framing), `RE-Bench` (ICML 2025 Spotlight anti-local-optima & 30-min context wipes), `Sakana v1/v2` (local-basin lock-in), and `Karpathy autoresearch` (simplicity criterion). Every iteration step deploys **parallel read-only subagent swarms** (`ml-devils-advocate` panels, `ml-frontier-scout`s, strictly isolated `ml-basin-ideator`s, and 2-chair unanimous `ml-sac-reviewer` panels) and weaves **papers + blogs, lab reports, OpenReview critiques, and GitHub/benchmark issue trackers** into every post-result check.

## 1. Persistent Basin- & Budget-Aware Hypothesis Ledger (`hypothesis_ledger.md`)

Initialize this file at **Turn 0** of `ml-spotlight-hypothesis` and carry it across every parallel subagent panel and iteration round so ground-truth constraints, remaining budget, used splits, retired basins, subagent fan-out, and source provenance never evaporate:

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

## Verified Literature & Grey-Lit Provenance Registry
- **Grounding Mode:** `full_text` | **Basins Covered:** `agent_coordination`, `inference_scaling`, `evaluation_validity` | **Critical/Negative:** `7` | **Grey-Lit Sources Checked (blogs/reports/OpenReview/repos):** `16`
- **Concept Primitives Searched:** `nuisance-covariate confounding in pairwise ordinal evaluation`; `differential item functioning response verbosity rank reversal`; `length-controlled counterfactual preference calibration`
- **Artifacts:** `lit_wide_scan.json` (68 unique sources: 54 papers + 14 blogs/reports/OpenReview/repos; 14 full-text reads in `full_text_digests.md`), `lit_scoop_check.json` (24 targeted sources), `lit_round_check.json` (20 sources)
- **Key Full-Text Reads:** [Paper A (2025, FULL TEXT)], [Lab Technical Report B (2025, REPORT)], [Researcher Post-Mortem C (2025, BLOG / NON-PEER-REVIEWED)], [OpenReview Meta-Review D (2025, OPENREVIEW)]

## Subagent Fan-Out & DA/SAC Audit Log
- **R1 Discovery Fleet:** 16 parallel `ml-frontier-scout`s (Turn 0–2, 5–6), 5 isolated `ml-basin-ideator`s (Turn 3), 3-DA `PRE_RUN_RED_TEAM` panel (flagged reflection-turn confound → added dummy reflection control), 2-chair unanimous SAC panel (`OVERRULED` → `SPOTLIGHT/ORAL CONTENDER — READY TO TEST`).
- **R2→R3 Iteration Fleet:** 2 parallel `POST_RESULT_SKEPTIC` DAs (Step 3), 4 parallel paper/blog/OpenReview/repo scouts (Step 3.5), 4 isolated `ml-basin-ideator`s (Step 4), 3-DA `PRE_RUN_RED_TEAM` panel (flagged rewrite-artifact confound → added same-length paraphrase control), 2-chair unanimous SAC panel (`OVERRULED` → `SPOTLIGHT/ORAL CONTENDER — READY TO TEST`), 2 `EXECUTION_GROUNDING_VERIFIER` scouts (verified disjoint Arena splits).

## Round History
| Round | Basin | Non-Conf. Streak | Split Used (Disjoint?) | Hypothesis (<=20-Word Hallway Claim) | Audited Result (Mean ± SE, n, Welch df & p, p_holm, Comp %, Spend) | Ledger Status | What We Learned / Ruled Out |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| R1 | `agent_coordination` | 1 | `stage_a_v1` | Debate beats dollar-matched best-of-N without verifier | Debate 0.61 vs. Best-of-N 0.62 (df=4, p=0.61, comp=100%, $0.03/task) | FALSIFIED | Unverified peer debate adds zero gain at matched API dollars. |
| R2 | `agent_coordination` | 2 | `stage_a_v2` | Prompt-tuned debate personas outperform best-of-N without external tools | Persona 0.63 vs. Best-of-N 0.62 (df=4, p=0.44, comp=96%, $0.03/task) | FALSIFIED | Retiring `agent_coordination`; error slices exposed judge verbosity bias. |
```

**Markdown Ledger Status Tags (human-readable table):** `CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE`. *(Note: `Non-Conf. Streak` resets to `0` on `CONFIRMED` / `STRONG_SUPPORT`, so a confirmed Stage-A winner is never falsely killed by a single Stage-B snag.)*

---

## 2. `iteration_context` JSON Schema Reference (For `next_round_spec.json`)

See [next-round-spec-schema.json](./next-round-spec-schema.json) for a complete standalone Round `>=2` JSON example (including `subagent_coverage_audit`, DA `panel_size`, and unanimous SAC `panel_size: 2` + `unanimous_contender: true`).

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
- Omitting `evaluation_split_id`, reusing any split ID listed in `used_splits` / `previously_used_splits`, omitting `first_experiment.target_assumption_ids`, `devils_advocate_audit`, `sac_review_audit`, or `subagent_coverage_audit` (on `main_spotlight_oral`), or setting `sac_review_audit.unanimous_contender: false` → `[ERROR]`

---

## 3. Copy-Paste Anti-Tunneling Iteration Prompts (A–D)

**Placeholders:**
- `[K]` — Completed round integer (e.g., `1`, `2`).
- `[TARGET_TRACK]` — `main_spotlight_oral` or explicit `workshop_oral`.
- `[INTEREST_AREAS]` — Broad research interest areas (also stored in `hypothesis_ledger.md`).
- `[PASTE_HYPOTHESIS_LEDGER]` — Current `hypothesis_ledger.md` with remaining budget, used splits, and abandoned basins.
- `[PASTE_AUDIT_REPORT]` / `[PASTE_ERROR_SLICES]` — Output of `audit_results_log.py` and raw failing/winning examples.

### Prompt A — Learning From a `NULL_OR_NEGATIVE` Result (Parallel Scouts + Isolated Basin/Bridge Jumps)
```text
Round [K] returned a NULL / NEGATIVE result. Be brutally honest: do NOT call p >= 0.05 noise, survivorship-biased drops, or tiny margins an "encouraging directional trend," do NOT rationalize it into a win, and do NOT propose micro-patches, extra gating networks, or narrow subgroup carve-outs.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report (Welch df & p, p_adj_holm, completion %, spend) & raw error slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]
Bug-vs-null diagnostic confirmation: [PASTE_DIAGNOSTIC]

Execute in order:
1. Parallel Post-Result DA Panel & Tunneling Brake: Spawn 2–3 PARALLEL ml-devils-advocate subagents (POST_RESULT_SKEPTIC mode: CONFOUNDER_AND_BASELINE + ASSUMPTION_AND_HINDSIGHT) on the raw audit report, error slices, and ledger to pinpoint WHICH exact atomic assumption (A_k) broke and mark it falsified. If consecutive_non_confirmed_same_basin_rounds >= 2 without confirmed support—or rescuing it requires >=2 special-case patches—RETIRE parent_basin into abandoned_basins AND its dead concept_primitive into abandoned_concept_primitives.
2. Parallel Concept-Space & Grey-Lit Frontier Swarm (3–5 ml-frontier-scout subagents IN ONE TURN): Strip the broken assumption and error-slice bottleneck into domain-neutral concept_primitive + target_assumption probes across Scout 1 (academic papers), Scout 2 (recent lab blogs, technical reports & system cards), Scout 3 (OpenReview critiques), Scout 4 (GitHub repos & benchmark issue trackers), and Scout 5 (FULL_TEXT_DIGEST_READER on top 2–3 hits). Save grey-lit into round_grey_lit.json and run `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md` (or `--mode scoop_check --since-year <YYYY-1>` when checking a consensus-refutation null).
3. Strictly Isolated Parallel Ideation (3–4 ml-basin-ideator subagents IN ONE TURN, zero sibling visibility):
   - Ideator 1: CONSENSUS_INVERSION_SYNTHESIS ONLY if TOST equivalence/non-superiority (`audit_results_log.py --expected-outcome equivalence|non_superiority --equivalence-margin <delta>`) cleanly refutes a major consensus (strictly once at consec == 2, consensus_refutation_pivot=true)
   - Ideator 2: ORTHOGONAL_BASIN_SYNTHESIS on an UNTOUCHED corpus-emergent basin (or freshly discovered lever from unanchored scouting if all Turn-1 basins are exhausted!) & new concept_primitive
   - Ideator 3: CROSS_DOMAIN_BRIDGE_SYNTHESIS importing a clean invariant from a seemingly unrelated domain (or honest ABSTAIN)
   - Ideator 4: MUNDANE_CONFOUNDER_DESIGNER building the sharpest matched-cost mundane baseline & negative control
   All proposals MUST evaluate on a DISJOINT fresh evaluation_split_id with crisp <=12-word distilled_title and 2–5 atomic first_principles_assumptions.
4. Draft next_round_spec.json conforming 1:1 to next-round-spec-schema.json and spawn a PARALLEL 2–3 single-mission ml-devils-advocate panel (PRE_RUN_RED_TEAM) on drafted next_round_spec.json + lit_round_check.json/md + hypothesis_ledger.md.
5. Spawn a PARALLEL 2-CHAIR UNANIMOUS ml-sac-reviewer panel (Chair A Novelty/Distillation + Chair B Rigor/Baselines/Splits) + 1–2 EXECUTION_GROUNDING_VERIFIER scouts for any new benchmark/repo, record devils_advocate_audit (round=[K+1], panel_size), sac_review_audit (round=[K+1], panel_size=2, unanimous_contender=true), and subagent_coverage_audit, validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

### Prompt B — Elevating a Confirmed Stage-A Win (`STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`) Toward Spotlight / Oral
```text
Round [K] produced STRONG SUPPORT (or STRONG_SUPPORT_EQUIVALENCE) passing exact Welch p < 0.05 (and Holm-Bonferroni p_adj_holm < 0.05 across all attempted arms), negative controls, completion parity, guardrails, and <=10% active + amortized spend parity.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Audited Round [K] report & raw error/edge-case slices: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. FIRST spawn 2–3 PARALLEL ml-devils-advocate subagents (POST_RESULT_SKEPTIC mode: CONFOUNDER_AND_BASELINE + ASSUMPTION_AND_HINDSIGHT—passing ONLY raw audit report, error slices, and ledger!) to expose which remaining untested_linchpin assumptions still cap this Stage-A win as a Poster, check if distilled_title overclaims, and prosecute up to 3 concrete confound/mirage risks.
2. Spawn 3–4 PARALLEL ml-frontier-scout subagents checking newest arXiv preprints, frontier lab technical reports/blogs, OpenReview threads, and GitHub baselines released since Turn 1 into round_queries.json + round_grey_lit.json, and run `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 6 --sort relevance --since-year <YYYY-1> --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md`.
3. Spawn 3–4 STRICTLY ISOLATED ml-basin-ideator subagents IN PARALLEL proposing:
   - Ideator 1 (STAGE_B_ELEVATION_SYNTHESIS, experiment_stage="stage_b" on DISJOINT Stage B splits—OMIT stale stage_b_spotlight_plan!): delete fragile_convention knobs so distilled_title compresses to <=12 plain words, bind target_assumption_ids to remaining untested_linchpin IDs across a 2nd pinned model family/scale/benchmark, and define one exact Failure-Boundary Prediction (TOST equivalence/non-superiority).
   - Ideator 2 (CROSS_DOMAIN_BRIDGE_SYNTHESIS): test whether the confirmed mechanism reveals a broader cross-domain isomorphism or exposes a benchmark-family flaw.
   - Ideator 3 (MUNDANE_CONFOUNDER_DESIGNER): strongest Stage-B matched-cost baseline & failure-boundary control.
4. Draft next_round_spec.json (observed_outcome="strong_support" or "strong_support_equivalence", consecutive_non_confirmed_same_basin_rounds=0), run a parallel 2–3 PRE_RUN_RED_TEAM DA panel + parallel 2-chair unanimous ml-sac-reviewer panel + 1–2 EXECUTION_GROUNDING_VERIFIER scouts for Stage-B splits/snapshots, record all audits + subagent_coverage_audit, validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

### Prompt C — Resolving `PARTIAL_OR_REGIME_SPECIFIC` or `GUARDRAIL_OR_COST_REGRESSION` Without Patchwork Drift
```text
Round [K] produced a MIXED outcome (PARTIAL_OR_REGIME_SPECIFIC across Holm-adjusted subgroups, OR GUARDRAIL_OR_COST_REGRESSION). Do NOT invent a hacky 3-condition patch to salvage a tiny niche.

Target track: [TARGET_TRACK]
Broad interest areas: [INTEREST_AREAS]
Persistent Hypothesis Ledger (with Remaining Budget & Used Splits): [PASTE_HYPOTHESIS_LEDGER]
Per-condition & per-subgroup audit + winning-vs-failing slice comparison: [PASTE_AUDIT_REPORT] | [PASTE_ERROR_SLICES]

Execute in order:
1. Tunneling Brake Check FIRST: Increment consecutive_non_confirmed_same_basin_rounds. If the streak is now >= 2, FORBID Track 1 in-basin redesign—retire parent_basin & dead concept_primitive immediately and execute Track 2!
2. Spawn 2–3 PARALLEL ml-devils-advocate subagents (POST_RESULT_SKEPTIC mode) on the raw audit & slices to identify the exact hidden assumption holding on the winning subgroup and breaking on the losing subgroup—testing whether the winning slice is an unimportant micro-corner (retire basin!) or exposes a clean first-principles regime-boundary / Pareto law.
3. Spawn 3–4 PARALLEL ml-frontier-scout subagents checking papers, blogs, lab reports, OpenReview critiques, and GitHub issue trackers for known subgroup/cost anomalies (`round_queries.json` + `round_grey_lit.json` via `lit_harvest.py search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md` if jumping).
4. Spawn 3–4 STRICTLY ISOLATED ml-basin-ideator subagents IN PARALLEL (disjoint fresh evaluation_split_id, <=12w distilled_title, atomic first_principles_assumptions, target_assumption_ids):
   - Track 1 (ONLY if streak < 2): Clean general regime-boundary law or simpler cost-matched redesign restoring <=10% spend & guardrail parity
   - Track 2 (Escape Hatch): Untouched corpus-emergent basin jump (or fresh unanchored lever) + cross-domain bridge turning the failing slice into an evaluation_expose or consensus_refutation
   - Mundane Designer: Sharpest matched-cost baseline & control
5. Draft next_round_spec.json, run a parallel 2–3 PRE_RUN_RED_TEAM DA panel + parallel 2-chair unanimous ml-sac-reviewer panel + live grounding verifier if new splits/repos added, record all audits + subagent_coverage_audit, validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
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
2. Diagnose Root Cause & Spawn 2–3 PARALLEL ml-devils-advocate subagents (POST_RESULT_SKEPTIC mode: CONFOUNDER_AND_BASELINE + RESOURCE_AND_STATS): Distinguish (a) survivorship bias (re-run `audit_results_log.py` with direction-appropriate `--fail-value`), (b) broken RNG / zero-variance seeds (`std=0`), (c) missing paired item-level CI (`--item-col`), (d) genuinely tiny effect size (< --min-effect) that will never clear Spotlight/Oral, vs. (e) clean signal lacking seed/item power. Also check GitHub repo/benchmark issue trackers via 1–2 ml-frontier-scout subagents for known harness/timeout bugs!
3. Kill-or-Fix Gate:
   - If intent-to-treat `--fail-value` flips negative, ANY DA finds a kill-shot, OR optimistic effect size is Poster-Ceiling/tiny -> KILL NOW, retire parent_basin & concept_primitive in hypothesis_ledger.md, and switch to Prompt A.
   - ONLY if streak < 2 AND fresh DA panel clears one clean bug/seed/paired-CI verification rerun within remaining budget -> draft next_round_spec.json on a DISJOINT evaluation_split_id, run a parallel 2-chair unanimous ml-sac-reviewer gate, record devils_advocate_audit, sac_review_audit (panel_size=2, unanimous_contender=true), and subagent_coverage_audit, validate with `validate_hypothesis_spec.py --input next_round_spec.json`, and update hypothesis_ledger.md.
```

---

## 4. Documented Local-Minimum & Statistical Failure Modes

- **Small-sample Welch `df` & winner's curse:** Using `z = 1.96` on `n = 3` seeds (`2 <= Welch df <= 4`, true `t_0.05` = `2.78–4.30`) or picking the best of `K` attempted arms without Holm-Bonferroni correction across ALL attempted arms (including `n=1`/crashed arms) inflates false positives to 30–90%.
- **Survivorship bias & guardrail pollution:** Silently dropping crashed/timed-out agent trajectories manufactures fake wins, while averaging `0.0` crash latencies fakes faster guardrails; always audit per-condition `completion_rate` on both baseline and treatment and score failures with `--fail-value`.
- **Error-slice data snooping:** Re-testing a Round `k+1` hypothesis on the same tasks whose errors inspired it guarantees overfitting; always enforce a disjoint `evaluation_split_id` not in `used_splits`.
- **Single-thread simulated diversity & context poisoning (`Sakana v1/v2`; `RE-Bench`):** 84% of *Restricted MLM* runs clung to Transformers, and 30-min context wipes beat 8h continuous threads—always fan out across strictly isolated parallel `ml-frontier-scout`, `ml-basin-ideator`, `ml-devils-advocate` panel, and unanimous `ml-sac-reviewer` chair subagents carrying only `hypothesis_ledger.md` and neutral raw artifact files.
