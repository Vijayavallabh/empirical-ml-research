---
name: ml-spotlight-hypothesis
description: >-
  Generates and stress-tests NeurIPS, ICLR, or ICML Main-Track Spotlight/Oral
  empirical ML and AI-agent hypotheses (or explicit Workshop Oral hypotheses
  strictly for workshop tracks) starting from ONLY broad interest areas and
  researcher-stated ground-truth resources (compute, disk space, API keys/budget,
  timeline)—with no initial hypothesis and no initial code required. Outputs a
  validated falsifiable hypothesis and test design ready for the researcher to run.
---

# Spotlight & Oral Hypothesis Engine (From Interest Areas + Stated Resources)

Start when the researcher has **no initial hypothesis and no initial code**—only **broad interest areas / related notes** and their **stated ground-truth resources**. Never probe local hardware or read `.env` files; trust the researcher's stated compute, disk space, API keys/dollar budget, and timeline as ground truth, and stop cleanly at a validated falsifiable hypothesis + test design (the researcher runs the experiments themselves).

- **Spotlight/Oral archetypes × resource envelope:** [archetypes-and-resources.md](./references/archetypes-and-resources.md)
- **JSON schema for deterministic validation:** [spec-schema.json](./references/spec-schema.json)
- **Standalone copy-paste prompts (Turns 0–6):** [prompt-templates.md](./references/prompt-templates.md)
- **Empirical evidence & NeurIPS/ICLR/ICML Oral/Spotlight criteria:** [source-evidence.md](./references/source-evidence.md)

## Script Path Resolution

- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py"`
- **Antigravity:** `<plugin_root>/scripts/validate_hypothesis_spec.py` (two directories above this `SKILL.md`)

## Entry-Point Router

| What the researcher has right now | Start at |
| :--- | :--- |
| Broad interest areas + stated resources (no papers/hypothesis yet) | **Turn 0** (Territory Framing & Live Literature Plan) |
| Initial retrieved papers/links ready to triage | **Turn 1** (Frontier Harvest & Feasible Baseline/Dataset Map) |
| Grounded Frontier Map (no sharp gap yet) | **Turn 2** (Field-Leverage Gap Mining + Optional Micro-Probe) |
| Verified high-leverage gap or exploratory failure slices | **Turn 3** (Competing Spotlight Hypotheses + Same-Test Matrix) |
| Weak, homogeneous, or **Poster-Ceiling** candidate batch | **Turn 4** (Weak-Batch & Poster-Ceiling Recovery) |
| 1–3 surviving candidates + closest prior papers | **Turn 5** (Senior Area Chair Kill-Gate) |
| Surviving hypothesis ready for falsifiable test design | **Turn 6** (Falsifiable Test Spec & Deterministic Validation) |

## Interactive Zero-to-Spotlight Procedure (Turns 0–6)

Execute **one turn at a time**, pause for human domain taste/steering, and enforce `rules/AGENTS.md` strictly.

### Turn 0 — Interest-to-Territory Framing & Search Plan (Zero Hypothesis)
Collect only what the researcher has not yet stated:
- **Interest areas & related context** (broad themes, model/agent families, optional liked papers or deadlines).
- **Ground-truth resources:** GPUs/VRAM, compute-hours cap, usable disk space (GB), available API keys & USD budget (for AI agents), model access (open-weights vs. black-box API), and timeline.
- **`target_track`:** Default **`main_spotlight_oral`** (NeurIPS/ICLR/ICML top ~1–5%). Use **`workshop_oral`** **strictly** when explicitly targeting a workshop.

Output:
1. **Feasible Archetypes vs. Resource Traps:** Using [archetypes-and-resources.md](./references/archetypes-and-resources.md), map their exact stated resources to the highest-leverage Spotlight/Oral archetypes and flag sub-problems inside their interest area that violate VRAM, disk space, or API budget.
2. **Three Orthogonal Frontier Angles:** (A) Dominant Consensus/Recipe (`consensus_refutation` / `minimal_mechanism`), (B) Benchmark/Evaluation Cracks (`evaluation_expose`), (C) Scaling/Systems Bottleneck (`scaling_or_structural_law` / `agentic_systems_principle`).
3. **6–9 Concrete Search Queries** (arXiv, OpenReview NeurIPS/ICLR/ICML, OpenAlex/Semantic Scholar, GitHub) covering primary and adjacent-subfield terms. If live search tools are available, execute them directly; if offline, ask the user for links/PDFs—**never invent citations from memory**.

### Turn 1 — Frontier Harvest & Feasible Baseline/Dataset Audit
Inspect **full-text methods, experiment tables, Limitations, and Appendices** of 5–10 real recent papers (warn loudly on `[ABSTRACT ONLY]`). Build a grounded **Frontier Map**:
`Paper | Core Claim | Strongest Public Baseline | Public Dataset & Est. Disk GB | Documented Failure/Contradiction | Provenance`.
- Filter out baselines/datasets violating stated VRAM, disk GB, or API keys.
- Label any memory-recalled fact `[UNVERIFIED — CHECK MANUALLY]`.

