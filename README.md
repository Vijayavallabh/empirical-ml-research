# Empirical ML Spotlight Hypothesis Engine — Claude Code & Antigravity Plugin

A high-parallelism, brutally honest **v5.2.0** plugin for **Claude Code** and **Google Antigravity** targeting **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** research (with `workshop_oral` strictly opt-in). You run experiments and write the paper yourself—the plugin embeds **scientific taste ("anyone could have done it, yet hard": `<=8`w titles, 30s whiteboard explanations, 1 killer figure, Taste Anchors)**, maps each field's **Grand Objectives**, scales up **1-slice-per-subagent scouting, Wave-1/Wave-2 ideation, and 4 web-armed single-axis DA Kill-Shot Memos**, enforces **exact noncentral-$t$ Power/MDE across 4 ML templates**, and routes go/no-go approval strictly to your **Human Decision Gate**.

- **`ml-spotlight-hypothesis` (Modes A & B):** **Mode A** (*Broad Discovery* + optional Day-1 Trace Probe) or **Mode B** (*Anomaly / SOTA Fast-Track*). Spawns 1 `ml-frontier-scout` per lens + 5–8 parallel `FULL_TEXT_DIGEST_READER`s, runs Wave-1 isolated ideation (`3–4` orthogonal zero-tool `ml-blinded-ideator`s + per-basin/SOTA/inversion `ml-basin-ideator`s) → Wave-2 tailored `MUNDANE_CONFOUNDER_DESIGNER`s, checks recent scoops + 5–15 yr historical dead ends (`since_year: null` / `*:dead_end`) + live splits/pricing, verifies **exact noncentral-$t$ Power/MDE (`>=80%`)**, and delivers **4 web-armed DA Kill-Shot Memos** to your **Human Decision Gate**.
- **`ml-result-iteration` (4 Steps + Mode C Stage-B):** Audits raw logs across **4 native ML templates** (`paired_benchmark_ab`, `pareto_efficiency_tost` incl. `--quality-deterministic` lossless speedups, `scaling_extrapolation` incl. `--baseline-pred-col`, `mechanistic_intervention` incl. per-control amplitude & endpoint Welch separation), runs parallel **20–30 trace failure coding** (`failure_trace_taxonomy`), enforces a **Stage-A Ablation-Equivalence Check** when Mode C simplifies a winning method, tracks **Grand Objectives progress**, and applies a **cause-typed anti-tunneling brake**.

## Core v5.2.0 Architecture

| Problem Solved | Built-In Design |
| :--- | :--- |
| Technically valid yet boring Poster-ceiling hypotheses | **Scientific Taste:** Stage-1 `taste_anchors`, **4-Line Oral Poster Cards** (`<=8`w `distilled_title`, `<=65`w `whiteboard_explanation`, 1 `killer_figure_sketch`, `why_hard_despite_simplicity`), DA **"Boring Even If True"** kill test, and Stage-B Taste Simplification + Ablation-Equivalence Check. |
| Aimless micro-gaps & over-penalized SOTA/systems ideas | **Grand Objectives + `sota_task_breakthrough`:** Dynamically tracks `historical_tried` & `active_frontier` per field/basin; welcomes SOTA task breakthroughs (fair parity + causal ablation) and systems/alignment wins (honest `scaling_sensitivity_risk`). |
| Shallow scouting, blind DAs & correlated LLM-SAC vetoes | **Wide Parallel Fleet + Web-Armed DAs + Human Gate:** 6–8 lens scouts, 5–8 full-text readers, Wave-1 6–10 ideators → Wave-2 mundane baselines, **4 web-armed single-axis DAs** (`ml-devils-advocate` with `WebSearch`/`WebFetch`), and explicit `human_decision_gate`. |
| Recent-paper mashups | **Orthogonal Method-Blinded Ideation (`ml-blinded-ideator`):** 4 lenses (`SUBTRACTION_DELETION`, `SOTA_CAPABILITY_UNLOCK`, `SCALING_OR_SYSTEMS_LAW`, `AXIOM_INVERSION`) on inline citation-free `problem_brief_blinded.md` (`tools: []` in Claude Code; zero-tool prompt isolation in Antigravity). |
| Underpowered pilots & broken small-df/binary stats | **Exact Noncentral-$t$ Power/MDE + 4 ML Templates:** Pure-stdlib Simpson noncentral-$t$ quadrature, reachable `paired_binary` variance, lossless TOST (`--quality-deterministic`), competing scaling-law check, per-control mechanistic amplitude & replicated endpoint checks, and item×seed pseudoreplication guard. |
| Blind brake & hand-wavy error inspection | **Cause-Typed Brake + Parallel 20–30 Trace Coding:** Strikes increment only on mechanism falsifications (or `>=40%` burn without signal)—never on `>=40%` bug-caused nulls or fixable engineering snags. |

## Layout

```text
empirical-ml-research/
├── .claude-plugin/          # Claude Code manifest & marketplace (v5.2.0)
├── plugin.json              # Antigravity manifest (v5.2.0)
├── rules/AGENTS.md          # Always-on rules in Antigravity (<4 KB; mirrored in both SKILL.md files)
├── agents/                  # 4 roles: ml-frontier-scout, ml-blinded-ideator (tools: []), ml-basin-ideator, ml-devils-advocate (+Web)
├── scripts/                 # Pure-stdlib tools: lit_harvest.py, validate_hypothesis_spec.py, audit_results_log.py
├── skills/
│   ├── ml-spotlight-hypothesis/  # Modes A & B + Recovery + references & spec-schema.json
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
# 1. Pre-run exact noncentral-t Power/MDE check (pure stdlib)
python scripts/audit_results_log.py --power-check --power-unit paired_binary --sample-size 250 --expected-effect 0.14 --baseline-rate 0.6 --num-arms 2

# 2. Harvest multi-era papers + grey-lit (wide_scan, fast_track, emergent_basins, scoop_check, bridge)
python scripts/lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 5 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
python scripts/lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins

# 3. Validate specs & audit logs across all 4 templates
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
