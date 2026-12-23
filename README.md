# Empirical ML Spotlight Hypothesis Engine — Claude Code & Antigravity Plugin

A lean, brutally honest **v5.1.0** plugin for **Claude Code** and **Google Antigravity** targeting **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** research (with `workshop_oral` strictly opt-in for workshops). You run experiments and write the paper yourself—the plugin embeds **explicit scientific taste ("anyone could have done it, yet it was hard": `<=8`w titles, 30s whiteboard explanations, 1 killer figure, Taste Anchors)**, maps each field's **glorious Grand Objectives**, supports **unique SOTA task breakthroughs + 4 native ML experiment templates**, enforces **pre-run statistical power/MDE**, replaces correlated LLM-SAC vetoes with **1–2 DA Kill-Shot Memos + an explicit Human Decision Gate**, and runs **cause-typed post-result learning with 20–30 trace failure coding**.

- **`ml-spotlight-hypothesis` (Modes A & B, ~4–12 Calls):** Choose **Mode A** (*Broad-Interest Discovery* + optional Day-1 Data/Trace Probe) or **Mode B** (*Empirical-Anomaly / Hunch Fast-Track* skipping 40-paper waterfalls). Maps each field and emergent basin to its historical & active **Grand Objectives**, runs true tool-less **`ml-blinded-ideator` (`tools: []`)** alongside **`SOTA_BREAKTHROUGH_SYNTHESIS` / `ml-basin-ideator`**, checks recent scoops + 5–10 yr historical dead ends (`since_year: null` / `*:dead_end`) + live splits/pricing, verifies **Power/MDE** and **Stage-A proxy validity**, and delivers **1–2 DA Kill-Shot Memos** to your **Human Decision Gate**.
- **`ml-result-iteration` (4 Steps + Mode C Fast-Path, ~3–6 Calls):** Audits raw logs across **4 native ML templates** (`paired_benchmark_ab`, `pareto_efficiency_tost`, `scaling_extrapolation`, `mechanistic_intervention`), enforces **20–30 trace failure coding** (`failure_trace_taxonomy` — fixing bugs first if `>=40%` `harness_bug`/`data_artifact`), tracks **Grand Objectives progress**, applies a **cause-typed anti-tunneling brake** (retiring basins on `>=2` mechanism falsifications or `>=40%` budget burn without punishing fixable engineering snags), and supports **Mode C Direct Stage-B Escalation** (~3–4 calls).

## Core v5.1.0 Architecture

| Problem Solved | Built-In Design |
| :--- | :--- |
| Technically valid yet boring Poster-ceiling hypotheses | **Scientific Taste — "Anyone Could Have Done It, Yet Hard":** Stage-1 **Taste Anchors** (`taste_anchors`), **Subtraction-Over-Addition** compression into a **4-Line Oral Poster Card** (`<=8`w `distilled_title`, `<=65`w `whiteboard_explanation`, 1 unforgettable `killer_figure_sketch`, `why_hard_despite_simplicity`), DA **"Boring Even If True"** kill test, and Stage-B Taste Simplification Pass. |
| Aimless micro-gaps disconnected from what matters | **Grand Objectives Everywhere (`grand_objectives`):** Dynamically extracts historical & active north-star objectives per field and emergent basin; binds every hypothesis (`grand_objective_link`) and post-result round (`objective_progress_update`). |
| Over-penalizing bold SOTA goals or systems/alignment wins | **`sota_task_breakthrough` + Lean `problem_grounding`:** First-class support for trying to be the best on a hard task (with fair parity + causal ablation) and honest `scaling_sensitivity_risk` (no Bitter-Lesson dogmatism killing FlashAttention/LoRA/DPO/Muon-class work). |
| 40-subagent bureaucracy & correlated LLM-SAC paradox | **~4–12 Call Fleet + Human Decision Gate:** Cuts bloated subagent/schema tax in half, retires identical-LLM "SAC" vetoes, and delivers **1–2 surgical DA Kill-Shot Memos** (`ml-devils-advocate`) directly to `human_decision_gate`. |
| Recent-paper mashups & honor-system blinding | **True Tool-Less `ml-blinded-ideator` (`tools: []`):** Receives ONLY an inline citation-free `problem_brief_blinded` with zero filesystem/web access and no forced basin tag. |
| Underpowered `n=3` / `N=60` pilots & forced A/B mold | **Pure-Stdlib Power/MDE + 4 ML Templates:** Pre-run `--power-check` & `power_analysis` (`paired_binary`, `paired_items`, `seeds`, `kendall_pairs`), Stage-A `proxy_validity_check`, plus native `pareto_efficiency_tost`, `scaling_extrapolation`, and `mechanistic_intervention` auditing. |
| Blind 2-round brake & hand-wavy error inspection | **Cause-Typed Brake + 20–30 Trace Coding:** Strikes increment only on mechanism falsifications (or `>=40%` burn without signal)—never on fixable engineering snags—paired with quantified `failure_trace_taxonomy`. |

## Layout

```text
empirical-ml-research/
├── .claude-plugin/          # Claude Code manifest & marketplace (v5.1.0)
├── plugin.json              # Antigravity manifest (v5.1.0)
├── rules/AGENTS.md          # Always-on rules in Antigravity (<5 KB; mirrored in both SKILL.md files)
├── agents/                  # 4 lean roles: ml-frontier-scout, ml-blinded-ideator (tools: []), ml-basin-ideator, ml-devils-advocate
├── scripts/                 # Pure-stdlib tools: lit_harvest.py, validate_hypothesis_spec.py, audit_results_log.py
├── skills/
│   ├── ml-spotlight-hypothesis/  # Modes A & B + Recovery + references & lean spec-schema.json
│   └── ml-result-iteration/      # 4-Step cause-typed learning + Mode C Stage-B + next-round-spec-schema.json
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
Commands: `/empirical-ml-research:ml-spotlight-hypothesis`, `/empirical-ml-research:ml-result-iteration` | Agents: `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-blinded-ideator`, `empirical-ml-research:ml-basin-ideator`, `empirical-ml-research:ml-devils-advocate`.

**Google Antigravity:**
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```

## CLI & Validation (Bash & PowerShell Single-Line)

```bash
# 1. Pre-run statistical Power/MDE check (pure stdlib)
python scripts/audit_results_log.py --power-check --power-unit paired_binary --sample-size 250 --expected-effect 0.14 --baseline-rate 0.6 --num-arms 2

# 2. Harvest multi-era papers + grey-lit (wide_scan, fast_track, emergent_basins, scoop_check)
python scripts/lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 6 --snowball-top 3 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
python scripts/lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins

# 3. Validate specs & audit logs across all 4 templates
python scripts/validate_hypothesis_spec.py --input skills/ml-spotlight-hypothesis/references/spec-schema.json
python scripts/validate_hypothesis_spec.py --input skills/ml-result-iteration/references/next-round-spec-schema.json
python scripts/audit_results_log.py --template pareto_efficiency_tost --input results.csv --metric latency_ms --direction lower --quality-col accuracy --quality-direction higher --non-inferiority-margin 0.01

# 4. Run full test suite & strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict .claude-plugin/plugin.json
```

## License

MIT — see [LICENSE](./LICENSE).
