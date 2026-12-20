---
name: ml-spotlight-hypothesis
description: >-
  Anti-drift hypothesis engine for NeurIPS, ICLR, or ICML Main-Track
  Spotlight/Oral empirical ML and AI-agent research (or explicit Workshop Orals
  strictly for workshop tracks). Starts from ONLY broad interest areas and
  researcher-stated ground-truth resources (no initial hypothesis or code),
  using multi-basin macro search and human anti-niche filters to block
  suboptimal local-minimum micro-tweaks.
---

# Anti-Drift Spotlight & Oral Hypothesis Engine

Start when the researcher brings **only broad interest areas** and **ground-truth resources** (no initial hypothesis, no initial code). Treat researcher-stated compute, disk space, API keys/dollar budget, and timeline as ground truth—never profile hardware or read `.env`. Stop cleanly at a validated falsifiable hypothesis + test spec ready for the researcher to run.

**Core Anti-Drift & Brutal Honesty Law:** Agents drift into *suboptimal, hyper-niche local minima* and sycophantically praise weak ideas. Prevent both structurally: **ask a field-wide macro question across >=3 orthogonal basins FIRST; shrink only the experimental apparatus SECOND; and tell the researcher bluntly whenever an angle, gap, or resource-vs-ambition pairing is dead-on-arrival, obvious, already done, or Poster-Ceiling—never sugar-coat fatal flaws or cave to attachment without new evidence.**

- **Anti-drift examples & archetypes × stated resources:** [archetypes-and-resources.md](./references/archetypes-and-resources.md)
- **JSON schema for deterministic validation:** [spec-schema.json](./references/spec-schema.json)
- **Standalone copy-paste prompts (Turns 0–6):** [prompt-templates.md](./references/prompt-templates.md)
- **Empirical evidence & NeurIPS/ICLR/ICML Oral/Spotlight criteria:** [source-evidence.md](./references/source-evidence.md)

## Script Path Resolution

- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py"`
- **Antigravity:** `<plugin_root>/scripts/validate_hypothesis_spec.py` (two directories above this `SKILL.md`)

## Entry-Point Router

| What the researcher has right now | Start at |
| :--- | :--- |
| Broad interest areas + stated resources (no papers/hypothesis yet) | **Turn 0** (Macro Debates & Multi-Basin Search Plan) |
| Initial papers/links retrieved across basins | **Turn 1** (Multi-Basin Frontier Harvest & Baseline Audit) |
| Grounded Frontier Map (no chosen gap yet) | **Turn 2** (Anti-Niche Gap Filter + Optional Micro-Probe) |
| Verified macro gaps / failure slices across basins | **Turn 3** (Multi-Basin Portfolio of Competing Hypotheses) |
| Too-niche, obvious, or **Poster-Ceiling** candidate batch | **Turn 4** (Local-Minimum Diagnosis & Hard Basin Jump) |
| 1–3 surviving candidates + closest prior papers | **Turn 5** (3-Second Human Sniff Test & SAC Kill-Gate) |
| Winning hypothesis ready for falsifiable test design | **Turn 6** (Falsifiable Test Spec + `anti_niche_audit` Validation) |

## Interactive Anti-Drift Procedure (Turns 0–6)

Execute **one turn at a time**, pause for human taste/steering, and enforce `rules/AGENTS.md` strictly.

### Turn 0 — Macro Debates & Multi-Basin Search Plan (Do NOT Hunt Narrow Tweaks)
Collect only missing context: `interest_areas`, ground-truth `user_resources` (GPUs/VRAM, GPU-hours, disk GB, API keys & USD cap, model access, timeline), and `target_track` (`main_spotlight_oral` default; `workshop_oral` *only* when explicitly targeting a workshop).
1. **Macro-First Mapping (Never shrink question importance to fit tight budgets):** List **5 big, high-stakes debates or widely assumed beliefs** inside `interest_areas` that hundreds of NeurIPS/ICLR/ICML attendees argue about—spanning **>=3 orthogonal problem basins** (e.g., `consensus_objective`, `data_distribution`, `inference_scaling`, `agent_coordination`, `evaluation_validity`, `representation_structure`).
2. **Compact-Apparatus Pairing & Brutal Resource Reality Check:** For each macro debate, explain how it can be tested cleanly inside the researcher's exact stated resources. **Be blunt** if their preferred sub-problem cannot realistically yield a Main Spotlight/Oral on their stated VRAM, disk GB, or API dollars—call it dead-on-arrival up front and steer toward feasible high-leverage archetypes (or ask explicitly about `workshop_oral` rather than letting them chase a doomed toy experiment).
3. **6–9 Multi-Basin Search Queries** (arXiv, OpenReview, OpenAlex/Semantic Scholar, GitHub) covering at least 3 distinct basins. Execute directly if live search tools are available; otherwise ask for papers—**never fabricate citations from memory**.

### Turn 1 — Multi-Basin Frontier Harvest & Feasible Baseline Audit
Inspect **full-text methods, experiment tables, Limitations, and Appendices** of 6–10 recent papers spanning **at least 3 basins** (warn on `[ABSTRACT ONLY]`). Do **NOT** latch onto a single paper's minor limitation!
Output a grounded Frontier Map:
`Basin | Paper | Widely Assumed Claim | Strongest Public Baseline | Public Dataset & Disk GB | Documented Contradiction or Crack | Provenance`.
Filter out datasets/baselines exceeding stated VRAM, disk GB, or API keys. Tag recalled facts `[UNVERIFIED — CHECK MANUALLY]`.

