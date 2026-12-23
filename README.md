# Empirical ML Spotlight Hypothesis Engine — Claude Code & Antigravity Plugin

A focused, brutally honest, anti-drift **v4.1.0** plugin for **Claude Code** and **Google Antigravity** targeting **NeurIPS, ICLR, and ICML Main-Track Spotlight / Oral** research (with `workshop_oral` strictly opt-in for workshops). You run experiments and write the paper yourself—the plugin builds a **longitudinal conceptual Field Model across eras, ideates method-blinded from first principles, trajectory, and diverse cross-disciplinary concepts (never recombining 5 recent papers), and runs closed-loop post-result learning**.

- **`ml-spotlight-hypothesis` (4 Stages + Recovery):** Starts from broad interest areas and stated ground-truth resources (no initial hypothesis, code, or pre-baked basin taxonomy). Uses multi-era papers + grey literature to reconstruct stripped **`field_model.md`** (*Core Problem Physics*, *Paradigm Arc*, *Bitter-Lesson Survivors*, *Unspoken Era-1 Axioms*) separately from **`emergent_basins.md`** (bottom-up emergent basins), deploys **method-blinded** trajectory/paradigm-shift + isolated ideators, stress-tests ideas on a recent-scoop + 5–10 yr historical dead-end anvil (`since_year: null` / `*:dead_end`), verifies live splits/repos/pricing before parallel DA + unanimous 2-chair SAC panels, and validates `spec.json`.
- **`ml-result-iteration` (4 Steps):** Audits raw logs deterministically (exact Welch `df`/`p`, Holm-Bonferroni across arms and subgroups, negative controls, survivorship, paired bootstrap CIs, TOST equivalence, 10% spend parity), updates **`field_model.md`** (`trajectory_update`), atomic assumptions, and `distilled_title`, enforces a hard 2-round non-confirmed brake, and clears Round `k+1` `next_round_spec.json` on disjoint splits through parallel DA + unanimous SAC panels.

## Core Anti-Drift Defenses

| Failure Mode | Built-In Defense |
| :--- | :--- |
| Recent-paper mashups ("combine 5 latest papers") & snapshot blindness | **Longitudinal `field_model.md` + Method-Blinded Firewall:** Stage 1 includes `FIELD_EVOLUTION_HISTORIAN` (`probe:trajectory`, `era_span >= 4` yrs); Stage 2 builds *Core Problem Physics*, *Paradigm Arc*, *Bitter-Lesson Survivors*, and *Unspoken Era-1 Axioms*; Stage 3 runs `TRAJECTORY_EXTRAPOLATION` & `PARADIGM_SHIFT` ideators blind to recent-paper method recipes; Stage 4 runs historical dead-end + 5-Paper Mashup Kill Tests (`field_evolution_audit`, `evolutionary_role`). |
| Pre-baked taxonomies & narrow buzzword search | **Zero-Taxonomy Dynamic Discovery (`scripts/lit_harvest.py`):** Stage 1 sweeps strictly by evidence lens (`probe:*`, `seed:*`) across multi-era papers + blogs/lab reports/OpenReview/repos (`--extra-sources`); Stage 2 clusters emergent basins bottom-up (`--mode emergent_basins`, Jaccard `< 0.7`) and probes unrelated disciplines unchained from stripped core-physics primitives. |
| Single-thread simulated diversity & skimming | **4 Parallel Read-Only Subagent Roles (`agents/*.md`):** Dynamic parallel `ml-frontier-scout`s (historian / lenses / 2–3 full texts / distant disciplines / scoop+dead-end anvil / grounding), method-blinded & isolated `ml-basin-ideator`s (zero sibling visibility), 2–4 single-mission `ml-devils-advocate` panels, and 2-chair unanimous `ml-sac-reviewer` panels—audited in `subagent_coverage_audit`. |
| Niche drift, bloated titles & Bitter-Lesson fragility | **First-Principles + 2×2 Hindsight-Obvious Bar:** Atomic `first_principles_assumptions` (incl. `unspoken_era_axiom`) bound via `target_assumption_ids`, `<=12`-word `distilled_title`, earned cross-disciplinary reformulations that delete complexity, and shrinking only *apparatus*—never *question importance*—within `Stage A + Stage B <= user_resources`. |
| P-hacking, survivorship & same-basin tunneling | **Exact Stats + Hard 2-Round Brake (`scripts/audit_results_log.py`, `scripts/validate_hypothesis_spec.py`):** Unrounded Welch `df` (`t >= 2.78–4.30` at `n=3`), `m*k_sg` Holm-Bonferroni, `--fail-value` survivorship guards, disjoint `evaluation_split_id`, `trajectory_update`, and hard errors on `>=2` non-confirmed same-basin rounds or re-entering `abandoned_basins` / `abandoned_concept_primitives`. |

