---
name: ml-resource-profiler
description: >-
  Profiles available GPUs/VRAM, free disk space (GB), wall-clock hours, and
  AI-agent API keys/budgets without reading or exposing secrets, then maps the
  environment to feasible NeurIPS/ICLR/ICML Spotlight/Oral (or explicit
  Workshop Oral) research archetypes. Use as Step 0 before generating
  hypotheses, scoping datasets/checkpoints, or planning AI-agent sweeps.
---

# Resource, Storage & API Profiler (Step 0)

Run this skill **before** hypothesis generation so every proposed mechanism, dataset, checkpoint policy, and AI-agent benchmark fits the researcher's actual compute, disk space, and API envelope.

- **Detailed tier-to-archetype lookup & cost formulas:** [resource-archetype-matrix.md](./references/resource-archetype-matrix.md)

## Script Path Resolution

- **Claude Code:** `"${CLAUDE_PLUGIN_ROOT}/scripts/profile_environment.py"`
- **Antigravity:** `<plugin_root>/scripts/profile_environment.py` (two directories above this `SKILL.md`)

## Procedure

### 1. Gather Target Track & External Budgets
Ask the user only for fields not already stated:
- **`target_track`:** Default to **`main_spotlight_oral`** (NeurIPS/ICLR/ICML main-track Spotlight/Oral). Set **`workshop_oral`** *strictly* if the user explicitly targets a workshop submission.
- **Execution target:** Local machine (auto-detected) or remote cluster/cloud (`--gpus`, `--vram-gb-per-gpu`, `--disk-budget-gb`).
- **Hard caps:** Total `--gpu-hours`, `--api-budget-usd` (for LLM/AI-agent runs), `--timeline-days`, and any remote `--available-apis` env-var names (e.g., `OPENAI_API_KEY,ANTHROPIC_API_KEY,HF_TOKEN`).

### 2. Run Secret-Safe Deterministic Profiler
Execute `profile_environment.py` (checks **boolean presence only** on standard public ML/agent env vars; never reads `.env` or prints secret values):

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/profile_environment.py" \
  --target-track main_spotlight_oral \
  --gpu-hours <HOURS_OR_OMIT> \
  --api-budget-usd <USD_OR_0> \
  --timeline-days <DAYS_OR_OMIT> \
  --output resource_profile.json
```

For remote cluster planning from a laptop, add `--gpus <N> --vram-gb-per-gpu <GB> --disk-budget-gb <GB> --available-apis <COMMA_LIST>`.

### 3. Compute Hard Envelope & Cost/Space Equations
Present a concise **Resource Contract** from `resource_profile.json`:
- **Compute Tier (`T0`–`T4`):** Max VRAM/GPU, total VRAM, GPU-hours cap, and Stage A kill-test allocation (`<= 10–15%` of total GPU-hours).
- **Storage Tier (`S0`–`S3`):** Free disk GB and **75% safe ceiling** (`model_weights_gb + dataset_gb + checkpoint_gb * retained_ckpts + activation_cache_gb <= safe_budget_gb`). Under `S0` (`<50 GB`), mandate streaming datasets and single-best rolling checkpoints.
- **API / AI-Agent Tier (`A0`–`A3`):** Present LLM & tool APIs, dollar cap, and Stage A spend cap (`<= 10–15%` of USD budget). For AI-agent hypotheses, enforce:
  `num_agents * turns_per_episode * avg_tokens_per_turn * num_tasks * num_seeds * retry_factor * price_per_token <= api_budget_usd`

### 4. Select Feasible Spotlight/Oral Archetypes
Using [resource-archetype-matrix.md](./references/resource-archetype-matrix.md), list:
1. **Top 2–3 recommended Spotlight/Oral archetypes** that maximize Significance & Originality *inside* this exact `(T, S, A)` envelope.
2. **Explicitly forbidden patterns** (e.g., no 70B full fine-tuning on `T1`, no multi-TB checkpoints on `S0/S1`, no multi-frontier-API sweeps on `A0`).
3. **Track honesty check:** If `main_spotlight_oral` looks feasible via a sharp diagnostic/refutation/scaling/evaluation archetype, stay on `main_spotlight_oral`. Only ask about `workshop_oral` if timeline or resources genuinely cannot support Stage B generalization—never silently downgrade.

Hand off `resource_profile.json` directly to **`ml-spotlight-ideation`**.
