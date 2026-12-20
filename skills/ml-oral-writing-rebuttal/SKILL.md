---
name: ml-oral-writing-rebuttal
description: >-
  Greenfield Spotlight/Oral (and explicit Workshop Oral) manuscript creation
  starting from ZERO initial draft: bootstraps conference LaTeX, verified
  BibTeX, and log-driven plotting scripts strictly from verified experiment
  logs, enforces Claim-to-Provenance mapping, audits LaTeX grounding, preps
  adversarial rebuttals, and storyboards 5-min Spotlight / 15-min Oral talks.
---

# Greenfield Spotlight / Oral Writing, Grounding & Rebuttal Playbook

Assume you start with **zero initial manuscript draft**—only a validated `spec.json`, verified `results/` logs from Stage A/B, and the inspected Frontier Map from `ml-spotlight-ideation`. Build a **4/4 Clarity + 4/4 Significance + 4/4 Soundness** paper calibrated to **`main_spotlight_oral`** (9-page NeurIPS/ICLR/ICML) or **`workshop_oral`** (4-page, strictly workshop submissions).

## Step 0 — Zero-Draft Paper, BibTeX & Log-Driven Figure Bootstrap

Before drafting prose, create a clean `paper/` directory (`paper/main.tex`, `paper/references.bib`, `paper/figures/`, `scripts/make_figures.py`):
1. **Verified BibTeX only:** Populate `paper/references.bib` strictly from papers actually fetched/inspected during `ml-spotlight-ideation` (or verified via DOI/arXiv/CrossRef lookup). Never guess BibTeX entries or seminal attributions from training weights.
2. **Log-driven plots & tables:** Write `scripts/make_figures.py` reading **directly** from `results/*.tsv|csv|json` to generate vector PDFs/PNGs and LaTeX table rows (with `mean ± SE` or bootstrap CI) automatically—zero hand-transcribed numbers!

## Step 1 — Claim-to-Provenance Map (Before Drafting Prose)

Map every planned quantitative claim, scaling curve, failure slice, and baseline comparison to exact observed provenance:

| Draft Claim | Exact Metric + Uncertainty (`mean ± SE`, `n`) | Source Log / Figure Script | Matched Baseline Parity Proof | Status |
| :--- | :--- | :--- | :--- | :--- |
| ... | ... | `results/stage_b.tsv:L4-L18` | Identical FLOPs / `$` budget | `[VERIFIED]` or `[UNSUPPORTED — DO NOT WRITE]` |

**Hard anti-hallucination rules:** Never invent unrun ablations, confidence intervals, hardware specs, or baseline numbers to satisfy formatting prompts. Report null, negative, and failure-boundary results transparently.

## Step 2 — Track-Calibrated Drafting

### `main_spotlight_oral` (9 Pages — NeurIPS / ICLR / ICML Main Track)
1. **Abstract & Intro (Pages 1–2):** Open with the falsifiable 1-sentence scientific question, why existing consensus/baselines fail, and a Page-1 Hero Figure showing the controlled diagnostic separation (generated from `results/`).
2. **Controlled Diagnostic & Competing Hypotheses (Pages 3–4):** Present the Same-Test Prediction Matrix (`H1` vs. mundane confounder), Popperian control, and Stage A kill-test result.
3. **Generalization & Matched-Budget Evidence (Pages 5–7):** Stage B cross-model / cross-domain / scaling results with multi-seed uncertainty, guardrails, and explicit compute/API spend parity.
4. **Ablations & Failure Boundaries (Page 8):** Component necessity/sufficiency ablations plus the explicit stress test proving *where the hypothesis breaks* (a hallmark of Oral-level rigor).
5. **Limitations, Reproducibility & Broader Impact (Page 9):** Exact GPU-hours, disk footprint, API USD spent, honest failure boundaries, and release plan (`eval/`, `cache/` schema, `reproduce.sh`).

### `workshop_oral` (4 Pages — Strictly Workshop Submissions)
1. **Half-Page Sharp Hook + Hero Figure (Page 1):** Crisp anomaly, refutation, or diagnostic discovery.
2. **Controlled Evidence (Pages 2–3):** Strong compute/cost-matched baseline + Popperian control + multi-seed uncertainty.
3. **Focused Limitations & Discussion Provocations (Page 4):** Clear scope boundaries and concrete open questions for the workshop room.

## Step 3 — Mode D LaTeX Audit & Fresh-Context SAC Pre-Submission Check

Run **`ml-experiment-audit` (Mode D)** (`audit_latex_grounding.py --track <target_track>`) to verify zero undefined `\cite{}`, zero `[?]`/`??`, zero missing/duplicate figures, zero duplicate sections/unclosed environments, uncertainty markers in numeric tables, and presence of a Limitations section on main-track drafts. Then delegate `paper/main.tex`, `results/`, and the Mode D report to **`ml-sac-reviewer`**.

## Step 4 — Pre-Submission Red-Team & Rebuttal Playbook

Stress-test the finished draft against the **top 5 lethal reviewer objections**:
1. *Missing stronger compute/cost-matched baseline*
2. *Generalization / model-family / scale doubt*
3. *Confounder, leakage, or metric-hacking suspicion*
4. *Prior-work overlap ("is this just a rename of X?")*
5. *Seed variance / statistical significance*

For each objection: pre-submission, either run a targeted cheap ablation fitting remaining `(GPU-hrs, disk GB, API USD)` or pre-empt it honestly in Limitations. During rebuttal, answer in 3 tight parts: (a) 1-sentence direct answer upfront, (b) exact verified numbers + uncertainty + cost parity, and (c) exact manuscript diff location.

## Step 5 — Spotlight (5-Min) / Oral (15-Min) Talk & Artifact Release

- **Talk Storyboard:** Slide 1 = 1-sentence scientific question & counterintuitive finding; Slide 2 = the diagnostic plot breaking prior intuition; Slides 3–4 (Spotlight) / 3–8 (Oral) = controlled mechanism, matched-budget evidence, generalization, and failure boundary; Final Slide = actionable practitioner takeaway + repo/reproduction link.
- **Artifact Checklist:** Verify clean `reproduce.sh`, untouched `eval/` + `eval/split_manifest.json`, documented `resource_profile.json` footprint, and zero leaked API keys in git history before public release.
