# Copy-Paste 6-Turn Empirical ML Prompt Templates

Placeholders used across turns:
- `[RESEARCH_QUESTION]` — Specific empirical ML question (models, data, training, or evaluation).
- `[SEED_PAPERS]` — Full-text excerpts, key tables, experimental setups, and reported limitations from 3–8 core papers.
- `[PRELIMINARY_OBSERVATIONS]` — Concrete pilot results, error slices, unexpected curves, or conflicting numbers between papers (or `None yet — literature only`).
- `[AVAILABLE_DATASETS]` — Exact dataset names, splits, and available fields/modalities.
- `[COMPUTE_BUDGET]` — Exact GPUs/hours, API budget, open vs. closed model access, and whether training/fine-tuning or inference-only is allowed.
- `[TIMELINE]` — Hard deadline or available researcher-weeks.

---

## Turn 1: Check Task Understanding

**Paste in:** Filled placeholders for `[RESEARCH_QUESTION]`, `[SEED_PAPERS]`, `[PRELIMINARY_OBSERVATIONS]`, `[AVAILABLE_DATASETS]`, `[COMPUTE_BUDGET]`, `[TIMELINE]`.

```text
Act as a critical empirical ML research collaborator targeting a NeurIPS/ICLR/ICML main-track submission. Do NOT propose methods or research ideas yet.

Here is my current context:
- Research question: [RESEARCH_QUESTION]
- Seed papers (with specific methods/tables/limitations): [SEED_PAPERS]
- Preliminary observations / pilot logs: [PRELIMINARY_OBSERVATIONS]
- Available datasets (exact splits and fields): [AVAILABLE_DATASETS]
- Compute & model-access budget: [COMPUTE_BUDGET]
- Timeline: [TIMELINE]

Before we analyze gaps or generate hypotheses, do ONLY these four things:
1. Restate my exact empirical goal and the concrete deliverable needed for this project in 3–4 sentences, preserving my model-access, dataset, and compute constraints.
2. Evidence vs. Assumptions table: Separate (a) facts directly stated in my pasted materials (cite which bullet/paper each comes from) from (b) background knowledge or assumptions you are bringing from outside my input.
3. Constraint boundaries: Explicitly list what is OUT OF SCOPE given my compute, model access (e.g., black-box vs. white-box), datasets, and timeline.
4. Missing high-leverage information: List the top 3–5 missing facts, baseline numbers, or paper details that could materially change what gap or hypothesis makes sense.

Stop after item 4 and wait for my confirmation.
```

**Verify yourself:** Confirm no dropped constraints, no invented dataset columns, no flipped metric directions. Do not treat a clean restatement as proof of downstream compliance.

**Follow-ups if it misses:**
- *Proposes methods prematurely:* `Stop—delete the proposed methods. Redo items 1–4 only, and quote the exact sentences from my prompt that define my constraints.`
- *Blurs pasted facts with memory:* `Mark every claim in item 2 with either [PASTED: <exact source>] or [UNVERIFIED MEMORY]. Remove any dataset or baseline you are not certain exists in my pasted notes.`

---

## Turn 2: Identify a Gap

**Paste in:** Corrections/answers to Turn 1 + any extra full-text failure tables, error slices, or conflicting findings.

```text
Confirmed (with these updates: [INSERT_UPDATES_OR_NONE]).

Now analyze ONLY the provided seed papers and preliminary observations to identify 3–5 candidate empirical gaps. Do NOT propose solutions or methods yet.

For each candidate gap, strictly separate documented evidence from speculation using this schema:
- Gap Name: concise, non-buzzword label.
- Gap Type: [Unresolved empirical tension | Unexplained failure mode | Untested shared assumption | Flawed/confounded baseline or metric].
- Documented Evidence (strictly from pasted inputs): Quote or cite the exact result, table, failure slice, or paper statement showing this issue exists. If my pasted materials do NOT directly document it, write "NOT DOCUMENTED IN INPUTS".
- Speculative / Unverified Part: State clearly what is merely a guess and what paper or quick check could refute that this gap exists.
- Why It Matters for NeurIPS/ICLR/ICML: What established claim or strong baseline would change if this gap is real?

Rules:
- Reject "X has not yet been combined with Y" unless there is documented evidence that existing X and Y both fail on a shared regime.
- If the pasted materials are too thin or abstract-only to support any documented gap, say so explicitly and tell me which exact section/table from the seed papers or what pilot diagnostic I need to inspect first.
```

