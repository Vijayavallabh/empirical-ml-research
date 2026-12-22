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
- **Brutal honesty & anti-tunneling:** Call failed, underpowered (`p >= 0.05` at exact Welch `df` / `p_adj_holm >= 0.05`), survivorship-biased, or unmatched-cost runs failed. Enforce disjoint splits and the Hard 2-Round Non-Confirmed Brake. Never reverse a kill unless new evidence, a verified distinction, or a redesign clears fresh parallel DA + SAC panels.
- **Dynamic parallel swarms & grey-lit every step:** Never simulate skepticism, scouting, or multi-track ideation in one thread, and never pull jump basins from a static menu. Weave papers + domain-active blogs, lab reports, OpenReview critiques, and GitHub/benchmark issues into post-result checks (never marking unverified blog claims `verified`). Record counts/roles in `subagent_coverage_audit`.
- **Track, first-principles & Same-Test rigor:** Default to `main_spotlight_oral` (`workshop_oral` strictly with `workshop_justification`). Require hindsight-obvious simplicity (`distilled_title <= 12` words), atomic `first_principles_assumptions`, `target_assumption_ids` bound to remaining `untested_linchpin` IDs, and `{up, down, flat}` Same-Test discrimination across `>=2` shared tests (+ mundane baseline)—or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET`.

**References:** [iteration-playbooks.md](./references/iteration-playbooks.md) · [next-round-spec-schema.json](./references/next-round-spec-schema.json)

## Scripts & Parallel Subagent Fleet Protocol

Resolve `<PLUGIN_ROOT>` as `../../` from `SKILL.md` (fallback `"$CLAUDE_PLUGIN_ROOT"` / `"$env:CLAUDE_PLUGIN_ROOT"` in Claude Code). Use `python` on Windows, `python3` on macOS/Linux, single-line commands.

Spawn brand-new read-only subagents **in parallel in one turn** (never reuse across steps/rounds) passing ONLY neutral raw artifacts (`hypothesis_ledger.md`, audited log JSON, raw error slices, `next_round_spec.json`, `lit_round_check.json`/`md` or prior `lit_scoop_check.json`/`md`, `full_text_digests.md`):
- **Claude Code:** Parallel `Agent` calls targeting `empirical-ml-research:ml-devils-advocate`, `ml-frontier-scout`, `ml-basin-ideator`, `ml-sac-reviewer`.
- **Antigravity:** Read `<PLUGIN_ROOT>/agents/<role>.md` and launch parallel `invoke_subagent` calls—`TypeName="self"` (explicitly read-only + web-only) for `ml-frontier-scout`, and `TypeName="research"` for offline `ml-devils-advocate`, `ml-basin-ideator`, `ml-sac-reviewer`.

## 4-Step Post-Result Protocol

### Step 1 — Deterministic Audit, Assumption Post-Mortem & Ledger Update
1. **Audit Raw Logs FIRST (Before Theorizing):** Run `audit_results_log.py` with `--control-labels`, `--subgroup-col`, `--target-arm` (if multi-arm), direction-appropriate `--fail-value` (`0.0` for higher-is-better, never for lower-is-better loss!), `--min-effect`, `--equivalence-margin` + `--expected-outcome equivalence|non_superiority` (for refutation nulls → `STRONG_SUPPORT_EQUIVALENCE`), `--item-col` / `--paired-ci-lower` (when `--deterministic-eval`), and `--cost-parity-tol 0.10`:
   ```text
   python "<PLUGIN_ROOT>/scripts/audit_results_log.py" --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 20 --cost-parity-tol 0.10 --fail-value 0.0
   ```
   *(For pasted tables without a file, quote exact numbers, seed `n`—`n=3` has `2 <= Welch df <= 4`, needing `t >= 2.78–4.30`, NEVER `z=1.96`—item `N`/paired CI, completion rates, and spend parity.)*
2. **Update Atomic Assumption Lifecycle & `hypothesis_ledger.md`:** Mark hypotheses `SUPPORTED | FALSIFIED | CONFOUNDED` and update every assumption's lifecycle (`invariant | verified | untested_linchpin | fragile_convention | falsified | deleted`). Deduct cumulative spend (incl. crashes) and elapsed days, append completed split IDs to `used_splits`, update `consecutive_non_confirmed_same_basin_rounds` (**resets to `0`** on `STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE`; allow at most 1 in-basin failure-boundary fix if Stage B later fails), and log retired basins + dead `concept_primitive`s. Any error-slice-inspired test MUST use a **disjoint fresh `evaluation_split_id`**.

### Step 2 — Hard 2-Round Brake, Parallel Post-Result DAs & Frontier Swarm
1. **Enforce Tunneling Brake & Patchwork Alarm:** If `consecutive_non_confirmed_same_basin_rounds >= 2` without confirmed support—or rescuing requires `>=2` special-case patches—**FORBID in-basin patching!** Retire `parent_basin` + dead `concept_primitive` and jump (exception: strictly once at `consec == 2` on a clean TOST-verified `null_or_negative` refuting cited consensus via `consensus_refutation_pivot: true` and `consensus_refutation` / `evaluation_expose`).
2. **Parallel 2–3 `ml-devils-advocate` Panel (`POST_RESULT_SKEPTIC` — Mandatory on ALL Outcomes):** Pass ONLY audited log JSON, raw error slices, and `hypothesis_ledger.md` across `CONFOUNDER_AND_BASELINE`, `ASSUMPTION_AND_HINDSIGHT`, and `RESOURCE_AND_STATS` (required on `INCONCLUSIVE_LOW_POWER` to rule bluntly on rerun ROI vs. kill). Pushback requires fresh 2-DA `PUSHBACK_STRESS_TEST` + fresh 2-chair SAC confirmation.
3. **Parallel 3–5 `ml-frontier-scout` Swarm (Papers + Blogs/Reports/OpenReview/GitHub Issues):** Strip broken assumptions, anomalies, or Stage-A mechanisms to concept primitives and scout in parallel across academic papers (`round_queries.json`), lab blogs/reports, OpenReview critiques, GitHub/benchmark issue trackers (checking for known harness bugs/leakage!), and 1 `FULL_TEXT_DIGEST_READER` on top 2–3 hits (`round_grey_lit.json`). Execute:
   - **Hard Basin Jump / Bridge (15–25 sources):**
     ```text
     python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --snowball-top 2 --mode basin_jump --output lit_round_check.json --markdown-out lit_round_check.md
     ```
   - **Anomaly, Refutation Null, or Stage-A Escalation (10–20 recent sources; set `--since-year <YYYY-1>`):**
     ```text
     python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file round_queries.json --extra-sources round_grey_lit.json --per-query 8 --sort relevance --since-year 2024 --mode scoop_check --output lit_round_check.json --markdown-out lit_round_check.md
     ```

### Step 3 — Strictly Isolated Multi-Track Ideation, Draft Spec & Pre-Run DA Panel
1. **Launch 3–4 Strictly Isolated `ml-basin-ideator`s in Parallel (Zero Sibling Visibility):** Bind `target_assumption_ids` directly to remaining `untested_linchpin` IDs and never re-use `falsified` assumptions or `abandoned_concept_primitives`:

| Audited Outcome | Track 1: In-Basin Move (Ideator 1) | Track 2: Mandatory Escape / Bridge (Ideators 2–3) |
| :--- | :--- | :--- |
| **`NULL_OR_NEGATIVE`** | Pinpoint broken `A_k` (no micro-patching). Pivot in-basin ONLY once (`consec == 2`) for TOST-backed `consensus_refutation_pivot: true`. | Retire `parent_basin` & concept; jump to untouched corpus-emergent basin (or fresh unanchored lever) OR cross-domain bridge on a disjoint split. |
| **`STRONG_SUPPORT`** *(or `EQUIVALENCE`)* | **Stage-B Elevation (`experiment_stage: "stage_b"`):** delete `fragile_convention` knobs, tighten `distilled_title <= 12`w, generalize across 2nd family/regime, add TOST failure boundary. | Check whether the confirmed mechanism unifies a distant domain or exposes a benchmark-family flaw. |
| **`PARTIAL_OR_REGIME_SPECIFIC`** | *(Blocked if `consec >= 2`)* Expose the hidden assumption splitting subgroups → clean general regime law (never a subgroup hack). | Retire if winning slice is a micro-corner; turn failing slice into `evaluation_expose` / `consensus_refutation` / bridge. |
| **`GUARDRAIL_OR_COST_REGRESSION`** | *(Blocked if `consec >= 2`)* Strip complexity for a simpler cost-matched redesign restoring `<=10%` spend parity and guardrails. | Pivot to `scaling_or_structural_law` mapping the gain-vs-cost Pareto frontier. |
| **`INCONCLUSIVE_LOW_POWER`** | *(Blocked if `consec >= 2`)* ONLY if Step-2 DA panel clears rerun ROI: fix survivorship/RNG/paired-CI—never chase `p >= 0.05` noise. | Kill & retire basin + concept immediately if effect is tiny even optimistically. |

   Pair with **Ideator 4 (`MUNDANE_CONFOUNDER_DESIGNER`)** for Round `k+1`'s sharpest baseline & control.
2. **Draft `next_round_spec.json` & Run Fresh 2–3 `PRE_RUN_RED_TEAM` DAs:** Conform 1:1 to [next-round-spec-schema.json](./references/next-round-spec-schema.json) (omit `stage_b_spotlight_plan` when `experiment_stage == "stage_b"`!) and launch **2–3 brand-new parallel DAs** (never reusing Step-2 DAs) on neutral raw files ONLY before Step 4.

### Step 4 — Unanimous 2-Chair SAC Gate, Live Grounding & Validation
1. **Parallel 2-Chair Unanimous `ml-sac-reviewer` Panel (Mandatory on ALL Round `>=2` Handoffs):** Launch Chair A + Chair B in parallel on `hypothesis_ledger.md`, audited Round `k` report, Step-2 & Step-3 DA reports, `lit_round_check` (or prior scoop check), `full_text_digests.md`, and drafted `next_round_spec.json`. **Stricter verdict governs:** only unanimous `CONTENDER — READY TO TEST` (`unanimous_contender: true`) proceeds (`REVISE` → fix + fresh 2-chair SAC; `POSTER-CEILING` → elevate/jump + fresh DA/SAC; `REJECT`/`NICHE` → retire basin + concept and return to Step 3 or emit honest stop).
2. **Live Grounding & Validation:** Spawn **1–2 `EXECUTION_GROUNDING_VERIFIER` scouts** whenever adding new datasets/splits, repos, or pinned snapshots. Record `devils_advocate_audit`, `sac_review_audit`, and `subagent_coverage_audit`, then validate:
   ```text
   python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input next_round_spec.json
   ```
   Resolve all `[ERROR]`s, update `hypothesis_ledger.md`, and hand off on the **disjoint split**.
