# Empirical ML Research — Antigravity Plugin

A source-backed Antigravity plugin for empirical machine learning researchers targeting **NeurIPS, ICLR, and ICML main-track** submissions (testable predictions about models, data, training, or evaluation—not mathematical conjectures or proof plans).

Every workflow gate, recovery strategy, and audit script in this bundle is grounded in verified firsthand sources:
- **Main-track ML conference studies:** Si et al. (*ICLR 2025 Poster* & *ICLR 2026: The Ideation–Execution Gap*), Wijk et al. (*RE-Bench, ICML 2025 Spotlight*), Huang et al. (*POPPER, ICML 2025*), Starace et al. (*PaperBench, ICML 2025*), Huang et al. (*MLAgentBench, ICML 2024*), Tang et al. (*HKUDS AI-Researcher, NeurIPS 2025 Spotlight*).
- **Additional peer-reviewed & firsthand engineering sources:** Liu et al. (*HypoRefine, ACL 2025*) / Zhou et al. (*HypoGeniC, EMNLP 2024 Workshop*), Sakana AI (*The AI Scientist* v1/v2 & ICLR 2025 *ICBINB* Workshop Experiment), Andrej Karpathy (`karpathy/autoresearch`, `program.md`), Nicholas Carlini (*"How I Use 'AI'"*), and Anthropic Engineering (*Best practices for Claude Code*).

## What's Inside

```text
empirical-ml-research/
├── plugin.json                                     # Antigravity plugin manifest
├── assets/logo.svg                                 # High-contrast square vector icon
├── rules/AGENTS.md                                 # Always-on epistemic & verification guardrails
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

## Core Guardrails Built Into This Plugin

1. **Same-Test Prediction Rule:** Competing hypotheses must predict *different* empirical outcomes under the same controlled test; terminology or method swaps with identical test predictions are flagged and merged.
2. **Escape Weak First Batches Without "Try Harder":** Replaces generic "be more creative" prompts (empirically shown to collapse to ~5% unique ideas and degrade post-execution scores) with shared-assumption negation, contradictory/mispredicted error-slice grounding, fresh context resets, and an explicit `"NO TEST-WORTHY HYPOTHESIS YET"` gate.
3. **Pre-Flight & Post-Run Verification:** Deterministic Python validators enforce black-box/white-box access consistency, baseline-first logging, multi-seed variance checks, Popperian implication validity (`if H is false, h must not look positive`), and raw execution evidence.

## Installation

### Option 1: Install globally in Antigravity

Clone this repository into your Antigravity global plugins directory:

```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

### Option 2: Install inside a single research project workspace

```bash
git clone https://github.com/Vijayavallabh/empirical-ml-research.git .agents/plugins/empirical-ml-research
```

## Running the Deterministic Validators

```bash
# Validate a hypothesis + Turn 6 pre-registration JSON spec
python skills/ml-hypothesis-workflow/scripts/validate_hypothesis_spec.py --input path/to/spec.json

# Audit a results.tsv / CSV / JSON experiment log
python skills/ml-experiment-audit/scripts/audit_results_log.py \
  --input path/to/results.tsv --metric val_bpb --direction lower

# Run the plugin self-test suite
python -m unittest discover -s tests -v
```

## License

MIT License — see [LICENSE](./LICENSE).
