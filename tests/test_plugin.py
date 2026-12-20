import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "skills" / "ml-hypothesis-workflow" / "scripts" / "validate_hypothesis_spec.py"
AUDITOR = ROOT / "skills" / "ml-experiment-audit" / "scripts" / "audit_results_log.py"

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


class TestPluginStructure(unittest.TestCase):
    def test_plugin_manifest_schema(self):
        manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "empirical-ml-research")
        unknown = set(manifest.keys()) - ALLOWED_MANIFEST_KEYS
        self.assertEqual(unknown, set(), f"Unknown top-level keys in plugin.json: {unknown}")
        self.assertTrue((ROOT / manifest["logo"]).exists(), "Logo file missing")
        self.assertEqual(len(manifest["suggestedPrompts"]), 3)

    def test_skills_and_rules_exist(self):
        rules = (ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertFalse(rules.lstrip().startswith("---"), "rules/AGENTS.md should not have YAML frontmatter")
        self.assertLess(len(rules.encode("utf-8")), 24000)

        for skill_name in ["ml-hypothesis-workflow", "ml-stage-playbooks", "ml-experiment-audit"]:
            skill_md = ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(skill_md.exists(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{skill_md} must start with YAML frontmatter")
            self.assertIn(f"name: {skill_name}", text)
            self.assertIn("description:", text)

        agent_md = ROOT / "agents" / "ml-area-chair.md"
        self.assertTrue(agent_md.exists(), "Missing agents/ml-area-chair.md")
        agent_text = agent_md.read_text(encoding="utf-8")
        self.assertTrue(agent_text.startswith("---\n"))
        self.assertIn("name: ml-area-chair", agent_text)
        self.assertIn("description:", agent_text)

    def test_claude_code_manifests(self):
        cc_plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        cc_mkt = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(cc_plugin["name"], "empirical-ml-research")
        self.assertEqual(cc_plugin["version"], "1.0.0")
        self.assertTrue(cc_mkt["plugins"])
        self.assertEqual(cc_mkt["plugins"][0]["name"], "empirical-ml-research")
        self.assertEqual(cc_mkt["plugins"][0]["source"], "./")


class TestHypothesisValidator(unittest.TestCase):
    def _run(self, payload):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(payload, f)
            tmp = Path(f.name)
        try:
            return subprocess.run(
                [sys.executable, str(VALIDATOR), "--input", str(tmp)],
                capture_output=True,
                text=True,
            )
        finally:
            tmp.unlink(missing_ok=True)

    def test_rejects_identical_predictions_and_blackbox_contradiction(self):
        bad = {
            "model_access": "black-box",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Semantic Constellation Reweighting",
                    "mechanism": "Adjust internal activations via gradient update.",
                    "predictions": {"test_1": "up", "test_2": "down"},
                },
                {
                    "id": "H2",
                    "name": "Duplicate Mechanism",
                    "mechanism": "Different wording only.",
                    "predictions": {"test_1": "up", "test_2": "down"},
                },
            ],
        }
        res = self._run(bad)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Same-Test Prediction Rule violation", res.stdout)
        self.assertIn("Model-access contradiction", res.stdout)

    def test_accepts_valid_preregistered_spec(self):
        good = {
            "model_access": "open-weights",
            "grounding_mode": "full_text",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Gradient norm clipping stabilizes tail tokens",
                    "mechanism": "Unclipped rare-token updates destabilize attention weights.",
                    "predictions": {"tail_loss_test": "down", "head_loss_test": "flat"},
                },
                {
                    "id": "H2",
                    "name": "Learning rate warmup mismatch (mundane baseline)",
                    "is_mundane_baseline": True,
                    "mechanism": "Early-step LR is too high regardless of token frequency.",
                    "predictions": {"tail_loss_test": "down", "head_loss_test": "down"},
                },
            ],
            "first_experiment": {
                "one_sentence_hypothesis": "Per-parameter clipping reduces rare-token perplexity without shifting head-token loss.",
                "conditions": "Standard AdamW vs. clipped AdamW on 125M LM, 500M tokens.",
                "strongest_baseline": "Tuned warmup + global grad norm clipping.",
                "baseline_compute_parity": "Matched 500M tokens and wall-clock H100 budget.",
                "primary_metric": "Rare-token val_bpb (lower is better).",
                "guardrail_metric": "Head-token val_bpb and tokens/sec throughput.",
                "key_control": "Global norm clipping at matched effective update norm.",
                "popperian_implication_check": "If global LR instability drives error, head and tail loss both improve equally under control.",
                "pilot_kill_test": "5-minute single-GPU run comparing baseline, control, and treatment.",
                "falsification_criterion": "Tail val_bpb fails to improve by >= 0.01 over matched control across 3 seeds.",
                "null_result_rules_out": "Frequency-specific gradient spikes as primary instability source.",
                "null_result_does_not_rule_out": "Effects emerging only above 1B parameters.",
                "bug_vs_null_diagnostic": "Log per-layer grad norms and verify single-batch overfit before pilot.",
                "num_seeds": 3,
                "eval_harness_readonly": True,
            },
        }
        res = self._run(good)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class TestResultsAuditor(unittest.TestCase):
    def test_audits_results_tsv_and_flags_single_seed_or_noise(self):
        tsv = (
            "commit\tval_bpb\tmemory_gb\tstatus\tdescription\n"
            "a1b2c3d\t0.9979\t44.0\tkeep\tbaseline\n"
            "b2c3d4e\t0.9960\t44.2\tkeep\tincrease LR to 0.04\n"
            "c3d4e5f\t0.0000\t0.0\tcrash\tdouble width OOM\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as f:
            f.write(tsv)
            tmp = Path(f.name)
        try:
            res = subprocess.run(
                [
                    sys.executable,
                    str(AUDITOR),
                    "--input",
                    str(tmp),
                    "--metric",
                    "val_bpb",
                    "--direction",
                    "lower",
                    "--json",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            report = json.loads(res.stdout)
            self.assertEqual(report["best_condition"], "increase LR to 0.04")
            self.assertEqual(report["baseline_mean"], 0.9979)
            self.assertTrue(any("single" in w.lower() or "n=1" in w for w in report["warnings"]))
        finally:
            tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
