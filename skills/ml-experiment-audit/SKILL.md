---
name: ml-experiment-audit
description: >-
  Audits empirical machine learning proposals, code diffs, and experiment
  results logs like a harsh NeurIPS, ICLR, or ICML Area Chair. Use before
  spending GPU hours (pre-flight audit of baselines, controls, datasets,
  metrics, and access consistency) or after running experiments (post-run audit
  of raw results.tsv/JSON logs, multi-seed variance, simplicity trade-offs,
  shortcuts/stubs, and paper claim grounding).
---

# Empirical ML Experiment & Results Audit

Run this skill to catch fatal methodological, implementation, and reporting flaws early—before burning compute or submitting to NeurIPS, ICLR, or ICML. Focus strictly on **correctness, empirical soundness, and evidence grounding**; skip style/formatting nitpicks.

## Mode A: Pre-Flight Audit (Before Running Compute)

Check the proposal or experiment plan against these 7 concrete rejection triggers:

1. **Prior-work overlap:** Compare *Problem + Mechanism + Empirical Claim* against the closest cited papers. Label any memory-recalled work `[UNVERIFIED — CHECK MANUALLY]`.
2. **Weak or unfair baseline:** Verify the strongest feasible baseline is included with matched parameters, FLOPs, tokens, wall-clock budget, or API calls.
3. **Dataset / metadata validity:** Confirm every dataset exists, has the claimed fields/modalities, and is not leaked or saturated.
4. **Access & compute consistency:** Confirm zero white-box operations (gradients, hidden states, fine-tuning, MC dropout) under black-box API assumptions, and confirm hardware/runtime fits the stated budget.
5. **Metric & Popperian implication validity:** Confirm the metric directly measures the claim, includes a guardrail metric, and cannot yield a positive result when the main hypothesis is false.
6. **Test-case leakage:** Check worked examples to ensure the proposed method's input does not smuggle ground-truth labels or hints unavailable at inference time.
7. **Deterministic validation (if JSON spec exists):**
   ```bash
   python ../ml-hypothesis-workflow/scripts/validate_hypothesis_spec.py --input <spec.json>
   ```

Issue an explicit verdict: `[DROP | REVISE SPECIFIC FLAW | READY FOR PILOT]`.

## Mode B: Implementation & Diff Audit (During / After Coding)

Inspect the actual code diff and raw terminal output—never trust a summary claiming `"all tests pass"`:

1. **Read-only boundary check:** Verify evaluation harnesses, scoring scripts, timeouts, and test splits were NOT modified.
2. **Anti-stub / anti-cheat check:** Search diff for hardcoded metrics, mock returns, skipped loops, copied reference checkpoints, truncated datasets, or disabled assertions.
3. **Baseline-first verification:** Confirm the unmodified baseline ran cleanly in the same environment and logged a concrete reference number before treatment changes.
4. **Clean-environment reproducibility:** Confirm a single entry command (e.g., `reproduce.sh` or `uv run train.py`) runs end-to-end without hidden manual state.

## Mode C: Post-Run Results & Claim Grounding Audit

Run the deterministic log auditor on `results.tsv`, `.csv`, or `.json` experiment logs before drafting claims:

```bash
python scripts/audit_results_log.py --input <path/to/results.tsv> --metric <metric_col> --direction <lower|higher>
```

Then verify manually:
1. **Multi-seed stability:** Flag any headline winner tested on only 1 seed or where gain is smaller than cross-seed standard deviation.
2. **Metric parity:** Confirm baseline and treatment used the exact same loss/eval function and sample count.
3. **Simplicity criterion:** Flag tiny improvements (`< 0.5%` relative or within noise) bought with disproportionate complexity or runtime overhead.
4. **Null-first honesty:** If results fail to beat the baseline or violate guardrail metrics, record a clear negative/null verdict without rationalizing.
5. **Claim-to-log traceability (for manuscript text):** Map every number and citation in draft text to an exact log line or verified `.bib` entry; mark anything else `[UNSUPPORTED]`.
