---
name: ml-spotlight-hypothesis
description: >-
  Brutally honest, anti-drift hypothesis engine for NeurIPS, ICLR, or ICML
  Main-Track Spotlight/Oral empirical ML and AI-agent research (or explicit
  Workshop Orals strictly for workshop tracks). Starts from ONLY broad interest
  areas and researcher-stated ground-truth resources (no initial hypothesis or
  code), using wide 4-axis literature harvesting, multi-basin macro search,
  human anti-niche filters, and adversarial scoop-checks.
---

# Anti-Drift Spotlight & Oral Hypothesis Engine

Start when the researcher brings **only broad interest areas** and **ground-truth resources** (no initial hypothesis, no initial code). Treat researcher-stated compute, disk space, API keys/dollar budget, and timeline as ground truth—never profile hardware or read `.env`. Stop cleanly at a validated falsifiable hypothesis + test spec ready for the researcher to run.

**Core Anti-Drift & Brutal Honesty Law:** Agents drift into *suboptimal, hyper-niche local minima*, scan too few positive-only papers, and sycophantically praise weak ideas. Prevent all three structurally: **harvest wide across 4 diversity axes FIRST; ask a field-wide macro question across >=3 orthogonal basins SECOND (shrinking only apparatus, never question importance); run an adversarial scoop-check BEFORE locking experiments; and tell the researcher bluntly whenever an idea is dead-on-arrival, obvious, already done, or Poster-Ceiling.**

- **Anti-drift examples & archetypes × stated resources:** [archetypes-and-resources.md](./references/archetypes-and-resources.md)
- **JSON schema for deterministic validation:** [spec-schema.json](./references/spec-schema.json)
- **Standalone copy-paste prompts (Turns 0–6):** [prompt-templates.md](./references/prompt-templates.md)
- **Empirical evidence & NeurIPS/ICLR/ICML Oral/Spotlight criteria:** [source-evidence.md](./references/source-evidence.md)

## Cross-Platform Script & Fresh-Subagent Protocol

Resolve `<PLUGIN_ROOT>` once for your environment (use `python` on Windows, `python3` on macOS/Linux; keep CLI commands single-line so they work in both bash and Windows PowerShell):
- **Claude Code (bash):** `"$CLAUDE_PLUGIN_ROOT"`
- **Claude Code (Windows PowerShell):** `"$env:CLAUDE_PLUGIN_ROOT"`
- **Antigravity:** absolute directory two levels above this `SKILL.md`

**Mandatory Fresh-Subagent Rule (Zero Self-Play, Zero Subagent Reuse):**
- **Devil's Advocate (`agents/ml-devils-advocate.md`):** Whenever ANY devil's advocate scenario arises (Turn 4 Drift Autopsy, Turn 5 Pre-Run Red-Team, or any ad-hoc assumption attack / pushback stress-test), ALWAYS spawn a **brand-new isolated read-only subagent** passing ONLY raw artifacts (candidates, Frontier Map, scoop-check JSON/MD, ledger, `user_resources`—never the ideation chat narrative!). **Claude Code:** spawn a new `empirical-ml-research:ml-devils-advocate`. **Antigravity:** read `<PLUGIN_ROOT>/agents/ml-devils-advocate.md` and call `invoke_subagent` with a fresh read-only subagent—NEVER reuse/message a prior subagent or role-play devil's advocate in the main thread. *(If subagents are unavailable, ask the user to paste the prompt into a fresh chat.)*
- **Senior Area Chair (`agents/ml-sac-reviewer.md`):** Spawn a **brand-new isolated read-only subagent** at Turn 5 Kill-Gate (never reuse an earlier SAC subagent).

## Entry-Point Router

