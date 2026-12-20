import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_hypothesis_spec.py"
AUDITOR = ROOT / "scripts" / "audit_results_log.py"
LATEX_AUDITOR = ROOT / "scripts" / "audit_latex_grounding.py"
SPEC_SCHEMA = ROOT / "skills" / "ml-hypothesis-workflow" / "references" / "spec-schema.json"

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

EXPECTED_VERSION = "1.1.0"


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

    def test_consolidated_scripts_and_no_stale_paths(self):
        for script in (VALIDATOR, AUDITOR, LATEX_AUDITOR):
            self.assertTrue(script.exists(), f"Missing consolidated script {script}")
        self.assertFalse((ROOT / "skills" / "ml-hypothesis-workflow" / "scripts").exists())
        self.assertFalse((ROOT / "skills" / "ml-experiment-audit" / "scripts").exists())

        for md in ROOT.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            self.assertNotIn("../ml-hypothesis-workflow/scripts", text, f"Stale cross-skill path in {md}")
            self.assertNotIn("skills/ml-hypothesis-workflow/scripts", text, f"Stale script path in {md}")
            self.assertNotIn("skills/ml-experiment-audit/scripts", text, f"Stale script path in {md}")

    def test_skills_rules_and_readonly_agent(self):
        rules = (ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertFalse(rules.lstrip().startswith("---"), "rules/AGENTS.md must not have YAML frontmatter")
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
        tools_match = re.search(r"^tools:\s*(.+)$", agent_text, re.M)
        self.assertIsNotNone(tools_match, "agents/ml-area-chair.md must declare tools:")
        declared_tools = [t.strip() for t in tools_match.group(1).split(",")]
        self.assertEqual(declared_tools, ["Read", "Grep", "Glob"])

    def test_spec_schema_example_passes_cleanly(self):
        res = subprocess.run(
            [sys.executable, str(VALIDATOR), "--input", str(SPEC_SCHEMA), "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        report = json.loads(res.stdout)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["warnings"], [])


class TestHypothesisValidator(unittest.TestCase):
    def _run_raw(self, raw_text: str, extra_args=None):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            f.write(raw_text)
            tmp = Path(f.name)
        try:
            cmd = [sys.executable, str(VALIDATOR), "--input", str(tmp)] + (extra_args or [])
            return subprocess.run(cmd, capture_output=True, text=True)
        finally:
            tmp.unlink(missing_ok=True)

    def _run(self, payload, extra_args=None):
        return self._run_raw(json.dumps(payload), extra_args=extra_args)

    def test_rejects_empty_spec_and_malformed_json(self):
        empty = self._run({}, ["--json"])
        self.assertEqual(empty.returncode, 1)
        self.assertTrue(any("Spec is empty" in e for e in json.loads(empty.stdout)["errors"]))

        bad_json = self._run_raw("{not valid json")
        self.assertEqual(bad_json.returncode, 2)
        self.assertIn("invalid JSON", bad_json.stderr)

    def test_rejects_non_dict_hypothesis_without_crash(self):
        res = self._run({"hypotheses": ["not-an-object", 123]}, ["--json"])
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stderr, "")
        errs = json.loads(res.stdout)["errors"]
        self.assertEqual(len(errs), 2)
        self.assertTrue(all("expected JSON object" in e for e in errs))

    def test_directional_synonyms_and_disjoint_keys(self):
        syn = {
            "hypotheses": [
                {"id": "H1", "mechanism": "M1", "predictions": {"t1": "increase", "t2": "no change"}},
                {"id": "H2", "mechanism": "M2", "is_mundane_baseline": True, "predictions": {"t1": "up", "t2": "flat"}},
            ]
        }
        res_syn = self._run(syn, ["--json"])
        self.assertEqual(res_syn.returncode, 1)
        self.assertTrue(any("predict identical outcomes" in e for e in json.loads(res_syn.stdout)["errors"]))

        disjoint = {
            "hypotheses": [
                {"id": "H1", "mechanism": "M1", "predictions": {"test_a": "up"}},
                {"id": "H2", "mechanism": "M2", "is_mundane_baseline": True, "predictions": {"test_b": "down"}},
            ]
        }
        res_dis = self._run(disjoint, ["--json"])
        self.assertEqual(res_dis.returncode, 1)
        self.assertTrue(any("share no common test keys" in e for e in json.loads(res_dis.stdout)["errors"]))

    def test_pairwise_check_does_not_falsely_flag_distinct_pair(self):
        spec = {
            "hypotheses": [
                {"id": "H1", "mechanism": "M1", "predictions": {"t1": "up", "t2": "flat"}},
                {"id": "H2", "mechanism": "M2", "is_mundane_baseline": True, "predictions": {"t1": "up", "t2": "down"}},
                {"id": "H3", "mechanism": "M3", "predictions": {"t1": "up", "t3": "down"}},
            ]
        }
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = json.loads(res.stdout)["errors"]
        self.assertFalse(any("H1 and H2" in e for e in errs))
        self.assertTrue(any("H1 and H3" in e for e in errs))
        self.assertTrue(any("H2 and H3" in e for e in errs))

    def test_no_false_positives_on_ellipses_or_legitimate_subfields(self):
        spec = {
            "model_access": "open-weights",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Neuro-symbolic routing across layers 1, 2, ..., L",
                    "mechanism": "Symbolic constraints prune invalid transitions across layers 1, 2, ..., L.",
                    "predictions": {"ood_test": "up"},
                },
                {
                    "id": "H2",
                    "name": "Quantum-inspired tensor compression (mundane control)",
                    "is_mundane_baseline": True,
                    "mechanism": "Parameter count reduction alone explains variance.",
                    "predictions": {"ood_test": "flat"},
                },
            ],
            "first_experiment": {
                "one_sentence_hypothesis": "Symbolic routing improves OOD accuracy across layers 1, 2, ..., L.",
                "conditions": "Standard vs. routed 125M model across layers 1, 2, ..., L.",
                "strongest_baseline": "Matched-FLOP standard transformer.",
                "baseline_compute_parity": "Matched tokens and wall-clock GPU hours.",
                "primary_metric": "OOD exact-match accuracy (higher is better).",
                "guardrail_metric": "In-distribution accuracy and inference latency.",
                "key_control": "Random routing mask at equal sparsity.",
                "popperian_implication_check": "If sparsity alone helps, random routing matches symbolic routing.",
                "pilot_kill_test": "1-hour pilot on 10k examples.",
                "falsification_criterion": "Fails to beat random routing by >= 2%.",
                "null_result_rules_out": "Constraint-guided routing benefit on this regime.",
                "null_result_does_not_rule_out": "Larger depth L > 24.",
                "bug_vs_null_diagnostic": "Verify routing mask entropy and exact-match unit tests.",
                "num_seeds": 1,
                "deterministic_eval": True,
                "eval_harness_readonly": True,
            },
        }
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        report = json.loads(res.stdout)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["warnings"], [])

    def test_blackbox_clause_level_negation_and_soft_warning(self):
        ok_negated = {
            "model_access": "black-box",
            "hypotheses": [
                {
                    "id": "H1",
                    "mechanism": "Prompt decomposition does not use gradients and avoids fine-tuning; relies on text outputs only.",
                    "predictions": {"t1": "up"},
                },
                {
                    "id": "H2",
                    "is_mundane_baseline": True,
                    "mechanism": "Longer context window alone drives gain without model weights.",
                    "predictions": {"t1": "flat"},
                },
            ],
        }
        res_ok = self._run(ok_negated, ["--json"])
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout)
        self.assertEqual(json.loads(res_ok.stdout)["warnings"], [])

        bad_second_clause = {
            "model_access": "black-box",
            "hypotheses": [
                {
                    "id": "H1",
                    "mechanism": "Avoid fine-tuning; compute hidden states from intermediate layers.",
                    "predictions": {"t1": "up"},
                },
                {
                    "id": "H2",
                    "is_mundane_baseline": True,
                    "mechanism": "Prompt length explains accuracy.",
                    "predictions": {"t1": "flat"},
                },
            ],
        }
        res_bad = self._run(bad_second_clause, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        errs = json.loads(res_bad.stdout)["errors"]
        self.assertTrue(any("hidden states" in e for e in errs))

        soft_logprobs = {
            "model_access": "api-only",
            "hypotheses": [
                {"id": "H1", "mechanism": "Calibrate answers using returned logprobs.", "predictions": {"t1": "up"}},
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Majority vote only.", "predictions": {"t1": "flat"}},
            ],
        }
        res_soft = self._run(soft_logprobs, ["--json"])
        self.assertEqual(res_soft.returncode, 0)
        warns = json.loads(res_soft.stdout)["warnings"]
        self.assertTrue(any("logprobs" in w for w in warns))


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

    def test_bom_blank_lines_discard_exclusion_and_exact_baseline(self):
        tsv = (
            "\ufeff commit \t val_bpb \t memory_gb \t status \t description \n"
            "\n"
            "a1\t1.0000\t40.0\tkeep\tbaseline\n"
            "a2\t0.9800\t41.0\tkeep\tbaseline + warmup\n"
            "a3\t0.9100\t42.0\tdiscard\tdiscarded overfit hack\n"
            "a4\t0.0000\t0.0\tcrash\toom run\n"
            "\n"
        )
        base_args = ["--metric", "val_bpb", "--direction", "lower", "--json"]
        res = self._run_file(tsv, ".tsv", base_args)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = json.loads(res.stdout)
        # Exact baseline matching keeps baseline mean at 1.0 (not contaminated by 'baseline + warmup')
        self.assertAlmostEqual(rep["baseline_mean"], 1.0, places=5)
        # Discarded row must not win by default
        self.assertEqual(rep["best_condition"], "baseline + warmup")

        # Opt-in --include-discarded exposes discarded row
        res_inc = self._run_file(tsv, ".tsv", base_args + ["--include-discarded"])
        self.assertEqual(res_inc.returncode, 0)
        self.assertEqual(json.loads(res_inc.stdout)["best_condition"], "discarded overfit hack")

    def test_welch_se_diff_and_guardrail_regression_and_misspelled_guardrail(self):
        # 3 seeds each: clear strong signal vs. noisy overlap
        strong_csv = (
            "condition,seed,accuracy,latency_ms,status\n"
            "baseline,1,0.700,10.0,ok\n"
            "baseline,2,0.702,10.0,ok\n"
            "baseline,3,0.698,10.0,ok\n"
            "treatment,1,0.750,14.0,ok\n"
            "treatment,2,0.752,14.0,ok\n"
            "treatment,3,0.748,14.0,ok\n"
        )
        res_strong = self._run_file(
            strong_csv,
            ".csv",
            [
                "--metric", "accuracy", "--direction", "higher",
                "--guardrail-col", "latency_ms", "--guardrail-direction", "lower",
                "--guardrail-max-regression", "10", "--json",
            ],
        )
        self.assertEqual(res_strong.returncode, 0, res_strong.stdout + res_strong.stderr)
        rep_strong = json.loads(res_strong.stdout)
        self.assertGreater(rep_strong["welch_t"], 10.0)
        self.assertTrue(any("Guardrail regression" in w for w in rep_strong["warnings"]))
        self.assertFalse(any("noise-overfitting" in w for w in rep_strong["warnings"]))

        # Misspelled guardrail column must error (exit 1)
        res_miss = self._run_file(
            strong_csv,
            ".csv",
            ["--metric", "accuracy", "--direction", "higher", "--guardrail-col", "latncy_ms", "--json"],
        )
        self.assertEqual(res_miss.returncode, 1)
        self.assertTrue(any("Guardrail column 'latncy_ms' not found" in e for e in json.loads(res_miss.stdout)["errors"]))

        # Noisy 3-seed overlap must trigger Welch t < 1.96 warning
        noisy_csv = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.65,ok\n"
            "baseline,2,0.75,ok\n"
            "baseline,3,0.70,ok\n"
            "treatment,1,0.67,ok\n"
            "treatment,2,0.77,ok\n"
            "treatment,3,0.72,ok\n"
        )
        res_noisy = self._run_file(noisy_csv, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res_noisy.returncode, 0)
        rep_noisy = json.loads(res_noisy.stdout)
        self.assertLess(rep_noisy["welch_t"], 1.96)
        self.assertTrue(any("noise-overfitting" in w for w in rep_noisy["warnings"]))

    def test_positive_metric_sentinel_is_baseline_col_and_malformed_json(self):
        # Active row with val_loss=0.0 triggers crash sentinel error
        zero_loss = json.dumps([
            {"condition": "ctrl", "is_baseline": True, "val_loss": 1.2, "status": "ok"},
            {"condition": "baseline", "is_baseline": False, "val_loss": 0.0, "status": "ok"},
        ])
        res_zero = self._run_file(zero_loss, ".json", ["--metric", "val_loss", "--direction", "lower", "--json"])
        self.assertEqual(res_zero.returncode, 1)
        rep_zero = json.loads(res_zero.stdout)
        self.assertTrue(any("unlogged crash sentinel" in e for e in rep_zero["errors"]))
        self.assertAlmostEqual(rep_zero["baseline_mean"], 1.2, places=5)

        # Malformed JSON exits 2 cleanly
        res_bad = self._run_file("{bad json", ".json", ["--metric", "val_loss", "--direction", "lower"])
        self.assertEqual(res_bad.returncode, 2)
        self.assertIn("failed to parse", res_bad.stderr)


