# Empirical ML Spotlight Hypothesis Engine — Plugin for Claude Code & Antigravity

A focused, brutally honest, anti-drift **v3.3.0** plugin for **Claude Code** and **Google Antigravity** built around a tight two-skill scientific discovery loop for **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track):

1. **`ml-spotlight-hypothesis`** — Starts from **only broad interest areas** (no initial hypothesis, no initial code) and **your stated ground-truth resources** (compute, disk space, API keys/budget, timeline), using **multi-basin macro search** and **human anti-niche filters** so agents don't drift into obscure, over-qualified local minima.
2. **`ml-result-iteration`** — Audits your raw experimental results (`SE_diff`, Welch `t`, guardrails, spend parity), enforces a **hard anti-tunneling brake** against endless micro-patching, updates a persistent Hypothesis Ledger (including retired `abandoned_basins`), and proposes either **Spotlight/Oral elevations** or **fresh-context basin jumps**.

You run the experiments and write the paper yourself—this plugin stays laser-focused on **anti-drift hypothesis discovery, falsifiable test design, and closed-loop post-result learning**.

## How `v3.1.0` Prevents Agent Niche-Drift & Local Minima

| Typical LLM Agent Drift | Structural Anti-Drift Defense in `v3.1.0` |
| :--- | :--- |
| Anchors on one narrow paper or shallow echo chamber | **3-Point, 4-Axis Literature Engine (`scripts/lit_harvest.py`):** Point 1 scans 40–80 papers via public arXiv + OpenAlex + citation snowballing across >=3 basins, pro + contra/negative stances, bleeding-edge + canonical + foundational horizons, and adjacent-field synonyms → 10–15 deep full-text reads; Point 2 runs a mandatory 15–30 paper Turn-5 adversarial scoop-check; Point 3 runs triggered 10–25 paper checks on basin jumps, unexpected anomalies, and Stage-B escalations. |
| Shrinks *question importance* to fit small GPU/API budget | **Macro Question First, Compact Apparatus Second:** Keep the question field-wide and memorable; shrink only the controlled test apparatus. |
| Stacks 4–5 jargon qualifiers ("adaptive X-aware Y-gated Z") | **3-Second Human Sniff Test + Validator Smell Check:** Enforces a plain <=20-word hallway pitch, `anti_niche_audit`, and automated qualifier-stacking/hyper-niche warnings. |
| Sugar-coats weak ideas, null/noisy results, or Poster-level wins | **Calibrated Brutal Honesty (Zero Sycophancy):** Kills dead/niche ideas bluntly with a 3/10 rejection prognosis, forbids spinning `t < 1.96` as an "encouraging trend," warns when Stage A is still only Poster-level, and holds ground under pushback unless new evidence closes the flaw (while forbidding invented nitpicks). |
| Tunnels into micro-patches after weak/null results | **Hard Anti-Tunneling Brake:** `validate_hypothesis_spec.py` **errors** on `>=2` consecutive non-confirmed rounds in the same basin or re-entering `abandoned_basins`; every iteration round includes an explicit escape-hatch / basin-jump option. |

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v3.3.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v3.3.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Always-on brutal honesty, anti-drift, 3-point lit-review & resource rules
├── agents/
│   └── ml-sac-reviewer.md                              # Read-only Senior Area Chair reviewer with 3-Second Human Sniff Test (Claude Code)
├── scripts/
│   ├── lit_harvest.py                                  # Zero-key arXiv + OpenAlex multi-axis harvester, citation snowballer & diversity auditor
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, lit_review_audit, basin diversity, anti_niche_audit, user_resources & anti-tunneling
│   └── audit_results_log.py                            # Audits TSV/CSV/JSON results (per-condition Welch t, guardrails, spend parity, iteration branch)
└── skills/
    ├── ml-spotlight-hypothesis/                        # Skill 1: Interest areas + stated resources -> multi-basin macro search -> best Spotlight/Oral hypothesis
    │   ├── SKILL.md
    │   └── references/
    │       ├── spec-schema.json                        # Concrete v3.1.0 JSON schema (field-wide multi-agent debate vs. matched-USD sampling example)
    │       ├── archetypes-and-resources.md             # 6 Spotlight/Oral archetypes + Macro-Question-First examples by resource tier
    │       ├── prompt-templates.md                     # Standalone copy-paste Turns 0–6 anti-drift templates
    │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
    └── ml-result-iteration/                            # Skill 2: Audit results -> anti-tunneling zoom-out -> ledger update -> next-round hypotheses/pivots
        ├── SKILL.md
        └── references/
            └── iteration-playbooks.md                  # Outcome-branching playbooks, Basin-Aware Hypothesis Ledger & copy-paste iteration prompts
```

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
Slash commands: `/empirical-ml-research:ml-spotlight-hypothesis`, `/empirical-ml-research:ml-result-iteration` | Subagent: `empirical-ml-research:ml-sac-reviewer`.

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
# 1. Harvest a wide 4-axis literature scan (arXiv + OpenAlex + citation snowballing, zero API keys)
python scripts/lit_harvest.py search \
  --query "agent_coordination::multi-agent LLM debate reasoning" \
  --query "agent_coordination::multi-agent debate fails matched compute" \
  --query "evaluation_validity::LLM judge verbosity bias calibration" \
  --query "inference_scaling::test-time compute parallel sampling scaling" \
  --per-query 8 --snowball-top 3 --mode wide_scan \
  --output lit_wide_scan.json --markdown-out lit_wide_scan.md

# 2. Validate a hypothesis / iteration spec JSON (anti-niche, lit_review_audit, user_resources, anti-tunneling)
python scripts/validate_hypothesis_spec.py \
  --input skills/ml-spotlight-hypothesis/references/spec-schema.json

# 3. Audit experiment results logs before running ml-result-iteration
python scripts/audit_results_log.py \
  --input path/to/results.tsv --metric pass_at_1 --direction higher \
  --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 \
  --cost-col api_cost_usd --cost-budget 150

# 4. Run full self-test suite + strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
```

## License

MIT License — see [LICENSE](./LICENSE).