| What the researcher has right now | Start at |
| :--- | :--- |
| Broad interest areas + stated resources (no papers/hypothesis yet) | **Turn 0** (Ledger Init, Resource Check & Unanchored 4-Axis Harvest) |
| Harvested corpus (`lit_wide_scan.json`) ready to cluster & triage | **Turn 1** (Evidence-Driven Debate Extraction → 10–15 Full-Text Reads) |
| Grounded Frontier Map (no chosen gap yet) | **Turn 2** (Anti-Niche Gap Filter + Optional Micro-Probe) |
| Verified macro gaps / failure slices across basins | **Turn 3** (Multi-Basin Portfolio of Competing Hypotheses) |
| Too-niche, obvious, or **Poster-Ceiling** candidate batch | **Turn 4** (Local-Minimum Diagnosis & Hard Basin Jump) |
| 1–3 surviving candidates ready for scoop-check & SAC kill-gate | **Turn 5** (Adversarial Scoop-Check + 3-Second Human Sniff Test) |
| Winning hypothesis ready for falsifiable test design | **Turn 6** (Falsifiable Test Spec + `lit_review_audit` Validation) |

## Interactive Anti-Drift Procedure (Turns 0–6)

Execute **one turn at a time**, pause for human taste/steering, and enforce `rules/AGENTS.md` strictly.

### Turn 0 — Persistent Ledger Init, Resource Reality Check & Unanchored 4-Axis Harvest (Point 1 Lit Review)
Collect only missing context: `interest_areas`, ground-truth `user_resources` (GPUs/VRAM, GPU-hours, disk GB, API keys & USD cap, model access, timeline), and `target_track` (`main_spotlight_oral` default; `workshop_oral` *only* when explicitly targeting a workshop—record `workshop_justification`).
1. **Initialize `hypothesis_ledger.md` at Turn 0** (so state survives Turn 4 fresh-session resets and carries into `ml-result-iteration`): record the **Budget Ledger** (`initial`, `cumulative_spent_incl_crashes = 0`, `remaining`), empty **Abandoned Basins**, and **Verified Literature Registry**.
2. **Brutal Resource Reality Check:** Be blunt up front if their preferred sub-problem cannot yield a Main Spotlight/Oral on their stated VRAM, disk GB, or API budget—steer toward resource-feasible high-leverage archetypes (or ask explicitly about `workshop_oral`).
3. **Unanchored Wide 4-Axis Harvest FIRST (Do NOT guess "top 5 debates" from stale pretraining memory before reading the literature!):** Build `queries.json` (`{basin: [q1, q2, ...]}`) targeting **40–80 unique papers across 9–12 queries** directly from `interest_areas`, spanning **all 4 mandatory diversity axes**:
   - **Axis 1 — Interest-Area-Derived Orthogonal Basins (Dynamic — No Fixed Global Menu):** Derive **>=3 (typically 3–6) orthogonal problem basins directly from `interest_areas`** so the basins genuinely reflect the domain's distinct causal levers (e.g., RL post-training basins differ completely from coding-agent, robotics, or generative-biology basins; see cross-domain examples & the 3-part orthogonality test in [archetypes-and-resources.md](./references/archetypes-and-resources.md)). Every pair of basins must vary a distinct causal lever and falsify independently. Include broad landscape + survey/position-paper queries so emergent debates surface organically rather than confirming memory bias.
   - **Axis 2 — Stance (Pro + Contra):** >=3–4 queries explicitly targeting negative results, failure analyses, critiques, or benchmark flaws (`"fails"`, `"rethinking"`, `"illusion"`, `"judge bias"`, `"matched compute"`).
   - **Axis 3 — Time Horizon:** Bleeding-edge arXiv preprints (last 6–12 months) + accepted NeurIPS/ICLR/ICML papers (1–3 yrs) + foundational classics (4+ yrs via per-basin backward citation snowballing).
   - **Axis 4 — Distant-Field Structural Bridges & Adjacent Synonyms:** Include **2–3 cross-domain structural analogy queries** from *seemingly unrelated disciplines* solving an isomorphic bottleneck (e.g., OS/compiler systems, control theory, psychometrics/IRT, mechanism design, statistical physics, causal inference, signal processing, evolutionary biology, HCI) alongside adjacent-subfield synonyms, OpenReview critiques, and public repos—so ideation can synthesize unrelated ideas rather than remixing nearby ML papers.
