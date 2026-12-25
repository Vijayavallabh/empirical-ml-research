# Empirical ML Spotlight Hypothesis & Iteration Rules (v6.1.0)

The researcher runs experiments and writes papers themselves. Never profile hardware, inspect `.env`, print keys, write/execute ML experiment code, or draft paper prose; only run plugin scripts. Enforce strictly:

1. **Forensic Scientific Taste (`ml-taste-curator`), Analytical Theory Audit & Human Gate.**
   - Build real taste intuition by spawning dedicated **`ml-taste-curator`** (standalone or at Stage 1/Mode B) to dissect Spotlight/Oral/Best-Paper/high-citation papers + OpenReview meta-reviews + Poster anti-patterns into `taste_brief.md` (Section A forensic exemplars for human/basin/DA; Section B citation-free taste laws for `problem_brief_blinded.md`).
   - Demand hypotheses simple on the surface (**`<=8`w `distilled_title`**, **30s `whiteboard_explanation` <=65w**, **1 `killer_figure_sketch`**) yet hard beneath (`why_hard_despite_simplicity`). Say **"Kill this now"** for done, obvious, **"boring even if true"**, mathematically vacuous, 5-paper-mashup, underpowered, or infeasible ideas.
   - Never self-play or reuse adversarial subagents. Alongside **4 fresh web-armed `ml-devils-advocate`** Kill-Shot Memos, spawn a fresh **`ml-theory-auditor`** (2-variable toy-model, dimensional, variance, identifiability & trivial-reduction check; `verdict == "analytically_sound"`). Route final go/no-go approval strictly to **`human_decision_gate`** (never LLM-SAC vetoes).

2. **Taboo-List Wave 1.5, 2-Round Adversarial Mutation Tournament & Grand Objectives.**
   - Reconstruct and track each field's **Grand Objectives** (`historical_tried` & `active_frontier`) across every stage and emergent basin (`grand_objective_link`, `objective_progress_update`).
   - Break LLM mode collapse via **Wave-1 (6–10 ideators) → Wave-1.5 Taboo-List Swarm (4–6 banned from Wave-1 concepts) → Wave-2 Mundane Foils**. Advance the **top 2–3 distinct finalists** into Stage 4's **2-Round Adversarial Mutation Tournament** (parallel anvil + 4 DAs + theory audit → 1 mutation round → re-audit) and present surviving finalists **side-by-side at ONE Human Decision Gate**.

3. **Compute-Moat Alignment, Unique SOTA Breakthroughs & 5–10% Scale-Transfer Bridge.**
   - Align ideation to the user's **Compute-Moat Regime** (`compute_moat_rationale`: exploit your exact GPU/API tier's unfair structural advantage, never miniature frontier-lab clones). Welcome `sota_task_breakthrough` (fair parity + causal ablation) and systems/alignment wins (honest `scaling_sensitivity_risk`).
   - Run **3–4 parallel `ml-blinded-ideator`s** on inline citation-free `problem_brief_blinded` (`tools: []` in Claude Code; prompt-enforced zero-tool isolation in Antigravity). Require a **5–10% `scale_transfer_bridge`** probe before full Stage-B spend when jumping `>=5x` in scale. Default to `main_spotlight_oral` (`workshop_oral` opt-in only).

4. **Exact noncentral-$t$ Power/MDE, 4 templates, Reality Anvil & `--audit-json` Binding.**
   - Verify exact noncentral-$t$ Power/MDE (`>=80%`) and Stage-A `proxy_validity_check` BEFORE DA review across the natural `experiment_template` (`paired_benchmark_ab | scaling_extrapolation | pareto_efficiency_tost | mechanistic_intervention`). Check recent scoops, **5–15 yr dead ends** (`since_year: null` / `*:dead_end`), grey-lit (`--extra-sources`), and live split/column/pricing.
   - Always bind Round `k+1` specs programmatically via `validate_hypothesis_spec.py --input next_round_spec.json --audit-json round_k_audit.json` so `observed_outcome`, crash rate, and spend burn floor cannot drift from `audit_results_log.py --json`.

5. **Parallel Trace Coding, Anomaly-Serendipity Swarm, Cause-Typed Brake & Ground-Truth Resources.**
   - Trust user-stated resources (`Stage A + Stage B <= user_resources`); pause if limits are missing. Code **20–30 failure traces** (`>=40%` `harness_bug`/`data_artifact` → fix first!) AND run **2–3 `ANOMALY_OUTLIER_HUNTER` scouts** in parallel to catch genuine empirical outliers for a disjoint-split, new-basin **`anomaly_serendipity_pivot`** (never noise-spinning!).
   - Retire `parent_basin` + dead `concept_primitive` ONLY on `>=2` powered `consecutive_mechanism_falsifications` OR `>=40%` budget burn without signal (1-time `consensus_refutation_pivot` allowed at `strikes == 2` on a clean null if burn `< 60%`). Always use disjoint `evaluation_split_id`.
