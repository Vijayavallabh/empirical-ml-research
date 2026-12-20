---
name: ml-spotlight-ideation
description: >-
  Greenfield zero-hypothesis discovery workflow for empirical ML and AI-agent
  research targeting NeurIPS/ICLR/ICML Main-Track Spotlight/Oral (or explicit
  Workshop Oral strictly for workshop tracks). Starts from ONLY broad interest
  areas and resource_profile.json (no initial hypothesis and no initial code):
  harvests real frontier literature, prescribes optional zero-hypothesis
  diagnostic micro-probes, synthesizes competing Spotlight-caliber hypotheses,
  rescues Poster-Ceiling batches, and pre-registers a greenfield Stage A/B plan.
---

# Greenfield Zero-to-Spotlight Hypothesis Ideation

Assume the researcher brings **ONLY broad interest areas, related notes/preferences, and `resource_profile.json`—NO initial hypothesis and NO initial codebase**. Never force the human to invent the research question or supply pre-existing code up front, and never hallucinate papers or datasets from memory.

- **Empirical evidence & NeurIPS/ICLR/ICML Oral criteria:** [source-evidence.md](./references/source-evidence.md)
- **JSON schema (including greenfield `bootstrap_plan`):** [spec-schema.json](./references/spec-schema.json)
- **Standalone zero-hypothesis copy-paste prompts (Turns 0–6):** [prompt-templates.md](./references/prompt-templates.md)

## Entry-Point Router

| What the user currently has | Start at |
| :--- | :--- |
| Interest areas only, no hardware/disk/API profile yet | Run **`ml-resource-profiler`** first (`resource_profile.json`) |
| Interest areas + `resource_profile.json` (no papers/hypothesis yet) | **Turn 0** (Territory Framing & Live Literature Plan) |
| Search queries / initial papers ready to read & triage | **Turn 1** (Frontier Harvest & Public Baseline/Dataset Audit) |
| Grounded Frontier Map (no gap or empirical anomaly yet) | **Turn 2** (Gap Mining + Optional Zero-Hypothesis Micro-Probe) |
| Verified high-leverage gap or micro-probe failure slices | **Turn 3** (Autonomous Competing Spotlight Hypotheses + Same-Test Matrix) |
| Homogeneous, obvious, or **Poster-Ceiling** candidate batch | **Turn 4** (Weak-Batch & Poster-Ceiling Recovery) |
| 1–3 surviving candidates + closest prior papers | **Turn 5** (Senior Area Chair Kill-Gate) |
| Surviving hypothesis ready for greenfield experiment plan | **Turn 6** (Greenfield Stage A Kill Test + Stage B Spotlight Plan) |

## Interactive Zero-to-Spotlight Procedure (Turns 0–6)

Execute **one turn at a time**, pause for human taste/steering, and enforce `rules/AGENTS.md` strictly.

### Turn 0 — Interest-to-Territory Framing & Search Plan (No Hypothesis Required)
Take only `interest_areas`, optional related notes/deadlines, `target_track` (`main_spotlight_oral` default; `workshop_oral` *only* if explicitly targeting a workshop), and `resource_profile.json`.
1. Break the broad interest areas into **3 orthogonal frontier angles** feasible inside `(compute, disk, API)`:
   - *Angle A — Dominant Consensus / Popular Recipe* (what everyone assumes works, ripe for `consensus_refutation` or `minimal_mechanism`).
   - *Angle B — Benchmark / Evaluation Cracks* (where metrics, judges, or agent harnesses may be confounded, ripe for `evaluation_expose`).
   - *Angle C — Scaling / Systems Bottleneck* (predictable phase transition, inference/agent budget trade-off, or failure regime, ripe for `scaling_or_structural_law` or `agentic_systems_principle`).
2. Emit **6–9 targeted search queries** (arXiv, OpenReview NeurIPS/ICLR/ICML, OpenAlex/Semantic Scholar, GitHub) spanning both primary and adjacent-subfield terminology.
3. **Tool-use rule:** If live literature/web search tools are available in this session, execute the queries directly and proceed to Turn 1; if offline, stop and ask the user to drop links/PDFs/abstracts—**never invent citations or experiment tables from memory**.

### Turn 1 — Frontier Harvest & Greenfield Baseline/Dataset Audit
Inspect **full-text methods, experiment tables, Limitations, and Appendices** of 5–10 real recent papers (warn loudly on any `[ABSTRACT ONLY]` entry) and check what public code/benchmarks actually exist. Output a grounded **Frontier Map**:
`Paper | Core Claim | Official Code / Runnable Baseline? | Public Dataset & Est. Disk GB | Documented Failure or Contradiction | Provenance ([FULL TEXT] / [ABSTRACT ONLY])`.
- Filter out any baseline/dataset that violates `resource_profile.json` (VRAM, 75% free disk GB, or missing API keys).
- Flag any fact recalled from memory as `[UNVERIFIED — CHECK MANUALLY]`.

### Turn 2 — Field-Leverage Gap Mining + Optional Zero-Hypothesis Micro-Probe
Extract 3–5 gaps anchored strictly to inspected Frontier Map tables/quotes (else write `"NOT DOCUMENTED IN INPUTS"`):
- Tag each: `[Consensus contradiction | Unexplained failure mode | Untested foundational assumption | Confounded benchmark/metric | Resource-to-performance bottleneck]`.
- **Spotlight Leverage Filter:** State what widely held belief, standard baseline, or practitioner workflow changes if solved. Reject `"combine X + Y"` or single-dataset incremental tweaks immediately.
- **Zero-Hypothesis Empirical Micro-Probe (Greenfield Breakthrough Trigger):** Because literature-only ideation often produces generic ideas (`HypoRefine`, ACL 2025), if harvested papers do not yet pinpoint a concrete failure mechanism, prescribe a **1–2 hour, <=5%-budget Zero-Hypothesis Exploratory Probe** (run ONE clean public baseline/model from scratch on 50–200 examples, inspect raw mispredicted examples/trajectories, and feed those real error slices into Turn 3!).