4. **Execute deterministically when online** via `lit_harvest.py` (single-line command, works in bash & PowerShell; adjust `--arxiv-cats` to match `interest_areas`, e.g. `cs.LG,cs.CL,cs.AI,stat.ML` or `cs.CV,cs.RO,cs.CR`):
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file queries.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --snowball-top 3 --mode wide_scan --output lit_wide_scan.json --markdown-out lit_wide_scan.md
   ```
   *(If offline, emit the exact queries and ask the user for papers—never fabricate citations or memory-guessed debates.)*

### Turn 1 — Evidence-Driven Debate Discovery & 2-Tier Full-Text Funnel (40–80 Scan → 10–15 Deep Reads)
1. Inspect `lit_wide_scan.md` and `diversity_report` (fix any warning: `<30` unique papers, `<3` basins, `<3` critical/negative papers, high Jaccard basin overlap `>0.7`, or missing bleeding-edge/foundational coverage). If the harvested papers reveal that two initial basins collapse (`Jaccard > 0.7`) or that a major orthogonal lever inside `interest_areas` emerged outside the initial queries, merge/split/rename basins now before deep reading.
2. **Extract Emergent Macro Debates FROM the Harvested Corpus (Zero Arbitrary Count, Zero Padding):** Cluster the harvested papers into **all genuinely distinct, high-stakes empirical tensions supported by the corpus** (typically 3–8 depending on field breadth—never pad to hit a quota and never cap prematurely). Every surfaced debate MUST cite **>=2–3 real harvested papers** (ideally conflicting pro vs. critique papers) and show how it maps to a compact apparatus fitting `user_resources`.
3. Select the **10–15 highest-signal papers** across those emergent debates (3–5 per basin, including **>=4 critical/negative-stance papers** and top public baselines) and inspect their **actual full texts** (Methods, Experiment Tables, Limitations, Appendices). Set `grounding_mode: "full_text"` ONLY when full texts were inspected; otherwise honestly set `grounding_mode: "abstract_only"` and label every abstract-only entry `[ABSTRACT ONLY]`.
4. Output a grounded **Multi-Basin Frontier Map** (and log key papers/URLs in `hypothesis_ledger.md`):
   `Basin | Paper & Year | Stance (Pro/Critique) | Widely Assumed Claim | Strongest Public Baseline | Exact Public Dataset & Disk GB | Documented Contradiction/Crack | Distant Structural Bridge (if any) | Provenance`.
   Exclude datasets/baselines exceeding stated `user_resources`. Label recalled facts `[UNVERIFIED — CHECK MANUALLY]`.

### Turn 2 — Human Anti-Niche & Hindsight-Obviousness Filter + Optional Micro-Probe
Extract 3–5 macro gaps spanning **>=2 distinct basins** anchored strictly to inspected evidence (else `"NOT DOCUMENTED IN INPUTS"`). Before keeping ANY gap, run the **4 Spotlight/Oral Filters** (applies to BOTH `main_spotlight_oral` AND `workshop_oral`) and DELETE failures:
1. **<=20-Word Hallway Filter:** Understandable outside your sub-sub-field in <=20 plain words?
2. **Surprising Ex Ante, Inevitable in Hindsight Filter (2×2 Test):** Hard to see *before* someone demonstrates it (kills boring ex-ante truisms & minor variations), YET natural and forehead-slappingly clean *in hindsight* once stated (kills contrived, baroque Rube Goldberg gimmicks)?
3. **Anti-Variation / Anti-Patchwork Filter (Bisociation ≠ Frankenstein):** Kill same-subfield variations, tiny percentile subsets, 4-adjective stacks, and lazy same-subfield `"bolt trick X + trick Y"` mashups—while **welcoming structural cross-domain synthesis** that imports an unrelated field's principle to *simplify* the core bottleneck.
4. **High-Stakes Filter:** Does resolving it change how practitioners train, prompt, evaluate, or spend compute/API dollars?
- *Optional Zero-Hypothesis Micro-Probe:* If papers alone are thin, suggest ONE tiny diagnostic (50–200 examples on a dedicated discovery split—never the final evaluation split!) to expose a real macro anomaly before Turn 3.

### Turn 3 — Multi-Basin & Cross-Domain Portfolio Synthesis (Diverge BEFORE Converging!)
Generate **3–4 Spotlight-caliber hypotheses spanning AT LEAST 2–3 ORTHOGONAL BASINS**, paired with a mundane/confounder baseline (`is_mundane_baseline: true`). **Anti-Variation Diversity Mandate:** At least **1–2 candidates MUST bring together seemingly unrelated ideas/fields** (structural cross-domain bisociation—recording `cross_domain_bridge`—where importing an outside principle *reduces* complexity and feels natural in hindsight rather than mutating an existing baseline):
1. **`basin`** (concise orthogonal basin tag derived from `interest_areas`), **`archetype`** matching stated resources, and optional **`cross_domain_bridge`** (donor field/principle + isomorphic bottleneck). (If `consensus_refutation`, cite >=2 real papers asserting the consensus and require faithful reference-baseline parity—never a strawman.)
2. **`hallway_pitch`** (<=20 plain words, zero jargon) + **1-line Hindsight-Inevitability Check** (*why it feels surprising ex ante yet natural once seen*).
3. **`sac_significance_pitch`** (1-sentence community impact) & plain 1–2 sentence **`mechanism`**.
4. **Resource Footprint Estimate:** `min_vram_gb`, `gpu_hours`, `disk_gb`, `api_cost_usd`, `required_apis` fitting stated `user_resources` (explicitly check arithmetic: `conditions * tasks * seeds * cost_per_task * 1.3_retry_factor`).
5. **Same-Test Prediction Matrix:** Use strict directional values (`up | down | flat`) across **>=2 shared diagnostic tests** (including at least 1 control/ablation test where competing or mundane hypotheses diverge). Do not force a winner before human steering.

### Turn 4 — Fresh-Subagent Devil's Advocate Autopsy & Hard Basin / Cross-Domain Jump
Whenever a batch smells **too niche, merely a variation of existing methods, contrived/baroque, or Poster-Ceiling**, DO NOT self-critique in the contaminated ideation thread:
1. **Spawn a Brand-New `ml-devils-advocate` Subagent (`DRIFT_AUTOPSY` mode):** Pass ONLY `hypothesis_ledger.md` (with `user_resources` and retired basins), verified Frontier Map/slices, and the drifted batch—never main-thread rationalizations! Have it expose hidden shared assumptions, diagnose variation lock-in or Rube Goldberg contrivance, **retire the drifted basin into `hypothesis_ledger.md`'s Abandoned Basins** *(serialized into `iteration_context.abandoned_basins` on Round >= 2)*, and propose orthogonal `interest_areas` basins and distant-field bridges.
2. **Three Hard Escape Jumps:** **(A)** Invert a field-wide consensus belief inside `interest_areas`; **(B)** Leap to an untouched interest-area orthogonal basin; **(C) Cross-Domain Structural Bridge** — import a clean mechanism from a *seemingly unrelated discipline* that collapses the bottleneck into a hindsight-obvious idea testable cleanly within stated resources. (Run `lit_harvest.py search --mode basin_jump` on any newly derived or unharvested basin before Turn 5!)
3. **Honesty Gate:** If nothing clears the bar, say plainly **"NO SPOTLIGHT-CALIBER HYPOTHESIS YET"** (or **"NO WORKSHOP-ORAL HYPOTHESIS YET"**) and state why running any current candidate wastes compute/API budget. Never silently downgrade `main_spotlight_oral` to `workshop_oral`.

### Turn 5 — Mandatory Adversarial Scoop-Check (Point 2 Lit Review) + Fresh Devil's Advocate & SAC Kill-Gate
**Never skip the fresh scoop-check—Turn 1's scan will NOT catch adjacent-field synonyms or last-month preprints matching a newly synthesized hypothesis!**
1. Run an **Adversarial Scoop-Check (15–30 targeted papers across 4–6 queries)** specifically trying to **KILL / SCOOP** each surviving hypothesis using exact mechanism terms, recent arXiv preprints (`--sort recent --mode scoop_check`), **2–3 adjacent-subfield synonym translations**, and specific ablation/baseline terms:
   ```text
   python "<PLUGIN_ROOT>/scripts/lit_harvest.py" search --queries-file scoop_queries.json --arxiv-cats cs.LG,cs.CL,cs.AI,stat.ML --per-query 8 --sort recent --mode scoop_check --output lit_scoop_check.json --markdown-out lit_scoop_check.md
   ```
2. **Spawn a Brand-New `ml-devils-advocate` Subagent (`PRE_RUN_RED_TEAM` mode):** Pass ONLY the surviving 1–3 candidates, `user_resources`, Frontier Map, and `lit_scoop_check.json`/`md` (never the ideation chat or an earlier subagent!) to prosecute the strongest mundane confounder, hidden assumptions, Popperian loopholes, and `queries_executed` blind spots. *(Run any missing synonym scoop queries it catches before proceeding!)*
3. **Spawn a Brand-New `ml-sac-reviewer` Subagent (Calibrated SAC Kill-Gate):** Pass the raw artifacts above PLUS the fresh `ml-devils-advocate` prosecution output to a **brand-new** read-only SAC subagent (`empirical-ml-research:ml-sac-reviewer` in Claude Code; fresh `invoke_subagent` with `<PLUGIN_ROOT>/agents/ml-sac-reviewer.md` in Antigravity). Audit the **3-Second Human Sniff Test**, blunt **3/10 rejection meta-review**, `queries_executed`, strongest matched baseline, dataset/snapshot/tuning/harness parity, Popperian validity, and resource math. If the researcher pushes back against a `DROP`/`NICHE-LOCAL-MINIMUM`, spawn a **new** `ml-devils-advocate` (`PUSHBACK_STRESS_TEST`)—hold ground unless new evidence closes the fatal flaw.

### Turn 6 — Falsifiable Test Design (`spec.json`) & Deterministic Validation
Serialize the winning hypothesis, `user_resources`, `grounding_mode` (`full_text | abstract_only`), optional `workshop_justification` (if `workshop_oral`), `lit_review_audit` (`wide_scan_papers`, `full_text_papers_read`, `basins_covered`, `critical_negative_papers`, `scoop_check_done: true`, `scoop_check_queries`), `devils_advocate_audit` (`fresh_subagent_used: true`, `strongest_kill_argument`, `how_addressed`), `first_experiment` (with exact named datasets/splits, pinned model snapshots, tuning & harness parity, `anti_niche_audit` including `why_natural_in_hindsight`, `experiment_stage: "stage_a"`, `df`-aware `p < 0.05` / paired-item CI falsification criterion, Stage A `<=10–15%` kill test), and `stage_b_spotlight_plan` (for `main_spotlight_oral`, with `Stage A + Stage B <= total budget`) conforming to [spec-schema.json](./references/spec-schema.json).

Validate deterministically (single-line command):
```text
python "<PLUGIN_ROOT>/scripts/validate_hypothesis_spec.py" --input spec.json
```
Resolve every `[ERROR]` (including cumulative budget overruns, missing `lit_review_audit`/`scoop_check_done`, `devils_advocate_audit.fresh_subagent_used != true`, missing `anti_niche_audit`, or non-standard prediction directions) and inspect every `[WARN]`. Once the researcher runs the test and brings back results, switch to **`ml-result-iteration`**.