**Verify yourself:** Check each claimed gap against full-text Related Work, Limitations, and Appendices of seed papers plus a fresh arXiv/Semantic Scholar check.

**Follow-ups if it misses:**
- *Generic gaps:* `Every gap above could apply to almost any ML paper. Narrow each gap to a specific failure slice, regime, or contradiction between two concrete baselines in my inputs—or mark it unsupported and drop it.`
- *Overstates novelty:* `You cannot verify global novelty from my pasted subset. List the exact 5 search queries (including alternative terminology from adjacent subfields) I should run on Semantic Scholar / arXiv to check whether this gap is already solved.`

---

## Turn 3: Generate Alternatives

**Paste in:** Selected 1–2 verified gaps from Turn 2 + any literature/pilot results checked in between.

```text
Focus exclusively on this verified gap: [PASTE_SELECTED_GAP_AND_OBSERVATION].

Generate 4 genuinely competing empirical explanations (hypotheses H1–H4) for this gap/observation BEFORE proposing any new method or ranking them. Include at least one "mundane/simpler" explanation (e.g., data artifact, optimization/hyperparameter mismatch, weak baseline, or evaluation metric flaw).

For each hypothesis H1–H4, provide:
1. Mechanistic Explanation (1–2 sentences): Plain technical language; NO invented jargon or metaphor-heavy names.
2. Core Assumption: What must be true about the model, data, training dynamics, or evaluation for this explanation to hold?
3. Distinguishing Empirical Prediction: Specify ONE shared diagnostic test or controlled intervention (feasible within [COMPUTE_BUDGET] and [AVAILABLE_DATASETS]) and state the exact directional outcome predicted by this hypothesis.
4. What Would Falsify It: The specific outcome on that same test that rules this explanation out.

Then produce a Same-Test Prediction Matrix:
- Rows = H1–H4; Columns = 2–3 concrete shared diagnostic tests; Cells = predicted outcome (+ / - / null / specific pattern).
- Explicit check: If any two hypotheses have identical rows across all tests, merge them as variants of one hypothesis or replace one with an explanation that predicts a DIFFERENT outcome on the same test.

Do NOT rank them or declare a winner yet.
```

**Verify yourself:** Audit the matrix row by row—identical rows mean variants of one hypothesis, not competing explanations. Verify every test fits `[AVAILABLE_DATASETS]` and `[COMPUTE_BUDGET]`.

**Follow-ups if it misses:**
- *Method pitches instead of explanations:* `H2 and H3 are method pitches, not testable explanations. Rewrite each as a causal hypothesis about WHY the current failure happens, and state what diagnostic measurement would separate them without building a new complex method.`
- *Identical prediction rows:* `H1 and H3 predict the exact same outcome on Test 1 and Test 2. Either propose one test where H1 predicts an increase while H3 predicts null/decrease, or admit they are empirically indistinguishable and replace H3.`

---

## Turn 4: Recover from a Weak Batch

**Paste in (prefer a fresh session):** Verified facts/constraints + weak batch from Turn 3 + any new counterexamples, error slices, or conflicting paper numbers.

