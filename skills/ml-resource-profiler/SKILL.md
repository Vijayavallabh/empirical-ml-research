---
name: ml-resource-profiler
description: >-
  Step 0 for greenfield empirical ML & AI-agent research when the user has only
  broad interest areas (no initial hypothesis and no initial codebase). Profiles
  available GPUs/VRAM, free disk space (GB), wall-clock hours, and AI-agent API
  keys/budgets without exposing secrets, then maps the user's interest areas to
  asymmetric, feasible NeurIPS/ICLR/ICML Spotlight/Oral (or explicit Workshop
  Oral) sub-niches and archetypes.
---

# Greenfield Resource & Interest-Area Scoping Profiler (Step 0)

Assume the researcher starts with **only broad interest areas and related notes—no hypothesis and no existing code**. Run this skill first to verify hardware, disk space, API keys/budgets, and available search tools, then translate vague interest areas into concrete, resource-feasible Spotlight/Oral territories.

- **Tier-to-archetype lookup & cost/storage formulas:** [resource-archetype-matrix.md](./references/resource-archetype-matrix.md)

## Script Path Resolution

- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/profile_environment.py"`
- **Antigravity:** `<plugin_root>/scripts/profile_environment.py` (two directories above this `SKILL.md`)

## Procedure

### 1. Collect Minimal Greenfield Inputs (No Code or Hypothesis Required)
Ask only for what the user has not already mentioned:
- **Interest areas & related context:** Broad themes, phenomena, model/agent families, liked papers, or open curiosities.
- **`target_track`:** Default **`main_spotlight_oral`** (NeurIPS/ICLR/ICML Main-Track Spotlight/Oral). Set **`workshop_oral`** *strictly* if the user explicitly targets a workshop submission.
- **Execution environment & hard caps:** Local machine (auto-detected) or remote cluster overrides (`--gpus`, `--vram-gb-per-gpu`, `--disk-budget-gb`), total `--gpu-hours`, `--api-budget-usd`, `--timeline-days`, and remote `--available-apis` env-var names.

### 2. Run Secret-Safe Deterministic Profiler
Run `profile_environment.py` (boolean-only presence checks on standard public ML/agent env vars; never reads `.env` or prints secret values):

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/profile_environment.py" \
  --target-track main_spotlight_oral \
  --gpu-hours <HOURS_OR_OMIT> \
  --api-budget-usd <USD_OR_OMIT> \
  --timeline-days <DAYS_OR_OMIT> \
  --output resource_profile.json
```

For remote cluster planning from a laptop, pass `--gpus <N> --vram-gb-per-gpu <GB> --disk-budget-gb <GB> --available-apis <COMMA_LIST>`.

### 3. Deliver the Greenfield Resource & Territory Contract
Present four crisp outputs derived from `resource_profile.json` + the user's interest areas:
1. **Verified Resource Envelope:**
   - **Compute (`T0`, `T1A <=8GB`, `T1B 12–24GB`, `T2`–`T4`):** Max VRAM/GPU, GPU-hours cap, and Stage A kill-test cap (`<=10–15%`).
   - **Disk Space (`S0`–`S3`):** Free GB and **75% safe ceiling** (`weights + datasets + checkpoints + caches <= safe_budget_gb`). On `S0`/`S1`, mandate dataset streaming and single-best rolling checkpoints.
   - **APIs & AI Agents (`A0`–`A3`):** Present LLM/tool APIs, dollar cap (flag explicitly if unspecified!), and multi-turn cost equation:
     `num_agents * turns_per_episode * avg_tokens * num_tasks * num_seeds * retry_factor * price_per_token <= api_budget_usd`.
   - **Literature Discovery Access:** Note whether live web/arXiv/OpenAlex/Semantic Scholar search is available so ideation never fabricates citations.
2. **2–3 Asymmetric Winning Sub-Niches inside the User's Interest Areas:** Concrete research territories where this exact `(T, S, A)` profile can legitimately beat frontier labs on Spotlight/Oral impact (paired with specific archetypes from [resource-archetype-matrix.md](./references/resource-archetype-matrix.md)).
3. **Resource Traps to Avoid:** Sub-problems inside those same interest areas that are dead-on-arrival given VRAM, disk GB, or API budget (e.g., multi-billion pretraining on `T1A`/`T1B`, multi-hundred-GB unsharded datasets on `S0`, uncached frontier-API sweeps on `A0`/`A1`).
4. **Track Discipline Check:** Keep `main_spotlight_oral` by pivoting to high-leverage feasible archetypes (e.g., `consensus_refutation`, `evaluation_expose`, `agentic_systems_principle`, `scaling_or_structural_law`). Only ask about `workshop_oral` if the timeline or budget truly cannot support Stage B generalization—never silently downgrade.

Hand off `resource_profile.json` + selected interest sub-niches directly to **`ml-spotlight-ideation`**.
