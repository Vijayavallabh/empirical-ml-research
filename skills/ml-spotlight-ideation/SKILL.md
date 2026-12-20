---
name: ml-spotlight-ideation
description: >-
  Guides empirical ML and AI-agent researchers through a 6-turn workflow to
  synthesize, stress-test, and pre-register NeurIPS/ICLR/ICML Main-Track
  Spotlight/Oral hypotheses (or explicit Workshop Oral hypotheses strictly for
  workshop submissions), dynamically constrained by verified compute, disk
  space, and API keys/budgets. Do not use for pure math proofs.
---

# Spotlight & Oral Empirical Hypothesis Ideation

Run this 6-turn workflow interactively to generate hypotheses capable of competing for **NeurIPS/ICLR/ICML Main-Track Spotlight or Oral** (default `main_spotlight_oral`)—or **Workshop Oral** (`workshop_oral`) **only** when the user explicitly targets a workshop—while strictly respecting verified GPU/VRAM, disk space, and API/agent budgets.

- **Empirical evidence & NeurIPS/ICLR/ICML Oral criteria:** [source-evidence.md](./references/source-evidence.md)
- **JSON schema for deterministic validation:** [spec-schema.json](./references/spec-schema.json)
- **Standalone copy-paste prompts:** [prompt-templates.md](./references/prompt-templates.md)

## Entry-Point Router

Route directly to the turn matching what the user already has:

| What the user already has | Start at |
| :--- | :--- |
| No verified GPU / disk / API profile yet | Run **`ml-resource-profiler`** first (`resource_profile.json`) |
| Resource profile + topic/seed papers | **Turn 1** (Scope, Track & Resource Lock) |
| Confirmed constraints/track; needs high-impact gap | **Turn 2** (Field-Leverage Gap Mining) |
| Verified high-leverage gap; needs hypotheses | **Turn 3** (Competing Spotlight Hypotheses + Same-Test Matrix) |
| Weak, homogeneous, or **Poster-Ceiling** batch | **Turn 4** (Weak-Batch & Poster-Ceiling Elevation/Recovery) |
| 1–3 candidate hypotheses + closest prior papers | **Turn 5** (Senior Area Chair Kill-Gate) |
| Surviving hypothesis ready for experiment plan | **Turn 6** (Stage A Kill Test + Stage B Escalation Ladder) |

## Interactive 6-Turn Procedure

Execute **one turn at a time**, pause for user verification, and enforce `rules/AGENTS.md` strictly.

### Turn 1 — Scope, Track & Resource Lock
Require (or flag missing): `target_track` (`main_spotlight_oral` default; `workshop_oral` *only* if explicitly requested), `resource_profile.json` (GPUs/VRAM, GPU-hours, 75% free disk GB, API keys & USD cap, timeline), `research_question`, `seed_papers` (warn if abstract-only), `preliminary_observations`, and `available_datasets` (exact splits & columns).
Output **only**:
1. 3–4 sentence empirical goal preserving target track and all hardware/disk/API constraints.
2. `[PASTED]` Evidence vs. Outside Assumptions table.
3. Explicit **Resource & Track Boundaries** (which Spotlight/Oral archetypes fit vs. what is forbidden by VRAM, disk GB, or API budget).
4. Top 3–5 missing high-leverage facts/tables that would change the direction. Stop and wait.

### Turn 2 — Field-Leverage Gap & Anomaly Mining
Identify 3–5 candidate gaps anchored to exact pasted tables, quotes, contradictions, or pilot error slices (else label `"NOT DOCUMENTED IN INPUTS"`).
- Tag each gap: `[Consensus contradiction | Unexplained failure mode | Untested foundational assumption | Confounded benchmark/metric | Resource-to-performance bottleneck]`.
- **Spotlight Filter:** For each gap, state *what widely accepted belief, baseline, or practitioner workflow would change* if resolved. Reject `"combine X + Y"` or narrow incremental gaps immediately.
- Give 5 concrete arXiv/Semantic Scholar queries (including cross-subfield terminology) to verify the gap is still open.

