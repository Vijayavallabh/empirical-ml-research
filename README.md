# Empirical ML Research — Plugin for Claude Code & Antigravity

A dual-compatible plugin for **Claude Code** and **Google Antigravity** built for empirical machine learning researchers targeting **NeurIPS, ICLR, and ICML main-track** submissions (testable predictions about models, data, training, or evaluation—not mathematical conjectures or proof plans).

Every workflow gate, weak-batch recovery strategy, subagent rubric, and deterministic validator in this bundle is grounded in verified firsthand sources:
- **Main-track ML conference studies:** Si et al. (*ICLR 2025 Poster* & *ICLR 2026: The Ideation–Execution Gap*), Wijk et al. (*RE-Bench, ICML 2025 Spotlight*), Huang et al. (*POPPER, ICML 2025*), Starace et al. (*PaperBench, ICML 2025*), Huang et al. (*MLAgentBench, ICML 2024*), Tang et al. (*HKUDS AI-Researcher, NeurIPS 2025 Spotlight*).
- **Additional peer-reviewed & firsthand engineering sources:** Liu et al. (*HypoRefine, ACL 2025*) / Zhou et al. (*HypoGeniC, EMNLP 2024 Workshop*), Sakana AI (*The AI Scientist* v1/v2 & ICLR 2025 *ICBINB* Workshop Experiment), Andrej Karpathy (`karpathy/autoresearch`, `program.md`), Nicholas Carlini (*"How I Use 'AI'"*), and Anthropic Engineering (*Best practices for Claude Code*).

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
│   └── ml-area-chair.md                            # Fresh-context NeurIPS/ICLR/ICML Area Chair subagent
└── skills/
    ├── ml-hypothesis-workflow/                     # 6-turn hypothesis & first kill-test workflow
    │   ├── SKILL.md
    │   ├── references/prompt-templates.md          # Copy-paste prompts + recovery follow-ups
    │   ├── references/source-evidence.md           # Verified empirical numbers & failure taxonomy
    │   └── scripts/validate_hypothesis_spec.py     # Deterministic JSON spec validator
    ├── ml-stage-playbooks/                         # 7-stage inputs, checks & failure playbooks
    │   ├── SKILL.md
    │   └── references/stage-prompts-and-failures.md
    └── ml-experiment-audit/                        # Pre-flight, diff & post-run Area Chair audit
        ├── SKILL.md
        └── scripts/audit_results_log.py            # Deterministic TSV/CSV/JSON results auditor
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

Or inside an interactive Claude Code session:
```text
/plugin marketplace add Vijayavallabh/empirical-ml-research
/plugin install empirical-ml-research@empirical-ml-research-marketplace
```

#### Option 2: Load a Local Clone Directly (No Marketplace)

```bash
git clone https://github.com/Vijayavallabh/empirical-ml-research.git
claude --plugin-dir ./empirical-ml-research
```

#### Available Claude Code Slash Commands & Subagent

Once installed, the plugin exposes:
- `/empirical-ml-research:ml-hypothesis-workflow` — Run the 6-turn hypothesis & kill-test workflow
- `/empirical-ml-research:ml-stage-playbooks` — Stage-specific inputs, understanding checks, and failure playbooks
- `/empirical-ml-research:ml-experiment-audit` — Pre-flight, diff, and post-run results audit
- **`empirical-ml-research:ml-area-chair`** subagent — Delegate independent, fresh-context NeurIPS/ICLR/ICML Area Chair reviews (`"Use the ml-area-chair agent to audit my experiment plan and diff"`)

#### Optional: Always-On `CLAUDE.md` + Read-Only Eval Harness Guard

Because Claude Code plugins load skills and agents on demand rather than injecting global `CLAUDE.md` rules, copy [rules/AGENTS.md](./rules/AGENTS.md) into your ML project's `CLAUDE.md` if you want those 5 epistemic guardrails active on every turn.

To deterministically lock a read-only evaluation script (e.g., `prepare.py` or `eval/`) in a research repo, add a `deny` rule to your project's `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Edit(./prepare.py)", "Edit(./eval/**)"]
  }
}
```

---

### Google Antigravity

#### Option 1: Install globally in Antigravity

```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

#### Option 2: Install inside a single research workspace

```bash
git clone https://github.com/Vijayavallabh/empirical-ml-research.git .agents/plugins/empirical-ml-research
```

---

## Core Guardrails Built Into This Plugin

1. **Same-Test Prediction Rule:** Competing hypotheses must predict *different* empirical outcomes under the same controlled test; terminology or method swaps with identical test predictions are flagged and merged.
2. **Escape Weak First Batches Without "Try Harder":** Replaces generic "be more creative" prompts (empirically shown to collapse to ~5% unique ideas and degrade post-execution scores) with shared-assumption negation, contradictory/mispredicted error-slice grounding, fresh context resets, and an explicit `"NO TEST-WORTHY HYPOTHESIS YET"` gate.
3. **Fresh-Context Area Chair Review & Deterministic Verification:** Ships an isolated `ml-area-chair` subagent plus deterministic Python validators checking black-box/white-box consistency, baseline-first logging, multi-seed variance, Popperian implication validity, and raw execution evidence.

## Running Validators & Tests

```bash
# Validate a hypothesis + Turn 6 pre-registration JSON spec
python skills/ml-hypothesis-workflow/scripts/validate_hypothesis_spec.py --input path/to/spec.json

# Audit a results.tsv / CSV / JSON experiment log
python skills/ml-experiment-audit/scripts/audit_results_log.py \
  --input path/to/results.tsv --metric val_bpb --direction lower

# Run the plugin self-test suite
python -m unittest discover -s tests -v

# Validate Claude Code plugin & marketplace manifests
claude plugin validate --strict .
```

## License

MIT License — see [LICENSE](./LICENSE).