### Turn 3 — Autonomous Competing Spotlight Hypotheses + Same-Test Matrix
Synthesize **4 genuinely competing empirical explanations (`H1`–`H4`)** directly from the verified gap and/or micro-probe failure slices—including **>=1 mundane/confounder baseline** (`is_mundane_baseline: true`, e.g., tuning/LR mismatch, prompt/token asymmetry, leakage, metric artifact). The human does not need to supply the hypothesis—they critique and steer!
For each non-mundane candidate, provide:
1. **Archetype** (`consensus_refutation | minimal_mechanism | scaling_or_structural_law | evaluation_expose | cross_paradigm_unification | agentic_systems_principle`) fitting `resource_profile.json`.
2. **1-Sentence SAC Significance Pitch:** Plain, jargon-free reason an SAC outside this narrow sub-niche would champion it for Spotlight/Oral (or Workshop Oral on workshop track).
3. **Mechanistic Explanation** (1–2 plain sentences; zero metaphor-salad buzzwords).
4. **Greenfield Resource & Bootstrap Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb`, `api_cost_usd`, `required_apis`, plus exact public dataset & baseline to build from scratch.
5. **Same-Test Prediction Matrix:** Directional outcomes (`up | down | flat`) for every hypothesis across the **exact same 2–3 shared diagnostic tests**. Merge/replace identical rows. Do not rank yet.

### Turn 4 — Weak-Batch & Poster-Ceiling Recovery
If candidates feel obvious, homogeneous, or **Poster-Ceiling** ("solid +0.8% tweak"), recommend a **fresh session** carrying only `resource_profile.json`, verified Frontier Map / micro-probe slices, and the weak batch:
1. Diagnose shared unstated assumptions + why an SAC would cap them as Poster-Ceiling or resource-infeasible.
2. Execute two structural pivots: **(A)** negate the biggest shared consensus assumption; **(B)** shift to a higher-leverage archetype feasible inside `(compute, disk, API)` anchored on real anomalies/failures.
3. Verify distinct prediction rows in the Same-Test Prediction Matrix.
4. **Honesty Gate:** If nothing clears the bar, output `"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"` (or `"NO WORKSHOP-ORAL HYPOTHESIS YET"`) and prescribe the cheapest 1–2 hour zero-hypothesis diagnostic probe or full-text paper check needed next. Never silently downgrade `main_spotlight_oral` to `workshop_oral`.

### Turn 5 — Senior Area Chair (SAC) Kill-Gate
Delegate top 1–3 survivors + `resource_profile.json` + harvested Frontier Map to **`ml-sac-reviewer`** (read-only fresh context) to audit:
1. Prior-work overlap against inspected papers (`[UNVERIFIED — CHECK MANUALLY]` for memory recall).
2. **Spotlight/Oral vs. Poster-Ceiling diagnosis.**
3. Strongest compute/token/API-cost-matched simpler baseline + **greenfield reproducibility check** (does a real dataset/baseline exist without fake stubs?).
4. Hard resource audit (VRAM, GPU-hours, 75% free disk GB, API keys/USD cap, agent multi-turn token amplification).
5. Popperian implication validity (`if H is false, could this test still look positive?`).
Keep final survivor selection human-led.

### Turn 6 — Greenfield Two-Stage Pre-Registration (`spec.json`)
Serialize the winning candidate into JSON conforming to [spec-schema.json](./references/spec-schema.json) with `"starting_codebase": "none"`:
- **Greenfield `bootstrap_plan` (Mandatory when starting from zero code):**
  - `dataset_source`: Exact public dataset/benchmark/generator, verified splits/columns, and disk GB footprint.
  - `baseline_source`: Exact official repo, model, or clean algorithm to implement and reproduce *first*.
  - `eval_harness_plan`: Standalone `eval/` scorer + SHA-256 split manifest locked read-only at commit `baseline-verified`.
  - `api_cache_and_cap_plan`: Required whenever `api_cost_usd > 0` (deterministic SQLite/JSONL prompt cache + hard dollar circuit-breaker).
- **Stage A (`first_experiment` — <=10–15% total GPU/API budget):** One-sentence hypothesis, conditions + seeds (or `deterministic_eval: true`), strongest matched baseline, primary + guardrail metrics, Popperian control & implication check, concrete numerical falsification criterion, asymmetric null-result plan + bug-vs-null diagnostic, and Stage A `resource_estimate`.
- **Stage B (`stage_b_spotlight_plan` — unlocked ONLY if Stage A passes; required for `main_spotlight_oral`, optional/lean for `workshop_oral`):** `generalization_axes` (>=2 model families/scales/domains), `key_ablations`, `failure_boundary_test`, and Stage B `resource_estimate`.

Stop before writing full experiment code and run the deterministic validator:
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" \
  --input <path/to/spec.json> \
  --env-profile <path/to/resource_profile.json>
```
*(Antigravity: use `<plugin_root>/scripts/validate_hypothesis_spec.py`.)* Fix all `[ERROR]` findings, then proceed to **`ml-experiment-execution`**.