### Turn 3 — Competing Spotlight-Caliber Hypotheses (Before Ranking)
Generate 4 genuinely competing mechanistic explanations (`H1`–`H4`) for the verified gap, including **at least one mundane/confounder baseline** (`is_mundane_baseline: true`, e.g., LR/tuning mismatch, prompt/token asymmetry, data leakage, evaluation artifact).
For each non-mundane hypothesis, specify:
1. **Archetype** (`consensus_refutation | minimal_mechanism | scaling_or_structural_law | evaluation_expose | cross_paradigm_unification | agentic_systems_principle`) matching `resource_profile.json`.
2. **1-Sentence SAC Significance Pitch:** Plain, jargon-free statement of why an SAC outside the immediate sub-niche would champion this for Spotlight/Oral (or Workshop Oral for workshop track).
3. **Mechanistic Explanation** (1–2 plain sentences; zero metaphor-salad buzzwords).
4. **Resource Footprint Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb` (weights + data + checkpoints), `api_cost_usd`, and `required_apis`.
5. **Same-Test Prediction Matrix:** Directional predictions (`up | down | flat`) for every hypothesis on the **exact same 2–3 shared diagnostic tests**. Merge or replace any pair with identical rows. Do not rank yet.

### Turn 4 — Weak-Batch & Poster-Ceiling Recovery
Never ask for "more creative" or "unhinged" ideas. Recommend a **fresh session** carrying only verified facts, `resource_profile.json`, and the weak/poster-ceiling batch:
1. Diagnose **both** shared unstated assumptions AND why the batch hits a **Poster-Ceiling** (e.g., narrow single-dataset gain, incremental X+Y stacking, unfalsifiable claim, or oversized resource demand).
2. Execute two structural pivots:
   - **Pivot A (Negate a shared assumption / Invert consensus):** Drop the field's default assumption and derive 2 hypotheses that only hold if it is false.
   - **Pivot B (Archetype / Anomaly Shift):** Switch to a higher-leverage archetype feasible within the exact `(compute, disk, API)` tier (e.g., turning a weak method tweak into a sharp `consensus_refutation`, `evaluation_expose`, or `scaling_or_structural_law` anchored on mispredicted examples).
3. Verify new candidates predict distinct outcomes in the Same-Test Prediction Matrix and fit `resource_profile.json`.
4. **Honesty Gate:** If nothing clears the bar, output `"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"` (or `"NO WORKSHOP-ORAL HYPOTHESIS YET"` for workshop track) and specify the single cheapest 1-day diagnostic or full-text table needed next. Never silently downgrade a main-track goal to a workshop.

### Turn 5 — Senior Area Chair (SAC) Kill-Gate
Stress-test top 1–3 survivors via **`ml-sac-reviewer`** (read-only fresh context) or its 8-point rubric:
1. One-by-one prior-work overlap against pasted papers (tag recalled work `[UNVERIFIED — CHECK MANUALLY]`).
2. **Spotlight/Oral vs. Poster-Ceiling test:** Why would a top reviewer score Contribution 4/4 instead of "solid poster, incremental"?
3. Strongest compute/token/API-cost-matched simpler baseline.
4. Hard resource audit against `resource_profile.json` (VRAM, GPU-hours, 75% free disk GB, API keys & USD cap, multi-turn agent cost blowup).
5. Metric leakage, judge bias, dataset-column mismatch, and Popperian validity.
6. Explicit Verdict (`REJECT | POSTER-CEILING | REVISE SPECIFIC FLAW | SPOTLIGHT/ORAL CONTENDER`). Keep final keep/drop human-led.

### Turn 6 — Two-Stage Pre-Registration (Stage A Kill Test + Stage B Spotlight Plan)
Design an executable pre-registration JSON conforming to [spec-schema.json](./references/spec-schema.json):
- **Stage A (`first_experiment` — ≤10–15% of total compute/API budget):** One-sentence falsifiable hypothesis, exact conditions + seeds (or `deterministic_eval: true`), strongest compute/cost-matched baseline, primary + guardrail metrics, Popperian control & implication check, read-only eval harness, concrete numerical falsification criterion, asymmetric null-result interpretation + bug-vs-null diagnostic, and Stage A `resource_estimate`.
- **Stage B (`stage_b_spotlight_plan` — unlocked ONLY if Stage A passes; required for `main_spotlight_oral`, optional/lean for `workshop_oral`):**
  - `generalization_axes` (≥2 distinct model families, scales, or domains feasible inside remaining budget).
  - `key_ablations` (isolating necessity/sufficiency of the mechanism + matched-cost baseline parity).
  - `failure_boundary_test` (explicit stress test identifying *where the hypothesis breaks*—a hallmark of Oral-caliber rigor).
  - Stage B `resource_estimate` fitting the remaining GPU-hours, disk GB, and API USD cap.

Stop before writing full experiment code.

## Deterministic Validation Gate

At the end of Turn 3, Turn 4, or Turn 6, serialize to JSON matching [spec-schema.json](./references/spec-schema.json) and validate against `resource_profile.json`:

- **Claude Code:**
  ```bash
  python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" \
    --input <path/to/spec.json> \
    --env-profile <path/to/resource_profile.json>
  ```
- **Antigravity:** Run the same script at `<plugin_root>/scripts/validate_hypothesis_spec.py`.

Resolve every `[ERROR]` (missing SAC pitch, Same-Test violation, VRAM/GPU-hour/disk/API-budget overrun, missing API key, black-box contradiction, placeholder tokens) before proceeding to **`ml-experiment-execution`**.
