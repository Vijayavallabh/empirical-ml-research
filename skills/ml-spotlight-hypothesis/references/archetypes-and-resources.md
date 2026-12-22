# Anti-Drift Guide: Macro Questions vs. Niche Local Minima (By Resource Tier)

Treat whatever the researcher states about compute, disk space, API keys/dollar budget, and timeline as **ground truth**.

## 1. Spotting AI-Agent Niche Drift in 3 Seconds

The #1 mistake LLM agents make under tight resources is shrinking **question importance** instead of shrinking **experimental apparatus**:

| Suboptimal AI Niche Drift (Human Spots Instantly & Rejects) | Field-Wide Spotlight / Oral Question (Same Exact Resources!) | Why Humans Care |
| :--- | :--- | :--- |
| *"Adaptive frequency-isolated gradient clipping for bottom-10% rare tokens in 125M LMs"* | *"Does post-training RLVR discover genuinely new reasoning solutions or only sharpen pass@1 inside the base model's existing pass@k support?"* | Changes how every post-training lab interprets RL gains |
| *"Dual-stage entropy-gated prompt reranking for multi-hop medical QA"* | *"At equal API dollars, does multi-agent debate ever beat single-agent best-of-N sampling without an external verifier?"* | Challenges hundreds of multi-agent papers using a $150 API budget |
| *"Hybrid layer-norm cosine temperature scheduling for ViT-Tiny on CIFAR-100"* | *"Do frozen vision-foundation backbones fail on physical manipulation solely due to 2D-to-3D spatial correspondence loss rather than visual capacity?"* | Reframes embodied perception across robotics and vision labs |
| *"Multi-head attention dropout tweak for small-molecule docking on one split"* | *"Do standard in-silico protein/drug design oracles systematically diverge from biophysical stability once generative samplers leave the training support?"* | Exposes an oracle-shift failure affecting all scientific-ML generative loops |

## 1b. The Spotlight/Oral Signature: Surprising Ex Ante, Inevitable in Hindsight (Main & Workshop Orals)

The hallmark of memorable Main-Track Spotlights/Orals **and** Workshop Orals is NOT weird complexity—it is **hindsight-obvious simplicity that was hard to see before someone showed it works**:

| | **Unnatural / Contrived in Hindsight** | **Natural & Inevitable in Hindsight (*"Wait—of course!"*)** |
| :--- | :--- | :--- |
| **Obvious Ex Ante** (*"Everyone already expects this"*) | Boring patchwork — **KILL** | Trivial truism / local variation — **KILL** |
| **Hard to See Ex Ante** (*"Wait—does that actually work?"*) | Baroque Rube Goldberg gimmick — **POSTER-CEILING / KILL** | **SPOTLIGHT / ORAL SWEET SPOT** *(Surprising before shown; crystal-clear once demonstrated)* |

### How to Escape Variations: Structural Cross-Domain Synthesis (Bisociation ≠ Frankenstein Patchwork)

| Same-Subfield Frankenstein Patchwork (**REJECT**) | Structural Cross-Domain Bisociation (**GOLD**) | Why It Feels Inevitable in Hindsight |
| :--- | :--- | :--- |
| Bolting two neighboring tricks in the same subfield (*"LoRA + cosine entropy-gated temperature scheduling"*) | **OS Virtual Memory Paging → LLM KV-Cache (PagedAttention):** Treats fragmented KV tensors like non-contiguous memory pages | Once shown, everyone asks why KV-caches weren't paged like RAM from day one |
| Stacking 3 prompt heuristics on one QA dataset | **Psychometrics / Item Response Theory → Benchmark Evaluation:** Models item difficulty & discrimination instead of raw unweighted accuracy | Immediately explains noisy leaderboards and slashes eval cost cleanly across ML |
| Adding an extra auxiliary loss to a vision/robotics policy | **Classical Control Lyapunov Stability → Diffusion/Flow Policies:** Constrains generative action rollouts via a simple energy-dissipation invariant | Replaces brittle multi-step trajectory smoothing with one principled stability guarantee |
| Tweaking molecular GNN layers on one narrow split | **Statistical Thermodynamics / Free-Energy Perturbation → Generative Sampling:** Reweights proposals via Boltzmann energy bounds rather than greedy oracle maximization | Explains oracle hacking naturally and generalizes across physics, chemistry, and biology |

