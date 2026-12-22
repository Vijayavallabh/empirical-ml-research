# Empirical ML Spotlight Hypothesis Engine — Plugin for Claude Code & Antigravity

A focused, brutally honest, anti-drift **v3.10.0** plugin for **Claude Code** and **Google Antigravity** built around a tight two-skill scientific discovery loop for **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track):

1. **`ml-spotlight-hypothesis`** — Starts from **only broad interest areas** (no initial hypothesis, no initial code) and **your stated ground-truth resources**, reasoning from **first principles all the way down to paper search**: decomposes every query into domain-neutral **`concept_primitive` + `target_assumption`** primitives before writing surface keywords, breaks every debate, gap, and hypothesis down into atomic assumptions (`invariant | verified | untested_linchpin | fragile_convention`), and **distills simpler, clearer `<=12`-word titles**—paired with **3-point 4-axis literature harvesting**, **interest-area-adaptive orthogonal basins**, **cross-domain synthesis**, the **ex-ante surprising / hindsight-obvious** bar, and **brand-new isolated Devil's Advocate & SAC subagents**.
2. **`ml-result-iteration`** — Audits raw experimental results with **exact Welch-Satterthwaite `df` & `p`**, **Holm-Bonferroni multiplicity**, **negative-control & survivorship guards**, **TOST equivalence**, and **10% spend parity**; maps outcomes back to **atomic assumption statuses** to expose remaining Spotlight/Oral gaps and tighten the **distilled working title**; spawns **brand-new Devil's Advocate & SAC subagents**; enforces a **hard 2-round non-confirmed brake**; and proposes Stage-B elevations or orthogonal basin / cross-domain bridge jumps on disjoint splits.

You run the experiments and write the paper yourself—this plugin stays laser-focused on **anti-drift hypothesis discovery, falsifiable test design, and closed-loop post-result learning**.

## How the Plugin Prevents Agent Drift, Scoops & Statistical Hallucinations

