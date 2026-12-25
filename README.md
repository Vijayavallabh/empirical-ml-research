# Empirical ML Spotlight Hypothesis Engine — Claude Code & Antigravity Plugin

A high-parallelism, brutally honest **v6.1.0** plugin for **Claude Code** and **Google Antigravity** targeting **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** research (with `workshop_oral` strictly opt-in). You run experiments and write the paper yourself—the plugin adds a **dedicated `ml-taste-curator` that forensically dissects Spotlight/Oral/Best-Paper/high-citation papers to build real scientific taste intuition**, **Compute-Moat routing**, **Grand Objectives tracking**, **Wave-1.5 Taboo-List orthogonalization + a 2-Round Adversarial Mutation Tournament (4 web-armed DAs + `ml-theory-auditor` across 2–3 finalists)**, **exact noncentral-$t$ Power/MDE across 4 ML templates**, **5–10% Scale-Transfer Bridge probes**, **programmatic `--audit-json` ledger binding**, and a **Post-Result Anomaly-Outlier Harvesting Swarm** routed to your **Human Decision Gate**.

- **`ml-spotlight-hypothesis` (Standalone Taste Study + Modes A & B):** Run **`ml-taste-curator`** standalone anytime to dissect Spotlight/Oral/high-citation papers into `taste_brief.md` (7-axis forensic autopsy + citation-free taste laws), OR run **Mode A** (*Broad Discovery*) / **Mode B** (*Anomaly / SOTA Fast-Track*) pairing `ml-taste-curator` with `6–8` 1-lens-per-scout `ml-frontier-scout`s, **Wave-1 → Wave-1.5 Taboo-List → Wave-2 Mundane** ideation, and a **2-Round Adversarial Mutation Tournament** (`4` web-armed DAs + `1` `ml-theory-auditor` per finalist) routed to a **side-by-side Human Decision Gate**.
- **`ml-result-iteration` (4 Steps + Mode C Stage-B + Anomaly-Serendipity Pivot):** Audits raw logs (`--json`) across **4 ML templates**, locks Round `k+1` specs programmatically via **`validate_hypothesis_spec.py --audit-json round_k_audit.json`**, runs parallel **20–30 trace failure coding** alongside **`2–3` `ANOMALY_OUTLIER_HUNTER` scouts** (`anomaly_serendipity_pivot` on disjoint splits), enforces **Stage-A Ablation-Equivalence** and **5–10% `scale_transfer_bridge`** checks in Mode C, and applies a **cause-typed anti-tunneling brake**.

## Core v6.1.0 Architecture

| Problem Solved | Built-In Design |
| :--- | :--- |
| Vague intuition of *why* papers win Spotlight/Oral vs. Posters | **6th Role — `ml-taste-curator` (Standalone + Stage 1/Mode B):** Thoroughly dissects Spotlight/Oral/Best-Paper/high-citation papers, OpenReview meta-reviews, and Poster anti-patterns across 7 forensic axes into `taste_brief.md` (Section A case studies for human/basin/DA; Section B citation-free taste laws for `ml-blinded-ideator`). |
| Mathematically vacuous / dimensionally broken prose ideas | **5th Role — `ml-theory-auditor`:** Runs a 2-variable analytical toy-model derivation, dimensional/scaling check, gradient/variance/identifiability sanity check, and trivial-reduction test before compute spend (`theory_audit.verdict == "analytically_sound"`). |
| LLM mode collapse & Stage-3 blind-pick sunk-cost bias | **Wave-1.5 Taboo-List + 2-Round Adversarial Mutation Tournament:** Bans all Wave-1 mechanisms in Wave 1.5, battle-tests **2–3 finalists** through 4 web-armed DAs + `ml-theory-auditor` + 1 mutation round, and presents survivors **side-by-side at ONE Human Decision Gate**. |
| Miniature frontier-lab clones & Stage-A→B transfer shocks | **Compute-Moat Router + 5–10% Scale-Transfer Bridge:** Steers ideation toward unfair-advantage problem geometries for your exact compute tier (`compute_moat_rationale`) and mandates a `5–10%` intermediate-scale bridge probe (`scale_transfer_bridge`) before large Stage-B jumps. |
| Self-reported ledger drift after experiments | **Programmatic `--audit-json` Binding:** `validate_hypothesis_spec.py --audit-json round_k_audit.json` locks `observed_outcome`, crash rates, and minimum spend burn floor directly to `audit_results_log.py --json`. |
| Missing serendipitous outliers inside "failed" runs | **Post-Result Anomaly-Outlier Swarm (`ANOMALY_OUTLIER_HUNTER`):** Parallel web-armed outlier hunters separate artifacts/known quirks from `NOVEL_EMPIRICAL_ANOMALY` discoveries for a disjoint-split, new-basin `anomaly_serendipity_pivot`. |
| Technically valid yet boring Poster-ceiling hypotheses | **Scientific Taste + Exact Noncentral-$t$ Power/MDE:** `taste_anchors`, **4-Line Oral Poster Cards** (`<=8`w title, `<=65`w whiteboard, 1 killer figure, `why_hard_despite_simplicity`), DA **"Boring Even If True"** kill test, and pure-stdlib Simpson noncentral-$t$ quadrature. |

