# Empirical ML Spotlight Hypothesis Engine — Plugin for Claude Code & Antigravity

A focused, brutally honest, anti-drift **v3.14.0** plugin for **Claude Code** and **Google Antigravity** built around a tight two-skill scientific discovery loop powered by **100% dynamic bottom-up corpus discovery** (zero pre-baked basin taxonomies!) and **per-turn parallel subagent swarms (4 specialized read-only roles)** for **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track):

1. **`ml-spotlight-hypothesis`** — Starts from **only broad interest areas** (no initial hypothesis, no initial code, and **no pre-baked basin buckets**) and **your stated ground-truth resources**, deploying **dynamically scaled parallel subagent swarms at EVERY turn** (`ml-frontier-scout`, strictly isolated `ml-basin-ideator`, 2–4 single-mission `ml-devils-advocate` panels, and 2-chair unanimous `ml-sac-reviewer` panels): Turn 0 runs an unanchored multi-lens sweep (`probe:*` / `seed:*`) across **papers + technical blogs, lab reports/system cards, OpenReview critiques, and public repos**; Turn 1 discovers orthogonal basins and their count **strictly bottom-up from the harvested corpus** (`--mode emergent_basins`, `< 0.7` Jaccard); Turn 2 discovers cross-domain donor disciplines dynamically from unchained concept-primitive probes; and Turn 3 fans out 1 isolated ideator per corpus-emergent basin/bridge to distill crisp `<=12`-word titles toward **surprising ex ante / hindsight-obvious** Spotlight/Oral specs.
2. **`ml-result-iteration`** — Audits raw experimental results with **exact Welch-Satterthwaite `df` & `p`**, **Holm-Bonferroni multiplicity**, **negative-control & survivorship guards**, **TOST equivalence**, and **10% spend parity**; maps outcomes back to **atomic assumption statuses** to expose remaining Spotlight/Oral gaps and tighten the **distilled working title**; deploys **parallel `POST_RESULT_SKEPTIC` DAs, 3–5 post-result paper/blog/report/repo scouts, 3–4 isolated `ml-basin-ideator`s, 2–3 `PRE_RUN_RED_TEAM` DAs, and 2 unanimous SAC chairs**; enforces a **hard 2-round non-confirmed brake**; and proposes Stage-B elevations or orthogonal basin / cross-domain bridge jumps on disjoint splits.

You run the experiments and write the paper yourself—this plugin stays laser-focused on **anti-drift hypothesis discovery, falsifiable test design, and closed-loop post-result learning**.

## How the Plugin Prevents Agent Drift, Scoops & Statistical Hallucinations