| Typical LLM Research Failure | Structural Defense |
| :--- | :--- |
| Anchors on one narrow paper, surface buzzwords/acronyms, or positive-only echo chambers | **Concept-Space 3-Point, 4-Axis Literature Engine (`scripts/lit_harvest.py`):** Decomposes queries into domain-neutral `concept_primitive` + `target_assumption` objects BEFORE writing surface keywords across all 3 points: Point 1 scans 40–80 papers via public arXiv + OpenAlex + per-basin citation snowballing across `>=3` **interest-area-derived orthogonal basins**, pro + contra stances, 3 time horizons, and cross-community synonyms (with automatic ML `--arxiv-cats` bypass on `bridge:*` distant-field queries in Turn 2) → compact full-text reads; Point 2 runs a mandatory 15–30 paper Turn-5 concept-space scoop-check + top-hit full-text inspection; Point 3 runs triggered 10–25 paper checks on basin jumps, anomalies, and Stage-B escalations. |
| Shrinks *question importance* to fit small GPU/API budget | **Macro Question First, Compact Apparatus Second:** Keep the question field-wide and memorable; shrink only the controlled test apparatus. Validator enforces cumulative `Stage A + Stage B <= user_resources` and `timeline_days` wall-clock feasibility. |
| Stacks jargon qualifiers, hides fragile assumptions, or writes bloated Poster-level titles | **First-Principles Assumption Decomposition + Title Distillation + Cross-Domain 2×2 Bar:** Every turn breaks hypotheses into atomic `first_principles_assumptions` (`invariant | verified | untested_linchpin | fragile_convention` + `if_false`), validates crisp `<=12`-word `distilled_title` clarity, harvests distant-field `bridge:*` invariants at Turn 2, and enforces `anti_niche_audit.why_natural_in_hindsight` (surprising ex ante, natural once shown). |
| Sugar-coats weak ideas, noisy `n=3` wins, or self-critiques in a biased chat | **Brand-New Isolated Devil's Advocate (`ml-devils-advocate`) + SAC (`ml-sac-reviewer`) + Exact Stats:** Every devil's advocate scenario and SAC gate spawns a **brand-new read-only subagent** reading neutral files only (hard-enforced by `devils_advocate_audit.fresh_subagent_used == true`); SAC explicitly rules `SUSTAINED`/`OVERRULED` on DA's kill-argument; `audit_results_log.py` uses unrounded Welch-Satterthwaite `df` (`t_0.05 = 2.78–4.30` at `n=3`), Holm-Bonferroni across all attempted arms & subgroups, survivorship guards (`--fail-value`), negative-control checks, and crash-inclusive `10%` spend parity. |
| Tunnels into micro-patches or reuses error-slice splits | **Hard 2-Round Non-Confirmed Brake & Disjoint Split Guard:** `validate_hypothesis_spec.py` errors on `>=2` consecutive non-confirmed rounds staying in `parent_basin`, slug-normalized re-entry into `abandoned_basins`, exact/fuzzy repeats of `falsified_hypotheses`, or reusing `used_splits`—while resetting the streak on confirmed Stage-A wins and allowing `consensus_refutation_pivot: true` strictly on `parent_basin` clean nulls. |

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v3.10.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v3.10.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Lean always-on rules in Antigravity (<5 KB; mirrored inline in both SKILL.md files for Claude Code)
├── agents/
│   ├── ml-devils-advocate.md                           # Fresh-context read-only Devil's Advocate red-teamer (native in Claude Code; invoke_subagent rubric in Antigravity)
│   └── ml-sac-reviewer.md                              # Fresh-context read-only Senior Area Chair reviewer (native in Claude Code; invoke_subagent rubric in Antigravity)
├── scripts/
│   ├── lit_harvest.py                                  # Zero-key arXiv + OpenAlex concept-space 4-axis harvester, per-basin snowballer, bridge-cat bypass & diversity auditor
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, atomic assumptions, distilled_title, lit_review_audit (incl. concept_primitives_searched), DA, disjoint splits, budgets & anti-tunneling
│   └── audit_results_log.py                            # Unrounded Welch df/p, Holm-Bonferroni (arms + subgroups), survivorship, controls, TOST equivalence & spend parity
├── skills/
│   ├── ml-spotlight-hypothesis/                        # Skill 1: Interest areas + ground-truth resources -> 4-axis harvest -> cross-domain Spotlight/Oral spec.json
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── spec-schema.json                        # Standalone Round-1 Spotlight/Oral JSON schema (with cross_domain_bridge & devils_advocate_audit)
│   │       ├── archetypes-and-resources.md             # 2×2 Hindsight-Obviousness matrix, cross-domain bisociation & interest-area basin examples
│   │       ├── prompt-templates.md                     # Standalone copy-paste Turns 0–6 anti-drift templates
│   │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
│   └── ml-result-iteration/                            # Skill 2: Audit results -> 2-round brake & fresh DA -> persistent ledger -> Round k+1 next_round_spec.json
│       ├── SKILL.md
│       └── references/
│           ├── next-round-spec-schema.json             # Standalone Round >= 2 JSON schema with iteration_context, used_splits & abandoned_basins
│           └── iteration-playbooks.md                  # Outcome-branching playbooks, full Budget/Basin Hypothesis Ledger & copy-paste Prompts A–D
└── tests/
    └── test_plugin.py                                  # Comprehensive offline deterministic unit test suite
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
Slash commands: `/empirical-ml-research:ml-spotlight-hypothesis`, `/empirical-ml-research:ml-result-iteration` | Read-only subagents (always spawned fresh): `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-sac-reviewer`.

### Google Antigravity
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```
*(In Antigravity, `rules/AGENTS.md` is auto-loaded always-on, and both skills spawn brand-new read-only subagents via `invoke_subagent` using `agents/ml-devils-advocate.md` and `agents/ml-sac-reviewer.md`.)*

---

## Running Scripts, Validators & Tests (Single-Line, Bash & PowerShell Compatible)

*(Use `python` on Windows and `python3` on macOS/Linux.)*

```bash
# 1. Harvest a concept-space 4-axis literature scan (arXiv + OpenAlex + per-basin snowballing, zero API keys; pass --queries-file with {axis, concept_primitive, target_assumption, query} objects or inline --query; bridge:* auto-bypasses ML --arxiv-cats)
python scripts/lit_harvest.py search --queries-file queries.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md

# 2. Validate Round-1 and Round-2+ hypothesis / iteration specs
python scripts/validate_hypothesis_spec.py --input skills/ml-spotlight-hypothesis/references/spec-schema.json
python scripts/validate_hypothesis_spec.py --input skills/ml-result-iteration/references/next-round-spec-schema.json

# 3. Audit experiment results logs (exact Welch df/p, Holm-Bonferroni, controls, subgroups, survivorship, TOST equivalence, 10% spend parity)
python scripts/audit_results_log.py --input path/to/results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --guardrail-col latency_s --guardrail-direction lower --guardrail-max-regression 10 --cost-col api_cost_usd --cost-budget 150 --fail-value 0.0

# 4. Run full self-test suite + strict Claude Code manifest validations (both marketplace and plugin manifests)
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict .claude-plugin/plugin.json
```

## License

MIT License — see [LICENSE](./LICENSE).
