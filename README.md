# Empirical ML Research — Plugin for Claude Code & Antigravity

A dual-compatible plugin for **Claude Code** and **Google Antigravity** built for empirical machine learning researchers targeting **NeurIPS, ICLR, and ICML main-track** submissions (testable predictions about models, data, training, or evaluation—not mathematical conjectures or proof plans).

Every workflow gate, recovery protocol, subagent rubric, and deterministic validator in this bundle is grounded in directly inspected firsthand sources ([source-evidence.md](./skills/ml-hypothesis-workflow/references/source-evidence.md)).

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                 # Claude Code plugin manifest
│   └── marketplace.json                            # Claude Code marketplace catalog
├── plugin.json                                     # Antigravity plugin manifest
├── assets/logo.svg                                 # High-contrast square vector icon
├── rules/AGENTS.md                                 # Always-on epistemic guardrails (Antigravity)
├── agents/
│   └── ml-area-chair.md                            # Strictly read-only fresh-context Area Chair subagent (Claude Code)
├── scripts/
│   ├── validate_hypothesis_spec.py                 # Validates Same-Test Prediction Matrix, Turn 6 spec & access consistency
│   ├── audit_results_log.py                        # Audits TSV/CSV/JSON logs (baseline parity, Welch SE_diff, guardrails)
│   └── audit_latex_grounding.py                    # Audits .tex/.bib citations, figures, duplicate sections & placeholders
└── skills/
    ├── ml-hypothesis-workflow/                     # 6-turn hypothesis & kill-test workflow (with entry router)
    │   ├── SKILL.md
    │   └── references/
    │       ├── spec-schema.json                    # Concrete JSON schema for validate_hypothesis_spec.py
    │       ├── prompt-templates.md                 # Standalone copy-paste templates
    │       └── source-evidence.md                  # Verified empirical findings + URLs + power caveats
    ├── ml-stage-playbooks/                         # 7-stage input contracts, understanding checks & deliverables
    │   ├── SKILL.md
    │   └── references/stage-prompts-and-failures.md
    └── ml-experiment-audit/                        # Orchestrates deterministic validators + ml-area-chair review
        └── SKILL.md
```

---

## Installation

### Claude Code

#### Option 1: Install from GitHub Marketplace (Recommended)

From your terminal:
```bash
claude plugin marketplace add Vijayavallabh/empirical-ml-research
claude plugin install empirical-ml-research@empirical-ml-research-marketplace
```

Or inside a Claude Code session:
```text
/plugin marketplace add Vijayavallabh/empirical-ml-research
/plugin install empirical-ml-research@empirical-ml-research-marketplace
```

#### Option 2: Load a Local Clone Directly

```bash
git clone https://github.com/Vijayavallabh/empirical-ml-research.git
claude --plugin-dir ./empirical-ml-research
```

#### Available Claude Code Slash Commands & Subagent

- `/empirical-ml-research:ml-hypothesis-workflow` — Interactive 6-turn hypothesis & kill-test workflow
- `/empirical-ml-research:ml-stage-playbooks` — Stage input contracts, understanding checks, and deliverable schemas
- `/empirical-ml-research:ml-experiment-audit` — Pre-flight, diff, log, and LaTeX audit orchestration
- **`empirical-ml-research:ml-area-chair`** subagent — Strictly read-only (`Read, Grep, Glob`), fresh-context Area Chair reviewer

#### Optional: Always-On `CLAUDE.md` + Read-Only Eval Harness Guard

Copy [rules/AGENTS.md](./rules/AGENTS.md) into your ML project's `CLAUDE.md` to enforce the 5 epistemic rules on every turn, and add a `deny` rule in `.claude/settings.json` to deterministically lock evaluation scripts:

```json
{
  "permissions": {
    "deny": ["Edit(./prepare.py)", "Edit(./eval/**)"]
  }
}
```

---

### Google Antigravity

#### Global Install
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

#### Single-Workspace Install
```bash
git clone https://github.com/Vijayavallabh/empirical-ml-research.git .agents/plugins/empirical-ml-research
```

---

## Running Validators & Tests

```bash
# 1. Validate a Turn 3/4/6 hypothesis & pre-registration JSON spec
python scripts/validate_hypothesis_spec.py \
  --input skills/ml-hypothesis-workflow/references/spec-schema.json

# 2. Audit experiment logs (TSV, CSV, or JSON) with guardrail regression check
python scripts/audit_results_log.py \
  --input path/to/results.tsv \
  --metric val_bpb --direction lower \
  --guardrail-col memory_gb --guardrail-direction lower --guardrail-max-regression 10

# 3. Audit LaTeX manuscript citations, figures, sections, and environments
python scripts/audit_latex_grounding.py \
  --tex path/to/paper.tex --bib path/to/references.bib --fig-dir path/to/figures

# 4. Run full self-test suite + strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
```

## License

MIT License — see [LICENSE](./LICENSE).
