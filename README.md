# Empirical ML Spotlight Hypothesis Engine — Plugin for Claude Code & Antigravity

A focused, brutally honest, anti-drift **v3.4.0** plugin for **Claude Code** and **Google Antigravity** built around a tight two-skill scientific discovery loop for **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track):

1. **`ml-spotlight-hypothesis`** — Starts from **only broad interest areas** (no initial hypothesis, no initial code) and **your stated ground-truth resources** (compute, disk space, API keys/budget, timeline), using **3-point 4-axis literature harvesting**, **multi-basin macro search**, **human anti-niche filters**, and a **mandatory Turn-5 adversarial scoop-check**.
2. **`ml-result-iteration`** — Audits your raw experimental results with **exact Welch-Satterthwaite `df` & `p`-values**, **Holm-Bonferroni multiplicity**, **negative-control & survivorship checks**, and **subgroup split detection**; enforces a **hard 2-round anti-tunneling brake**; maintains a persistent **Budget- & Basin-Aware Hypothesis Ledger**; and proposes either **Spotlight/Oral elevations** or **orthogonal macro basin jumps** on disjoint evaluation splits.

You run the experiments and write the paper yourself—this plugin stays laser-focused on **anti-drift hypothesis discovery, falsifiable test design, and closed-loop post-result learning**.

## How the Plugin Prevents Agent Drift, Scoops & Statistical Hallucinations

| Typical LLM Research Failure | Structural Defense |
| :--- | :--- |
| Anchors on one narrow paper or positive-only echo chamber | **3-Point, 4-Axis Literature Engine (`scripts/lit_harvest.py`):** Point 1 scans 40–80 papers via public arXiv + OpenAlex + per-basin citation snowballing across `>=3` basins, pro + contra/negative stances, bleeding-edge + canonical + foundational horizons, and adjacent-field synonyms → 10–15 deep full-text reads; Point 2 runs a mandatory 15–30 paper Turn-5 recency-sorted scoop-check; Point 3 runs triggered 10–25 paper checks on basin jumps, anomalies, and Stage-B escalations. |
| Shrinks *question importance* to fit small GPU/API budget | **Macro Question First, Compact Apparatus Second:** Keep the question field-wide and memorable; shrink only the controlled test apparatus. Validator enforces cumulative `Stage A + Stage B <= user_resources`. |
| Stacks 4–5 jargon qualifiers ("adaptive X-aware Y-gated Z") | **3-Second Human Sniff Test + Deterministic Checks:** Enforces `<=20`-word plain hallway pitches, mandatory `first_experiment.anti_niche_audit`, strict `{up, down, flat}` predictions across `>=2` shared tests, and qualifier-stacking/patchwork warnings. |
| Sugar-coats weak ideas, noisy `n=3` wins, or dropped crashes | **Calibrated Brutal Honesty + Exact Small-Sample Stats:** Kills weak ideas with a 3/10 rejection meta-review; `audit_results_log.py` computes exact Welch-Satterthwaite `df` & `p` (`t_0.05 >= 2.78` at `n=3`, not `1.96`), Holm-Bonferroni `p_adj_holm`, per-condition completion/survivorship rates (`--fail-value`), negative-control checks (`--control-labels`), subgroup splits (`--subgroup-col`), and `10%` spend parity. |
| Tunnels into micro-patches after weak/null results | **Hard Anti-Tunneling Brake:** `validate_hypothesis_spec.py` errors on `>=2` consecutive non-confirmed rounds staying in `parent_basin`, re-entering `abandoned_basins`, or repeating falsified hypotheses (exact or fuzzy token overlap), while permitting an explicit `consensus_refutation_pivot: true` on clean nulls. |

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v3.4.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v3.4.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Lean always-on brutal honesty, anti-drift, lit-review & statistical rules
├── agents/
│   └── ml-sac-reviewer.md                              # Read-only Senior Area Chair reviewer (native in Claude Code; invoke_subagent rubric in Antigravity)
├── scripts/
│   ├── lit_harvest.py                                  # Zero-key arXiv + OpenAlex multi-axis harvester, per-basin snowballer & diversity auditor
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, lit_review_audit, cumulative user_resources, anti_niche_audit & anti-tunneling
│   └── audit_results_log.py                            # Exact Welch df/p, Holm-Bonferroni, survivorship/controls/subgroups, TOST, guardrails & spend parity
├── skills/
│   ├── ml-spotlight-hypothesis/                        # Skill 1: Interest areas + stated resources -> 4-axis lit harvest -> multi-basin Spotlight hypothesis
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── spec-schema.json                        # Standalone Round-1 Spotlight/Oral JSON schema
│   │       ├── archetypes-and-resources.md             # 6 Spotlight/Oral archetypes + Macro-Question-First examples by resource tier
│   │       ├── prompt-templates.md                     # Standalone copy-paste Turns 0–6 anti-drift templates
│   │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
│   └── ml-result-iteration/                            # Skill 2: Audit results -> anti-tunneling zoom-out -> persistent ledger -> Round k+1 hypotheses
│       ├── SKILL.md
│       └── references/
│           ├── next-round-spec-schema.json             # Standalone Round >= 2 JSON schema with iteration_context & abandoned_basins
│           └── iteration-playbooks.md                  # Outcome-branching playbooks, Budget/Basin Hypothesis Ledger & copy-paste prompts
└── tests/
    └── test_plugin.py                                  # Offline deterministic unit test suite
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
*(In Antigravity, both skills invoke the `agents/ml-sac-reviewer.md` rubric in a fresh read-only subagent via `invoke_subagent`.)*

---

## Running Scripts, Validators & Tests (Single-Line, Bash & PowerShell Compatible)

```bash
# 1. Harvest a wide 4-axis literature scan (arXiv + OpenAlex + per-basin snowballing, zero API keys)
python scripts/lit_harvest.py search --query "agent_coordination::multi-agent LLM debate fails" --query "evaluation_validity::LLM judge verbosity bias" --query "inference_scaling::test-time compute parallel sampling" --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --snowball-top 3 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md

# 2. Validate Round-1 and Round-2+ hypothesis / iteration specs
python scripts/validate_hypothesis_spec.py --input skills/ml-spotlight-hypothesis/references/spec-schema.json
python scripts/validate_hypothesis_spec.py --input skills/ml-result-iteration/references/next-round-spec-schema.json

# 3. Audit experiment results logs (exact Welch df/p, Holm-Bonferroni, controls, subgroups, survivorship, 10% spend parity)
python scripts/audit_results_log.py --input path/to/results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 150 --fail-value 0.0

# 4. Run full self-test suite + strict Claude Code manifest validations (both marketplace and plugin manifests)
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict .claude-plugin/plugin.json
```

## License

MIT License — see [LICENSE](./LICENSE).
