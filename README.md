# Empirical ML Spotlight & Oral Research — Zero-to-Spotlight Plugin for Claude Code & Antigravity

A dual-compatible **v2.1.0** plugin for **Claude Code** and **Google Antigravity** built for **greenfield** empirical ML and AI-agent research—starting when you have **only broad interest areas and preferences (no initial hypothesis and no initial codebase)**—and driving all the way to **NeurIPS, ICLR, or ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track).

Every step—territory scoping, frontier paper harvesting, optional zero-hypothesis micro-probes, competing hypothesis discovery, greenfield repo & baseline bootstrapping, Stage A/B execution, LaTeX writing, and rebuttal defense—is **dynamically gated on verified compute (GPUs/VRAM/hours), disk space (GB), and AI-agent API keys/budgets**.

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v2.1.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v2.1.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Always-on greenfield, resource, Spotlight/Oral & epistemic rules
├── agents/
│   └── ml-sac-reviewer.md                              # Read-only Senior Area Chair / Oral Committee subagent (Claude Code)
├── scripts/
│   ├── profile_environment.py                          # Secret-safe GPU/VRAM, disk space & API-key presence profiler
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, resource envelope, greenfield bootstrap & Stage A/B spec
│   ├── audit_results_log.py                            # Audits TSV/CSV/JSON logs (Welch SE_diff, guardrails, API/compute cost parity, Kill/Escalate gate)
│   └── audit_latex_grounding.py                        # Audits .tex/.bib citations, figures, uncertainty & Limitations readiness
└── skills/
    ├── ml-resource-profiler/                           # Step 0: Profile GPUs, disk space & API keys + map interest areas -> feasible Spotlight niches
    │   ├── SKILL.md
    │   └── references/resource-archetype-matrix.md
    ├── ml-spotlight-ideation/                          # Steps 1–6: Interest areas -> frontier harvest -> micro-probe -> competing hypotheses -> Stage A/B pre-reg
    │   ├── SKILL.md
    │   └── references/
    │       ├── spec-schema.json                        # Concrete v2.1.0 JSON schema (Spotlight/Oral + greenfield bootstrap + resource footprint + Stage A/B)
    │       ├── prompt-templates.md                     # Standalone copy-paste zero-hypothesis templates (Turns 0–6)
    │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
    ├── ml-experiment-execution/                        # Steps 7–9: Empty dir -> repo scaffold -> verified baseline -> locked eval harness -> Stage A->B execution
    │   ├── SKILL.md
    │   └── references/execution-protocols.md
    ├── ml-oral-writing-rebuttal/                       # Steps 10–12: Zero-draft LaTeX/.bib bootstrap -> claim provenance -> red-team rebuttal & talk storyboard
    │   └── SKILL.md
    └── ml-experiment-audit/                            # Cross-cutting 4-mode deterministic audit (including greenfield baseline-verified diff check) + ml-sac-reviewer
        └── SKILL.md
```

---

## Greenfield Zero-to-Spotlight Pipeline

1. **Step 0 (`ml-resource-profiler`):** Input only your **broad interest areas** (+ target track/deadline). Profiles local or cluster GPUs/VRAM (`T0`, `T1A <=8GB`, `T1B 12–24GB`, `T2`–`T4`), 75% safe free disk (`S0`–`S3`), and boolean-only API keys/USD caps (`A0`–`A3`), then identifies asymmetric winning sub-niches and feasible Spotlight/Oral archetypes.
2. **Steps 1–6 (`ml-spotlight-ideation`):** Starts with **zero human hypothesis**—harvests real recent papers/datasets/baselines (never hallucinated from memory), runs an optional 1–2h **zero-hypothesis exploratory micro-probe** to collect real failure slices when literature is thin, generates competing Spotlight/Oral hypotheses with Same-Test Prediction Matrices, rescues Poster-Ceiling batches, runs the SAC kill-gate, and outputs a greenfield Stage A/B pre-registration JSON.
3. **Steps 7–9 (`ml-experiment-execution`):** Starts from an **empty directory (zero initial code)**—scaffolds a clean git repo, verifies real datasets & split hashes within disk limits, builds and reproduces the strongest matched baseline first (`baseline-verified`), locks `eval/` read-only, wires SQLite API caching + dollar circuit-breakers for AI agents, and gates Stage A → Stage B strictly on statistical, guardrail, and cost-parity audits.
4. **Steps 10–12 (`ml-oral-writing-rebuttal`):** Starts with **zero initial manuscript**—bootstraps conference `.tex` + verified `.bib` + log-driven plotting scripts from scratch, enforces Claim-to-Provenance mapping, audits LaTeX grounding, preps red-team rebuttals, and storyboards 5-min Spotlight / 15-min Oral talks.
5. **Cross-Cutting (`ml-experiment-audit` + `ml-sac-reviewer`):** 4-mode deterministic scripts + strictly read-only fresh-context Senior Area Chair reviews at every gate.

---

## Installation

### Claude Code
```bash
claude plugin marketplace add Vijayavallabh/empirical-ml-research
claude plugin install empirical-ml-research@empirical-ml-research-marketplace
```
To update an existing install:
```bash
claude plugin marketplace update empirical-ml-research-marketplace
claude plugin update empirical-ml-research@empirical-ml-research-marketplace
```
Available slash commands: `/empirical-ml-research:ml-resource-profiler`, `/empirical-ml-research:ml-spotlight-ideation`, `/empirical-ml-research:ml-experiment-execution`, `/empirical-ml-research:ml-oral-writing-rebuttal`, `/empirical-ml-research:ml-experiment-audit`, plus subagent `empirical-ml-research:ml-sac-reviewer`.

### Google Antigravity
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

---

## Running Profilers, Validators & Tests

```bash
# 1. Profile local machine (or pass cluster overrides) — strictly boolean API presence, zero secrets printed
python scripts/profile_environment.py \
  --target-track main_spotlight_oral \
  --gpu-hours 40 --api-budget-usd 50 --timeline-days 30 \
  --output resource_profile.json

# 2. Validate greenfield hypothesis & Stage A/B spec against resource profile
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
