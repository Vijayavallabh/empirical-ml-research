# Empirical ML Spotlight & Oral Research — Plugin for Claude Code & Antigravity

A dual-compatible **v2.0.0** plugin for **Claude Code** and **Google Antigravity** built for empirical machine learning and AI-agent researchers targeting **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with an explicit, opt-in **`workshop_oral`** track strictly for workshop submissions).

Every workflow stage—from hypothesis ideation to Stage A kill tests, Stage B scaling/generalization, manuscript grounding, and rebuttal prep—is **dynamically adapted to verified compute (GPUs/VRAM/hours), disk space (GB), and available AI-agent API keys and dollar budgets**.

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v2.0.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v2.0.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Always-on resource, Spotlight/Oral & epistemic rules
├── agents/
│   └── ml-sac-reviewer.md                              # Read-only Senior Area Chair / Oral Committee subagent (Claude Code)
├── scripts/
│   ├── profile_environment.py                          # Secret-safe GPU/VRAM, disk space & API-key presence profiler
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, resource envelope, Same-Test Matrix & Stage A/B spec
│   ├── audit_results_log.py                            # Audits TSV/CSV/JSON logs (Welch SE_diff, guardrails, API/compute cost parity, Kill/Escalate gate)
│   └── audit_latex_grounding.py                        # Audits .tex/.bib citations, figures, sections, uncertainty & Limitations readiness
└── skills/
    ├── ml-resource-profiler/                           # Step 0: Profile GPUs, disk space & API keys -> map feasible Spotlight/Oral archetypes
    │   ├── SKILL.md
    │   └── references/resource-archetype-matrix.md
    ├── ml-spotlight-ideation/                          # Steps 1–5: Gap mining, competing hypotheses, weak-batch/poster-ceiling escape & Stage A/B pre-reg
    │   ├── SKILL.md
    │   └── references/
    │       ├── spec-schema.json                        # Concrete v2.0.0 JSON schema (Spotlight/Oral + resource footprint + Stage A/B)
    │       ├── prompt-templates.md                     # Standalone copy-paste 6-turn templates
    │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
    ├── ml-experiment-execution/                        # Steps 6–8: Read-only eval locking, disk-safe checkpoints, AI-agent API caching & Stage A->B gate
    │   ├── SKILL.md
    │   └── references/execution-protocols.md
    ├── ml-oral-writing-rebuttal/                       # Steps 9–11: Spotlight/Oral framing, claim-to-log provenance, red-team rebuttal & talk storyboard
    │   └── SKILL.md
    └── ml-experiment-audit/                            # Cross-cutting 4-mode deterministic audit + ml-sac-reviewer fresh-context review
        └── SKILL.md
```

---

## Core Design Principles

1. **Resource-First Ideation (Compute + Space + API Keys):** Low compute or tight disk does *not* block a Spotlight/Oral paper—trying to run a mismatched archetype does. `profile_environment.py` classifies your machine/cluster (`T0`–`T4` compute, `S0`–`S3` disk space, `A0`–`A3` API/agent budget) without ever reading or printing secret values, and `validate_hypothesis_spec.py --env-profile` deterministically blocks proposals that exceed VRAM, GPU-hours, 75% free disk, dollar caps, or missing API keys.
2. **Main Spotlight/Oral Default; `workshop_oral` Strictly Workshop-Only:** By default, proposals are judged against the NeurIPS/ICLR/ICML Main-Track Spotlight/Oral bar (high Significance + Originality + bulletproof Soundness), rejecting incremental "combine X+Y" poster-ceiling ideas. `workshop_oral` is enabled *only* when you explicitly target a workshop—never as a silent downgrade.
3. **Two-Stage Kill-Test → Escalation Ladder:** Stage A spends ≤10–15% of compute/API budget to try to falsify the core mechanism against the strongest compute/cost-matched baseline. Stage B (cross-model, cross-domain, scaling, and failure-boundary evidence for Main Spotlight/Oral—or crisp focused ablations for Workshop Oral) unlocks only if Stage A passes statistical, guardrail, and cost-parity audits.

---

## Installation

### Claude Code

#### Option 1: Install from GitHub Marketplace (Recommended)
```bash
claude plugin marketplace add Vijayavallabh/empirical-ml-research
claude plugin install empirical-ml-research@empirical-ml-research-marketplace
```
Or update an existing install:
```bash
claude plugin marketplace update empirical-ml-research-marketplace
claude plugin update empirical-ml-research@empirical-ml-research-marketplace
```

#### Option 2: Load a Local Clone Directly
```bash
git clone https://github.com/Vijayavallabh/empirical-ml-research.git
claude --plugin-dir ./empirical-ml-research
```

#### Claude Code Slash Commands & Subagent
- `/empirical-ml-research:ml-resource-profiler` — Profile GPUs, disk space, and API keys/budgets & pick feasible archetypes
- `/empirical-ml-research:ml-spotlight-ideation` — 6-turn Spotlight/Oral (or Workshop Oral) hypothesis & Stage A/B pre-registration workflow
- `/empirical-ml-research:ml-experiment-execution` — Resource-safe coding, read-only eval locking, API caching & Stage A→B gating
- `/empirical-ml-research:ml-oral-writing-rebuttal` — Spotlight/Oral paper structure, claim grounding, rebuttal defense & talk storyboard
- `/empirical-ml-research:ml-experiment-audit` — 4-mode deterministic verification + Senior Area Chair review
- **`empirical-ml-research:ml-sac-reviewer`** — Strictly read-only (`Read, Grep, Glob`) Senior Area Chair / Oral Committee reviewer

### Google Antigravity

```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

---

## Running Deterministic Profilers, Validators & Tests

```bash
# 1. Profile local machine (or pass cluster overrides) — strictly boolean API presence, zero secrets printed
python scripts/profile_environment.py \
  --target-track main_spotlight_oral \
  --gpu-hours 40 --api-budget-usd 50 --timeline-days 30 \
  --output resource_profile.json

# 2. Validate hypothesis & Stage A/B spec against Spotlight/Oral criteria + resource profile
python scripts/validate_hypothesis_spec.py \
  --input skills/ml-spotlight-ideation/references/spec-schema.json \
  --env-profile resource_profile.json

# 3. Audit multi-seed experiment logs with guardrail + compute/API cost parity checks
python scripts/audit_results_log.py \
  --input path/to/results.tsv --metric val_bpb --direction lower \
  --guardrail-col memory_gb --guardrail-direction lower --guardrail-max-regression 10 \
  --cost-col api_cost_usd --cost-budget 50

# 4. Audit LaTeX manuscript citations, figures, uncertainty markers & Limitations readiness
python scripts/audit_latex_grounding.py \
  --tex path/to/paper.tex --bib path/to/references.bib \
  --fig-dir path/to/figures --track main_spotlight_oral

# 5. Run full self-test suite + strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
```

## License

MIT License — see [LICENSE](./LICENSE).