class TestLatexAuditor(unittest.TestCase):
    def test_clean_latex_passes_with_zero_errors_and_warnings(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            figs = d / "figs"
            figs.mkdir()
            (figs / "curve.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (d / "refs.bib").write_text("@article{smith2025, title={Test}, author={Smith}, year={2025}}\n", encoding="utf-8")
            tex = (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "We achieved 50\\% gain \\cite{smith2025}. \\nocite{*}\n"
                "% TODO: this comment should be ignored\n"
                "\\begin{figure}\\includegraphics{curve}\\end{figure}\n"
                "\\begin{verbatim}\n"
                "TODO \\section{Introduction} [?]\n"
                "\\end{verbatim}\n"
                "\\end{document}\n"
            )
            tex_p = d / "paper.tex"
            tex_p.write_text(tex, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(LATEX_AUDITOR), "--tex", str(tex_p), "--bib", str(d / "refs.bib"), "--fig-dir", str(figs), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            rep = json.loads(res.stdout)
            self.assertEqual(rep["errors"], [])
            self.assertEqual(rep["warnings"], [])

    def test_catches_undefined_cite_missing_and_dup_figures_sections_envs_and_placeholders(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            (d / "ok.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (d / "refs.bib").write_text("@article{real2025, title={Real}}\n", encoding="utf-8")
            tex = (
                "\\begin{document}\n"
                "\\section{Results}\n"
                "See \\cite{real2025, ghost2026} and [?] TODO.\n"
                "\\includegraphics{ok.png}\n"
                "\\includegraphics{ok.png}\n"
                "\\includegraphics{missing.pdf}\n"
                "\\section{Results}\n"
                "\\begin{table}\n"
                "</end{table}>\n"
                "\\end{document}\n"
            )
            tex_p = d / "bad.tex"
            tex_p.write_text(tex, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(LATEX_AUDITOR), "--tex", str(tex_p), "--bib", str(d / "refs.bib"), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 1)
            rep = json.loads(res.stdout)
            errs = " | ".join(rep["errors"])
            warns = " | ".join(rep["warnings"])
            self.assertIn("ghost2026", errs)
            self.assertIn("unresolved citation/reference placeholder", errs)
            self.assertIn("missing.pdf", errs)
            self.assertIn("Duplicate \\section{Results}", errs)
            self.assertIn("Mismatched LaTeX environment 'table'", errs)
            self.assertIn("</end", errs)
            self.assertIn("ok.png", warns)
            self.assertIn("TODO", warns)


if __name__ == "__main__":
    unittest.main()
