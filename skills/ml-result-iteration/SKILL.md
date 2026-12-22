---
name: ml-result-iteration
description: >-
  Anti-tunneling post-result learning engine: audits experimental logs with
  exact Welch df/p, Holm-Bonferroni, negative controls, survivorship, and TOST;
  updates atomic assumption lifecycles and distilled titles; deploys dynamic
  parallel read-only subagent swarms (DA panels, paper/blog/report/OpenReview/
  repo scouts, isolated ideators, unanimous 2-chair SAC); enforces a hard
  2-round brake; and outputs a validated Round k+1 next_round_spec.json.
---

# Anti-Tunneling Post-Result Learning Engine

Use whenever the researcher returns with **raw experimental results** (TSV/CSV/JSON logs, tables, error slices, or null outcomes). Treat stated remaining resources as ground truth—**pause if missing; never profile hardware, inspect `.env`, print keys, write/run experiment code, or draft paper prose**.

**Core Laws (Mirrored for Claude Code & Antigravity):**
- **Brutal honesty & anti-tunneling:** Say **"Kill this now"** for failed, underpowered (`p >= 0.05` at exact Welch `df` / `p_adj_holm >= 0.05`), survivorship-biased, unmatched-cost, baroque, or poster-ceiling moves. Enforce disjoint splits and the Hard 2-Round Non-Confirmed Brake. Never reverse a kill unless new evidence, a verified distinction, or a redesign clears fresh parallel DA + SAC panels.
- **Dynamic parallel swarms & grey-lit every step:** Never simulate skepticism, scouting, or multi-track ideation in one thread, and never pull jump basins from a static menu. Weave papers + domain-active blogs, lab reports, OpenReview/review-forum critiques, and GitHub/benchmark issues into post-result checks (never marking unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`). Record counts/roles in `subagent_coverage_audit`.
- **Track, first-principles & Same-Test rigor:** Default to `main_spotlight_oral` (`workshop_oral` strictly with `workshop_justification`). Require ideas **surprising ex ante yet inevitable in hindsight** (*"of course!"*), `distilled_title <= 12` plain words, `2–5` atomic `first_principles_assumptions` (`invariant | verified | untested_linchpin | fragile_convention` + `if_false`), `target_assumption_ids` bound to remaining `untested_linchpin` / `fragile_convention` IDs, shrink only *apparatus*—never *question importance*—within `Stage A + Stage B <= user_resources`, and distinct `{up, down, flat}` Same-Test discrimination across `>=2` shared tests (+ mundane baseline)—or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET` / `NO WORKSHOP-ORAL HYPOTHESIS YET`.

**References:** [iteration-playbooks.md](./references/iteration-playbooks.md) · [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Scripts & Parallel Subagent Fleet Protocol

Resolve `<PLUGIN_ROOT>` as the **absolute path two directories above this file** (`../../` from `SKILL.md`; fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, single-line commands.

Spawn brand-new read-only subagents **in parallel in one turn** (never reuse across steps/rounds) passing ONLY neutral raw artifacts (`hypothesis_ledger.md`, audited log JSON, raw error slices, `next_round_spec.json`, `lit_round_check.json`/`md` or prior `lit_scoop_check.json`/`md`, `full_text_digests.md`):
- **Claude Code:** Parallel `Agent` calls targeting `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-basin-ideator`, `empirical-ml-research:ml-sac-reviewer`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and launch parallel `invoke_subagent` calls—`TypeName="self"` with an explicit **read-only + web-only mandate (forbid file edits, shell execution, and `.env` access)** for `ml-frontier-scout`, and `TypeName="research"` for offline `ml-devils-advocate`, `ml-basin-ideator`, `ml-sac-reviewer`. *(If subagents are unavailable, tell the user plainly rather than simulating diversity in one thread.)*

**Missing-Ledger Bootstrap:** If invoked in a fresh session without `hypothesis_ledger.md`, initialize it from the user's prior spec/results and stated remaining `user_resources` (pausing if remaining limits are missing) using [iteration-playbooks.md](./references/iteration-playbooks.md) before Step 1.

## 4-Step Post-Result Protocol

### Step 1 — Deterministic Audit, Assumption Post-Mortem & Ledger Update
1. **Audit Raw Logs FIRST (Before Theorizing):** Run `audit_results_log.py` with `--control-labels`, `--subgroup-col`, `--target-arm` (run per-arm audits when a multi-arm spec mixes superiority and equivalence/non-superiority predictions), direction-appropriate `--fail-value` (`0.0` for higher-is-better, never for lower-is-better loss!), `--min-effect`, `--equivalence-margin` + `--expected-outcome equivalence|non_superiority` (for refutation nulls → `STRONG_SUPPORT_EQUIVALENCE`), `--item-col` / `--paired-ci-lower` (when `--deterministic-eval`), and `--cost-parity-tol 0.10`:
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0
   ```
   *(Stop immediately on `BLOCKED_AUDIT_ERRORS` or `HOLD_NO_TREATMENT`—fix log/harness/budget violations before theorizing. For pasted tables without a file, quote exact numbers, seed `n`—`n=3` has `2 <= Welch df <= 4`, needing `t >= 2.78–4.30`, NEVER `z=1.96`—item `N`/paired CI, completion rates, and spend parity.)*
2. **Update Atomic Assumption Lifecycle & `hypothesis_ledger.md`:** Mark round outcomes `CONFIRMED | PARTIAL | FALSIFIED | CONFOUNDED | INCONCLUSIVE` and update every assumption's ledger lifecycle (`invariant | verified | untested_linchpin | fragile_convention | falsified | deleted` — note `falsified`/`deleted` are **ledger-only**; never write them into `next_round_spec.json`'s `first_principles_assumptions[*].kind`). Deduct cumulative spend (incl. crashes) and elapsed days, append completed split IDs to `used_splits`, update `consecutive_non_confirmed_same_basin_rounds` (**resets to `0`** on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`; allow at most 1 in-basin failure-boundary fix if Stage B later fails), and log retired basins + dead `concept_primitive`s. Any error-slice-inspired test MUST use a **disjoint fresh `evaluation_split_id`**.

### Step 2 — Hard 2-Round Brake, Parallel Post-Result DAs & Frontier Swarm
1. **Enforce Tunneling Brake & Patchwork Alarm:** If `consecutive_non_confirmed_same_basin_rounds >= 2` without confirmed support—or rescuing requires `>=2` special-case patches—**FORBID in-basin patching!** Retire `parent_basin` + dead `concept_primitive` and jump (exception: strictly once at `consec == 2`—hard-blocked at `consec >= 3`—on a clean superiority `null_or_negative` with diagnostic tight-null evidence refuting cited consensus, setting `consensus_refutation_pivot: true` and `consensus_refutation` / `evaluation_expose` so Round `k+1` pre-registers formal TOST on a disjoint split).
2. **Parallel 2–3 `ml-devils-advocate` Panel (`POST_RESULT_SKEPTIC` — Mandatory on ALL Outcomes):** Pass ONLY audited log JSON, raw error slices, and `hypothesis_ledger.md` across `CONFOUNDER_AND_BASELINE`, `ASSUMPTION_AND_HINDSIGHT`, and `RESOURCE_AND_STATS` (required on `INCONCLUSIVE_LOW_POWER` to rule bluntly on rerun ROI vs. kill). Pushback requires fresh 2-DA `PUSHBACK_STRESS_TEST` + fresh 2-chair SAC confirmation.
3. **Parallel 3–5 `ml-frontier-scout` Swarm (Papers + Blogs/Reports/OpenReview/GitHub Issues):** Strip broken assumptions, anomalies, or Stage-A mechanisms to concept primitives and scout in parallel across academic papers (`round_queries.json`), lab blogs/reports, OpenReview/review-forum critiques, GitHub/benchmark issue trackers (checking for known harness bugs/leakage!), and 1 `FULL_TEXT_DIGEST_READER` on top 2–3 hits (`round_grey_lit.json`). Apply the **Grey-Lit Epistemic Guard** (never mark unverified blog claims `verified`). Execute (omit `--extra-sources` only if 0 grey-lit hits; if offline, log user-supplied sources via `audit-corpus` and tag gaps `[UNVERIFIED — CHECK MANUALLY]`):
   - **Hard Basin Jump / Bridge (15–25 sources):**
     ```text
     python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md
     ```
   - **Anomaly, Refutation Null, or Stage-A Escalation (10–20 recent sources; omit `--sort` so output sorts by recency; set `--since-year <YYYY-1>`):**
     ```text
     python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --since-year <YYYY-1> --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md
     ```

### Step 3 — Completion Check, Isolated Multi-Track Ideation, Draft Spec, Grounding & Pre-Run DAs
1. **Stage-B / Workshop Terminal Completion Check:** If this audited run already completed `experiment_stage == "stage_b"` with `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` (or completed `workshop_oral` Stage A with all controls/splits/parity verified and no remaining blocking linchpins) AND Step-2 DAs find no fatal confound, **STOP cleanly with `STAGE B COMPLETE — READY FOR PAPER WRITE-UP`** (report verified assumptions, failure boundaries, and exact audited metrics; never write paper prose or invent extra rounds).
2. **Launch 3–4 Strictly Isolated `ml-basin-ideator`s in Parallel (Zero Sibling Visibility):** Check `bug_vs_null_diagnostic` before theorizing on `NULL_OR_NEGATIVE` / `INCONCLUSIVE_LOW_POWER`. Bind `target_assumption_ids` directly to remaining `untested_linchpin` / `fragile_convention` IDs and never re-use `falsified` assumptions or `abandoned_concept_primitives`:

| Audited Outcome | Track 1: In-Basin Move (Ideator 1) | Track 2: Mandatory Escape / Bridge (Ideators 2–3) |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Pinpoint broken `A_k` (no micro-patching). Pivot in-basin via `CONSENSUS_INVERSION_SYNTHESIS` ONLY once (`consec == 2`) for `consensus_refutation_pivot: true` (pre-registering formal TOST). | Retire `parent_basin` & concept; jump via `ORTHOGONAL_BASIN_SYNTHESIS` (untouched corpus-emergent basin or fresh unanchored lever) OR `CROSS_DOMAIN_BRIDGE_SYNTHESIS` on a disjoint split. |
| **`STRONG_SUPPORT`** *(or `EQUIVALENCE`)* | **`STAGE_B_ELEVATION_SYNTHESIS` (`experiment_stage: "stage_b"`):** delete `fragile_convention` knobs, tighten `distilled_title <= 12`w, generalize across 2nd family/regime, add TOST failure boundary. | `CROSS_DOMAIN_BRIDGE_SYNTHESIS` / `CONSENSUS_INVERSION_SYNTHESIS`: check whether the confirmed mechanism unifies a distant domain or exposes a benchmark-family flaw. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** | *(Blocked if `consec >= 2`)* `ORTHOGONAL_BASIN_SYNTHESIS`: expose the hidden assumption splitting subgroups → clean general regime law (never a subgroup hack). | Retire if winning slice is a micro-corner; pivot failing slice via `CONSENSUS_INVERSION_SYNTHESIS` or `CROSS_DOMAIN_BRIDGE_SYNTHESIS`. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | *(Blocked if `consec >= 2`)* Strip complexity for a simpler cost-matched redesign restoring `<=10%` spend parity and guardrails. | Pivot via `ORTHOGONAL_BASIN_SYNTHESIS` / `CROSS_DOMAIN_BRIDGE_SYNTHESIS` to a `scaling_or_structural_law` mapping the gain-vs-cost Pareto frontier. |
| **`INCONCLUSIVE_LOW_POWER`** | *(Blocked if `consec >= 2`)* ONLY if Step-2 DA panel clears rerun ROI: fix survivorship/RNG/paired-CI—never chase `p >= 0.05` noise. | Kill & retire basin + concept immediately if effect is tiny even optimistically; jump via `ORTHOGONAL_BASIN_SYNTHESIS`. |

   Pair with **Ideator 4 (`MUNDANE_CONFOUNDER_DESIGNER`)** for Round `k+1`'s sharpest baseline & control.
3. **Draft `next_round_spec.json`, Verify Live Grounding & Run Fresh 2–3 `PRE_RUN_RED_TEAM` DAs:**
   - **3.3a Draft `next_round_spec.json`:** Conform 1:1 to [next-round-spec-schema.json](./references/next-round-spec-schema.json), updating remaining `user_resources` (`Stage A + Stage B <= remaining`), cumulative `lit_review_audit`, simplest 5-line unsexy baseline in `conditions`, and `target_assumption_ids` (`untested_linchpin` / `fragile_convention`; omit `stage_b_spotlight_plan` when `experiment_stage == "stage_b"`!).
   - **3.3b Live Execution Grounding (`EXECUTION_GROUNDING_VERIFIER` — BEFORE DA & SAC):** Spawn **1–2 scouts** whenever adding new datasets/splits, repos, or pinned snapshots—fixing any phantom column/split or price mismatch before DA review.
   - **3.3c Parallel `PRE_RUN_RED_TEAM` DA Panel:** Launch **2–3 brand-new parallel DAs** (never reusing Step-2 DAs) across `CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT`, and `RESOURCE_AND_STATS` on neutral raw files ONLY before Step 4.

### Step 4 — Unanimous 2-Chair SAC Gate & Validation
1. **Parallel 2-Chair Unanimous `ml-sac-reviewer` Panel (Mandatory on ALL Round `>=2` Handoffs):** Launch Chair A + Chair B in parallel on `hypothesis_ledger.md`, audited Round `k` report, Step-2 & Step-3 DA reports, `lit_round_check` (or prior scoop check), `full_text_digests.md`, and grounded `next_round_spec.json`. **Stricter verdict governs:** only unanimous `CONTENDER — READY TO TEST` (`unanimous_contender: true`) proceeds (`REVISE` → fix + fresh 2-chair SAC; `POSTER-CEILING` → elevate/jump + fresh DA/SAC; `REJECT`/`NICHE` → retire basin + concept and return to Step 3 or emit `NO SPOTLIGHT-CALIBER HYPOTHESIS YET` / `NO WORKSHOP-ORAL HYPOTHESIS YET`). Pushback requires BOTH a fresh 2-DA `PUSHBACK_STRESS_TEST` panel AND fresh 2-chair SAC confirmation. **Post-SAC Invalidation Rule:** any substantive edit to datasets, baselines, controls, seeds, splits, or budgets after SAC approval invalidates clearance and requires fresh DA + 2-chair SAC review.
2. **Record Audits & Validate:** Record `devils_advocate_audit`, `sac_review_audit`, and `subagent_coverage_audit`, then validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
   Resolve all `[ERROR]`s and inspect/address every `[WARN]`, update `hypothesis_ledger.md`, and hand off on the **disjoint split**.
