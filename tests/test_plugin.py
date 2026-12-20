import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILER = ROOT / "scripts" / "profile_environment.py"
VALIDATOR = ROOT / "scripts" / "validate_hypothesis_spec.py"
AUDITOR = ROOT / "scripts" / "audit_results_log.py"
LATEX_AUDITOR = ROOT / "scripts" / "audit_latex_grounding.py"
SPEC_SCHEMA = ROOT / "skills" / "ml-spotlight-ideation" / "references" / "spec-schema.json"

ALLOWED_MANIFEST_KEYS = {
    "name",
    "displayName",
    "description",
    "version",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

EXPECTED_VERSION = "2.1.0"
EXPECTED_SKILLS = [
    "ml-resource-profiler",
    "ml-spotlight-ideation",
    "ml-experiment-execution",
    "ml-oral-writing-rebuttal",
    "ml-experiment-audit",
]


class TestPluginStructure(unittest.TestCase):
    def test_manifests_consistent_and_no_pii(self):
        ag_raw = (ROOT / "plugin.json").read_text(encoding="utf-8")
        cc_raw = (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        mkt_raw = (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")

        for label, raw in [("plugin.json", ag_raw), (".claude-plugin/plugin.json", cc_raw), ("marketplace.json", mkt_raw)]:
            self.assertNotIn("@", raw, f"Possible personal email/PII leaked in {label}")

        ag = json.loads(ag_raw)
        cc = json.loads(cc_raw)
        mkt = json.loads(mkt_raw)

        self.assertEqual(ag["name"], "empirical-ml-research")
        self.assertEqual(ag["version"], EXPECTED_VERSION)
        self.assertEqual(cc["name"], "empirical-ml-research")
        self.assertEqual(cc["version"], EXPECTED_VERSION)
        self.assertEqual(ag["description"], cc["description"])
        self.assertEqual(ag["description"], mkt["plugins"][0]["description"])
        self.assertEqual(mkt["plugins"][0]["name"], "empirical-ml-research")
        self.assertEqual(mkt["plugins"][0]["source"], "./")

        unknown = set(ag.keys()) - ALLOWED_MANIFEST_KEYS
        self.assertEqual(unknown, set(), f"Unknown top-level keys in plugin.json: {unknown}")
        self.assertTrue((ROOT / ag["logo"]).exists(), "Logo file missing")
        self.assertEqual(len(ag["suggestedPrompts"]), 3)

    def test_v2_layout_no_legacy_files_or_stale_paths(self):
        for script in (PROFILER, VALIDATOR, AUDITOR, LATEX_AUDITOR):
            self.assertTrue(script.exists(), f"Missing script {script}")

        # Legacy v1 files removed cleanly
        self.assertFalse((ROOT / "skills" / "ml-hypothesis-workflow").exists())
        self.assertFalse((ROOT / "skills" / "ml-stage-playbooks").exists())
        self.assertFalse((ROOT / "agents" / "ml-area-chair.md").exists())

        for md in ROOT.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            self.assertNotIn("ml-hypothesis-workflow", text, f"Stale v1 skill ref in {md}")
            self.assertNotIn("ml-stage-playbooks", text, f"Stale v1 skill ref in {md}")
            self.assertNotIn("ml-area-chair", text, f"Stale v1 agent ref in {md}")

    def test_skills_rules_and_readonly_sac_agent(self):
        rules = (ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertFalse(rules.lstrip().startswith("---"), "rules/AGENTS.md must not have YAML frontmatter")
        self.assertLess(len(rules.encode("utf-8")), 24000)

        for skill_name in EXPECTED_SKILLS:
            skill_md = ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(skill_md.exists(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{skill_md} must start with YAML frontmatter")
            self.assertIn(f"name: {skill_name}", text)
            self.assertIn("description:", text)

        agent_md = ROOT / "agents" / "ml-sac-reviewer.md"
        self.assertTrue(agent_md.exists(), "Missing agents/ml-sac-reviewer.md")
        agent_text = agent_md.read_text(encoding="utf-8")
        self.assertTrue(agent_text.startswith("---\n"))
        self.assertIn("name: ml-sac-reviewer", agent_text)
        tools_match = re.search(r"^tools:\s*(.+)$", agent_text, re.M)
        self.assertIsNotNone(tools_match, "agents/ml-sac-reviewer.md must declare tools:")
        declared_tools = [t.strip() for t in tools_match.group(1).split(",")]
        self.assertEqual(declared_tools, ["Read", "Grep", "Glob"])

    def test_spec_schema_passes_standalone_and_against_matching_env_profile(self):
        res = subprocess.run(
            [sys.executable, str(VALIDATOR), "--input", str(SPEC_SCHEMA), "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = json.loads(res.stdout)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["warnings"], [])

        with tempfile.TemporaryDirectory() as tmpdir:
            prof_path = Path(tmpdir) / "profile.json"
            p_res = subprocess.run(
                [
                    sys.executable, str(PROFILER),
                    "--gpus", "1", "--vram-gb-per-gpu", "24",
                    "--disk-budget-gb", "100", "--gpu-hours", "40",
                    "--target-track", "main_spotlight_oral",
                    "--output", str(prof_path),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_res.returncode, 0, p_res.stdout + p_res.stderr)

            v_res = subprocess.run(
                [sys.executable, str(VALIDATOR), "--input", str(SPEC_SCHEMA), "--env-profile", str(prof_path), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(v_res.returncode, 0, v_res.stdout + v_res.stderr)
            v_rep = json.loads(v_res.stdout)
            self.assertEqual(v_rep["errors"], [])
            self.assertEqual(v_rep["warnings"], [])


class TestEnvironmentProfiler(unittest.TestCase):
    def test_secret_safe_boolean_only_and_tier_classification(self):
        secret_canary = "sk-CANARY-NEVER-PRINT-987654321"
        env = os.environ.copy()
        env["OPENAI_API_KEY"] = secret_canary

        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "env.json"
            res = subprocess.run(
                [
                    sys.executable, str(PROFILER),
                    "--gpus", "0", "--disk-budget-gb", "25",
                    "--api-budget-usd", "25",
                    "--available-apis", "ANTHROPIC_API_KEY",
                    "--target-track", "main_spotlight_oral",
                    "--output", str(out_file), "--json",
                ],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            saved_raw = out_file.read_text(encoding="utf-8")
            self.assertNotIn(secret_canary, res.stdout)
            self.assertNotIn(secret_canary, res.stderr)
            self.assertNotIn(secret_canary, saved_raw)

            prof = json.loads(res.stdout)
            self.assertEqual(prof["compute"]["compute_tier"], "T0_CPU_OR_API_ONLY")
            self.assertEqual(prof["storage"]["storage_tier"], "S0_TIGHT_LT_50GB")
            self.assertEqual(prof["apis_and_agents"]["api_tier"], "A1_LOW_API_BUDGET")
            self.assertTrue(prof["apis_and_agents"]["llm_apis_present"]["OPENAI_API_KEY"])
            self.assertTrue(prof["apis_and_agents"]["llm_apis_present"]["ANTHROPIC_API_KEY"])
            self.assertIn("agentic_systems_principle", prof["recommended_archetypes"])
            self.assertIn("from_scratch_llm_pretraining", prof["blocked_patterns"])
            self.assertIn("multi_checkpoint_retention_gt_3b", prof["blocked_patterns"])

    def test_entry_gpu_and_unspecified_api_cap(self):
        env = os.environ.copy()
        env["OPENAI_API_KEY"] = "sk-CANARY-ENTRY-TEST"
        res = subprocess.run(
            [
                sys.executable, str(PROFILER),
                "--gpus", "1", "--vram-gb-per-gpu", "4",
                "--disk-budget-gb", "80", "--json",
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertNotIn("sk-CANARY-ENTRY-TEST", res.stdout)
        prof = json.loads(res.stdout)
        self.assertEqual(prof["compute"]["compute_tier"], "T1A_ENTRY_GPU_LE_8GB")
        self.assertIn("local_finetuning_gt_1b", prof["blocked_patterns"])
        self.assertEqual(prof["apis_and_agents"]["api_tier"], "A1_API_KEY_UNSPECIFIED_CAP")
        self.assertIsNone(prof["apis_and_agents"]["api_budget_usd"])

    def test_cluster_override_and_workshop_track(self):
        res = subprocess.run(
            [
                sys.executable, str(PROFILER),
                "--gpus", "4", "--vram-gb-per-gpu", "80",
                "--disk-budget-gb", "1500", "--gpu-hours", "200",
                "--api-budget-usd", "600", "--available-apis", "OPENAI_API_KEY,HF_TOKEN",
                "--target-track", "workshop_oral", "--json",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        prof = json.loads(res.stdout)
        self.assertEqual(prof["target_track"], "workshop_oral")
        self.assertEqual(prof["compute"]["compute_tier"], "T3_MULTI_GPU_NODE")
        self.assertEqual(prof["storage"]["storage_tier"], "S3_LARGE_GE_1TB")
        self.assertEqual(prof["apis_and_agents"]["api_tier"], "A3_HIGH_API_BUDGET")


class TestHypothesisValidator(unittest.TestCase):
    def _run_raw(self, raw_text: str, env_profile=None, extra_args=None):
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            spec_p = d / "spec.json"
            spec_p.write_text(raw_text, encoding="utf-8")
            cmd = [sys.executable, str(VALIDATOR), "--input", str(spec_p)]
            if env_profile is not None:
                ep_p = d / "env.json"
                ep_p.write_text(json.dumps(env_profile), encoding="utf-8")
                cmd.extend(["--env-profile", str(ep_p)])
            if extra_args:
                cmd.extend(extra_args)
            return subprocess.run(cmd, capture_output=True, text=True)

    def _run(self, payload, env_profile=None, extra_args=None):
        return self._run_raw(json.dumps(payload), env_profile=env_profile, extra_args=extra_args)

    def test_rejects_empty_invalid_track_missing_sac_pitch_and_malformed_json(self):
        self.assertEqual(self._run({}, extra_args=["--json"]).returncode, 1)
        self.assertEqual(self._run_raw("{bad json").returncode, 2)

        bad_track = {
            "target_track": "poster",
            "hypotheses": [
                {"id": "H1", "mechanism": "M1", "predictions": {"t1": "up"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "M2", "predictions": {"t1": "flat"}},
            ],
        }
        res = self._run(bad_track, extra_args=["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("Invalid target_track", errs)
        self.assertIn("missing 'sac_significance_pitch'", errs)

    def test_incremental_pitch_warning_and_workshop_justification_warning(self):
        spec = {
            "target_track": "workshop_oral",
            "hypotheses": [
                {
                    "id": "H1",
                    "archetype": "minimal_mechanism",
                    "sac_significance_pitch": "We combine LoRA and dropout for a slight improvement on SST-2.",
                    "mechanism": "Regularizes adapter rank.",
                    "predictions": {"t1": "up"},
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Weight decay alone.", "predictions": {"t1": "flat"}},
            ],
        }
        res = self._run(spec, extra_args=["--json"])
        self.assertEqual(res.returncode, 0, res.stdout)
        warns = " | ".join(json.loads(res.stdout)["warnings"])
        self.assertIn("workshop_justification", warns)
        self.assertIn("incremental/poster-ceiling", warns)

    def test_resource_profile_cross_validation_catches_all_overruns(self):
        tight_env = {
            "target_track": "main_spotlight_oral",
            "compute": {"gpu_count": 1, "max_vram_gb": 16, "gpu_hours_budget": 10, "compute_tier": "T1_SINGLE_CONSUMER_GPU"},
            "storage": {"safe_budget_gb": 30, "storage_tier": "S0_TIGHT_LT_50GB"},
            "apis_and_agents": {
                "llm_apis_present": {"OPENAI_API_KEY": True, "ANTHROPIC_API_KEY": False},
                "research_tool_apis_present": {"HF_TOKEN": False},
                "has_any_llm_api": True,
                "api_budget_usd": 20.0,
            },
        }
        over_budget_spec = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {
                    "id": "H1",
                    "archetype": "agentic_systems_principle",
                    "sac_significance_pitch": "Structured verifier loops cut multi-agent error propagation across tool benchmarks at fixed token cost.",
                    "mechanism": "Verifier checks intermediate tool states before branching.",
                    "predictions": {"t1": "up"},
                    "resource_estimate": {
                        "min_vram_gb": 80,
                        "gpu_hours": 50,
                        "disk_gb": 60,
                        "api_cost_usd": 100,
                        "required_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"],
                    },
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Best-of-N matches it.", "predictions": {"t1": "flat"}},
            ],
        }
        res = self._run(over_budget_spec, env_profile=tight_env, extra_args=["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("80.0 GB VRAM", errs)
        self.assertIn("50.0 GPU-hours", errs)
        self.assertIn("60.0 GB exceeds safe disk budget", errs)
        self.assertIn("$100.00 exceeds profiled budget $20.00", errs)
        self.assertIn("ANTHROPIC_API_KEY", errs)

    def test_clean_api_only_ai_agent_spotlight_spec_passes_with_zero_warnings(self):
        api_env = {
            "target_track": "main_spotlight_oral",
            "compute": {"gpu_count": 0, "max_vram_gb": 0, "gpu_hours_budget": 0, "compute_tier": "T0_CPU_OR_API_ONLY"},
            "storage": {"safe_budget_gb": 40, "storage_tier": "S0_TIGHT_LT_50GB"},
            "apis_and_agents": {
                "llm_apis_present": {"OPENAI_API_KEY": True, "ANTHROPIC_API_KEY": True},
                "research_tool_apis_present": {},
                "has_any_llm_api": True,
                "api_budget_usd": 200.0,
            },
        }
        agent_spec = {
            "target_track": "main_spotlight_oral",
            "model_access": "black-box",
            "grounding_mode": "full_text",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "External state verification prevents multi-agent error cascades",
                    "archetype": "agentic_systems_principle",
                    "sac_significance_pitch": "Replacing free-form peer debate with schema-checked tool verification halves agent failure rates across two model families at matched API dollars.",
                    "mechanism": "Free-form debate amplifies shared hallucinations without accessing gradients or model weights; external execution verification breaks consensus cascades.",
                    "predictions": {"error_recovery_rate": "up", "matched_usd_pass_rate": "up"},
                    "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 2, "api_cost_usd": 140, "required_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]},
                },
                {
                    "id": "H2",
                    "name": "Repeated sampling best-of-N (mundane cost-matched baseline)",
                    "is_mundane_baseline": True,
                    "mechanism": "Spending the same API budget on independent single-agent retries matches verification.",
                    "predictions": {"error_recovery_rate": "flat", "matched_usd_pass_rate": "up"},
                },
            ],
            "first_experiment": {
                "one_sentence_hypothesis": "Schema-checked tool verification outperforms dollar-matched best-of-N sampling by >= 8% pass@1 on stateful coding tasks.",
                "conditions": "Single-agent best-of-N vs. debate vs. execution-verified agent on 100 sandboxed tasks across 3 seeds.",
                "strongest_baseline": "Dollar-matched best-of-N single-agent sampling with identical sandbox tools.",
                "baseline_compute_parity": "Matched $0.15/task average API spend and identical tool timeout.",
                "primary_metric": "Task pass rate (higher is better).",
                "guardrail_metric": "Wall-clock latency and total API dollars per solved task.",
                "key_control": "Dummy self-critique step matching turn count without external execution feedback.",
                "popperian_implication_check": "If extra reflection turns rather than external verification cause the gain, the dummy self-critique control matches H1.",
                "pilot_kill_test": "3-seed pilot on 50 held-out tasks capped at $20 total API spend with SQLite prompt cache.",
                "falsification_criterion": "Fails to exceed dollar-matched best-of-N by >= 8% with Welch t >= 1.96 across 3 seeds.",
                "null_result_rules_out": "Execution-grounded verification as superior to simple dollar-matched sampling on this task family.",
                "null_result_does_not_rule_out": "Long-horizon (>30-step) tasks where single-shot sampling has near-zero success.",
                "bug_vs_null_diagnostic": "Audit 10 cached trajectories and verify sandbox execution return codes match oracle tests.",
                "num_seeds": 3,
                "deterministic_eval": False,
                "eval_harness_readonly": True,
                "bootstrap_plan": {
                    "dataset_source": "Public SWE-bench Lite 100-task subset verified via HuggingFace datasets (~0.5 GB).",
                    "baseline_source": "Minimal single-agent best-of-N tool loop implemented cleanly in baselines/.",
                    "eval_harness_plan": "Docker sandbox verifier in eval/score.py + SHA-256 task split manifest locked at baseline-verified.",
                    "api_cache_and_cap_plan": "SQLite prompt-response cache in cache/api_cache.sqlite + hard $20 Stage A / $140 Stage B circuit-breaker.",
                },
                "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 1, "api_cost_usd": 20, "required_apis": ["OPENAI_API_KEY"]},
            },
            "stage_b_spotlight_plan": {
                "generalization_axes": "Replicate across OpenAI and Anthropic families on coding + web-tool benchmarks.",
                "key_ablations": "Vary verifier frequency, tool noise level, and matched spend curve ($0.05 to $0.50/task).",
                "failure_boundary_test": "Tasks with non-deterministic/unverifiable intermediate states where execution checks cannot detect errors.",
                "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 4, "api_cost_usd": 140, "required_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]},
            },
        }
        res = self._run(agent_spec, env_profile=api_env, extra_args=["--json"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = json.loads(res.stdout)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["warnings"], [])

    def test_greenfield_bootstrap_plan_validation(self):
        base_exp = {
            "one_sentence_hypothesis": "P",
            "conditions": "C",
            "strongest_baseline": "B",
            "baseline_compute_parity": "Matched",
            "primary_metric": "Acc (higher)",
            "guardrail_metric": "Cost",
            "key_control": "Ctrl",
            "popperian_implication_check": "Null stays null.",
            "pilot_kill_test": "Small pilot.",
            "falsification_criterion": "Fails by >= 5%.",
            "null_result_rules_out": "M1",
            "null_result_does_not_rule_out": "Scale",
            "bug_vs_null_diagnostic": "Overfit check",
            "num_seeds": 3,
            "eval_harness_readonly": True,
            "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 2, "api_cost_usd": 15, "required_apis": []},
        }
        # Missing bootstrap_plan on greenfield warns
        res_miss = self._run({"target_track": "workshop_oral", "workshop_justification": "Targeted workshop.", "starting_codebase": "none", "first_experiment": base_exp}, extra_args=["--json"])
        self.assertEqual(res_miss.returncode, 0)
        self.assertTrue(any("bootstrap_plan" in w for w in json.loads(res_miss.stdout)["warnings"]))

        # Placeholder inside bootstrap_plan errors (exit 1)
        bad_exp = dict(base_exp, bootstrap_plan={"dataset_source": "TBD", "baseline_source": "", "eval_harness_plan": "eval/"})
        res_bad = self._run({"target_track": "workshop_oral", "workshop_justification": "Targeted workshop.", "starting_codebase": "none", "first_experiment": bad_exp}, extra_args=["--json"])
        self.assertEqual(res_bad.returncode, 1)
        errs = " | ".join(json.loads(res_bad.stdout)["errors"])
        self.assertIn("dataset_source", errs)
        self.assertIn("baseline_source", errs)

        # Paid API without api_cache_and_cap_plan warns
        nocache_exp = dict(base_exp, bootstrap_plan={"dataset_source": "GSM8K", "baseline_source": "CoT", "eval_harness_plan": "eval/score.py"})
        res_nc = self._run({"target_track": "workshop_oral", "workshop_justification": "Targeted workshop.", "starting_codebase": "none", "first_experiment": nocache_exp}, extra_args=["--json"])
        self.assertEqual(res_nc.returncode, 0)
        self.assertTrue(any("api_cache_and_cap_plan" in w for w in json.loads(res_nc.stdout)["warnings"]))

    def test_same_test_synonyms_pairwise_accuracy_and_inferred_blackbox(self):
        syn = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {"id": "H1", "archetype": "minimal_mechanism", "sac_significance_pitch": "Fixes tail instability across models.", "mechanism": "M1", "predictions": {"t1": "increase", "t2": "no change"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "M2", "predictions": {"t1": "up", "t2": "flat"}},
            ],
        }
        self.assertEqual(self._run(syn).returncode, 1)

        # Inferred black-box under T0 API-only profile catches gradient usage
        t0_env = {
            "target_track": "main_spotlight_oral",
            "compute": {"gpu_count": 0, "max_vram_gb": 0, "compute_tier": "T0_CPU_OR_API_ONLY"},
            "storage": {"safe_budget_gb": 50},
            "apis_and_agents": {"llm_apis_present": {"OPENAI_API_KEY": True}, "has_any_llm_api": True, "api_budget_usd": 50},
        }
        whitebox_on_t0 = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {"id": "H1", "archetype": "minimal_mechanism", "sac_significance_pitch": "Sharp diagnostic law.", "mechanism": "Avoid fine-tuning; compute hidden states from layer 12.", "predictions": {"t1": "up"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Prompt length.", "predictions": {"t1": "flat"}},
            ],
        }
        res = self._run(whitebox_on_t0, env_profile=t0_env, extra_args=["--json"])
        self.assertEqual(res.returncode, 1)
        self.assertTrue(any("Model-access contradiction" in e for e in json.loads(res.stdout)["errors"]))


class TestResultsAuditor(unittest.TestCase):
    def _run_file(self, content: str, suffix: str, extra_args):
        with tempfile.NamedTemporaryFile("wb", suffix=suffix, delete=False) as f:
            f.write(content.encode("utf-8"))
            tmp = Path(f.name)
        try:
            cmd = [sys.executable, str(AUDITOR), "--input", str(tmp)] + extra_args
            return subprocess.run(cmd, capture_output=True, text=True)
        finally:
            tmp.unlink(missing_ok=True)

    def test_bom_discard_exclusion_exact_baseline_and_escalate_gate(self):
        csv_data = (
            "\ufeffcondition,seed,accuracy,latency_ms,api_cost_usd,status\n"
            "\n"
            "baseline,1,0.600,100,1.00,ok\n"
            "baseline,2,0.605,101,1.02,ok\n"
            "baseline,3,0.595,99,0.98,ok\n"
            "baseline + verifier,1,0.720,104,1.05,ok\n"
            "baseline + verifier,2,0.725,103,1.04,ok\n"
            "baseline + verifier,3,0.715,102,1.06,ok\n"
            "overfit_hack,1,0.950,100,5.00,discard\n"
        )
        res = self._run_file(
            csv_data, ".csv",
            [
                "--metric", "accuracy", "--direction", "higher",
                "--guardrail-col", "latency_ms", "--guardrail-direction", "lower", "--guardrail-max-regression", "5",
                "--cost-col", "api_cost_usd", "--cost-budget", "15.0",
                "--json",
            ],
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = json.loads(res.stdout)
        self.assertAlmostEqual(rep["baseline_mean"], 0.6, places=4)
        self.assertEqual(rep["best_condition"], "baseline + verifier")
        # Cumulative spend MUST include discarded row ($5.00)!
        self.assertAlmostEqual(rep["total_cost"], 11.15, places=2)
        self.assertEqual(rep["stage_gate_recommendation"], "ESCALATE_TO_STAGE_B")
        self.assertEqual(rep["warnings"], [])

    def test_cost_budget_overrun_spend_parity_and_null_gate(self):
        # Cost overrun including crashed run
        overrun = (
            "condition,seed,accuracy,api_cost_usd,status\n"
            "baseline,1,0.60,2.0,ok\n"
            "baseline,2,0.61,2.0,ok\n"
            "baseline,3,0.59,2.0,ok\n"
            "agent,1,0.70,5.0,ok\n"
            "agent,2,0.71,5.0,ok\n"
            "agent,3,0.69,5.0,ok\n"
            "agent,4,0.00,8.0,crash\n"
        )
        res = self._run_file(
            overrun, ".csv",
            ["--metric", "accuracy", "--direction", "higher", "--cost-col", "api_cost_usd", "--cost-budget", "25.0", "--json"],
        )
        self.assertEqual(res.returncode, 1)
        rep = json.loads(res.stdout)
        self.assertAlmostEqual(rep["total_cost"], 29.0, places=2)
        self.assertTrue(any("Budget overrun" in e for e in rep["errors"]))
        self.assertTrue(any("Unmatched spend parity" in w for w in rep["warnings"]))
        self.assertEqual(rep["stage_gate_recommendation"], "BLOCKED_AUDIT_ERRORS")

        # Null treatment recommends KILL_OR_PIVOT_NULL
        null_csv = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.70,ok\n"
            "baseline,2,0.71,ok\n"
            "baseline,3,0.69,ok\n"
            "treatment,1,0.68,ok\n"
            "treatment,2,0.69,ok\n"
            "treatment,3,0.67,ok\n"
        )
        res_null = self._run_file(null_csv, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res_null.returncode, 0)
        self.assertEqual(json.loads(res_null.stdout)["stage_gate_recommendation"], "KILL_OR_PIVOT_NULL")


class TestLatexAuditor(unittest.TestCase):
    def test_clean_main_track_draft_passes_with_zero_warnings(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            figs = d / "figs"
            figs.mkdir()
            (figs / "hero.pdf").write_bytes(b"%PDF-1.4\n")
            (d / "refs.bib").write_text("@article{si2026, title={Gap}, author={Si}, year={2026}}\n", encoding="utf-8")
            tex = (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "We confirm 50\\% error reduction \\cite{si2026}. \\nocite{*}\n"
                "\\begin{figure}\\includegraphics{hero}\\end{figure}\n"
                "\\begin{tabular}{lc} Method & Acc \\\\ H1 & $72.1 \\pm 0.4$ \\\\ \\end{tabular}\n"
                "\\section{Limitations and Reproducibility}\n"
                "Failure boundary tested on uniform distributions.\n"
                "\\begin{verbatim}\nTODO \\section{Introduction} [?]\n\\end{verbatim}\n"
                "\\end{document}\n"
            )
            tex_p = d / "paper.tex"
            tex_p.write_text(tex, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(LATEX_AUDITOR), "--tex", str(tex_p), "--bib", str(d / "refs.bib"), "--fig-dir", str(figs), "--track", "main_spotlight_oral", "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            rep = json.loads(res.stdout)
            self.assertEqual(rep["errors"], [])
            self.assertEqual(rep["warnings"], [])
            self.assertTrue(rep["has_limitations_section"])

    def test_catches_missing_limitations_missing_uncertainty_and_broken_latex(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            (d / "refs.bib").write_text("@article{real2025, title={Real}}\n", encoding="utf-8")
            tex = (
                "\\begin{document}\n"
                "\\section{Results}\n"
                "See \\cite{real2025, ghost2026} and [?] TODO.\n"
                "\\begin{tabular}{lc} Method & Score \\\\ H1 & 0.85 \\\\ \\end{tabular}\n"
                "\\includegraphics{missing.png}\n"
                "\\section{Results}\n"
                "\\begin{table}\n</end{table}>\n"
                "\\end{document}\n"
            )
            tex_p = d / "bad.tex"
            tex_p.write_text(tex, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(LATEX_AUDITOR), "--tex", str(tex_p), "--bib", str(d / "refs.bib"), "--track", "main_spotlight_oral", "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 1)
            rep = json.loads(res.stdout)
            errs = " | ".join(rep["errors"])
            warns = " | ".join(rep["warnings"])
            self.assertIn("ghost2026", errs)
            self.assertIn("missing.png", errs)
            self.assertIn("Duplicate \\section{Results}", errs)
            self.assertIn("Mismatched LaTeX environment 'table'", errs)
            self.assertIn("</end", errs)
            self.assertIn("Limitations", warns)
            self.assertIn("without uncertainty markers", warns)
            self.assertIn("TODO", warns)


if __name__ == "__main__":
    unittest.main()
