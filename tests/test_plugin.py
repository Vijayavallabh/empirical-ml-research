import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIT_HARVEST = ROOT / "scripts" / "lit_harvest.py"
VALIDATOR = ROOT / "scripts" / "validate_hypothesis_spec.py"
AUDITOR = ROOT / "scripts" / "audit_results_log.py"
SPEC_SCHEMA = ROOT / "skills" / "ml-spotlight-hypothesis" / "references" / "spec-schema.json"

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

EXPECTED_VERSION = "3.3.0"
EXPECTED_SKILLS = ["ml-spotlight-hypothesis", "ml-result-iteration"]
REMOVED_NAMES = [
    "ml-resource-profiler",
    "ml-experiment-execution",
    "ml-oral-writing-rebuttal",
    "ml-experiment-audit",
    "ml-spotlight-ideation",
    "ml-hypothesis-workflow",
    "ml-stage-playbooks",
    "ml-area-chair",
    "profile_environment.py",
    "audit_latex_grounding.py",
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

    def test_lean_two_skill_layout_and_zero_stale_references(self):
        actual_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual(actual_skills, sorted(EXPECTED_SKILLS))

        actual_scripts = sorted(p.name for p in (ROOT / "scripts").glob("*.py"))
        self.assertEqual(actual_scripts, ["audit_results_log.py", "lit_harvest.py", "validate_hypothesis_spec.py"])

        actual_agents = sorted(p.name for p in (ROOT / "agents").glob("*.md"))
        self.assertEqual(actual_agents, ["ml-sac-reviewer.md"])

        for md in ROOT.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            for removed in REMOVED_NAMES:
                self.assertNotIn(removed, text, f"Stale reference '{removed}' found in {md}")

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

        agent_text = (ROOT / "agents" / "ml-sac-reviewer.md").read_text(encoding="utf-8")
        self.assertTrue(agent_text.startswith("---\n"))
        self.assertIn("name: ml-sac-reviewer", agent_text)
        tools_match = re.search(r"^tools:\s*(.+)$", agent_text, re.M)
        self.assertIsNotNone(tools_match)
        self.assertEqual([t.strip() for t in tools_match.group(1).split(",")], ["Read", "Grep", "Glob"])

    def test_spec_schema_passes_with_zero_errors_and_warnings(self):
        res = subprocess.run(
            [sys.executable, str(VALIDATOR), "--input", str(SPEC_SCHEMA), "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = json.loads(res.stdout)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["warnings"], [])


class TestHypothesisValidator(unittest.TestCase):
    def _run_raw(self, raw_text: str, extra_args=None):
        with tempfile.TemporaryDirectory() as tmpdir:
            spec_p = Path(tmpdir) / "spec.json"
            spec_p.write_text(raw_text, encoding="utf-8")
            cmd = [sys.executable, str(VALIDATOR), "--input", str(spec_p)] + (extra_args or [])
            return subprocess.run(cmd, capture_output=True, text=True)

    def _run(self, payload, extra_args=None):
        return self._run_raw(json.dumps(payload), extra_args=extra_args)

    def test_rejects_empty_invalid_track_missing_sac_pitch_and_malformed_json(self):
        self.assertEqual(self._run({}, ["--json"]).returncode, 1)
        self.assertEqual(self._run_raw("{bad json").returncode, 2)

        bad = {
            "target_track": "poster",
            "hypotheses": [
                {"id": "H1", "mechanism": "M1", "predictions": {"t1": "up"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "M2", "predictions": {"t1": "flat"}},
            ],
        }
        res = self._run(bad, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("Invalid target_track", errs)
        self.assertIn("missing 'sac_significance_pitch'", errs)

    def test_user_resources_ground_truth_overrun_detection(self):
        over = {
            "target_track": "main_spotlight_oral",
            "user_resources": {
                "gpu_count": 1,
                "max_vram_gb": 16,
                "gpu_hours_budget": 10,
                "disk_budget_gb": 30,
                "api_budget_usd": 20,
                "available_apis": ["OPENAI_API_KEY"],
            },
            "hypotheses": [
                {
                    "id": "H1",
                    "archetype": "agentic_systems_principle",
                    "sac_significance_pitch": "Structured tool verification halves error propagation across two model families at fixed API dollars.",
                    "mechanism": "Verifier checks intermediate tool state before branching.",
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
        res = self._run(over, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("80.0 GB VRAM", errs)
        self.assertIn("50.0 GPU-hours", errs)
        self.assertIn("60.0 GB exceeds stated disk_budget_gb", errs)
        self.assertIn("$100.00 exceeds stated api_budget_usd=$20.00", errs)
        self.assertIn("ANTHROPIC_API_KEY", errs)

    def test_clean_api_only_ai_agent_spec_and_inferred_blackbox_catch(self):
        good_agent = {
            "target_track": "main_spotlight_oral",
            "model_access": "black-box",
            "grounding_mode": "full_text",
            "lit_review_audit": {
                "wide_scan_papers": 48,
                "full_text_papers_read": 11,
                "basins_covered": ["agent_coordination", "inference_scaling", "evaluation_validity"],
                "critical_negative_papers": 4,
                "scoop_check_done": True,
                "scoop_check_queries": ["multi-agent debate vs best-of-N", "LLM self-correction without external feedback"],
            },
            "user_resources": {
                "gpu_count": 0,
                "max_vram_gb": 0,
                "gpu_hours_budget": 0,
                "disk_budget_gb": 40,
                "api_budget_usd": 200,
                "available_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"],
            },
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "External state verification breaks multi-agent error cascades",
                    "basin": "agent_coordination",
                    "archetype": "agentic_systems_principle",
                    "hallway_pitch": "At equal API dollars, external execution verification beats both debate and independent sampling.",
                    "sac_significance_pitch": "Replacing free-form peer debate with tool verification halves agent failure rates across two model families at matched API dollars.",
                    "mechanism": "Free-form debate amplifies shared errors without accessing gradients or model weights; external tool verification interrupts cascades.",
                    "predictions": {"error_recovery": "up", "matched_usd_pass": "up"},
                    "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 2, "api_cost_usd": 140, "required_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]},
                },
                {
                    "id": "H2",
                    "name": "Dollar-matched best-of-N (mundane baseline)",
                    "is_mundane_baseline": True,
                    "mechanism": "Spending the same API budget on independent single-agent retries matches verification.",
                    "predictions": {"error_recovery": "flat", "matched_usd_pass": "up"},
                },
            ],
            "first_experiment": {
                "one_sentence_hypothesis": "Schema-checked tool verification beats dollar-matched best-of-N by >= 8% pass@1 on stateful coding tasks.",
                "conditions": "Best-of-N vs. peer debate vs. tool-verified agent on 100 sandboxed tasks across 3 seeds.",
                "strongest_baseline": "Dollar-matched best-of-N single-agent sampling with identical sandbox tools.",
                "baseline_compute_parity": "Matched $0.15/task average API spend and identical timeout.",
                "primary_metric": "Task pass rate (higher is better).",
                "guardrail_metric": "Latency and API dollars per solved task.",
                "key_control": "Dummy reflection step matching turn count without external tool feedback.",
                "popperian_implication_check": "If extra reflection turns rather than external verification drive gains, dummy reflection matches H1.",
                "pilot_kill_test": "3-seed pilot on 50 held-out tasks capped at $20 total API spend.",
                "falsification_criterion": "Fails to beat dollar-matched best-of-N by >= 8% with Welch t >= 1.96 across 3 seeds.",
                "null_result_rules_out": "Execution verification outperforming equal-dollar sampling on this task family.",
                "null_result_does_not_rule_out": "Long-horizon (>30-step) tasks with near-zero single-shot pass rate.",
                "bug_vs_null_diagnostic": "Audit 10 trajectories to confirm verifier return codes match ground-truth tests.",
                "anti_niche_audit": {
                    "who_cares_outside_subniche": "Every LLM agent and test-time compute researcher evaluating multi-agent orchestration.",
                    "why_not_obvious_to_human": "Highly cited debate frameworks rarely control for dollar-matched independent sampling.",
                    "why_not_narrow_patch": "Tests a general coordination principle across model families rather than a prompt tweak.",
                },
                "num_seeds": 3,
                "deterministic_eval": False,
                "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 1, "api_cost_usd": 20, "required_apis": ["OPENAI_API_KEY"]},
            },
            "stage_b_spotlight_plan": {
                "generalization_axes": "Replicate across OpenAI and Anthropic families on coding + web-tool benchmarks.",
                "key_ablations": "Vary verifier frequency, tool noise, and matched spend curve ($0.05 to $0.50/task).",
                "failure_boundary_test": "Tasks with non-deterministic/unverifiable intermediate states where execution checks cannot catch errors.",
                "resource_estimate": {"min_vram_gb": 0, "gpu_hours": 0, "disk_gb": 4, "api_cost_usd": 140, "required_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]},
            },
        }
        res_ok = self._run(good_agent, ["--json"])
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
        rep = json.loads(res_ok.stdout)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["warnings"], [])

        # Inferred black-box when gpu_count=0 + available_apis catches hidden states
        inferred_bad = {
            "target_track": "main_spotlight_oral",
            "user_resources": {"gpu_count": 0, "available_apis": ["OPENAI_API_KEY"], "api_budget_usd": 50},
            "hypotheses": [
                {"id": "H1", "archetype": "minimal_mechanism", "sac_significance_pitch": "Sharp law.", "mechanism": "Avoid fine-tuning; compute hidden states.", "predictions": {"t1": "up"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Prompt length.", "predictions": {"t1": "flat"}},
            ],
        }
        res_bad = self._run(inferred_bad, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        self.assertTrue(any("Model-access contradiction" in e for e in json.loads(res_bad.stdout)["errors"]))

    def test_iteration_context_prevents_repeating_falsified_hypotheses(self):
        repeat_dead = {
            "target_track": "main_spotlight_oral",
            "iteration_context": {
                "round": 2,
                "parent_hypothesis": "Old Dead Idea",
                "observed_outcome": "null_or_negative",
                "key_lesson": "Welch t=0.32 ruled out gradient spikes.",
                "falsified_hypotheses": ["Old Dead Idea"],
            },
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Old Dead Idea",
                    "archetype": "consensus_refutation",
                    "sac_significance_pitch": "Refutes popular clipping belief across benchmarks.",
                    "mechanism": "Same dead mechanism.",
                    "predictions": {"t1": "up"},
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "LR warmup.", "predictions": {"t1": "flat"}},
            ],
        }
        res_dup = self._run(repeat_dead, ["--json"])
        self.assertEqual(res_dup.returncode, 1)
        self.assertTrue(any("repeats previously falsified hypothesis" in e for e in json.loads(res_dup.stdout)["errors"]))

        clean_r2 = dict(repeat_dead)
        clean_r2["hypotheses"] = [
            {
                "id": "H1",
                "name": "Co-occurrence starvation drives tail error (fresh framing)",
                "basin": "data_distribution",
                "archetype": "consensus_refutation",
                "sac_significance_pitch": "Proves tail-token error stems from context co-occurrence sparsity rather than gradient spikes, overturning standard clipping heuristics.",
                "mechanism": "Tail tokens fail only when paired with unseen neighbor prefixes.",
                "predictions": {"unseen_prefix_error": "down", "seen_prefix_error": "flat"},
            },
            {
                "id": "H2",
                "name": "Embedding norm decay (mundane confounder)",
                "is_mundane_baseline": True,
                "mechanism": "Weight decay shrinks rare-token embeddings equally regardless of prefix.",
                "predictions": {"unseen_prefix_error": "down", "seen_prefix_error": "down"},
            },
        ]
        res_ok = self._run(clean_r2, ["--json"])
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
        self.assertEqual(json.loads(res_ok.stdout)["warnings"], [])

    def test_anti_niche_basin_collapse_qualifier_stacking_and_audit(self):
        # 3 non-mundane candidates trapped in 1 basin + qualifier stacking + micro-percentile + long hallway pitch
        drifted = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Adaptive frequency-aware entropy-gated clipping for bottom-10% rare tokens",
                    "basin": "training_micro",
                    "archetype": "minimal_mechanism",
                    "hallway_pitch": " ".join(["word"] * 32),
                    "sac_significance_pitch": "Stabilizes rare-token optimization specifically for bottom-10% vocabulary slices.",
                    "mechanism": "Clips rare gradients.",
                    "predictions": {"t1": "up", "t2": "flat"},
                },
                {
                    "id": "H2",
                    "name": "Layer-norm clipping variant",
                    "basin": "training_micro",
                    "archetype": "minimal_mechanism",
                    "sac_significance_pitch": "Alternative layer norm clip.",
                    "mechanism": "Clips norm gradients.",
                    "predictions": {"t1": "up", "t2": "down"},
                },
                {
                    "id": "H3",
                    "name": "Warmup clipping variant",
                    "basin": "training_micro",
                    "archetype": "minimal_mechanism",
                    "sac_significance_pitch": "Clips early warmup gradients.",
                    "mechanism": "Clips early steps.",
                    "predictions": {"t1": "down", "t2": "flat"},
                },
                {
                    "id": "H4",
                    "name": "Global LR baseline",
                    "is_mundane_baseline": True,
                    "mechanism": "Global LR explains loss.",
                    "predictions": {"t1": "flat", "t2": "flat"},
                },
            ],
        }
        res = self._run(drifted, ["--json"])
        self.assertEqual(res.returncode, 0, res.stdout)
        warns = " | ".join(json.loads(res.stdout)["warnings"])
        self.assertIn("Local-minimum / basin-collapse risk", warns)
        self.assertIn("qualifier-stacking niche-drift smell", warns)
        self.assertIn("niche/patchwork local-minimum smell", warns)
        self.assertIn("hallway_pitch has 32 words", warns)

        # Empty field inside anti_niche_audit triggers ERROR (exit 1)
        bad_audit = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_audit["first_experiment"]["anti_niche_audit"]["why_not_obvious_to_human"] = ""
        res_bad = self._run(bad_audit, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        self.assertTrue(any("anti_niche_audit.why_not_obvious_to_human" in e for e in json.loads(res_bad.stdout)["errors"]))

    def test_hard_anti_tunneling_brake_and_abandoned_basins(self):
        # Staying in parent_basin after 2 non-confirmed rounds -> ERROR
        tunneling = {
            "target_track": "main_spotlight_oral",
            "iteration_context": {
                "round": 3,
                "parent_hypothesis": "Clip v2",
                "parent_basin": "training_micro",
                "consecutive_same_basin_rounds": 2,
                "observed_outcome": "null_or_negative",
                "key_lesson": "Two clipping rounds produced t < 0.5.",
                "falsified_hypotheses": ["Clip v1", "Clip v2"],
                "abandoned_basins": ["training_micro"],
            },
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Clip v3",
                    "basin": "training_micro",
                    "archetype": "minimal_mechanism",
                    "sac_significance_pitch": "Third clipping attempt.",
                    "mechanism": "Clips slightly differently.",
                    "predictions": {"t1": "up"},
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "LR warmup.", "predictions": {"t1": "flat"}},
            ],
        }
        res_tun = self._run(tunneling, ["--json"])
        self.assertEqual(res_tun.returncode, 1)
        errs = " | ".join(json.loads(res_tun.stdout)["errors"])
        self.assertIn("re-entered abandoned local-minimum basin", errs)
        self.assertIn("local-minimum tunneling violation", errs)

        # Jumping cleanly to an orthogonal basin passes with 0 errors and 0 warnings
        escaped = dict(tunneling)
        escaped["hypotheses"] = [
            {
                "id": "H1",
                "name": "LLM judges inflate verbose outputs across leaderboards",
                "basin": "evaluation_validity",
                "archetype": "evaluation_expose",
                "hallway_pitch": "Verbosity bias alone reverses top leaderboard rankings unless length-calibrated.",
                "sac_significance_pitch": "Exposes systematic length bias in flagship benchmarks and validates a simple pairwise calibration fix.",
                "mechanism": "Pairwise judges reward response length independently of correctness.",
                "predictions": {"length_matched_rank_shift": "up"},
            },
            {"id": "H2", "is_mundane_baseline": True, "mechanism": "Length correlates with actual detail.", "predictions": {"length_matched_rank_shift": "flat"}},
        ]
        res_ok = self._run(escaped, ["--json"])
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
        rep = json.loads(res_ok.stdout)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["warnings"], [])

    def test_lit_review_audit_blocks_missing_scoop_check_and_warns_shallow_scan(self):
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["lit_review_audit"] = {
            "wide_scan_papers": 8,
            "full_text_papers_read": 3,
            "basins_covered": ["agent_coordination"],
            "critical_negative_papers": 0,
            "scoop_check_done": False,
        }
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        rep = json.loads(res.stdout)
        errs = " | ".join(rep["errors"])
        warns = " | ".join(rep["warnings"])
        self.assertIn("Adversarial Turn-5 scoop-check not completed", errs)
        self.assertIn("Shallow wide literature scan", warns)
        self.assertIn("Thin full-text reading", warns)
        self.assertIn("Narrow literature basins_covered", warns)
        self.assertIn("Echo-chamber risk", warns)

    def test_same_test_synonyms_and_no_ellipsis_false_positive(self):
        syn = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {"id": "H1", "archetype": "minimal_mechanism", "sac_significance_pitch": "Fixes instability across scales.", "mechanism": "Layers 1, 2, ..., L.", "predictions": {"t1": "increase", "t2": "no change"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "M2", "predictions": {"t1": "up", "t2": "flat"}},
            ],
        }
        res = self._run(syn, ["--json"])
        self.assertEqual(res.returncode, 1)
        self.assertTrue(any("Same-Test Prediction Rule violation" in e for e in json.loads(res.stdout)["errors"]))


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

    def test_per_condition_welch_t_discard_exclusion_and_strong_support_branch(self):
        csv_data = (
            "\ufeffcondition,seed,accuracy,latency_ms,api_cost_usd,status\n"
            "\n"
            "baseline,1,0.600,100,1.00,ok\n"
            "baseline,2,0.605,101,1.02,ok\n"
            "baseline,3,0.595,99,0.98,ok\n"
            "dummy_control,1,0.602,100,1.00,ok\n"
            "dummy_control,2,0.599,100,1.01,ok\n"
            "dummy_control,3,0.601,100,0.99,ok\n"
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
                "--cost-col", "api_cost_usd", "--cost-budget", "20.0",
                "--json",
            ],
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = json.loads(res.stdout)
        self.assertAlmostEqual(rep["baseline_mean"], 0.6, places=4)
        self.assertEqual(rep["best_condition"], "baseline + verifier")
        self.assertEqual(rep["iteration_branch"], "STRONG_SUPPORT")
        # Per-condition stats computed for BOTH dummy_control and verifier
        self.assertGreater(rep["summary"]["baseline + verifier"]["welch_t"], 10.0)
        self.assertLess(abs(rep["summary"]["dummy_control"]["welch_t"]), 1.0)
        # Cumulative spend includes discarded $5.00 row
        self.assertAlmostEqual(rep["total_cost"], 14.15, places=2)
        self.assertEqual(rep["warnings"], [])

    def test_branches_for_null_cost_parity_and_low_power(self):
        # Null result -> NULL_OR_NEGATIVE
        null_csv = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.70,ok\nbaseline,2,0.71,ok\nbaseline,3,0.69,ok\n"
            "treatment,1,0.68,ok\ntreatment,2,0.69,ok\ntreatment,3,0.67,ok\n"
        )
        res_null = self._run_file(null_csv, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res_null.returncode, 0)
        self.assertEqual(json.loads(res_null.stdout)["iteration_branch"], "NULL_OR_NEGATIVE")

        # Unmatched cost parity -> GUARDRAIL_OR_COST_REGRESSION
        cost_csv = (
            "condition,seed,accuracy,api_cost_usd,status\n"
            "baseline,1,0.60,1.0,ok\nbaseline,2,0.61,1.0,ok\nbaseline,3,0.59,1.0,ok\n"
            "expensive,1,0.75,3.0,ok\nexpensive,2,0.76,3.0,ok\nexpensive,3,0.74,3.0,ok\n"
        )
        res_cost = self._run_file(
            cost_csv, ".csv",
            ["--metric", "accuracy", "--direction", "higher", "--cost-col", "api_cost_usd", "--cost-budget", "20", "--json"],
        )
        self.assertEqual(res_cost.returncode, 0)
        self.assertEqual(json.loads(res_cost.stdout)["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        # Noisy overlap -> INCONCLUSIVE_LOW_POWER
        noisy_csv = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.65,ok\nbaseline,2,0.75,ok\nbaseline,3,0.70,ok\n"
            "noisy,1,0.67,ok\nnoisy,2,0.77,ok\nnoisy,3,0.72,ok\n"
        )
        res_noisy = self._run_file(noisy_csv, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res_noisy.returncode, 0)
        self.assertEqual(json.loads(res_noisy.stdout)["iteration_branch"], "INCONCLUSIVE_LOW_POWER")


class TestLitHarvester(unittest.TestCase):
    def test_arxiv_openalex_parsing_dedup_and_stance_tagging(self):
        import importlib.util

        spec_mod = importlib.util.spec_from_file_location("lit_harvest", LIT_HARVEST)
        mod = importlib.util.module_from_spec(spec_mod)
        spec_mod.loader.exec_module(mod)

        arxiv_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
          <entry>
            <id>http://arxiv.org/abs/2501.12345v2</id>
            <title>Does Multi-Agent Debate Really Beat Sampling?</title>
            <summary>We show debate fails under matched compute and release our benchmark on github.com/example/repo.</summary>
            <published>2025-01-15T00:00:00Z</published>
            <author><name>Alice Smith</name></author>
            <category term="cs.LG"/>
          </entry>
        </feed>"""

        oa_payload = {
            "results": [
                {
                    "id": "https://openalex.org/W999",
                    "display_name": "Does Multi-Agent Debate Really Beat Sampling?",
                    "publication_year": 2025,
                    "doi": "https://doi.org/10.48550/arXiv.2501.12345",
                    "ids": {"arxiv": "https://arxiv.org/abs/2501.12345"},
                    "cited_by_count": 42,
                    "primary_location": {"source": {"display_name": "ICLR 2025"}},
                    "authorships": [{"author": {"display_name": "Alice Smith"}}],
                    "abstract_inverted_index": {"Debate": [0], "fails": [1], "at": [2], "equal": [3], "budget.": [4]},
                },
                {
                    "id": "https://openalex.org/W100",
                    "display_name": "Foundational Ensemble Theory",
                    "publication_year": 2019,
                    "cited_by_count": 500,
                    "primary_location": {"source": {"display_name": "NeurIPS 2019"}},
                    "authorships": [{"author": {"display_name": "Bob Lee"}}],
                    "abstract_inverted_index": {"Theoretical": [0], "analysis": [1], "of": [2], "ensembles.": [3]},
                },
            ]
        }

        p1 = mod.parse_arxiv_atom(arxiv_xml, axis="agent_coordination", query="debate")
        p2 = mod.parse_openalex_works(oa_payload, axis="inference_scaling", query="sampling")
        merged = mod.merge_and_deduplicate(p1 + p2, current_year=2026)

        self.assertEqual(len(merged), 2)
        debate = next(p for p in merged if p["arxiv_id"] == "2501.12345")
        self.assertEqual(set(debate["sources"]), {"arxiv", "openalex"})
        self.assertEqual(set(debate["matched_axes"]), {"agent_coordination", "inference_scaling"})
        self.assertEqual(debate["cited_by_count"], 42)
        self.assertEqual(debate["venue"], "ICLR 2025")
        self.assertEqual(debate["time_bucket"], "bleeding_edge")
        self.assertTrue(debate["is_critical_or_negative"])
        self.assertTrue(debate["has_code_or_benchmark_hint"])

        found = next(p for p in merged if p["title"] == "Foundational Ensemble Theory")
        self.assertEqual(found["time_bucket"], "foundational")
        self.assertFalse(found["is_critical_or_negative"])

    def test_audit_corpus_cli_quotas(self):
        # Diverse 36-paper corpus across 3 basins, pro+contra, bleeding_edge+canonical -> 0 warnings
        basins = ["agent_coordination", "inference_scaling", "evaluation_validity"]
        good_papers = []
        for i in range(36):
            yr = 2026 if i % 3 == 0 else (2024 if i % 3 == 1 else 2020)
            crit_word = "fails due to bias" if i % 5 == 0 else "improves accuracy"
            good_papers.append({
                "title": f"Paper {i} on {basins[i % 3]}",
                "year": yr,
                "abstract": f"Method {crit_word} on benchmark.",
                "matched_axes": [basins[i % 3]],
                "sources": ["openalex"],
            })

        with tempfile.TemporaryDirectory() as tmpdir:
            good_p = Path(tmpdir) / "good.json"
            good_p.write_text(json.dumps({"papers": good_papers}), encoding="utf-8")
            res_ok = subprocess.run(
                [sys.executable, str(LIT_HARVEST), "audit-corpus", "--input", str(good_p), "--mode", "wide_scan", "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
            rep_ok = json.loads(res_ok.stdout)
            self.assertEqual(rep_ok["total_unique_papers"], 36)
            self.assertEqual(rep_ok["distinct_basins"], 3)
            self.assertEqual(rep_ok["warnings"], [])

            # Shallow 4-paper single-basin positive-only corpus -> warns on all axes
            bad_p = Path(tmpdir) / "bad.json"
            bad_p.write_text(json.dumps(good_papers[:4]), encoding="utf-8")
            res_bad = subprocess.run(
                [sys.executable, str(LIT_HARVEST), "audit-corpus", "--input", str(bad_p), "--mode", "wide_scan", "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_bad.returncode, 0)
            warns = " | ".join(json.loads(res_bad.stdout)["warnings"])
            self.assertIn("Shallow wide scan", warns)
            self.assertIn("Echo-chamber risk", warns)


if __name__ == "__main__":
    unittest.main()