## 1c. First-Principles Assumption Decomposition & Title Distillation

At **every turn**, break each debate, gap, hypothesis, or experimental result down into **2–5 atomic assumptions**, classifying each strictly (anti-theater rule: `untested_linchpin` MUST state an atomic causal premise, never a compound `%` restatement of the full hypothesis; `fragile_convention` ALWAYS states the field's inherited default being deleted or inverted):

- **`invariant`:** Hard math, physics, information-theoretic, or resource constraint (defines what cannot be violated).
- **`verified`:** Supported directly by inspected full-text tables or audited Stage-A/B runs.
- **`untested_linchpin`:** Load-bearing assumption silently relied on by the field or hypothesis—**testing this single gap is what elevates a paper to Spotlight/Oral.**
- **`fragile_convention`:** Inherited default or heuristic knob that can be **deleted or inverted** to simplify the idea.

**Title Distillation Rule (`<=12` plain words):** Strip every `fragile_convention` and qualifier until only the surviving first-principles mechanism remains. If you still need 3 modifiers to state the title, the core idea is not distilled yet:

| Bloated Draft / Niche Title (Poster or Reject) | Exposed First-Principles Linchpin / Deleted Convention | Distilled Spotlight/Oral Title (`<=12` Plain Words) |
| :--- | :--- | :--- |
| *"Adaptive Multi-Persona Deliberation with Cost-Aware Reranking for Verifiable Code & Math QA"* | **Linchpin:** Do peer agents break correlated errors at matched USD without an external oracle? **Deleted:** persona prompts & reranker | *"Multi-Agent Debate Fails Without External Verification"* |
| *"Length-Regularized Position-Debiased Pairwise Prompt Calibration for LLM Evaluation Benchmarks"* | **Linchpin:** Does controlling response length alone invert flagship judge rankings? **Deleted:** rubric heuristics | *"Controlling Response Length Flips LLM-Judge Leaderboards"* |
| *"Spatial-Geometry-Conditioned Feature Distillation for Frozen Vision Encoders in Manipulation"* | **Linchpin:** Does 2D-to-3D correspondence loss alone explain frozen-encoder failure? **Deleted:** auxiliary distillation heads | *"Why Frozen Vision Backbones Fail at 3D Manipulation"* |

### Searching Papers in First-Principles Concept & Assumption Space (Not Surface Buzzwords!)

Surface keyword queries (`"GRPO math reasoning"`, `"multi-agent LLM debate"`) trap literature retrieval inside existing variations and miss cross-field prior work. Before writing ANY query in `queries.json`, `scoop_queries.json`, or `round_queries.json`, decompose into **`concept_primitive` + `target_assumption`**:

| Surface-Keyword Search (Traps You in Local Variations) | First-Principles Concept-Space Decomposition (`concept_primitive` + `target_assumption`) | Why It Unlocks Better Papers & Catches Hidden Scoops |
| :--- | :--- | :--- |
| `"GRPO math reasoning improvement"` | **`concept_primitive`:** policy reweighting over finite support vs. novelty generation · **`target_assumption`:** RL expands reachable support beyond base `pass@k` | Surfaces both RLVR critiques AND evolutionary selection-without-mutation / importance-sampling bounds |
| `"multi-agent LLM debate prompts"` | **`concept_primitive`:** correlated replica error amplification without external oracle · **`target_assumption`:** identical-model peer consensus beats independent sampling | Catches self-correction negative results AND Condorcet correlated-voter / N-version common-mode failure theorems |
| `"LLM judge prompt calibration"` | **`concept_primitive`:** nuisance-covariate confounding in pairwise ordinal evaluation · **`target_assumption`:** position swapping alone ensures measurement validity | Pulls length/style bias exposes AND psychometrics Differential Item Functioning (DIF) / IRT frameworks |

### Combining Academic Papers With Blogs, Lab Reports, OpenReview & Public Repos

In fast-moving empirical ML and AI-agent fields, arXiv alone misses critical practitioner insights and recent un-arXived scoops. Pair papers with structured grey literature (`--extra-sources` in `lit_harvest.py`), applying strict source-type provenance:

| `source_type` | Examples | Uniquely Strong At | Bias / Failure Mode | Epistemic Rule in Assumption Tracker |
| :--- | :--- | :--- | :--- | :--- |
| `paper` | NeurIPS/ICLR/ICML proceedings, arXiv preprints, foundational cross-field papers | Controlled ablations, formal theory, peer-reviewed baselines | Slow publication lag; positive-result publication bias | Label `verified` only after reading full-text tables/limitations (`[FULL TEXT READ]`) |
| `tech_report` | Frontier lab technical reports, model/system cards, and institutional research reports active in the user's `interest_areas` | Real scaling bottlenecks, frontier failure modes, post-training & eval realities | Often lacks open data/code or cherry-picks eval splits | Tag `[REPORT]`; treat controlled numbers as `verified` only if methodology/splits are transparent, else `untested_linchpin` |
| `blog` | Researcher essays, engineering post-mortems, and practitioner blogs active in the user's `interest_areas` | Tacit failure modes, honest negative results, 5-line practical baselines, un-arXived scoops | Non-peer-reviewed; small-N anecdotes or hype demos | Tag `[BLOG / NON-PEER-REVIEWED]`; **NEVER mark `verified` without independent empirical proof**—prime fuel for `untested_linchpin` or `consensus_refutation`! |
| `openreview` | OpenReview reviews, author rebuttals, rejected papers, public area-chair meta-reviews (or domain-equivalent review forums) | Documented flaws, missing baselines, failed replications, reviewer skepticism | Occasionally noisy individual reviews | Tag `[OPENREVIEW]`; invaluable for Turn-1 critique balance & Turn-5 reviewer-objection anticipation |
| `repo_or_benchmark` | GitHub repos, benchmark issue trackers, leaderboard contamination audits, competition post-mortems | Exact dataset/column realities, harness bugs, contamination leaks, strongest public code baselines | Uncurated PRs or stale defaults | Tag `[REPO]`; verify exact commit/snapshot & columns before locking `spec.json` |

### Per-Turn Dynamic Parallel Subagent Swarm Map (Real Coverage — Zero Pre-Baked Taxonomies!)

Never simulate broad exploration, deep reading, multi-angle ideation, or adversarial review inside a single main thread, and **never pre-slice the research space into static buckets before reading the corpus**. Fan out read-only subagents **dynamically in parallel in the same turn** across all 4 specialized roles (`agents/*.md`), logging actual counts and roles into `subagent_coverage_audit`:

| Turn / Step | Dynamic Parallel Subagent Fan-Out (Same Turn) | Specialized Role & Mode | Papers + Blogs/Reports/OpenReview/Repos Coverage |
| :--- | :--- | :--- | :--- |
| **Skill 1 · Turn 0** | **6+ parallel** *(scales with user interest phrases)* | `ml-frontier-scout` (`EXPLORATORY_LENS_SCOUT` — **ZERO pre-baked basins!**) | Partitioned strictly by **evidence lens** (`probe:landscape`, `probe:bleeding_edge`, `probe:critique`, `probe:synonym`, `probe:reports_blogs`, `probe:openreview_repos`, plus `seed:<user_phrase>`) → 40–80 papers + 10–20 grey-lit (`grey_lit.json`) |
| **Skill 1 · Turn 1** | **1 scout per 2–3 top sources** *(typically 5–8+ parallel)* | Bottom-up clustering (`--mode emergent_basins`) → `ml-frontier-scout` (`FULL_TEXT_DIGEST_READER`) | Discover emergent orthogonal basins + their count **strictly from the Turn-0 corpus**, then deep-read full papers, reports, blogs & OpenReview threads → `full_text_digests.md` |
| **Skill 1 · Turn 2** | **1 per dynamically discovered donor field + 1–2 grey-lit checks** | Unchained concept probe → `ml-frontier-scout` (`BRIDGE_DONOR_SCOUT` + grey-lit check) | Strip `untested_linchpin` to domain-free `concept_primitive` → discover which unrelated fields actually publish on it → fan out donor scouts + practitioner reality checks → `lit_bridges.json` |
| **Skill 1 · Turn 3** | **1 per emergent basin + 1 per verified bridge + 1 mundane** | `ml-basin-ideator` (`ORTHOGONAL_BASIN`, `CROSS_DOMAIN_BRIDGE`, `MUNDANE_CONFOUNDER`) | Dynamically scaled strictly isolated ideators (zero sibling visibility!) matching the corpus-emergent basins + verified bridges; honest `ABSTAIN` allowed |
| **Skill 1 · Turn 4** | **2–3 DAs + dynamic jump scouts + dynamic escape ideators** | `ml-devils-advocate` (`DRIFT_AUTOPSY`) + `ml-frontier-scout` + `ml-basin-ideator` | Multi-lens drift autopsy → parallel jump scouting on untouched corpus-emergent basins (or fresh unanchored sweep) → isolated Jump A/B/C + mundane ideators |
| **Skill 1 · Turn 5** | **3–5 Scouts → 3–4 DAs → 2 SAC Chairs** | `SCOOP_AND_BASELINE_SCOUT` → `PRE_RUN_RED_TEAM` panel → 2-chair `ml-sac-reviewer` | Parallel paper/blog/OpenReview/repo scoop-check → 3–4 single-mission DAs on drafted `spec.json` → 2 unanimous SAC chairs |
| **Skill 1 · Turn 6** | **1–2 parallel** | `ml-frontier-scout` (`EXECUTION_GROUNDING_VERIFIER`) | Live verification of dataset cards, split names, columns, GitHub baseline commits, pinned model snapshots & API pricing |
| **Skill 2 · Steps 3 & 3.5** | **2–3 DAs + 3–5 Scouts** | `ml-devils-advocate` (`POST_RESULT_SKEPTIC`) + `ml-frontier-scout` | Multi-lens post-result skepticism + parallel paper/blog/report/OpenReview/GitHub-issue scouting on jumps, anomalies & Stage-B baselines |
| **Skill 2 · Steps 4–5** | **Dynamic ideators → 2–3 DAs → 2 SAC + 1–2 Grounding** | `ml-basin-ideator` → `PRE_RUN_RED_TEAM` → 2-chair `ml-sac-reviewer` + `EXECUTION_GROUNDING_VERIFIER` | Parallel isolated Stage-B/Jump/Bridge/Mundane ideators → fresh pre-run DA panel → 2 unanimous SAC chairs + live split/repo check |

*(Platform rule: in **Claude Code**, call `Agent` in parallel with `empirical-ml-research:<role>`. In **Google Antigravity**, launch parallel `invoke_subagent` calls in one turn using `TypeName="self"` strictly read-only+web for `ml-frontier-scout`—since `research` has no network access—and `TypeName="research"` for offline `ml-basin-ideator`, `ml-devils-advocate`, and `ml-sac-reviewer`.)*

## 2. Dynamic Bottom-Up Emergent Basin Discovery (Zero Static Menus!) & Contribution Archetypes

**NEVER pre-split or name orthogonal basins from LLM priors before reading the literature, and NEVER pull basin labels from a preset domain lookup table.** Pre-naming basins in Turn 0 anchors retrieval and downstream ideation to stale pretraining taxonomies instead of what the field is actually discovering and fighting over today.

**Two-Stage Dynamic Discovery Protocol (100% Corpus-Driven):**
1. **Turn 0 (Unanchored, Zero-Taxonomy Harvest):** Partition parallel `ml-frontier-scout`s strictly by **evidence / retrieval lens** (`probe:landscape`, `probe:bleeding_edge`, `probe:critique`, `probe:synonym`, `probe:reports_blogs`, `probe:openreview_repos`, plus `seed:<user_phrase>` using the user's exact interest phrases) — **ZERO invented topic basins!**
2. **Turn 1 (Bottom-Up Empirical Clustering):** Inspect the actual Turn-0 corpus (papers, lab reports, blogs, OpenReview threads, and repos). Group sources **bottom-up** by the empirical citation neighborhoods, competing causal levers, and Pro-vs-Critique fault lines that *actually emerge from the corpus*. Let **both the basin names AND the number of basins** come purely from the data (no fixed count, no canned menu!).
3. **Domain-Agnostic 3-Part Orthogonality Verification:** Keep an emergent cluster as a distinct basin ONLY if it passes all three tests against sibling clusters, then verify deterministically via `lit_harvest.py audit-corpus --input lit_clustered.json --mode emergent_basins`:
   - **Distinct Causal Lever:** Manipulates a fundamentally different mechanism/intervention than sibling clusters (not two hyperparameter tweaks of one lever).
   - **Independent Falsification:** Disproving the core hypothesis in Cluster A does NOT settle the core question in Cluster B.
   - **Empirical Corpus Separation:** Retrieved source sets show low overlap (`Jaccard < 0.7`, ideally `< 0.35`, audited programmatically by `--mode emergent_basins`). If two candidate clusters exceed `0.7` Jaccard overlap, merge them; if the corpus reveals `< 2` orthogonal clusters, check whether Turn-0 retrieval missed a synonym/critique/grey-lit channel before concluding the space has only one lever.

### Scientific Contribution Archetypes (Claim Shapes — NOT Topic Buckets)

| Archetype Key | What Wins SAC Champions (Top ~1–5%) | Fits Tight Resources? | Typical Failure Mode to Block |
| :--- | :--- | :--- | :--- |
| `consensus_refutation` | Clean controlled test falsifying a widely held training, prompting, scaling, or agent belief | Yes (CPU/API or 1 small GPU) | Attacking a strawman or untuned baseline |
| `evaluation_expose` | Proves an influential benchmark, leaderboard, or judge metric is confounded + validates a clean fix | Yes (CPU/API or 1 small GPU) | Complaining without counterfactual proof & fix |
| `agentic_systems_principle` | Model-agnostic control, memory, verification, or budget-allocation law across >=2 model families | Yes (API keys + USD cap) | Unmatched API spend vs. best-of-N baseline |
| `minimal_mechanism` | Shockingly simple, drop-in change yielding large gains across regimes at matched compute | Medium (1 consumer/datacenter GPU) | Qualifier-stacked multi-term hack on 1 dataset |
| `scaling_or_structural_law` | Predictable quantitative trade-off/phase transition altering practitioner allocation | Small-to-Large (clean multi-scale sweep) | Noisy fit on <4 scale points |
| `cross_paradigm_unification` | Proves two separate subfields/failure modes stem from one mechanism with unified cross-domain predictions | Medium-to-Large | Verbal analogy without quantitative predictions |

## 3. Adapting Apparatus (NOT Ambition!) to Researcher-Stated Constraints

- **CPU / API-only (`gpu_count = 0` + API keys):** Keep the question field-wide (`consensus_refutation`, `evaluation_expose`, `agentic_systems_principle`, inference-compute laws); forbid local weight/gradient interventions; verify `arms * turns * avg_tokens * tasks * seeds * 1.3_retry * price <= api_budget_usd`.
- **Entry GPU (`<=8 GB VRAM`):** Test macro questions via controlled compact scales (`<=100M–350M`), sharp synthetic/tabular/vision scaling laws, evaluation audits, or API-hybrid agent experiments; forbid `>1B` local fine-tuning or `>3B` unquantized inference.
- **Single Consumer GPU (`12–24 GB VRAM`):** Clean mechanistic/scaling sweeps (`10M–350M` from scratch, `<=1B` full fine-tune, `<=7B` QLoRA/4-bit) answering field-wide questions.
- **Datacenter / Multi-GPU (`>=40 GB VRAM` or multi-GPU):** All 6 archetypes unlocked across larger scales.
- **Tight Disk Space (`<50 GB` usable):** Stream datasets, retain single-best weights-only checkpoints (`fp16 ~ 2 GB/1B`, `AdamW ~ 16 GB/1B`), avoid raw activation dumps.

## 4. Main Spotlight/Oral vs. Explicit Workshop Oral

| Dimension | `main_spotlight_oral` (Default) | `workshop_oral` (Strictly Workshop-Only) |
| :--- | :--- | :--- |
| **Activation** | Always default | **ONLY** when researcher explicitly targets a workshop |
| **Target tier** | Top ~1–5% NeurIPS/ICLR/ICML Main Track | Top ~5–15% target workshop (Oral talk) |
| **Anti-niche & hindsight bar** | Must matter beyond a narrow sub-niche, feel **surprising ex ante yet inevitable in hindsight**, and verify Stage B generalization & failure boundaries | Must spark real workshop-room debate AND feel **surprising ex ante yet natural in hindsight**—never a fiddly obvious variation or contrived gimmick |
