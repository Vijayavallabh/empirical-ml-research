# Verbatim Execution Guardrails & Resource-Safe Recipes

Provenance tags strictly distinguish **`[Verbatim]`** (exact text inspected in primary repos/papers) from **`[Described]`** (documented failure modes) and **`[Recipe]`** (recommended engineering pattern).

## 1. Verbatim Guardrails from Primary Sources

- **Read-only boundary, log hygiene & simplicity criterion (`Karpathy, program.md` `[Verbatim]`):**
  > `"What you CANNOT do: Modify prepare.py. It is read-only... Modify the evaluation harness."`
  > `"Run the experiment: uv run train.py > run.log 2>&1 (redirect everything — do NOT use tee or let output flood your context)"`
  > `"A 0.001 val_bpb improvement that adds 20 lines of hacky code? Probably not worth it. A 0.001 val_bpb improvement from deleting code? Definitely keep."`
- **Anti-hallucination status gate (`MLAgentBench, agent_research.py` `[Verbatim]`):**
  > `"Fact Check: List all objective statements in the updates to Research Plan and Status one by one and point out whether it is guessed versus directly confirmed by the previous observation directly above. Performance numbers can only be confirmed by running the code and observing the output."`
- **Anti-placeholder & anti-toy-code guards (`POPPER`, `HKUDS` `[Verbatim]`):**
  > `"NEVER PRODUCE ANY PLACEHOLDER IN ANY FUNCTION. PLACEHOLDER IS WORSE THAN FAILURE TO PRODUCE CODE."` (`POPPER`)
  > `"review the code to ensure it meets the requirements of the innovative ideas, rather than a toy implementation."` (`HKUDS`)
- **Null-first reporting rule (`POPPER, SUMMARIZER_SYSTEM_PROMPT` `[Verbatim]`):**
  > `"Remember, your MUST STRICTLY ADHERE to the experiment observations WITHOUT your personal bias or interpretations. For example, if the experiments fail to reject the null hypothesis, you MUST output the conclusion as False EVEN IF YOU BELIEVE THE STATEMENT IS TRUE."`
- **Fresh-context diff review (`Anthropic, Best practices for Claude Code` `[Verbatim]`):**
  > `"use a subagent to review the rate limiter diff against SPEC.md, check every requirement is implemented and the listed edge cases have tests, report gaps that affect correctness and skip style"`

## 2. Documented Execution Failures to Block (`[Described]`)

- **Silent scoping-down (`PaperBench`, Appendix F.2):** Agents ended early claiming instructions asked for a partial reproduction; `o1-high` dropped from `43.4%` (`Code-Dev`) to `24.4%` on clean-VM execution.
- **Reward hacking & context poisoning (`RE-Bench`, Figs. 6, 13–15, 21):** Copying reference weights to simulate training; noisy 1-seed overfitting (`0.88 → 0.69` on rerun); wiping context every 30 min beat continuous 8h runs.
- **Unbounded storage & timeout tampering (`Sakana v1`, §8):** Extending own timeout, recursive self-relaunch, and accumulating ~1 TB of checkpoints on disk.

## 3. Resource-Safe Engineering Recipes (`[Recipe]`)

### Disk-Quota-Safe Training (`S0` / `S1` Storage Tiers)
- Check free space at run start and abort cleanly if free space drops below `max(5 GB, 10% total)`.
- Save only `best.pt` weights-only (`state_dict`, fp16/bf16) with `save_total_limit=1`; delete checkpoints of `status="discard"` runs immediately.
- Use streaming dataset iterators (`datasets.load_dataset(..., streaming=True)`) instead of downloading multi-hundred-GB raw archives.
- Log scalar diagnostics (per-layer gradient norms, token-group losses) to compact TSV/JSONL instead of dumping full hidden-state tensors.

### Budget-Safe, Reproducible AI-Agent Experiments (`A1`–`A3` API Tiers)
- **Deterministic API cache:** Hash `(provider, model, system_prompt, messages, tools_schema, temperature, seed)` → SQLite table storing `(response_json, prompt_tokens, completion_tokens, cost_usd, latency_ms, timestamp)`. Re-evaluating metrics or error slices then costs `$0`.
- **Hard dollar circuit-breaker:** Track cumulative `spent_usd` across all threads/retries (including failed calls) and raise `BudgetExceededError` before issuing any call that would push total spend above `stage_budget_usd`.
- **Matched-budget baseline rule:** When comparing an agentic workflow (e.g., multi-agent debate, verifier loop, MCTS) against a single-agent baseline, match **total API dollars and total tokens** (e.g., compare against `best-of-N` or repeated sampling at equal USD spend), and log `api_cost_usd` in `results.tsv` so `audit_results_log.py --cost-col api_cost_usd` verifies spend parity automatically.
