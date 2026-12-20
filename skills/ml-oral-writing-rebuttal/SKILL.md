---
name: ml-oral-writing-rebuttal
description: >-
  Guides Spotlight/Oral (and explicit Workshop Oral) manuscript framing,
  strict claim-to-log provenance mapping, LaTeX grounding audits, pre-submission
  adversarial red-teaming, rebuttal drafting, and 5-minute Spotlight / 15-minute
  Oral talk storyboarding. Use after Stage A/B experiments pass Mode C auditing.
---

# Spotlight / Oral Writing, Grounding & Rebuttal Playbook

Translate verified empirical results into a **4/4 Clarity + 4/4 Significance + 4/4 Soundness** submission calibrated to **`main_spotlight_oral`** (9-page NeurIPS/ICLR/ICML main track) or **`workshop_oral`** (4-page workshop oral, only when explicitly targeting a workshop).

## Step 1 — Claim-to-Provenance Map (Before Drafting Prose)

Build an explicit provenance table pairing **every quantitative claim, scaling trend, failure slice, and baseline citation** with its exact source artifact:

| Draft Claim | Exact Metric + Uncertainty (`mean ± SE` / `n`) | Raw Log / Figure File & Line | Matched Baseline Parity Proof | Status |
| :--- | :--- | :--- | :--- | :--- |
| ... | ... | `results.tsv:L12-L17` | Identical FLOPs / `$` budget | `[VERIFIED]` or `[UNSUPPORTED — DO NOT WRITE]` |

**Hard rules (Sakana v1/v2 failure prevention):**
- Never invent hardware details, unrun ablations, confidence intervals, or baseline numbers to satisfy style prompts.
- Verify every seminal citation directly against `.bib` and primary text (prevent misattributions like LSTM → Goodfellow 2016).
- Report null/negative or boundary results transparently—showing *where a hypothesis stops working* increases Soundness and SAC trust.

## Step 2 — Track-Calibrated Narrative Architecture

### `main_spotlight_oral` (9 Pages — NeurIPS / ICLR / ICML Main Track)
1. **Abstract & Intro (Pages 1–2):** Open with the falsifiable 1-sentence scientific question and why existing consensus/baselines fail (include a crisp Hero Figure on Page 1 showing the controlled diagnostic separation, not a cluttered architecture cartoon).
2. **Controlled Diagnostic / Mechanism (Pages 3–4):** Present the competing hypotheses (`H1` vs. mundane confounder), Same-Test Prediction Matrix, and Stage A kill-test result establishing causality cleanly.
3. **Generalization & Matched-Budget Evidence (Pages 5–7):** Present Stage B cross-model / cross-domain / scaling tables with multi-seed uncertainty (`± SE` or bootstrap CI), guardrails, and exact compute/API cost parity.
4. **Ablations & Failure Boundaries (Page 8):** Prove necessity/sufficiency of each component and explicitly show the regime where the effect disappears or reverses.
5. **Limitations, Reproducibility & Broader Impact (Page 9):** Honest resource footprint (GPU-hours, disk GB, API USD), failure boundaries, and exact seed/harness/cache release plan.

### `workshop_oral` (4 Pages — Strictly Workshop Submissions)
1. **Half-Page Sharp Hook:** Crisp empirical anomaly, refutation, or diagnostic discovery + Hero Figure on Page 1.
2. **Clean Controlled Test (Pages 2–3):** Strong matched baseline + Popperian control + multi-seed uncertainty.
3. **Focused Discussion & Open Questions (Page 4):** Explicit scope boundaries, honest limitations, and concrete provocations for workshop discussion.

## Step 3 — Deterministic LaTeX & Fresh-Context SAC Audit

Run **`ml-experiment-audit` (Mode D)** (`audit_latex_grounding.py --track <target_track>`) to catch undefined `\cite{}`, `[?]` placeholders, missing/duplicate figures, duplicate sections, unclosed environments, numeric tables missing `\pm`/uncertainty, and missing Limitations sections. Then delegate the raw logs + `.tex` draft to **`ml-sac-reviewer`** for a final substance-only pre-submission review.

## Step 4 — Pre-Submission Red-Team & Rebuttal Preparation

Before submission (and again once reviews arrive), list the **top 5 lethal reviewer objections**:
1. *Missing stronger compute/cost-matched baseline*
2. *Generalization / scale doubt (different model family, dataset, or backbone)*
3. *Confounder / leakage / metric-hacking suspicion*
4. *Incrementalism / prior-work overlap ("is this just X?")*
5. *Seed variance / statistical significance*

For each objection:
- **Pre-submission:** Either run a targeted cheap ablation fitting remaining `(GPU-hrs, disk GB, API USD)` budget, OR pre-empt it transparently in Limitations.
- **During rebuttal:** Respond directly with (a) 1-sentence answer upfront, (b) exact new or existing quantitative evidence with uncertainty and cost parity, and (c) exact manuscript diff location—never argue defensively or overclaim beyond observed logs.

## Step 5 — Spotlight (5-Min) & Oral (15-Min) Talk Storyboard

When preparing the presentation:
- **Slide 1:** The 1-sentence scientific question & counterintuitive finding (no long related-work slog).
- **Slide 2:** Why prior intuition/baselines break (the single clean diagnostic plot).
- **Slides 3–4 (Spotlight) / 3–8 (Oral):** Controlled mechanism, matched-budget main result, generalization + failure boundary (what breaks it).
- **Final Slide:** One crisp takeaway practitioners can apply tomorrow + code/eval release pointer.