```text
The batch of candidate hypotheses below is too weak, obvious, or homogeneous to pursue for a NeurIPS/ICLR/ICML main-track paper. Do NOT try to polish their wording or make them sound "more creative."

Weak batch:
[PASTE_WEAK_HYPOTHESES_H1_TO_H4]

New or under-used evidence (conflicting paper results, pilot failure examples, subgroup errors, or resource constraints):
[PASTE_NEW_EVIDENCE_OR_STATE_NONE]

Execute this recovery diagnosis in order:
1. Diagnose what the weak batch has in common:
   - List the 3–5 unstated assumptions shared by ALL (or almost all) candidates in the batch (e.g., about model architecture, training objective, data distribution, baseline capability, or evaluation metric).
   - State why each candidate is weak (already studied, unfalsifiable, relies on a weak baseline, or predicts the same outcome as another candidate).
2. Break the framing (choose two distinct pivots):
   - Pivot A (Drop a shared assumption): Pick the most consequential shared assumption from Step 1, explicitly NEGATE it, and derive 2 new hypotheses that only make sense if that assumption is false.
   - Pivot B (Start from anomalies/contradictions): Using the under-used evidence or edge cases where the current consensus fails, derive 2 hypotheses that explain WHY those specific cases break.
   (You have explicit permission to abandon the framing and key mechanism of the weak batch completely.)
3. Prediction-difference test: Put the new candidates against the strongest old candidate in a Same-Test Prediction Matrix. Explicitly verify that every new candidate predicts a DIFFERENT outcome on at least one concrete test.
4. Honesty gate (do NOT force a winner): If none of the new candidates survive scrutiny given my current evidence, say "NO TEST-WORTHY HYPOTHESIS YET" and specify the exact 1–2 missing observations, paper tables, or 1-day pilot diagnostics I should collect before running another ideation round.
```

**Verify yourself:** Confirm new candidates are not rebranded versions of the old batch and stay empirically plausible when the assumption is negated.

**Follow-ups if it misses:**
- *Stacks old ideas:* `You combined H1 and H2 instead of breaking their shared assumption. Identify the single assumption about [model/data/training/eval] that all 4 old ideas took for granted, forbid it completely, and regenerate.`
- *Forces a weak winner:* `Stop trying to pick a winner. Tell me the single cheapest 2-hour diagnostic script I could run on [AVAILABLE_DATASETS] whose output would eliminate at least half of these explanations.`

---

## Turn 5: Challenge the Strongest Candidates

**Paste in:** Top 1–3 surviving hypotheses + closest 3–5 prior papers/tables retrieved manually.

```text
Switch roles to a harsh, skeptical NeurIPS/ICLR/ICML Area Chair looking for valid technical reasons to REJECT these candidate hypotheses before I invest weeks of compute. Skip tone/style feedback; attack substance only.

Candidates under review:
[PASTE_TOP_1_TO_3_HYPOTHESES]

Closest prior work I retrieved:
[PASTE_CLOSEST_PRIOR_PAPERS_AND_BASELINES]

My constraints:
- Datasets: [AVAILABLE_DATASETS]
- Compute & model access: [COMPUTE_BUDGET]
- Timeline: [TIMELINE]

Audit EACH candidate across all 6 failure modes:
1. Prior-work overlap: Compare Problem + Mechanism + Empirical Claim one-by-one against each pasted prior paper. Flag if it is a minor tweak, already tested in an ablation/appendix, or merely renames a known technique. Clearly flag any prior-work claims you are making from memory as [UNVERIFIED — CHECK MANUALLY].
2. Simpler-explanation / strong-baseline attack: What is the simplest existing baseline or mundane tuning change (e.g., matched compute/tokens, standard prompting, better LR/regularization, data filtering) that could match or beat this hypothesis? Why might the proposed mechanism fail to outperform it?
3. Hidden assumption & feasibility check: Flag any silent contradiction with [COMPUTE_BUDGET] or [AVAILABLE_DATASETS] (e.g., needing white-box weights on API models, missing dataset metadata, hidden human-annotation costs, or infeasible model scale).
4. Metric & confounder audit: Could the proposed metric show an illusory gain due to leakage, judge bias, metric redefinition, or high seed variance?
5. Unsupported novelty claims: Quote any phrasing in the candidate that exaggerates novelty or hides vague steps behind buzzwords.
6. Verdict per candidate: [DROP | REVISE SPECIFIC FLAW | ADVANCE TO PILOT] — and remember, "DROP ALL" is a valid outcome.
```