### Turn 2 — Human Anti-Niche Gap Filter + Optional Micro-Probe
Extract 3–5 macro gaps spanning **>=2 distinct basins** anchored strictly to inspected evidence (else `"NOT DOCUMENTED IN INPUTS"`). Before keeping ANY gap, run the **4 Human Anti-Niche Filters** and DELETE any gap that fails:
1. **15-Word Hallway Filter:** Can you explain why this matters to an ML PhD outside your sub-sub-field in <=15 plain words?
2. **Not-Obvious Filter:** Would a senior researcher actually be surprised by at least one outcome, or say *"obviously true"*?
3. **No Micro-Corner / Qualifier-Stacking Filter:** Reject gaps scoped to a tiny percentile subset, 4-adjective modifier stack, or `"combine X + Y"` tweak.
4. **High-Stakes Filter:** Does resolving it change how practitioners train, prompt, evaluate, or allocate compute/API dollars?
- *Optional Zero-Hypothesis Micro-Probe:* If papers alone are thin, propose ONE tiny diagnostic run (50–200 examples on one public baseline) to expose a real macro anomaly before Turn 3.

### Turn 3 — Multi-Basin Portfolio Synthesis (Diverge BEFORE Converging!)
**Critical Anti-Drift Rule:** Do NOT put all 4 candidates inside one narrow basin!
Generate **3–4 Spotlight-caliber hypotheses spanning AT LEAST 2–3 ORTHOGONAL BASINS**, paired with a mundane/confounder baseline (`is_mundane_baseline: true`), so the human compares genuinely different big-picture bets side-by-side:
1. **`basin`** (explicit macro basin tag) & **`archetype`** matching stated resources.
2. **`hallway_pitch`** (<=20 plain words, zero jargon—passes the 3-second human sniff test).
3. **`sac_significance_pitch`** (1-sentence community impact pitch) & plain 1–2 sentence **`mechanism`**.
4. **Resource Footprint Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb`, `api_cost_usd`, `required_apis` fitting stated `user_resources`.
5. **Same-Test Prediction Matrix:** Within the selected basin(s), verify competing explanations (`H_candidate` vs. `H_alternative` vs. `H_mundane`) predict **different directional outcomes (`up | down | flat`) under the exact same controlled test**. Do not force a ranking before human steering.

### Turn 4 — Local-Minimum Diagnosis & Hard Basin Jump
Whenever a batch smells **too niche, obvious, patched together, or Poster-Ceiling**, open a **fresh session** carrying only `user_resources`, verified Frontier Map/slices, and the drifted batch:
1. **Drift Autopsy:** Name the exact drift mechanism (first-paper anchoring, small-compute ambition collapse, qualifier stacking, or shared unstated assumption) and **retire the drifted basin explicitly (`abandoned_basins`)**.
2. **Two Hard Basin Jumps (Total permission to drop the old framing):**
   - **Jump A (Invert Field Consensus):** Negate a widely trusted belief across the whole interest area and derive 2 hypotheses that only hold if it is false.
   - **Jump B (Untouched Macro Basin):** Leap to a completely different basin (`evaluation_validity`, `agent_coordination`, `inference_scaling`, or `data_distribution`) feasible within the same stated resources.
3. Verify distinct prediction rows in the Same-Test Prediction Matrix.
4. **Honesty Gate (No Forced Winner, No Sugar-Coating):** If nothing clears the bar, state plainly **"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"** (or **"NO WORKSHOP-ORAL HYPOTHESIS YET"**) and say directly why running any current candidate would waste compute/API budget—then prescribe the cheapest diagnostic next. Never silently downgrade `main_spotlight_oral` to `workshop_oral`, and never reverse a kill call just because the researcher likes an idea unless new evidence closes the flaw.

### Turn 5 — 3-Second Human Sniff Test & Brutally Honest SAC Kill-Gate
Delegate top 1–3 survivors + `user_resources` + Frontier Map to **`ml-sac-reviewer`** (read-only fresh context) to deliver an unvarnished, zero-sycophancy audit:
1. **3-Second Human Sniff Test** (instant `NICHE-LOCAL-MINIMUM (ABANDON BASIN)` verdict if a human would dismiss it in 3 seconds, plus the blunt 2–3 sentence **3/10 rejection meta-review** explaining why it fails as-is).
2. Prior-work overlap against inspected papers (`[UNVERIFIED — CHECK MANUALLY]` for recalled work—admit plainly when full text was not read).
3. Strongest compute/token/API-cost-matched simpler baseline + Popperian implication validity.
4. Hard feasibility check against researcher-stated `user_resources`.
Keep final selection human-led—and if the researcher pushes back on a kill verdict, hold ground unless new evidence actually resolves the fatal flaw.

### Turn 6 — Falsifiable Test Design (`spec.json`) & Deterministic Validation
Serialize the winning hypothesis, `user_resources`, and falsifiable test spec into JSON conforming to [spec-schema.json](./references/spec-schema.json), including mandatory **`first_experiment.anti_niche_audit`** (`who_cares_outside_subniche`, `why_not_obvious_to_human`, `why_not_narrow_patch`), **Stage A** (`<=10–15%` kill test), and **Stage B** (`stage_b_spotlight_plan` for `main_spotlight_oral`, optional/lean for `workshop_oral`).

Validate deterministically before handing off to the researcher to run:
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hypothesis_spec.py" --input <path/to/spec.json>
```
Resolve every `[ERROR]` and inspect every niche-drift/basin-collapse `[WARN]`. Once the researcher executes the experiment and brings back results, switch to **`ml-result-iteration`**.
