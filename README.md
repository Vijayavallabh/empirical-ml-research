# Empirical ML Spotlight Hypothesis Engine — Plugin for Claude Code & Antigravity

A focused, brutally honest, anti-drift **v3.12.0** plugin for **Claude Code** and **Google Antigravity** built around a tight two-skill scientific discovery loop for **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** submissions (with **`workshop_oral`** strictly as an explicit workshop-only track):

1. **`ml-spotlight-hypothesis`** — Starts from **only broad interest areas** (no initial hypothesis, no initial code) and **your stated ground-truth resources**, reasoning from **first principles all the way down to paper and grey-lit search**: decomposes every query into domain-neutral **`concept_primitive` + `target_assumption`** primitives before writing surface keywords across **papers + technical blogs, lab reports/system cards, OpenReview critiques, and public repos**, breaks every debate, gap, and hypothesis down into atomic assumptions (`invariant | verified | untested_linchpin | fragile_convention`), and **distills simpler, clearer `<=12`-word titles**—paired with **3-point 4-axis frontier harvesting**, **interest-area-adaptive orthogonal basins**, **cross-domain synthesis**, the **ex-ante surprising / hindsight-obvious** bar, and **brand-new isolated Devil's Advocate & SAC subagents**.
2. **`ml-result-iteration`** — Audits raw experimental results with **exact Welch-Satterthwaite `df` & `p`**, **Holm-Bonferroni multiplicity**, **negative-control & survivorship guards**, **TOST equivalence**, and **10% spend parity**; maps outcomes back to **atomic assumption statuses** to expose remaining Spotlight/Oral gaps and tighten the **distilled working title**; spawns **brand-new Devil's Advocate & SAC subagents**; enforces a **hard 2-round non-confirmed brake**; and proposes Stage-B elevations or orthogonal basin / cross-domain bridge jumps on disjoint splits.

You run the experiments and write the paper yourself—this plugin stays laser-focused on **anti-drift hypothesis discovery, falsifiable test design, and closed-loop post-result learning**.

## How the Plugin Prevents Agent Drift, Scoops & Statistical Hallucinations

| Typical LLM Research Failure | Structural Defense |
| :--- | :--- |
| Anchors on one narrow paper, surface buzzwords/acronyms, or misses un-arXived practitioner insights | **Concept-Space 3-Point, 4-Axis Frontier Engine (`scripts/lit_harvest.py`):** Decomposes queries into domain-neutral `concept_primitive` + `target_assumption` objects BEFORE writing surface keywords across **papers + technical blogs, lab reports/system cards, OpenReview critiques, and public repos** (`--extra-sources` with explicit `source_type` provenance and anti-hype guard—never treating unverified blog claims as `verified`): Point 1 scans 40–80 papers + 5–15 grey-lit sources across `>=3` **interest-area-derived orthogonal basins**, pro + contra stances, 3 time horizons, and cross-community synonyms (`bridge:*` + `*:synonym` auto-bypass ML `--arxiv-cats`) → `8–15` compact full-text reads (`full_text_digests.md`); Turn 2 runs `--mode bridge` distant-field harvest; Point 2 runs a mandatory 15–30 source Turn-5 brand-free + inverse-claim scoop-check (incl. recent lab blogs/reports/repos); Point 3 runs triggered 10–25 source checks on jumps, anomalies, and Stage-B escalations. |
| Shrinks *question importance* to fit small GPU/API budget | **Macro Question First, Compact Apparatus Second:** Keep the question field-wide and memorable; shrink only the controlled test apparatus. Validator enforces cumulative `Stage A + Stage B <= user_resources` and `timeline_days` wall-clock feasibility. |
| Stacks jargon qualifiers, hides fragile assumptions, or writes bloated Poster-level titles | **First-Principles Assumption Decomposition + Title Distillation + Earned Cross-Domain 2×2 Bar:** Every turn breaks hypotheses into `2–5` atomic `first_principles_assumptions` (`invariant | verified | untested_linchpin | fragile_convention` + `if_false`), binds `first_experiment.target_assumption_ids` directly to `untested_linchpin` IDs, enforces crisp `<=12`-word `distilled_title` clarity, harvests distant-field `bridge:*` invariants at Turn 2 (`donor_implied_prediction`), and enforces `anti_niche_audit.why_natural_in_hindsight` (surprising ex ante, natural once shown). |
| Sugar-coats weak ideas, skips spec audits, or self-critiques in a biased chat | **Brand-New Isolated Devil's Advocate (`ml-devils-advocate`) + SAC (`ml-sac-reviewer`) on Drafted Specs + Exact Stats:** Turn 5 drafts the full `spec.json` BEFORE spawning fresh DA + SAC (passing raw `lit_wide_scan.md` + `full_text_digests.md` too), hard-enforced by both `devils_advocate_audit` and `sac_review_audit`; `audit_results_log.py` uses unrounded Welch-Satterthwaite `df` (`t_0.05 = 2.78–4.30` at `n=3`), Holm-Bonferroni across all attempted arms & `m * k_sg` subgroups, per-subgroup survivorship guards, paired item-level bootstrap CIs (`--item-col`), negative-control checks, TOST equivalence / non-superiority, and active + amortized `10%` spend parity. |
| Tunnels into micro-patches, launders basin slugs, or reuses error-slice splits | **Hard 2-Round Non-Confirmed Brake, Concept-Primitive Guard & Disjoint Split Guard:** `validate_hypothesis_spec.py` errors on `>=2` consecutive non-confirmed rounds staying in `parent_basin`, slug/token-overlap re-entry into `abandoned_basins` or `abandoned_concept_primitives`, re-assuming `falsified_assumptions`, exact/fuzzy repeats of `falsified_hypotheses` (exempting polarity-inverted refutation pivots), or omitting/reusing `evaluation_split_id` vs. `used_splits`—while resetting the streak on `strong_support` / `strong_support_equivalence`. |