### Turn 2 — Field-Leverage Gap Mining + Optional Tiny Micro-Probe
Extract 3–5 gaps anchored strictly to inspected Frontier Map tables/quotes (else write `"NOT DOCUMENTED IN INPUTS"`):
- Tag each: `[Consensus contradiction | Unexplained failure mode | Untested foundational assumption | Confounded benchmark/metric | Resource-to-performance bottleneck]`.
- **Spotlight Filter:** State what widely held belief, baseline, or practitioner workflow changes if resolved. Reject `"combine X + Y"` or single-dataset incremental tweaks.
- **Optional Zero-Hypothesis Micro-Probe:** If literature alone is thin (`HypoRefine`, ACL 2025), suggest ONE cheap exploratory diagnostic (e.g., running one public baseline on 50–200 examples) so the researcher can bring back real failure slices before Turn 3.

### Turn 3 — Competing Spotlight Hypotheses + Same-Test Matrix
Autonomously generate **4 genuinely competing empirical explanations (`H1`–`H4`)** for the verified gap/anomaly—including **>=1 mundane/confounder baseline** (`is_mundane_baseline: true`, e.g., LR/tuning mismatch, prompt/token asymmetry, leakage, metric flaw).
For each non-mundane hypothesis, specify:
1. **Archetype** (`consensus_refutation | minimal_mechanism | scaling_or_structural_law | evaluation_expose | cross_paradigm_unification | agentic_systems_principle`) matching stated resources.
2. **1-Sentence SAC Significance Pitch:** Plain, jargon-free statement of why an SAC outside the narrow sub-niche would champion it for Spotlight/Oral (or Workshop Oral on workshop track).
3. **Mechanistic Explanation** (1–2 plain sentences; zero metaphor-salad buzzwords).
4. **Resource Footprint Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb`, `api_cost_usd`, `required_apis` (must fit stated ground-truth `user_resources`).
5. **Same-Test Prediction Matrix:** Directional outcomes (`up | down | flat`) across the **exact same 2–3 shared diagnostic tests**. Merge/replace any pair with identical rows. Do not rank yet.

### Turn 4 — Weak-Batch & Poster-Ceiling Recovery
Never ask for "more creative" or "unhinged" ideas. Prefer a **fresh session** carrying only stated resources, verified Frontier Map/slices, and the weak/Poster-Ceiling batch:
1. Diagnose shared unstated assumptions + why an SAC would cap the batch as Poster-Ceiling or resource-infeasible.
2. Execute two structural pivots: **(A)** negate the biggest shared consensus assumption; **(B)** shift to a higher-leverage archetype feasible within stated `(compute, disk, API)` constraints.
3. Verify distinct rows in the Same-Test Prediction Matrix.
4. **Honesty Gate:** If nothing clears the bar, output `"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"` (or `"NO WORKSHOP-ORAL HYPOTHESIS YET"`) and name the cheapest diagnostic or paper check needed next. Never silently downgrade `main_spotlight_oral` to `workshop_oral`.

### Turn 5 — Senior Area Chair (SAC) Kill-Gate
Delegate top 1–3 survivors + `user_resources` + Frontier Map to **`ml-sac-reviewer`** (read-only fresh context) to attack:
1. Prior-work overlap against inspected papers (`[UNVERIFIED — CHECK MANUALLY]` for recalled work).
2. **Spotlight/Oral vs. Poster-Ceiling diagnosis** (Contribution 4/4 vs. "solid but incremental").
3. Strongest compute/token/API-cost-matched simpler baseline.
4. Hard resource feasibility against researcher-stated VRAM, GPU-hours, disk GB, API keys, and multi-turn agent cost growth.
5. Popperian validity (`if H is false, could this test still look positive?`).
Keep final survivor selection human-led.

### Turn 6 — Falsifiable Test Design Contract (`spec.json`) & Deterministic Validation
Serialize the winning hypothesis, `user_resources`, and falsifiable test design into JSON conforming to [spec-schema.json](./references/spec-schema.json):
- **Stage A (`first_experiment` — <=10–15% of stated compute/API budget):** One-sentence hypothesis, exact conditions & seed count (or `deterministic_eval: true`), strongest compute/cost-matched baseline & parity proof, primary + guardrail metrics, key control + Popperian implication check, minimal kill test, concrete numerical falsification threshold, asymmetric null-result interpretation + bug-vs-null diagnostic, and Stage A `resource_estimate`.
- **Stage B (`stage_b_spotlight_plan` — unlocked ONLY if Stage A succeeds; required for `main_spotlight_oral`, optional/lean for `workshop_oral`):** `generalization_axes` (>=2 model families/scales/domains), `key_ablations`, `failure_boundary_test` (where H *must* break if causal), and Stage B `resource_estimate` fitting remaining stated resources.

Validate deterministically before handing off to the researcher to run:
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" --input <path/to/spec.json>
```
Fix all `[ERROR]` findings. Once the researcher runs the test and has results (metrics, logs, or error slices), switch to **`ml-result-iteration`**.