## Layout

```text
empirical-ml-research/
├── .claude-plugin/          # Claude Code manifest & marketplace (v4.1.0)
├── plugin.json              # Antigravity manifest (v4.1.0)
├── rules/AGENTS.md          # Always-on rules in Antigravity (<5 KB; mirrored in both SKILL.md files)
├── agents/                  # 4 read-only roles: ml-frontier-scout, ml-basin-ideator, ml-devils-advocate, ml-sac-reviewer
├── scripts/                 # Pure-stdlib tools: lit_harvest.py, validate_hypothesis_spec.py, audit_results_log.py
├── skills/
│   ├── ml-spotlight-hypothesis/  # 4-Stage discovery + Recovery + references & spec-schema.json
│   └── ml-result-iteration/      # 4-Step post-result learning + playbooks & next-round-spec-schema.json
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
Commands: `/empirical-ml-research:ml-spotlight-hypothesis`, `/empirical-ml-research:ml-result-iteration` | Agents: `empirical-ml-research:ml-frontier-scout`, `empirical-ml-research:ml-basin-ideator`, `empirical-ml-research:ml-devils-advocate`, `empirical-ml-research:ml-sac-reviewer`.

**Google Antigravity:**
```bash
# macOS / Linux
git clone https://github.com/Vijayavallabh/empirical-ml-research.git ~/.gemini/config/plugins/empirical-ml-research

# Windows PowerShell
git clone https://github.com/Vijayavallabh/empirical-ml-research.git "$env:USERPROFILE\.gemini\config\plugins\empirical-ml-research"
```
*(Antigravity loads `rules/AGENTS.md` always-on and spawns parallel subagents via `invoke_subagent`: `TypeName="self"` read-only+web for `ml-frontier-scout`, `TypeName="research"` for offline `ml-basin-ideator`, `ml-devils-advocate`, `ml-sac-reviewer`. Use `python` on Windows and `python3` on macOS/Linux.)*

## CLI & Validation (Bash & PowerShell Single-Line)

```bash
# 1. Unanchored Stage-1 harvest (papers + grey-lit) & Stage-2 emergent basin audit
python scripts/lit_harvest.py search --queries-file queries.json --extra-sources grey_lit.json --per-query 8 --snowball-top 4 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
python scripts/lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins

# 2. Validate specs & audit experiment logs
python scripts/validate_hypothesis_spec.py --input skills/ml-spotlight-hypothesis/references/spec-schema.json
python scripts/validate_hypothesis_spec.py --input skills/ml-result-iteration/references/next-round-spec-schema.json
python scripts/audit_results_log.py --input results.tsv --metric pass_at_1 --direction higher --control-labels dummy_control --subgroup-col domain --cost-col api_cost_usd --cost-budget 150 --fail-value 0.0

# 3. Run test suite & strict Claude Code manifest validation
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict .claude-plugin/plugin.json
```

## License

MIT — see [LICENSE](./LICENSE).