## What's Inside

```text
empirical-ml-research/
├── .claude-plugin/
│   ├── plugin.json                                     # Claude Code plugin manifest (v3.12.0)
│   └── marketplace.json                                # Claude Code marketplace catalog
├── plugin.json                                         # Antigravity plugin manifest (v3.12.0)
├── assets/logo.svg                                     # Vector plugin icon
├── rules/AGENTS.md                                     # Lean always-on rules in Antigravity (<5 KB; mirrored inline in both SKILL.md files for Claude Code)
├── agents/
│   ├── ml-devils-advocate.md                           # Fresh-context read-only Devil's Advocate red-teamer (native in Claude Code; invoke_subagent rubric in Antigravity)
│   └── ml-sac-reviewer.md                              # Fresh-context read-only Senior Area Chair reviewer (native in Claude Code; invoke_subagent rubric in Antigravity)
├── scripts/
│   ├── lit_harvest.py                                  # Zero-key arXiv + OpenAlex + grey-lit (--extra-sources) concept-space 4-axis harvester, snowballer, bridge/synonym bypass & diversity auditor
│   ├── validate_hypothesis_spec.py                     # Validates Spotlight/Oral bar, atomic assumptions, target_assumption_ids, distilled_title, lit_review_audit, DA + SAC audits, disjoint splits, budgets & anti-tunneling
│   └── audit_results_log.py                            # Unrounded Welch df/p, Holm-Bonferroni (arms + m*k subgroups), per-subgroup survivorship, paired bootstrap CIs, controls, TOST equivalence/non-superiority & active+amortized spend parity
├── skills/
│   ├── ml-spotlight-hypothesis/                        # Skill 1: Interest areas + ground-truth resources -> 4-axis concept-space harvest -> drafted spec + fresh DA/SAC -> validated spec.json
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── spec-schema.json                        # Standalone Round-1 Spotlight/Oral JSON schema (assumptions, distilled_title, target_assumption_ids, cross_domain_bridge, DA + SAC audits)
│   │       ├── archetypes-and-resources.md             # 2×2 Hindsight-Obviousness matrix, §1c atomic assumptions & concept-space search table, bisociation & interest-area basins
│   │       ├── prompt-templates.md                     # Standalone copy-paste Turns 0–6 anti-drift templates
│   │       └── source-evidence.md                      # Primary empirical ML evidence + NeurIPS/ICLR/ICML Oral/Spotlight criteria
│   └── ml-result-iteration/                            # Skill 2: Audit results -> 2-round brake & fresh DA -> persistent ledger -> fresh SAC -> Round k+1 next_round_spec.json
│       ├── SKILL.md
│       └── references/
│           ├── next-round-spec-schema.json             # Standalone Round >= 2 JSON schema with iteration_context, abandoned_concept_primitives, falsified_assumptions & DA/SAC audits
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
# 1. Harvest a concept-space 4-axis frontier scan (arXiv + OpenAlex + optional --extra-sources grey_lit.json for blogs/lab reports/OpenReview/repos; bridge:* and *:synonym auto-bypass ML --arxiv-cats)
python scripts/lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md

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
