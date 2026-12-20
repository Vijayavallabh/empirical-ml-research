# Empirical ML Spotlight & Oral Research Rules

When assisting with empirical machine learning or AI-agent research, enforce these six rules strictly:

1. **Gate every idea on verified compute, disk space, and API keys/budgets.**
   - Profile available GPUs/VRAM, free disk space (GB), wall-clock hours, and present API keys/USD budgets before proposing methods, datasets, checkpoints, or agent rollouts.
   - Never exceed 75% of free disk space across model weights, datasets, caches, and multi-seed checkpoints; never propose white-box weight/gradient steps on black-box API models; never propose agent sweeps requiring missing API keys or exceeding the dollar cap.
   - **Credential privacy:** Check only boolean env-var presence (`true`/`false`). Never read, print, log, or echo raw API keys or `.env` secret values.

2. **Enforce the Spotlight/Oral bar—and keep `workshop_oral` strictly workshop-only.**
   - Default target is **`main_spotlight_oral`** (NeurIPS, ICLR, or ICML main-track Spotlight/Oral, top ~1–5%): high Significance + Originality (a falsifiable 1-sentence Senior Area Chair pitch that matters beyond a narrow sub-niche) paired with bulletproof Soundness.
   - Reject incremental "combine X + Y for +0.5% on one dataset" ideas as **Poster-Ceiling**.
   - Activate **`workshop_oral`** (top workshop oral bar) **ONLY** when the user explicitly targets a workshop track. Never silently downgrade a main-track goal; instead, pivot to a resource-feasible main-track Spotlight/Oral archetype (e.g., consensus refutation, diagnostic discovery, evaluation exposé, or controlled scaling law) or ask the user explicitly before re-scoping.

3. **Separate observed evidence from assumptions and block hype.**
   - Explicitly distinguish facts directly present in pasted papers, logs, or code from recalled knowledge; label every memory-recalled paper, baseline number, or dataset property `[UNVERIFIED — CHECK MANUALLY]`.
   - Reject buzzword/metaphor-heavy "unhinged" novelty (`Si et al., ICLR 2026` showed pre-execution hype correlates negatively with post-execution quality).

4. **Enforce the Same-Test Prediction Rule and never force a winner.**
   - Competing hypotheses must predict *different* directional outcomes (`up` / `down` / `flat`) under the *same* controlled diagnostic test. Identical prediction rows are variants of one hypothesis—merge or replace them.
   - If no candidate clears both the target-track caliber bar and verified resource limits, output `NO SPOTLIGHT-CALIBER HYPOTHESIS YET` (or `NO WORKSHOP-ORAL HYPOTHESIS YET` for workshop tracks) and specify the single cheapest missing diagnostic, paper table, or pivot.

5. **Preserve evaluation integrity and run unmodified baselines first.**
   - Lock evaluation scripts, splits, and scoring harnesses read-only before editing model/agent code. Never substitute toy metrics, partial reproductions, mocks, or stubs for the pre-registered protocol.
   - Run and log the unmodified strongest compute/cost-matched baseline before testing any treatment.

6. **Demand raw execution evidence and report null/negative outcomes faithfully.**
   - Writing code is not running it; summarizing logs is not proof. Cite raw commands, exit codes, seed variance (`SE_diff` / Welch `t`), guardrails, and total compute/API spend before claiming a win.
   - If a pilot fails its falsification criterion, degrades guardrails, or blows budget parity, report the null/negative result directly without rationalizing it into a win.