## Layout

```text
empirical-ml-research/
├── .claude-plugin/          # Claude Code manifest & marketplace (v6.1.0)
├── plugin.json              # Antigravity manifest (v6.1.0)
├── rules/AGENTS.md          # Always-on rules in Antigravity (<5 KB; mirrored in both SKILL.md files)
├── agents/                  # 6 roles: ml-frontier-scout, ml-taste-curator (+Web), ml-blinded-ideator (tools: []), ml-basin-ideator, ml-devils-advocate (+Web), ml-theory-auditor
├── scripts/                 # Pure-stdlib tools: lit_harvest.py, validate_hypothesis_spec.py (--audit-json), audit_results_log.py
├── skills/
│   ├── ml-spotlight-hypothesis/  # Modes A & B + Taboo-List + 2-Round Tournament + spec-schema.json
│   └── ml-result-iteration/      # 4-Step cause-typed learning + Anomaly Swarm + Mode C Stage-B + next-round-spec-schema.json
└── tests/test_plugin.py     # Offline deterministic unit test suite
```

## Installation

**Claude Code:**
```bash
claude plugin marketplace add Vijayavallabh/empirical-ml-research
claude plugin install empirical-ml-research@empirical-ml-research-marketplace
```
Update (separate commands work in both Bash and PowerShell):
```bash
claude plugin marketplace update empirical-ml-research-marketplace
claude plugin update empirical-ml-research@empirical-ml-research-marketplace
```
Commands: `/empirical-ml-research:ml-spotlight-hypothesis`, `/empirical-ml-research:ml-result-iteration` | Agents: `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-taste-curator`, `empirical-ml-research:ml-blinded-ideator`, `empirical-ml-research:ml-basin-ideator`, `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-theory-auditor`.

**Google Antigravity:**
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

## CLI & Validation (Bash & PowerShell Single-Line)

```bash
# 1. Pre-run exact noncentral-t Power/MDE check (pure stdlib)
python scripts/audit_results_log.py --power-check --power-unit paired_binary --sample-size 250 --expected-effect 0.14 --baseline-rate 0.6 --num-arms 2

# 2. Harvest multi-era papers + grey-lit (wide_scan, fast_track, emergent_basins, scoop_check, bridge)
python scripts/lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 5 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
python scripts/lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins

# 3. Validate specs (with optional --audit-json ledger binding) & audit logs across all 4 templates
python scripts/validate_hypothesis_spec.py --input skills/ml-spotlight-hypothesis/references/spec-schema.json
python scripts/validate_hypothesis_spec.py --input skills/ml-result-iteration/references/next-round-spec-schema.json
python scripts/audit_results_log.py --template pareto_efficiency_tost --input results.csv --metric latency_ms --direction lower --quality-col accuracy --quality-direction higher --non-inferiority-margin 0.01 --quality-deterministic --json

# 4. Run full test suite & strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict .claude-plugin/plugin.json
```

## License

MIT — see [LICENSE](./LICENSE).
