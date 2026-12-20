# Empirical ML Spotlight Hypothesis Engine — Plugin for Claude Code & Antigravity

A focused, dual-compatible **v3.0.0** plugin for **Claude Code** and **Google Antigravity** built around a tight two-skill scientific discovery loop for **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track):

1. **Generate the strongest hypothesis** starting from **only broad interest areas** (no initial hypothesis, no initial code) and **your stated ground-truth resources** (compute, disk space, API keys/dollar budget, timeline).
2. **Learn from your experimental results** (metrics, multi-seed logs, failure slices, null outcomes) to update a persistent Hypothesis Ledger and propose sharper next-round hypotheses, refutations, or Spotlight/Oral elevations.

You run the experiments and write the paper yourself—this plugin stays laser-focused on **hypothesis discovery, falsifiable test design, and closed-loop post-result iteration**.

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v3.0.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v3.0.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Always-on hypothesis, resource & epistemic guardrails
├── agents/
│   └── ml-sac-reviewer.md                              # Read-only Senior Area Chair / Oral Committee reviewer (Claude Code)
├── scripts/
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, user_resources feasibility, Same-Test Matrix & iteration novelty
│   └── audit_results_log.py                            # Audits TSV/CSV/JSON experiment results (Welch SE_diff, guardrails, spend parity, outcome regime)
└── skills/
    ├── ml-spotlight-hypothesis/                        # Skill 1: Interest areas + user-stated resources -> best Spotlight/Oral hypothesis & test spec
    │   ├── SKILL.md
    │   └── references/
    │       ├── spec-schema.json                        # Concrete v3.0.0 JSON schema (user_resources + Spotlight hypotheses + Stage A/B test design)
    │       ├── archetypes-and-resources.md             # 6 Spotlight/Oral archetypes mapped to user-stated compute, disk & API budgets
    │       ├── prompt-templates.md                     # Standalone copy-paste Turns 0–6 templates
    │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
    └── ml-result-iteration/                            # Skill 2: Audit experimental results & error slices -> update ledger -> next-round hypotheses/improvements
        ├── SKILL.md
        └── references/
            └── iteration-playbooks.md                  # Outcome-branching playbooks, Hypothesis Ledger template & copy-paste iteration prompts
```

---

## The Two-Skill Closed Discovery Loop

1. **`ml-spotlight-hypothesis` (Round 1 — Zero Hypothesis, Zero Code):**
   - Give only your **interest areas** and **ground-truth resources** (GPUs/VRAM, compute hours, disk space GB, available API keys & USD cap, timeline, and `main_spotlight_oral` vs. explicit `workshop_oral`).
   - Scouts real frontier literature (never hallucinated from memory), mines field-leverage gaps (plus optional tiny micro-probes if literature is thin), generates 4 competing mechanistic hypotheses + a Same-Test Prediction Matrix, escapes weak/Poster-Ceiling batches, runs the SAC kill-gate, and outputs a validated falsifiable test spec ready for you to run.
2. **`ml-result-iteration` (Rounds 2..N — Learn From Results & Elevate):**
   - Paste your raw results, error slices, or experiment log (`results.tsv` / `.csv` / `.json`).
   - Audits statistical separation (`SE_diff`, Welch `t`), guardrail regressions, and compute/API spend parity via `audit_results_log.py`; updates a persistent **Hypothesis Ledger** so dead ideas are never repeated; and branches cleanly by outcome:
     - **Null / Falsified:** Check bug vs. real null → pivot via error-slice reframing or convert clean falsification into a `consensus_refutation` / `evaluation_expose` Spotlight hypothesis.
     - **Strong Support:** Elevate beyond Poster-Ceiling via **mechanism simplification**, **cross-model / scaling generalization predictions**, and **failure-boundary predictions** (proving *where* the hypothesis must break).
     - **Partial / Subgroup Split:** Formulate competing regime-boundary hypotheses explaining the exact split.
     - **Guardrail / Cost Regression or Low Power:** Design minimal matched-cost redesigns or exact power-tightening reruns.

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
Available slash commands:
- `/empirical-ml-research:ml-spotlight-hypothesis` — Generate & stress-test the best Spotlight/Oral (or explicit Workshop Oral) hypothesis from interest areas + stated resources
- `/empirical-ml-research:ml-result-iteration` — Audit results, update Hypothesis Ledger & generate stronger next-round hypotheses/improvements
- Subagent: `empirical-ml-research:ml-sac-reviewer` (strictly read-only `Read, Grep, Glob`)

### Google Antigravity
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

---

## Running Validators & Tests

```bash
# 1. Validate a hypothesis & test-design JSON spec (including user_resources & iteration_context checks)
python scripts/validate_hypothesis_spec.py \
  --input skills/ml-spotlight-hypothesis/references/spec-schema.json

# 2. Audit experiment results logs before running ml-result-iteration
python scripts/audit_results_log.py \
  --input path/to/results.tsv --metric val_bpb --direction lower \
  --guardrail-col memory_gb --guardrail-direction lower --guardrail-max-regression 10 \
  --cost-col api_cost_usd --cost-budget 50

# 3. Run full self-test suite + strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
```

## License

MIT License — see [LICENSE](./LICENSE).
