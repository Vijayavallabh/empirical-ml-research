# Resource Tier × Spotlight/Oral Archetype Matrix

Low compute, tight disk space, or API-only access does **not** prevent a NeurIPS, ICLR, or ICML Spotlight/Oral paper—picking a resource-mismatched archetype does.

## 1. The Six Spotlight / Oral Empirical Archetypes

| Archetype Key | What Wins SAC Champions (Top ~1–5%) | Minimum Viable Resources | Typical Failure Mode to Guard Against |
| :--- | :--- | :--- | :--- |
| `consensus_refutation` | Clean controlled test falsifying a widely used training trick, prompting heuristic, scaling assumption, or agent design pattern | `T0`–`T1`, `S0`, `A1` (or open small models) | Attacking a strawman or poorly tuned baseline |
| `evaluation_expose` | Proves an influential benchmark, leaderboard, or LLM-judge metric is confounded (leakage, harness artifacts, reward hacking) + validates a clean fix | `T0`–`T1`, `S0`, `A0`–`A1` | Complaining without controlled counterfactual proof & reproducible replacement |
| `agentic_systems_principle` | Model-agnostic control, memory, verification, tool-use, or multi-agent budget-allocation law that transfers across ≥2 backbone families | `T0` + `A1`–`A2` (or local vLLM/Ollama on `T1`–`T2`), `S0`–`S1` | Unmatched token/API spend vs. strong single-agent/best-of-N baseline; uncached retries blowing USD cap |
| `minimal_mechanism` | Remarkably simple, drop-in algorithmic, data, or optimization change yielding large, robust gains across regimes at matched compute | `T1`–`T3`, `S1`–`S2`, `A0` | Complex multi-term hack that collapses under compute-matched tuning or fails outside 1 dataset |
| `scaling_or_structural_law` | Predictable quantitative relationship (phase transition, inference-vs-train compute trade-off, data scaling law) that alters practitioner allocation | `T1`–`T3`, `S1`–`S2`, `A0`–`A2` | Fitting noisy curves to <4 scale points or untested extrapolation |
| `cross_paradigm_unification` | Proves two separate subfields/failure modes stem from one mechanism and confirms unified predictions across ≥2 distinct domains | `T1`–`T3`, `S1`–`S2`, `A0`–`A1` | Verbal analogy without quantitative cross-domain predictions |

---

## 2. Compute × Storage × API Mapping

### Compute Tiers
- **`T0_CPU_OR_API_ONLY` (0 GPUs):**
  - *Best Spotlight/Oral bets:* `evaluation_expose`, `consensus_refutation`, `agentic_systems_principle` (with LLM APIs), theoretical-empirical diagnostics on classical/tabular/synthetic or cached-output datasets.
  - *Forbidden:* From-scratch LLM pretraining, full fine-tuning, white-box gradient/hidden-state interventions on large neural models.
- **`T1A_ENTRY_GPU_LE_8GB` (1 GPU, ≤8 GB VRAM — e.g., 4–8 GB laptop GPU):**
  - *Best Spotlight/Oral bets:* Small controlled neural/vision/tabular/synthetic studies (≤100M–350M models), `evaluation_expose`, `consensus_refutation`, `scaling_or_structural_law` on compact architectures, or hybrid local-code + API-based `agentic_systems_principle`.
  - *Forbidden:* Local fine-tuning >1B, local unquantized inference >3B, multi-billion pretraining.
- **`T1B_CONSUMER_GPU_12_24GB` (1 GPU, 12–24 GB VRAM — e.g., RTX 3090/4090/A10G):**
  - *Best Spotlight/Oral bets:* Controlled small/medium mechanistic studies (10M–350M from scratch, ≤1B full fine-tune, or ≤7B QLoRA/4-bit), `consensus_refutation`, `minimal_mechanism`, `scaling_or_structural_law`, `cross_paradigm_unification`.
  - *Forbidden:* Multi-billion from-scratch training, full fp32 fine-tuning >7B, 100-seed brute-force sweeps.
- **`T2_SINGLE_DATACENTER_GPU` (1 GPU, 40–80 GB VRAM) & `T3`/`T4` (Multi-GPU / Cluster):**
  - *Best Spotlight/Oral bets:* All 6 archetypes unlocked, including multi-scale pretraining/post-training (`0.5B–14B+`), RLVR/reasoning dynamics, and cross-family white-box interventions.

### Storage Tiers (75% Safe Free-Disk Ceiling)
- **`S0_TIGHT_LT_50GB` (<50 GB safe):**
  - Stream datasets (`streaming=True`), keep at most 1 best rolling weights-only checkpoint (`save_total_limit=1`, no optimizer state saved unless resuming), never dump raw hidden-state tensors across full datasets, prune HF cache after switching models.
  - Approximate footprint rule: fp16 weights ≈ `2 GB / 1B params`; AdamW full training checkpoint (weights + fp32 master + 2 moments) ≈ `16 GB / 1B params`.
- **`S1_MODERATE_50_250GB` (50–250 GB safe):**
  - Cap retained checkpoints per seed; delete discarded-run checkpoints automatically via the training loop; pre-compute total dataset + cache GB before downloading.
- **`S2` / `S3` (≥250 GB safe):**
  - Multi-seed checkpoint retention and cached activation studies feasible, but still enforce per-run cleanup to prevent unbounded growth (e.g., Sakana v1's 1 TB checkpoint failure).

### API & AI-Agent Tiers
- **`A0_NO_PAID_API` ($0 / no LLM key):** Use local open-weights models (`ollama`/`vllm`/HuggingFace) or focus on non-API empirical ML; do not design paid frontier-API sweeps.
- **`A1_LOW_API_BUDGET` (≤$50):**
  - Mandatory deterministic SQLite/JSONL prompt-response cache keyed on `(model, messages, temperature, seed, tools)` so re-analysis costs $0.
  - Reserve ≤$5–$10 for Stage A kill test; prefer smaller/cheaper frontier models (`mini`/`flash`/`haiku`) for Stage A diagnostics and reserve flagship models strictly for targeted Stage B confirmation.
- **`A2_MEDIUM_API_BUDGET` ($50–$500) & `A3_HIGH_API_BUDGET` (>$500):**
  - Multi-provider cross-model generalization (≥2 distinct model families, e.g., OpenAI + Anthropic or Gemini + open-weights) to prove agent principles are model-agnostic.
  - Always budget a `1.3x–1.5x` safety multiplier for tool errors, context growth across turns, and retries.

---

## 3. Main Spotlight/Oral vs. Workshop Oral Track Calibration

| Dimension | `main_spotlight_oral` (Default) | `workshop_oral` (Explicit Workshop-Only) |
| :--- | :--- | :--- |
| **Activation** | Always default | **ONLY** when user explicitly targets a workshop |
| **Target tier** | Top ~1–5% of NeurIPS/ICLR/ICML Main Track | Top ~5–15% of target workshop (Oral talk) |
| **Evidence breadth** | Stage A kill test + Stage B generalization (≥2 model families or regimes, ablations, failure boundary) | Stage A kill test + crisp focused ablations (4-page scope) |
| **Significance bar** | Must matter beyond a narrow sub-niche (SAC 1-sentence pitch) | Sharp provocation, timely negative result, or clean breakthrough diagnostic for the workshop community |
| **Soundness bar** | Bulletproof: strongest matched baseline, multi-seed SE/CI, Popperian control | Equally strict soundness on narrower scope—no sloppy baselines or unverified claims |