| Typical LLM Research Failure | Structural Defense |
| :--- | :--- |
| Anchors on one narrow paper, invents pre-harvest basin taxonomies from LLM priors, or misses un-arXived practitioner insights | **Zero-Taxonomy Turn-0 Multi-Lens Scouts → Bottom-Up Turn-1 Emergent Basins (`scripts/lit_harvest.py`):** Turn 0 NEVER pre-invents basins—parallel `EXPLORATORY_LENS_SCOUT`s sweep by evidence lens (`probe:landscape`, `probe:bleeding_edge`, `probe:critique`, `probe:synonym`, `probe:reports_blogs`, `probe:openreview_repos`, plus `seed:<user_phrase>`) across **papers + domain-active blogs, lab reports, OpenReview critiques, and repos** (`--extra-sources`, Grey-Lit Epistemic Guard). Turn 1 discovers orthogonal basins and their count **strictly bottom-up from the corpus** (`--mode emergent_basins`, `< 0.7` Jaccard) and spawns 1 `FULL_TEXT_DIGEST_READER` per 2–3 top sources; Turn 2 discovers unrelated donor disciplines dynamically from unchained concept-primitive probes; Turn 5 & 6 run parallel scoop and live grounding scouts. |
| Shrinks *question importance* to fit small GPU/API budget | **Macro Question First, Compact Apparatus Second:** Keep the question field-wide and memorable; shrink only the controlled test apparatus. Validator enforces cumulative `Stage A + Stage B <= user_resources` and `timeline_days` wall-clock feasibility. |
| Collapses into 1-thread variations, stacks jargon qualifiers, or writes bloated Poster-level titles | **Strictly Isolated Parallel `ml-basin-ideator`s + Atomic Assumptions + Title Distillation + Earned 2×2 Bar:** Turn 3 & Step 4 spawn **4–6+ strictly isolated `ml-basin-ideator` subagents** (1 per orthogonal basin/bridge + 1 `MUNDANE_CONFOUNDER_DESIGNER`, zero sibling visibility) so diversity is genuine, not simulated; every turn breaks hypotheses into `2–5` atomic `first_principles_assumptions`, binds `target_assumption_ids`, enforces `<=12`-word `distilled_title`, and enforces `why_natural_in_hindsight`. |
| Sugar-coats weak ideas, skips spec audits, or simulates red-teaming in a biased chat | **Parallel 2–4 Single-Mission DA Panels + 2-Chair Unanimous SAC Panels + `subagent_coverage_audit` + Exact Stats:** Turn 5 drafts full `spec.json` BEFORE spawning a **3–4 parallel single-mission `ml-devils-advocate` panel** (`CONFOUNDER_AND_BASELINE`, `SCOOP_AND_GREY_LIT`, `ASSUMPTION_AND_HINDSIGHT`, `RESOURCE_AND_STATS`) and **2 parallel unanimous `ml-sac-reviewer` chairs** (Chair A Novelty/Distillation + Chair B Rigor/Baselines), enforced deterministically by `devils_advocate_audit`, `sac_review_audit` (`unanimous_contender`), and `subagent_coverage_audit`; `audit_results_log.py` enforces exact Welch `df`, Holm-Bonferroni (`m * k_sg`), per-subgroup survivorship, paired bootstrap CIs, controls, TOST equivalence, and `10%` spend parity. |
| Tunnels into micro-patches, launders basin slugs, or reuses error-slice splits | **Hard 2-Round Non-Confirmed Brake, Concept-Primitive Guard & Disjoint Split Guard:** `validate_hypothesis_spec.py` errors on `>=2` consecutive non-confirmed rounds staying in `parent_basin`, slug/token-overlap re-entry into `abandoned_basins` or `abandoned_concept_primitives`, re-assuming `falsified_assumptions`, exact/fuzzy repeats of `falsified_hypotheses` (exempting polarity-inverted refutation pivots), or omitting/reusing `evaluation_split_id` vs. `used_splits`—while resetting the streak on `strong_support` / `strong_support_equivalence`. |

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v3.14.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v3.14.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Lean always-on rules in Antigravity (<5 KB; mirrored inline in both SKILL.md files for Claude Code)
├── agents/
│   ├── ml-frontier-scout.md                            # Parallel read-only + web concept-space scout (papers, blogs, lab reports, OpenReview, repos, full-text digests, bridges, live grounding)
│   ├── ml-basin-ideator.md                             # Strictly isolated read-only single-basin / cross-domain bridge / mundane confounder ideator (zero sibling visibility)
│   ├── ml-devils-advocate.md                           # Parallel 2–4 single-mission read-only Devil's Advocate prosecutors (4 orthogonal attack lenses)
│   └── ml-sac-reviewer.md                              # Parallel 2-chair unanimous read-only Senior Area Chair panel (Chair A Novelty/Distillation + Chair B Rigor/Baselines)
├── scripts/
│   ├── lit_harvest.py                                  # Zero-key arXiv + OpenAlex + grey-lit (--extra-sources) concept-space 4-axis harvester, snowballer, bridge/synonym bypass & diversity auditor
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, atomic assumptions, distilled_title, lit_review_audit, DA + SAC panels, subagent_coverage_audit, disjoint splits, budgets & anti-tunneling
│   └── audit_results_log.py                            # Unrounded Welch df/p, Holm-Bonferroni (arms + m*k subgroups), per-subgroup survivorship, paired bootstrap CIs, controls, TOST equivalence/non-superiority & active+amortized spend parity
├── skills/
│   ├── ml-spotlight-hypothesis/                        # Skill 1: Interest areas + ground-truth resources -> per-turn parallel scout/ideator/DA/SAC swarms -> validated spec.json
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── spec-schema.json                        # Standalone Round-1 Spotlight/Oral JSON schema (assumptions, distilled_title, target_assumption_ids, DA/SAC panels & subagent_coverage_audit)
│   │       ├── archetypes-and-resources.md             # 2×2 Hindsight-Obviousness matrix, atomic assumptions, concept-space & grey-lit provenance, Per-Turn Parallel Subagent Swarm Map
│   │       ├── prompt-templates.md                     # Standalone copy-paste Turns 0–6 anti-drift templates with per-turn parallel subagents & grey-lit coverage
│   │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
│   └── ml-result-iteration/                            # Skill 2: Audit results -> parallel post-result DAs & scouts -> isolated ideators -> unanimous SAC panel -> next_round_spec.json
│       ├── SKILL.md
│       └── references/
│           ├── next-round-spec-schema.json             # Standalone Round >= 2 JSON schema with iteration_context, abandoned_concept_primitives, DA/SAC panels & subagent_coverage_audit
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
Slash commands: `/empirical-ml-research:ml-spotlight-hypothesis`, `/empirical-ml-research:ml-result-iteration` | Read-only parallel subagents (always spawned fresh): `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-basin-ideator`, `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-sac-reviewer`.

### Google Antigravity
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```
*(In Antigravity, `rules/AGENTS.md` is auto-loaded always-on, and both skills launch parallel subagents in the same turn via `invoke_subagent`: `TypeName="self"` strictly read-only+web for `agents/ml-frontier-scout.md`, and `TypeName="research"` for strictly offline read-only `agents/ml-basin-ideator.md`, `agents/ml-devils-advocate.md`, and `agents/ml-sac-reviewer.md`.)*

---

## Running Scripts, Validators & Tests (Single-Line, Bash & PowerShell Compatible)

*(Use `python` on Windows and `python3` on macOS/Linux.)*

```bash
# 1. Harvest an unanchored concept-space frontier scan (arXiv + OpenAlex + --extra-sources grey_lit.json; zero pre-baked basins or hardcoded --arxiv-cats!)
python scripts/lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
# 1b. Audit Turn-1 bottom-up corpus-emergent basins (verifies Jaccard < 0.7 without pre-baked menus)
python scripts/lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins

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
