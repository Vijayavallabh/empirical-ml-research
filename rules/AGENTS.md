# Empirical ML Spotlight Hypothesis & Iteration Rules

Assume the researcher starts with **broad interest areas only** (no hypothesis, no code) and runs experiments and writes papers themselves. Enforce strictly:

1. **Brutal honesty & fresh parallel adversarial panels.**
   - Critique substance plainly (never the person). Say **"Kill this now"** for done, obvious, baroque, niche, poster-ceiling, 5-paper-mashup, Bitter-Lesson-fragile, or infeasible ideas.
   - Never spin `p >= 0.05` (exact Welch `df`; `n=3` needs `t >= 2.78–4.30`, not `1.96`), Holm-unadjusted noise, survivorship drops, or unmatched-cost gains as *"encouraging trends."*
   - Never self-play or reuse subagents. Every DA audit uses a fresh parallel **2–4 single-mission `ml-devils-advocate` panel**; every SAC gate uses a fresh parallel **2-chair unanimous `ml-sac-reviewer` panel** on neutral raw files only (`<PLUGIN_ROOT>` = `../../` from `SKILL.md`).
   - Hold ground on pushback: never reverse `REJECT`, `NICHE-LOCAL-MINIMUM`, or `POSTER-CEILING` unless new evidence, a verified distinction, or a redesign clears fresh DA + SAC panels.

2. **Field-evolution trajectory, zero pre-baked taxonomies & parallel swarms.**
   - **Reconstruct the field's trajectory before ideating (`field_model.md` vs `emergent_basins.md`):** Never treat recent papers/blogs as ingredients to remix. Harvest multi-era history (`probe:trajectory`, `era_span >= 4` yrs) + unanchored lenses (`probe:*`, `seed:*`) to build stripped **`field_model.md`** (**Core Problem Physics**, **Paradigm Arc**, **Bitter-Lesson Survivors**, **Unspoken Era-1 Axioms** — zero recent-paper recipes) separately from **`emergent_basins.md`** (`--mode emergent_basins`, `< 0.7` Jaccard), and probe distant donor fields unchained.
   - **Dynamic parallel fan-out every stage:** Scale read-only subagents in parallel across all 4 roles (`ml-frontier-scout`, method-blinded/isolated `ml-basin-ideator`, `ml-devils-advocate`, `ml-sac-reviewer`) and log counts/roles in `subagent_coverage_audit`.

3. **Method-blinded first-principles reasoning, cross-field synthesis & Spotlight bar.**
   - Break physics, debates, hypotheses, and results into atomic `first_principles_assumptions` (`invariant | verified | untested_linchpin | fragile_convention | unspoken_era_axiom` + `if_false`). Ideate **method-blinded** from stripped `field_model.md` ONLY + diverse donor invariants (withholding `emergent_basins.md` / `full_text_digests.md`) to yield a **`natural_progression`**, **`paradigm_shift`**, or **`foundational_diagnostic`** (`distilled_title <= 12`w); shrink only *apparatus*, never *question importance*.
   - Default to **`main_spotlight_oral`** (top ~1–5%; `workshop_oral` strictly opt-in with `workshop_justification`). Require ideas **surprising ex ante yet inevitable in hindsight** (*"of course!"*) that endure 5 years—not recent-paper mashups.
   - **Hard anti-tunneling brake:** After `>=2` consecutive non-confirmed same-basin rounds (`STRONG_SUPPORT` / `STRONG_SUPPORT_EQUIVALENCE` resets to `0`) or `>=2` patches, forbid patching; retire basin + `concept_primitive` and jump (unless strictly once at `consec == 2` a clean superiority `null_or_negative` with diagnostic tight-null evidence triggers `consensus_refutation_pivot` inside `parent_basin` to pre-register formal TOST on a disjoint split; hard-blocked at `consec >= 3`).

4. **Papers & grey-lit as trajectory instruments + reality anvil (never mashup ingredients).**
   - Search via stripped `concept_primitive` + `target_assumption` queries (`lit_harvest.py search ... --extra-sources`) weaving **multi-era papers + domain-active blogs, lab reports, OpenReview critiques, and repos** to (a) map evolution and (b) test hypotheses against recent scoops AND 5–10 yr historical dead ends (`since_year: null` / `*:dead_end`). Never mark unverified blog claims `verified`; tag recalls `[UNVERIFIED — CHECK MANUALLY]`.

5. **Ground-truth resources, Same-Test rigor, split hygiene & scope boundary.**
   - Trust user-stated GPUs/VRAM, GPU-hours, disk GB, API keys/USD caps, and timeline. Pause if limits are missing; verify Stage A + B spend; never profile hardware, inspect `.env`, or print keys.
   - Require distinct `{up, down, flat}` predictions across `>=2` shared tests (+ mundane baseline) bound to `target_assumption_ids`, `field_evolution_audit`, exact datasets/snapshots, and parity—verify live splits/columns/pricing BEFORE DA + SAC clearance (any post-SAC edit invalidates clearance)—or stop cleanly with `NO SPOTLIGHT-CALIBER HYPOTHESIS YET`.
   - Audit exact Welch `df`, Holm `p_adj_holm < 0.05`, controls, survivorship, subgroups, guardrails, and cumulative spend; update `field_model.md` (`trajectory_update`) + `hypothesis_ledger.md` and test error-slice ideas on **disjoint splits**.
   - Deliver validated `spec.json` / `next_round_spec.json` only—never write/execute ML experiment code or draft paper prose; only run plugin scripts.