**Verify yourself:** Manually verify every memory-recalled citation and baseline; keep the final keep/drop decision human-led.

**Follow-ups if it misses:**
- *Soft or generic critique:* `That critique is too soft and generic. Assume this project gets executed for 100 hours and still gets rejected with score 3/10 at ICLR. Write the exact 3 paragraphs explaining WHY the empirical result failed to beat a strong baseline or proved unsound.`
- *Cites unverified memory as proof:* `Separate overlap verified against my pasted papers from papers recalled from your training weights. For memory-recalled papers, give only the concept/keywords so I can search and verify them myself.`

---

## Turn 6: Choose the First Experiment

**Paste in:** Single winning hypothesis + `[AVAILABLE_DATASETS]`, `[COMPUTE_BUDGET]`, `[TIMELINE]`, and any existing codebase/harness details.

```text
Design the smallest, cleanest, most informative FIRST empirical experiment to test (and try to falsify) this surviving hypothesis within [COMPUTE_BUDGET] and [TIMELINE].

Surviving hypothesis: [PASTE_SURVIVING_HYPOTHESIS]
Datasets & splits available: [AVAILABLE_DATASETS]
Compute & model access: [COMPUTE_BUDGET]
Existing codebase / eval harness (if any): [PASTE_OR_NONE]

Output an executable pre-registration spec with EVERY section below:
1. One-Sentence Hypothesis: State the exact causal/empirical prediction in one plain sentence (no buzzwords).
2. Experimental Conditions: Exact independent variable(s), model(s), dataset split(s), sample size, and number of random seeds / runs.
3. Strongest Feasible Baseline: The toughest fair baseline within [COMPUTE_BUDGET], explicitly verifying matched parameters / FLOPs / tokens / API calls.
4. Primary & Guardrail Metrics: Exact primary metric (with direction) + at least one guardrail metric (e.g., utility, runtime/cost, calibration, or simplicity) to catch metric hacking or regressions.
5. Key Control & Implication Check:
   - What control isolates your hypothesized mechanism from confounds?
   - Implication check (Popperian validity): If my main hypothesis is FALSE, could this experiment still produce a positive result? If yes, tighten the control until that loophole is closed.
6. Smallest Informative Pilot (Kill Test): The cheapest 1-day / minimal-GPU test to run FIRST before full scaling, plus exact sanity checks (e.g., unmodified baseline reproduction, single-batch overfit or deterministic seed check, read-only eval script).
7. Explicit Falsification Criterion: The exact numerical/directional result on the pilot that counts AGAINST the hypothesis and triggers a stop or pivot.
8. Null-Result Interpretation:
   - What a null result WOULD tell me (which mechanism/assumption is ruled out).
   - What a null result would NOT tell me (remaining failure modes like under-training, bugs, or domain mismatch) and the single diagnostic log/ablation to record during the pilot so we can distinguish an implementation bug from a false hypothesis.

Do NOT write full training code yet; stop after the spec so I can audit and lock the evaluation harness first.
```

**Verify yourself:** Confirm split hygiene (no iterating on test set), lock eval harness read-only, match compute/tokens fairly, run baseline first, and compute statistics in deterministic Python code.

**Follow-ups if it misses:**
- *Pilot is oversized:* `This is too big for a first kill test. Cut the scope by 10x: pick ONE dataset, ONE model, ONE strong matched baseline, and ONE control that fits inside <10% of [COMPUTE_BUDGET] and can still falsify the core claim.`
- *Vague falsification bar:* `Replace "doesn't significantly improve" with a concrete effect-size/direction threshold across N seeds, and name the exact sanity check that proves a null result isn't just a bug in my implementation.`
