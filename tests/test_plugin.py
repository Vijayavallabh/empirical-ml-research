import datetime
import importlib.util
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
NEXT_ROUND_SCHEMA = ROOT / "skills" / "ml-result-iteration" / "references" / "next-round-spec-schema.json"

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

EXPECTED_VERSION = "6.1.0"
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
    "ml-sac-reviewer",
    "profile_environment.py",
    "audit_latex_grounding.py",
]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestPluginStructure(unittest.TestCase):
    def test_manifests_consistent_versions_synced_and_no_pii(self):
        ag_raw = (ROOT / "plugin.json").read_text(encoding="utf-8")
        cc_raw = (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        mkt_raw = (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        readme_raw = (ROOT / "README.md").read_text(encoding="utf-8")
        lh_mod = _load_module("lit_harvest_ver", LIT_HARVEST)

        for label, raw in [("plugin.json", ag_raw), (".claude-plugin/plugin.json", cc_raw), ("marketplace.json", mkt_raw)]:
            self.assertNotIn("@", raw, f"Possible personal email/PII leaked in {label}")

        ag = json.loads(ag_raw)
        cc = json.loads(cc_raw)
        mkt = json.loads(mkt_raw)

        self.assertEqual(ag["name"], "empirical-ml-research")
        self.assertEqual(ag["version"], EXPECTED_VERSION)
        self.assertEqual(cc["name"], "empirical-ml-research")
        self.assertEqual(cc["version"], EXPECTED_VERSION)
        self.assertEqual(mkt["plugins"][0]["version"], EXPECTED_VERSION)
        self.assertIn(f"/{EXPECTED_VERSION} ", lh_mod.USER_AGENT)
        self.assertIn(f"**v{EXPECTED_VERSION}**", readme_raw)
        self.assertNotIn(" && ", readme_raw, "Avoid PowerShell-breaking '&&' command chaining in README.md")
        self.assertEqual(ag["description"], cc["description"])
        self.assertEqual(ag["description"], mkt["plugins"][0]["description"])
        self.assertEqual(ag["repository"], cc["repository"])
        self.assertEqual(mkt["plugins"][0]["name"], "empirical-ml-research")
        self.assertEqual(mkt["plugins"][0]["source"], "./")

        unknown = set(ag.keys()) - ALLOWED_MANIFEST_KEYS
        self.assertEqual(unknown, set(), f"Unknown top-level keys in plugin.json: {unknown}")
        self.assertTrue((ROOT / ag["logo"]).exists(), "Logo file missing")
        self.assertEqual(len(ag["suggestedPrompts"]), 3)

    def test_lean_two_skill_layout_cross_platform_cli_and_no_stale_refs(self):
        actual_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual(actual_skills, sorted(EXPECTED_SKILLS))

        actual_scripts = sorted(p.name for p in (ROOT / "scripts").glob("*.py"))
        self.assertEqual(actual_scripts, ["audit_results_log.py", "lit_harvest.py", "validate_hypothesis_spec.py"])

        actual_agents = sorted(p.name for p in (ROOT / "agents").glob("*.md"))
        self.assertEqual(
            actual_agents,
            [
                "ml-basin-ideator.md",
                "ml-blinded-ideator.md",
                "ml-devils-advocate.md",
                "ml-frontier-scout.md",
                "ml-taste-curator.md",
                "ml-theory-auditor.md",
            ],
        )

        stale_stage_re = re.compile(r"\b(?:Turn[\s-]?\d|turn\d|Step\s*3\.5|Step\s*4\.5)\b")
        for fpath in list(ROOT.rglob("*.md")) + list((ROOT / "scripts").glob("*.py")):
            text = fpath.read_text(encoding="utf-8")
            for removed in REMOVED_NAMES:
                self.assertNotIn(removed, text, f"Stale reference '{removed}' found in {fpath}")
            self.assertIsNone(stale_stage_re.search(text), f"Stale Turn-N / Step-3.5 terminology found in {fpath}")

        for skill_name in EXPECTED_SKILLS:
            text = (ROOT / "skills" / skill_name / "SKILL.md").read_text(encoding="utf-8")
            self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", text, f"Hardcoded ${{CLAUDE_PLUGIN_ROOT}} breaks PowerShell/Antigravity in {skill_name}")
            self.assertNotRegex(text, r"\\\s*\n\s*--", f"Backslash line continuation breaks PowerShell in {skill_name}")
            self.assertIn("empirical-ml-research:ml-frontier-scout", text if skill_name == "ml-result-iteration" else text.replace("empirical-ml-research:<role>", "empirical-ml-research:ml-frontier-scout"))
            self.assertIn("forbidding edits/shell" if skill_name == "ml-result-iteration" else "forbid file edits, shell execution, and `.env` access", text)

    def test_skills_rules_and_readonly_agents(self):
        rules = (ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertFalse(rules.lstrip().startswith("---"), "rules/AGENTS.md must not have YAML frontmatter")
        self.assertLess(len(rules.encode("utf-8")), 5000, "Keep always-on rules/AGENTS.md lean (<5 KB)")

        for skill_name in EXPECTED_SKILLS:
            skill_md = ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(skill_md.exists(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            self.assertIn(f"name: {skill_name}", text)
            self.assertIn("description:", text)

        expected_agent_tools = {
            "ml-frontier-scout": ["Read", "Grep", "Glob", "WebSearch", "WebFetch"],
            "ml-taste-curator": ["Read", "Grep", "Glob", "WebSearch", "WebFetch"],
            "ml-blinded-ideator": [],
            "ml-basin-ideator": ["Read", "Grep", "Glob"],
            "ml-devils-advocate": ["Read", "Grep", "Glob", "WebSearch", "WebFetch"],
            "ml-theory-auditor": ["Read", "Grep", "Glob"],
        }
        for agent_name, exp_tools in expected_agent_tools.items():
            agent_text = (ROOT / "agents" / f"{agent_name}.md").read_text(encoding="utf-8")
            self.assertTrue(agent_text.startswith("---\n"), f"{agent_name}.md missing YAML frontmatter")
            self.assertIn(f"name: {agent_name}", agent_text)
            self.assertIn(".env", agent_text, f"{agent_name}.md must explicitly forbid reading .env")
            tools_match = re.search(r"^tools:\s*(.+)$", agent_text, re.M)
            self.assertIsNotNone(tools_match, f"{agent_name}.md missing tools list")
            raw_t = tools_match.group(1).strip()
            parsed_t = [] if raw_t == "[]" else [t.strip() for t in raw_t.split(",") if t.strip()]
            self.assertEqual(parsed_t, exp_tools)

        pt_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "references" / "prompt-templates.md").read_text(encoding="utf-8")
        self.assertNotIn("lit_harvest.py --mode", pt_text)
        ip_text = (ROOT / "skills" / "ml-result-iteration" / "references" / "iteration-playbooks.md").read_text(encoding="utf-8")
        self.assertNotIn("lit_harvest.py --mode", ip_text)
        self.assertNotIn("lit_harvest.py --sort", ip_text)

        ar_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "references" / "archetypes-and-resources.md").read_text(encoding="utf-8")
        self.assertIn("sota_task_breakthrough", ar_text)
        self.assertIn("Grand Objectives", ar_text)
        self.assertIn("pareto_efficiency_tost", ar_text)
        self.assertIn("scaling_extrapolation", ar_text)
        self.assertIn("mechanistic_intervention", ar_text)

        sk1_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "SKILL.md").read_text(encoding="utf-8")
        sk2_text = (ROOT / "skills" / "ml-result-iteration" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("--arxiv-cats cs.LG", sk1_text)
        self.assertIn("Grand Objectives", sk1_text)
        self.assertIn("Grand Objectives", sk2_text)
        self.assertIn("human_decision_gate", sk1_text)
        self.assertIn("human_decision_gate", sk2_text)

        # v6.0.0 schema checks (Theory Auditor, Tournament, Compute-Moat, Scale-Transfer Bridge, Anomaly Serendipity, Scientific Taste, Grand Objectives, Human Decision Gate)
        s1 = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(s1["hypotheses"][0]["archetype"], "sota_task_breakthrough")
        self.assertIn("grand_objectives", s1["problem_grounding"])
        self.assertIn("taste_anchors", s1["problem_grounding"])
        self.assertIn("compute_moat_rationale", s1["problem_grounding"])
        self.assertIn("scale_transfer_bridge", s1["stage_b_spotlight_plan"])
        self.assertEqual(s1["theory_audit"]["verdict"], "analytically_sound")
        self.assertTrue(s1["tournament_audit"]["taboo_list_used"])
        self.assertTrue(s1["taste_calibration_audit"]["fresh_subagent_used"])
        self.assertGreaterEqual(s1["taste_calibration_audit"]["exemplars_analyzed"], 2)
        self.assertLessEqual(len(s1["hypotheses"][0]["distilled_title"].split()), 8)
        for tfld in ("whiteboard_explanation", "why_hard_despite_simplicity", "killer_figure_sketch"):
            self.assertIn(tfld, s1["hypotheses"][0])
        self.assertEqual(s1["human_decision_gate"]["decision"], "approved")
        self.assertNotIn("sac_review_audit", s1)

        s2 = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        self.assertIn("failure_trace_taxonomy", s2["iteration_context"])
        self.assertIn("anomaly_serendipity_pivot", s2["iteration_context"])
        self.assertIn("compute_moat_rationale", s2["problem_grounding"])
        self.assertIn("scale_transfer_bridge", s2["stage_b_spotlight_plan"])
        self.assertEqual(s2["theory_audit"]["verdict"], "analytically_sound")
        self.assertEqual(s2["iteration_context"]["consecutive_mechanism_falsifications"], 2)
        self.assertLessEqual(len(s2["hypotheses"][0]["distilled_title"].split()), 8)
        for tfld in ("whiteboard_explanation", "why_hard_despite_simplicity", "killer_figure_sketch"):
            self.assertIn(tfld, s2["hypotheses"][0])
        self.assertEqual(s2["human_decision_gate"]["decision"], "approved")
        self.assertNotIn("sac_review_audit", s2)

    def test_both_reference_schemas_pass_with_zero_errors_and_warnings(self):
        for schema_path in (SPEC_SCHEMA, NEXT_ROUND_SCHEMA):
            res = subprocess.run(
                [sys.executable, str(VALIDATOR), "--input", str(schema_path), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"{schema_path}: {res.stdout}\n{res.stderr}")
            rep = json.loads(res.stdout)
            self.assertEqual(rep["errors"], [], f"Errors in {schema_path}: {rep['errors']}")
            self.assertEqual(rep["warnings"], [], f"Warnings in {schema_path}: {rep['warnings']}")


class TestHypothesisValidator(unittest.TestCase):
    def _run_raw(self, raw_text: str, extra_args=None):
        with tempfile.TemporaryDirectory() as tmpdir:
            spec_p = Path(tmpdir) / "spec.json"
            spec_p.write_text(raw_text, encoding="utf-8")
            cmd = [sys.executable, str(VALIDATOR), "--input", str(spec_p)] + (extra_args or [])
            return subprocess.run(cmd, capture_output=True, text=True)

    def _run(self, payload, extra_args=None):
        return self._run_raw(json.dumps(payload), extra_args=extra_args)

    def test_v500_rejects_empty_numeric_nan_enum_and_missing_required_gates(self):
        self.assertEqual(self._run({}, ["--json"]).returncode, 1)
        self.assertEqual(self._run_raw("{bad json").returncode, 2)

        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["model_access"] = "blackbox_typo"
        spec["grounding_mode"] = "abstract-only"
        spec["entry_mode"] = "bogus_mode"
        spec["first_experiment"]["experiment_stage"] = "stage-b"
        spec["first_experiment"]["one_sentence_hypothesis"] = 123
        spec["first_experiment"]["key_control"] = {}
        spec["first_experiment"]["resource_estimate"]["api_cost_usd"] = "NaN"
        del spec["lit_review_audit"]
        del spec["devils_advocate_audit"]
        del spec["human_decision_gate"]
        del spec["problem_grounding"]
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("Invalid model_access", errs)
        self.assertIn("Invalid grounding_mode", errs)
        self.assertIn("Invalid entry_mode", errs)
        self.assertIn("experiment_stage='stage-b' invalid", errs)
        self.assertIn("one_sentence_hypothesis is missing or empty", errs)
        self.assertIn("key_control is missing or empty", errs)
        self.assertIn("api_cost_usd must be a non-negative finite number", errs)
        self.assertIn("lit_review_audit is required", errs)
        self.assertIn("devils_advocate_audit is required", errs)
        self.assertIn("human_decision_gate is required", errs)
        self.assertIn("problem_grounding is required", errs)

    def test_v500_grand_objectives_sota_breakthrough_human_gate_and_legacy_sac_warn(self):
        # 1. Missing grand_objectives / grand_objective_link / unapproved human_decision_gate error
        bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad["problem_grounding"]["grand_objectives"]["active_frontier"] = []
        del bad["hypotheses"][0]["grand_objective_link"]
        bad["human_decision_gate"]["decision"] = "revise"
        bad["sac_review_audit"] = {"verdict": "legacy"}
        res = self._run(bad, ["--json"])
        self.assertEqual(res.returncode, 1)
        rep = json.loads(res.stdout)
        errs = " | ".join(rep["errors"])
        warns = " | ".join(rep["warnings"])
        self.assertIn("grand_objectives.active_frontier must be a non-empty list", errs)
        self.assertIn("missing 'grand_objective_link'", errs)
        self.assertIn("does not approve execution", errs)
        self.assertIn("Legacy 'sac_review_audit'", warns)

        # 2. Fast-track entry mode with 10 sources reviewed passes with 0 warnings (no 40-paper nag!)
        ft = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ft["entry_mode"] = "fast_track_hunch"
        ft["lit_review_audit"]["sources_reviewed"] = 10
        res_ft = self._run(ft, ["--json"])
        self.assertEqual(res_ft.returncode, 0, res_ft.stdout)
        self.assertEqual(json.loads(res_ft.stdout)["warnings"], [])

    def test_v500_power_mde_proxy_validity_and_four_experiment_templates(self):
        # 1. Underpowered kendall_pairs N=60 (+0.08, m=2) emits sharp warning with min_n_for_80_power!
        under = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        under["first_experiment"]["power_analysis"] = {
            "unit": "kendall_pairs",
            "sample_size": 60,
            "expected_effect": 0.08,
            "num_treatment_arms": 2,
        }
        del under["first_experiment"]["proxy_validity_check"]
        res_u = self._run(under, ["--json"])
        self.assertEqual(res_u.returncode, 1)
        rep_u = json.loads(res_u.stdout)
        self.assertIn("proxy_validity_check is required", " | ".join(rep_u["errors"]))
        self.assertTrue(any("underpowered pre-run design" in w.lower() for w in rep_u["warnings"]))
        self.assertLess(rep_u["power_report"]["estimated_power"], 0.10)

        # 2. scaling_extrapolation requires scale_points >= 4, extrapolation_target, extrapolation_error_bound
        sc_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        sc_bad["first_experiment"]["experiment_template"] = "scaling_extrapolation"
        sc_bad["first_experiment"]["scale_points"] = 3
        res_sb = self._run(sc_bad, ["--json"])
        self.assertEqual(res_sb.returncode, 1)
        errs_sb = " | ".join(json.loads(res_sb.stdout)["errors"])
        self.assertIn("scale_points >= 4", errs_sb)
        self.assertIn("extrapolation_target", errs_sb)
        self.assertIn("extrapolation_error_bound", errs_sb)

        sc_ok = json.loads(json.dumps(sc_bad))
        sc_ok["first_experiment"]["scale_points"] = [10, 30, 100, 300]
        sc_ok["first_experiment"]["extrapolation_target"] = "1000M held-out scale"
        sc_ok["first_experiment"]["extrapolation_error_bound"] = 0.02
        res_so = self._run(sc_ok, ["--json"])
        self.assertEqual(res_so.returncode, 0, res_so.stdout)
        self.assertEqual(json.loads(res_so.stdout)["errors"], [])

        # 3. pareto_efficiency_tost requires efficiency_metric, quality_guardrail_metric, positive non_inferiority_margin
        pe_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        pe_bad["first_experiment"]["experiment_template"] = "pareto_efficiency_tost"
        res_pb = self._run(pe_bad, ["--json"])
        self.assertEqual(res_pb.returncode, 1)
        errs_pb = " | ".join(json.loads(res_pb.stdout)["errors"])
        self.assertIn("efficiency_metric", errs_pb)
        self.assertIn("quality_guardrail_metric", errs_pb)
        self.assertIn("non_inferiority_margin", errs_pb)

        pe_ok = json.loads(json.dumps(pe_bad))
        pe_ok["first_experiment"]["efficiency_metric"] = "Wall-clock inference latency (ms)"
        pe_ok["first_experiment"]["quality_guardrail_metric"] = "HumanEval+ pass@1"
        pe_ok["first_experiment"]["non_inferiority_margin"] = 0.01
        self.assertEqual(self._run(pe_ok, ["--json"]).returncode, 0)

        # 4. mechanistic_intervention requires causal_intervention, negative_control_intervention, dose_response_prediction
        mi_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        mi_bad["first_experiment"]["experiment_template"] = "mechanistic_intervention"
        res_mb = self._run(mi_bad, ["--json"])
        self.assertEqual(res_mb.returncode, 1)
        errs_mb = " | ".join(json.loads(res_mb.stdout)["errors"])
        self.assertIn("causal_intervention", errs_mb)
        self.assertIn("negative_control_intervention", errs_mb)
        self.assertIn("dose_response_prediction", errs_mb)

    def test_v500_cause_typed_brake_failure_trace_taxonomy_and_budget_burn(self):
        # 1. Fixable engineering/cost snag with 0 mechanism falsification strikes PASSES cleanly (no blind punishment!)
        eng_ok = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        eng_ok["iteration_context"]["parent_basin"] = "evaluation_validity"
        eng_ok["iteration_context"]["abandoned_basins"] = []
        eng_ok["iteration_context"]["observed_outcome"] = "guardrail_or_cost_regression"
        eng_ok["iteration_context"]["consecutive_mechanism_falsifications"] = 0
        eng_ok["iteration_context"]["cumulative_budget_burned_pct"] = 18.0
        res_eo = self._run(eng_ok, ["--json"])
        self.assertEqual(res_eo.returncode, 0, res_eo.stdout)
        self.assertEqual(json.loads(res_eo.stdout)["errors"], [])

        # 2. >=40% cumulative budget burn without confirmed support triggers brake EVEN at strikes=1!
        burn_bad = json.loads(json.dumps(eng_ok))
        burn_bad["iteration_context"]["consecutive_mechanism_falsifications"] = 1
        burn_bad["iteration_context"]["cumulative_budget_burned_pct"] = 45.0
        res_bb = self._run(burn_bad, ["--json"])
        self.assertEqual(res_bb.returncode, 1)
        self.assertIn("cumulative_budget_burned_pct=45.0% >= 40%", " | ".join(json.loads(res_bb.stdout)["errors"]))

        # 3. failure_trace_taxonomy >=40% harness_bug warns to fix bugs first; bad share sum errors
        bug_warn = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        bug_warn["iteration_context"]["failure_trace_taxonomy"] = [
            {"category": "timeout_parser_crash", "count": 15, "share_pct": 60.0, "root_cause_type": "harness_bug"},
            {"category": "true_reasoning_error", "count": 10, "share_pct": 40.0, "root_cause_type": "core_mechanism_failure"},
        ]
        res_bw = self._run(bug_warn, ["--json"])
        self.assertEqual(res_bw.returncode, 0, res_bw.stdout)
        self.assertTrue(any("fix harness/data bugs before inventing" in w for w in json.loads(res_bw.stdout)["warnings"]))

        bad_sum = json.loads(json.dumps(bug_warn))
        bad_sum["iteration_context"]["failure_trace_taxonomy"][0]["share_pct"] = 20.0
        res_bs = self._run(bad_sum, ["--json"])
        self.assertEqual(res_bs.returncode, 1)
        self.assertIn("sums to 60.0%", " | ".join(json.loads(res_bs.stdout)["errors"]))

    def test_v500_retained_hardening_budgets_blackbox_same_test_and_anti_tunneling(self):
        # 1. Stage A + B budget overrun errors; experiment_stage="stage_b" with stale plan does NOT double-count
        over = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        over["user_resources"]["api_budget_usd"] = 150
        over["first_experiment"]["resource_estimate"]["api_cost_usd"] = 30
        over["stage_b_spotlight_plan"]["resource_estimate"]["api_cost_usd"] = 140
        self.assertIn("Cumulative API budget violation", " | ".join(json.loads(self._run(over, ["--json"]).stdout)["errors"]))

        sb_stale = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        sb_stale["user_resources"]["api_budget_usd"] = 150
        sb_stale["hypotheses"][0]["resource_estimate"]["api_cost_usd"] = 120
        sb_stale["first_experiment"]["experiment_stage"] = "stage_b"
        sb_stale["first_experiment"]["resource_estimate"]["api_cost_usd"] = 120
        sb_stale["stage_b_spotlight_plan"]["resource_estimate"]["api_cost_usd"] = 120
        res_sb = self._run(sb_stale, ["--json"])
        self.assertEqual(res_sb.returncode, 0, res_sb.stdout)
        self.assertTrue(any("omit stale 'stage_b_spotlight_plan'" in w for w in json.loads(res_sb.stdout)["warnings"]))

        # 2. Oxford-comma black-box negation passes; ", we extract hidden states" fails!
        ox_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ox_bad["hypotheses"][0]["mechanism"] = "With no extra tokens, we extract hidden states from layer 12."
        self.assertEqual(self._run(ox_bad, ["--json"]).returncode, 1)

        # 3. 3-hyp multi-basin Stage-3 same-basin 0-key error, falsified_assumptions as fragile_convention,
        #    consensus_refutation_pivot jump-away block, and split-snooping ALL error!
        fc_bad = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        fc_bad["iteration_context"]["consensus_refutation_pivot"] = True
        fc_bad["iteration_context"]["abandoned_basins"] = []
        fc_bad["first_experiment"]["evaluation_split_id"] = "stage_a_v1"
        fc_bad["hypotheses"][0]["first_principles_assumptions"].append({
            "id": "A4",
            "assumption": "Unverified peer deliberation extracts independent error cancellation beyond matched-dollar sampling",
            "kind": "fragile_convention",
            "if_false": "Deleting deliberation saves tokens.",
        })
        res_fc = self._run(fc_bad, ["--json"])
        self.assertEqual(res_fc.returncode, 1)
        errs_fc = " | ".join(json.loads(res_fc.stdout)["errors"])
        self.assertIn("skipped retiring 'agent_coordination'", errs_fc)
        self.assertIn("Split-snooping violation", errs_fc)
        self.assertIn("re-uses previously falsified assumption", errs_fc)

        mb_same_zero = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {"id": "H1", "name": "A1", "distilled_title": "Alpha Mechanism One", "basin": "b_alpha", "archetype": "minimal_mechanism", "grand_objective_link": "Advances active objective of fast reasoning.", "mechanism": "M1", "predictions": {"a1": "up", "a2": "up"}},
                {"id": "H2", "name": "A2", "distilled_title": "Alpha Mechanism Two", "basin": "b_alpha", "archetype": "minimal_mechanism", "grand_objective_link": "Advances active objective of fast reasoning.", "mechanism": "M2", "predictions": {"a3": "up", "a4": "down"}},
                {"id": "H3", "name": "B1", "distilled_title": "Beta Evaluation Expose", "basin": "b_beta", "archetype": "evaluation_expose", "grand_objective_link": "Advances active objective of clean evaluation.", "mechanism": "M3", "predictions": {"b1": "up", "b2": "down"}},
                {"id": "H4", "name": "Null", "is_mundane_baseline": True, "mechanism": "M4", "predictions": {"a1": "flat", "a2": "flat", "a3": "flat", "a4": "flat", "b1": "flat", "b2": "flat"}},
            ],
        }
        res_c4 = self._run(mb_same_zero, ["--json"])
        self.assertEqual(res_c4.returncode, 1)
        self.assertIn("share no common test keys", " | ".join(json.loads(res_c4.stdout)["errors"]))

    def test_v510_scientific_taste_simplicity_yet_hard_and_whiteboard_checks(self):
        # 1. Missing whiteboard_explanation / why_hard_despite_simplicity / killer_figure_sketch hard-error on main_spotlight_oral
        miss_t = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del miss_t["hypotheses"][0]["whiteboard_explanation"]
        del miss_t["hypotheses"][0]["why_hard_despite_simplicity"]
        del miss_t["hypotheses"][0]["killer_figure_sketch"]
        miss_t["problem_grounding"]["taste_anchors"] = ["TBD"]
        res_mt = self._run(miss_t, ["--json"])
        self.assertEqual(res_mt.returncode, 1)
        errs_mt = " | ".join(json.loads(res_mt.stdout)["errors"])
        self.assertIn("missing 'whiteboard_explanation'", errs_mt)
        self.assertIn("missing 'why_hard_despite_simplicity'", errs_mt)
        self.assertIn("missing 'killer_figure_sketch'", errs_mt)
        self.assertIn("taste_anchors contains placeholder", errs_mt)

        # 2. On workshop_oral, missing taste fields warn (do not hard-error)
        ws_t = json.loads(json.dumps(miss_t))
        ws_t["target_track"] = "workshop_oral"
        ws_t["workshop_justification"] = "Targeting an explicit workshop oral on minimal agent verification."
        ws_t["problem_grounding"]["taste_anchors"] = ["LoRA: simple rank constraint with clean impact."]
        res_ws = self._run(ws_t, ["--json"])
        self.assertEqual(res_ws.returncode, 0, res_ws.stdout)
        warns_ws = " | ".join(json.loads(res_ws.stdout)["warnings"])
        self.assertIn("missing 'whiteboard_explanation'", warns_ws)
        self.assertIn("missing 'why_hard_despite_simplicity'", warns_ws)
        self.assertIn("missing 'killer_figure_sketch'", warns_ws)

        # 3. Bloated >10w title, >65w whiteboard_explanation, and verbatim copy of why_hard_despite_simplicity warn cleanly!
        bloat = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bloat["hypotheses"][0]["distilled_title"] = "An Execution Guided Iterative Loop For Better Multi Step Code Generation Performance Over Debate"
        long_wb = " ".join(["word"] * 70)
        bloat["hypotheses"][0]["whiteboard_explanation"] = long_wb
        bloat["hypotheses"][0]["why_hard_despite_simplicity"] = long_wb
        res_bl = self._run(bloat, ["--json"])
        self.assertEqual(res_bl.returncode, 0, res_bl.stdout)
        warns_bl = " | ".join(json.loads(res_bl.stdout)["warnings"])
        self.assertIn("distilled_title has 14 words (>10)", warns_bl)
        self.assertIn("whiteboard_explanation has 70 words (>65)", warns_bl)
        self.assertIn("verbatim copies whiteboard_explanation", warns_bl)

    def test_v520_validator_hardening_blackbox_templates_power_taxonomy_and_sota(self):
        # C8: Black-box scan catches white-box ops inside causal_intervention, stage_b_spotlight_plan, and whiteboard_explanation
        bb_deep = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bb_deep["hypotheses"][0]["whiteboard_explanation"] = "We apply activation patching directly to layer 12 hidden states to guide generation."
        bb_deep["stage_b_spotlight_plan"]["key_ablations"] = "Compare LoRA fine-tuning against full weight updates across families."
        res_bbd = self._run(bb_deep, ["--json"])
        self.assertEqual(res_bbd.returncode, 1)
        errs_bbd = " | ".join(json.loads(res_bbd.stdout)["errors"])
        self.assertIn("H1.whiteboard_explanation", errs_bbd)
        self.assertIn("stage_b_spotlight_plan.key_ablations", errs_bbd)

        # H12: Relative-clause negation ("Unlike methods that compute gradients...") PASSES; ", instead patching internal activations" FAILS!
        rel_ok = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        rel_ok["hypotheses"][0]["mechanism"] = "Unlike methods that compute gradients or inspect hidden states, our loop uses deterministic exit codes."
        self.assertEqual(self._run(rel_ok, ["--json"]).returncode, 0)

        rel_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        rel_bad["hypotheses"][0]["mechanism"] = "Without extra tokens, instead patching internal activations during decoding."
        self.assertEqual(self._run(rel_bad, ["--json"]).returncode, 1)

        # C9: Rejects malformed scale_points=[None]*4, TBD extrapolation_error_bound, negative/zero non_inferiority_margin
        sc_mal = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        sc_mal["first_experiment"]["experiment_template"] = "scaling_extrapolation"
        sc_mal["first_experiment"]["scale_points"] = [None, None, None, None]
        sc_mal["first_experiment"]["extrapolation_target"] = "1000M"
        sc_mal["first_experiment"]["extrapolation_error_bound"] = "TBD"
        res_sm = self._run(sc_mal, ["--json"])
        self.assertEqual(res_sm.returncode, 1)
        errs_sm = " | ".join(json.loads(res_sm.stdout)["errors"])
        self.assertIn("scale_points[0]", errs_sm)
        self.assertIn("extrapolation_error_bound", errs_sm)

        pe_mal = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        pe_mal["first_experiment"]["experiment_template"] = "pareto_efficiency_tost"
        pe_mal["first_experiment"]["efficiency_metric"] = "latency_ms"
        pe_mal["first_experiment"]["quality_guardrail_metric"] = "pass@1"
        pe_mal["first_experiment"]["non_inferiority_margin"] = "-0.02"
        self.assertEqual(self._run(pe_mal, ["--json"]).returncode, 1)

        # H4: 70-79.9% power warns "Marginally underpowered (<80%)" (NEVER "<70%"!); seeds mismatch errors
        marg = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        marg["first_experiment"]["power_analysis"] = {"unit": "paired_binary", "sample_size": 215, "baseline_rate": 0.6, "expected_effect": 0.14, "num_treatment_arms": 2}
        rep_mg = json.loads(self._run(marg, ["--json"]).stdout)
        self.assertEqual(rep_mg["errors"], [])
        self.assertTrue(any("Marginally underpowered" in w and "<80%" in w and "<70%" not in w for w in rep_mg["warnings"]))

        # H7, H8, H9: missing user_resources, string deterministic_eval, ft > sources_reviewed, SOTA missing causal control ALL error!
        reg_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        reg_bad["user_resources"] = {}
        reg_bad["first_experiment"]["deterministic_eval"] = "false"
        reg_bad["lit_review_audit"]["full_text_papers_read"] = 99
        reg_bad["first_experiment"]["experiment_template"] = "pareto_efficiency_tost"
        reg_bad["first_experiment"]["efficiency_metric"] = "latency"
        reg_bad["first_experiment"]["quality_guardrail_metric"] = "pass@1"
        reg_bad["first_experiment"]["non_inferiority_margin"] = 0.01
        del reg_bad["first_experiment"]["key_control"]
        del reg_bad["stage_b_spotlight_plan"]
        res_rb = self._run(reg_bad, ["--json"])
        self.assertEqual(res_rb.returncode, 1)
        errs_rb = " | ".join(json.loads(res_rb.stdout)["errors"])
        self.assertIn("user_resources is required", errs_rb)
        self.assertIn("deterministic_eval='false' must be a boolean", errs_rb)
        self.assertIn("exceeds sources_reviewed", errs_rb)
        self.assertIn("sota_task_breakthrough test spec requires a causal control", errs_rb)

        # H10, H11: bug-caused null (>=40% harness_bug) permits strikes=0; count/share mismatch errors; burn >= 60% blocks consensus_refutation_pivot!
        bug_null = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        bug_null["iteration_context"]["parent_basin"] = "evaluation_validity"
        bug_null["iteration_context"]["abandoned_basins"] = []
        bug_null["iteration_context"]["observed_outcome"] = "null_or_negative"
        bug_null["iteration_context"]["consecutive_mechanism_falsifications"] = 0
        bug_null["iteration_context"]["cumulative_budget_burned_pct"] = 15.0
        bug_null["iteration_context"]["failure_trace_taxonomy"] = [
            {"category": "parser_bug", "count": 18, "share_pct": 72.0, "root_cause_type": "harness_bug"},
            {"category": "core_fail", "count": 7, "share_pct": 28.0, "root_cause_type": "core_mechanism_failure"},
        ]
        res_bn = self._run(bug_null, ["--json"])
        self.assertEqual(res_bn.returncode, 0, res_bn.stdout)

        burn60 = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        burn60["iteration_context"]["consensus_refutation_pivot"] = True
        burn60["iteration_context"]["cumulative_budget_burned_pct"] = 62.0
        burn60["iteration_context"]["failure_trace_taxonomy"][0]["share_pct"] = 80.0
        burn60["iteration_context"]["failure_trace_taxonomy"][1]["share_pct"] = 20.0
        burn60["iteration_context"]["failure_trace_taxonomy"][2]["share_pct"] = 0.0
        res_b60 = self._run(burn60, ["--json"])
        self.assertEqual(res_b60.returncode, 1)
        errs_b60 = " | ".join(json.loads(res_b60.stdout)["errors"])
        self.assertIn("cannot override critical budget burn", errs_b60)
        self.assertIn("disagrees with count=", errs_b60)

    def test_v600_theory_audit_tournament_moat_bridge_serendipity_and_audit_json_binding(self):
        # 1. Upgrade 1 (ml-theory-auditor): missing/contradictory/black-box-leaking theory_audit errors on main_spotlight_oral
        no_th = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del no_th["theory_audit"]
        res_nt = self._run(no_th, ["--json"])
        self.assertEqual(res_nt.returncode, 1)
        self.assertIn("theory_audit is required", " | ".join(json.loads(res_nt.stdout)["errors"]))

        bad_th = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_th["theory_audit"]["fresh_subagent_used"] = False
        bad_th["theory_audit"]["verdict"] = "contradictory_kill"
        bad_th["theory_audit"]["toy_model_check"] = "Extracting hidden states from layer 6 shows the gradient vanishes identically."
        res_bt = self._run(bad_th, ["--json"])
        self.assertEqual(res_bt.returncode, 1)
        errs_bt = " | ".join(json.loads(res_bt.stdout)["errors"])
        self.assertIn("theory_audit.fresh_subagent_used must be true", errs_bt)
        self.assertIn("theory_audit.verdict='contradictory_kill' blocks execution", errs_bt)
        self.assertIn("Model-access contradiction (theory_audit.toy_model_check)", errs_bt)

        # 2. Upgrade 2 (Tournament) & Upgrade 3 (Compute-Moat & 5-10% Scale-Transfer Bridge)
        mb_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del mb_bad["problem_grounding"]["compute_moat_rationale"]
        del mb_bad["stage_b_spotlight_plan"]["scale_transfer_bridge"]
        mb_bad["tournament_audit"]["eliminated_finalists_summary"] = ""
        res_mb = self._run(mb_bad, ["--json"])
        self.assertEqual(res_mb.returncode, 1)
        errs_mb = " | ".join(json.loads(res_mb.stdout)["errors"])
        self.assertIn("compute_moat_rationale is missing", errs_mb)
        self.assertIn("scale_transfer_bridge is missing", errs_mb)
        self.assertIn("eliminated_finalists_summary is required", errs_mb)

        # On workshop_oral, missing theory_audit / compute_moat_rationale / scale_transfer_bridge warn instead of error
        ws_v6 = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ws_v6["target_track"] = "workshop_oral"
        ws_v6["workshop_justification"] = "Targeting an explicit workshop oral on verifier loops."
        del ws_v6["theory_audit"]
        del ws_v6["problem_grounding"]["compute_moat_rationale"]
        del ws_v6["stage_b_spotlight_plan"]["scale_transfer_bridge"]
        del ws_v6["tournament_audit"]
        res_ws6 = self._run(ws_v6, ["--json"])
        self.assertEqual(res_ws6.returncode, 0, res_ws6.stdout)
        warns_ws6 = " | ".join(json.loads(res_ws6.stdout)["warnings"])
        self.assertIn("theory_audit is required", warns_ws6)
        self.assertIn("compute_moat_rationale is missing", warns_ws6)
        self.assertIn("scale_transfer_bridge is missing", warns_ws6)

        # 3. Upgrade 5 (anomaly_serendipity_pivot): mutual exclusion with consensus_refutation_pivot, missing fields, and cannot bypass retired parent_basin
        asp_bad = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        asp_bad["iteration_context"]["consensus_refutation_pivot"] = True
        asp_bad["iteration_context"]["anomaly_serendipity_pivot"]["artifact_and_leakage_ruled_out"] = ""
        res_ab = self._run(asp_bad, ["--json"])
        self.assertEqual(res_ab.returncode, 1)
        errs_ab = " | ".join(json.loads(res_ab.stdout)["errors"])
        self.assertIn("cannot set both consensus_refutation_pivot=true and anomaly_serendipity_pivot", errs_ab)
        self.assertIn("artifact_and_leakage_ruled_out is missing", errs_ab)

        asp_stay = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        asp_stay["iteration_context"]["abandoned_basins"] = []
        asp_stay["hypotheses"][0]["basin"] = "agent_coordination"
        res_as = self._run(asp_stay, ["--json"])
        self.assertEqual(res_as.returncode, 1)
        self.assertIn("Cause-typed anti-tunneling", " | ".join(json.loads(res_as.stdout)["errors"]))

        # 4. Upgrade 4 (Programmatic --audit-json ledger binding end-to-end with audit_results_log.py --json!)
        null_log = (
            "condition,seed,pass_at_1,api_cost_usd,status\n"
            "baseline,1,0.62,8.0,ok\nbaseline,2,0.63,8.0,ok\nbaseline,3,0.61,8.0,ok\n"
            "debate,1,0.58,8.5,ok\ndebate,2,0.59,8.5,ok\ndebate,3,0.57,9.0,ok\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            log_p = Path(tmpdir) / "round2.csv"
            aud_p = Path(tmpdir) / "round2_audit.json"
            spec_p = Path(tmpdir) / "next_round.json"
            log_p.write_text(null_log, encoding="utf-8")

            aud_res = subprocess.run(
                [sys.executable, str(AUDITOR), "--input", str(log_p), "--metric", "pass_at_1", "--direction", "higher", "--cost-col", "api_cost_usd", "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(aud_res.returncode, 0, aud_res.stderr)
            aud_obj = json.loads(aud_res.stdout)
            self.assertEqual(aud_obj["iteration_branch"], "NULL_OR_NEGATIVE")
            self.assertEqual(aud_obj["cost_col"], "api_cost_usd")
            self.assertEqual(aud_obj["template"], "paired_benchmark_ab")
            self.assertAlmostEqual(aud_obj["total_cost"], 50.0, places=2)
            aud_p.write_text(aud_res.stdout, encoding="utf-8")

            # Honest NEXT_ROUND_SCHEMA ($150 remaining, 25.0% burn == 50/(150+50)) PASSES!
            honest = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
            spec_p.write_text(json.dumps(honest), encoding="utf-8")
            val_ok = subprocess.run(
                [sys.executable, str(VALIDATOR), "--input", str(spec_p), "--audit-json", str(aud_p), "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(val_ok.returncode, 0, val_ok.stdout)
            self.assertEqual(json.loads(val_ok.stdout)["errors"], [])

            # Lying observed_outcome="strong_support" AND under-reported burn 5.0% (< 25.0% floor) BOTH hard-error!
            lied = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
            lied["iteration_context"]["observed_outcome"] = "strong_support"
            lied["iteration_context"]["cumulative_budget_burned_pct"] = 5.0
            spec_p.write_text(json.dumps(lied), encoding="utf-8")
            val_lie = subprocess.run(
                [sys.executable, str(VALIDATOR), "--input", str(spec_p), "--audit-json", str(aud_p), "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(val_lie.returncode, 1)
            errs_lie = " | ".join(json.loads(val_lie.stdout)["errors"])
            self.assertIn("Audit-JSON branch mismatch", errs_lie)
            self.assertIn("Audit-JSON burn mismatch", errs_lie)

            # Blocked audit JSON hard-blocks Round k+1!
            blk_p = Path(tmpdir) / "blocked_audit.json"
            blk_p.write_text(json.dumps({"errors": ["Budget overrun"], "iteration_branch": "BLOCKED_AUDIT_ERRORS"}), encoding="utf-8")
            spec_p.write_text(json.dumps(honest), encoding="utf-8")
            val_blk = subprocess.run(
                [sys.executable, str(VALIDATOR), "--input", str(spec_p), "--audit-json", str(blk_p), "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(val_blk.returncode, 1)
            self.assertIn("Audit-JSON block", " | ".join(json.loads(val_blk.stdout)["errors"]))

    def test_v610_taste_curator_and_calibration_audit(self):
        # 1. Invalid taste_calibration_audit catches fresh_subagent_used=False, exemplars_analyzed < 2, placeholder key_taste_pattern
        bad_tc = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_tc["taste_calibration_audit"] = {
            "fresh_subagent_used": False,
            "exemplars_analyzed": 1,
            "anti_taste_foils_checked": "yes",
            "key_taste_pattern": "TBD",
        }
        res_btc = self._run(bad_tc, ["--json"])
        self.assertEqual(res_btc.returncode, 1)
        errs_btc = " | ".join(json.loads(res_btc.stdout)["errors"])
        self.assertIn("taste_calibration_audit.fresh_subagent_used must be true", errs_btc)
        self.assertIn("exemplars_analyzed=1", errs_btc)
        self.assertIn("anti_taste_foils_checked='yes'", errs_btc)
        self.assertIn("key_taste_pattern contains placeholder", errs_btc)

        # 2. Fewer than 2 taste_anchors on broad_discovery main_spotlight_oral warns to run ml-taste-curator
        thin_ta = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        thin_ta["problem_grounding"]["taste_anchors"] = ["Chinchilla: isoFLOP parity."]
        res_tta = self._run(thin_ta, ["--json"])
        self.assertEqual(res_tta.returncode, 0, res_tta.stdout)
        self.assertTrue(any("run ml-taste-curator" in w for w in json.loads(res_tta.stdout)["warnings"]))

        # 3. Verify ml-taste-curator.md has both Section A (case studies) and Section B (citation-free blinded taste laws)
        tc_md = (ROOT / "agents" / "ml-taste-curator.md").read_text(encoding="utf-8")
        self.assertIn("IN_DOMAIN_SPOTLIGHT_AUTOPSY", tc_md)
        self.assertIn("COMPUTE_MOAT_EXEMPLAR_STUDY", tc_md)
        self.assertIn("STANDALONE_TASTE_COACH", tc_md)
        self.assertIn("Section B — Citation-Free Distilled Taste Principles", tc_md)
        self.assertIn("STRICT ZERO-LEAK RULE", tc_md)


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

    def test_exact_welch_unrounded_small_scale_holm_across_crashed_arms_and_zero_variance(self):
        # 1. Small-scale (1e-6) true win MUST NOT round se_diff to 0.0 and falsely claim zero variance!
        tiny_csv = (
            "condition,seed,loss,status\n"
            "baseline,1,0.0000050,ok\nbaseline,2,0.0000051,ok\nbaseline,3,0.0000049,ok\n"
            "treat,1,0.0000010,ok\ntreat,2,0.0000011,ok\ntreat,3,0.0000009,ok\n"
        )
        res_tiny = self._run_file(tiny_csv, ".csv", ["--metric", "loss", "--direction", "lower", "--json"])
        self.assertEqual(res_tiny.returncode, 0, res_tiny.stdout)
        rep_tiny = json.loads(res_tiny.stdout)
        self.assertEqual(rep_tiny["iteration_branch"], "STRONG_SUPPORT")
        self.assertGreater(rep_tiny["se_diff"], 0.0)

        # 2. Multi-arm Holm-Bonferroni counts ALL attempted arms (including 100%-crashed arms!)
        # arm1 has raw p ~ 0.025 (<0.05), but with 3 attempted arms (arm2 crashed, arm3 n=1), p_adj_holm ~ 0.075 >= 0.05!
        holm_csv = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.62,ok\nbaseline,3,0.58,ok\n"
            "arm1,1,0.655,ok\narm1,2,0.675,ok\narm1,3,0.635,ok\n"
            "arm2,1,0.00,crash\narm2,2,0.00,crash\narm2,3,0.00,crash\n"
            "arm3,1,0.61,ok\n"
        )
        res_h = self._run_file(holm_csv, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res_h.returncode, 0, res_h.stdout)
        rep_h = json.loads(res_h.stdout)
        self.assertLess(rep_h["p_value"], 0.05)
        self.assertGreaterEqual(rep_h["p_adj_holm"], 0.05)
        self.assertEqual(rep_h["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertEqual(rep_h["summary"]["arm2"]["n"], 0)
        self.assertEqual(rep_h["summary"]["arm2"]["completion_rate"], 0.0)

        # 3. Zero variance without --deterministic-eval -> INCONCLUSIVE_LOW_POWER
        zero_var = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.600,ok\nbaseline,2,0.600,ok\nbaseline,3,0.600,ok\n"
            "treat,1,0.601,ok\ntreat,2,0.601,ok\ntreat,3,0.601,ok\n"
        )
        rep_zv = json.loads(self._run_file(zero_var, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"]).stdout)
        self.assertEqual(rep_zv["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

    def test_survivorship_precedence_over_subgroups_tost_equivalence_and_controls(self):
        # 1. 50% survivorship bias MUST NOT be masked as PARTIAL_OR_REGIME_SPECIFIC!
        surv_sg = (
            "condition,domain,seed,pass_at_1,status\n"
            "baseline,coding,1,0.50,ok\nbaseline,coding,2,0.51,ok\nbaseline,coding,3,0.49,ok\n"
            "baseline,math,1,0.50,ok\nbaseline,math,2,0.51,ok\nbaseline,math,3,0.49,ok\n"
            "agent,coding,1,0.85,ok\nagent,coding,2,0.86,ok\nagent,coding,3,0.84,ok\n"
            "agent,coding,4,0.00,timeout\nagent,coding,5,0.00,timeout\nagent,coding,6,0.00,timeout\n"
            "agent,math,1,0.45,ok\nagent,math,2,0.46,ok\nagent,math,3,0.44,ok\n"
        )
        rep_surv_sg = json.loads(
            self._run_file(surv_sg, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--subgroup-col", "domain", "--json"]).stdout
        )
        self.assertEqual(rep_surv_sg["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertTrue(any("Survivorship bias" in w for w in rep_surv_sg["warnings"]))

        # 2. Clean subgroup heterogeneity (0% crashes) with Holm-adjusted subgroup wins -> PARTIAL_OR_REGIME_SPECIFIC
        clean_sg = (
            "condition,domain,seed,pass_at_1,status\n"
            "baseline,coding,1,0.50,ok\nbaseline,coding,2,0.51,ok\nbaseline,coding,3,0.49,ok\n"
            "baseline,math,1,0.50,ok\nbaseline,math,2,0.51,ok\nbaseline,math,3,0.49,ok\n"
            "agent,coding,1,0.85,ok\nagent,coding,2,0.86,ok\nagent,coding,3,0.84,ok\n"
            "agent,math,1,0.45,ok\nagent,math,2,0.46,ok\nagent,math,3,0.44,ok\n"
        )
        rep_sg = json.loads(
            self._run_file(clean_sg, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--subgroup-col", "domain", "--json"]).stdout
        )
        self.assertEqual(rep_sg["iteration_branch"], "PARTIAL_OR_REGIME_SPECIFIC")
        self.assertTrue(rep_sg["subgroup_summary"]["coding"]["significant_win"])
        self.assertIsNotNone(rep_sg["subgroup_summary"]["coding"]["p_adj_holm"])

        # 3. TOST equivalence with --expected-outcome equivalence -> STRONG_SUPPORT_EQUIVALENCE
        tost_csv = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.620,ok\nbaseline,2,0.622,ok\nbaseline,3,0.618,ok\n"
            "debate,1,0.621,ok\ndebate,2,0.619,ok\ndebate,3,0.620,ok\n"
        )
        rep_tost = json.loads(
            self._run_file(
                tost_csv, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--equivalence-margin", "0.02", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertTrue(rep_tost["tost_equivalent"])
        self.assertEqual(rep_tost["iteration_branch"], "STRONG_SUPPORT_EQUIVALENCE")

        # 4. Missing/typo'd --control-labels MUST error; underpowered n=1 control MUST NOT return STRONG_SUPPORT!
        ctrl_n1 = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.61,ok\nbaseline,3,0.59,ok\n"
            "dummy_control,1,0.799,ok\n"
            "agent,1,0.80,ok\nagent,2,0.81,ok\nagent,3,0.79,ok\n"
        )
        rep_c1 = json.loads(
            self._run_file(ctrl_n1, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--control-labels", "dummy_control", "--json"]).stdout
        )
        self.assertEqual(rep_c1["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        res_typo = self._run_file(ctrl_n1, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--control-labels", "dummy-typo", "--json"])
        self.assertEqual(res_typo.returncode, 1)
        self.assertIn("zero active runs", " | ".join(json.loads(res_typo.stdout)["errors"]))

    def test_guardrail_crash_isolation_json_edge_cases_and_truncated_csv(self):
        # 1. Crashed rows with latency=0.0 under --fail-value MUST NOT pollute guardrail mean!
        gr_csv = (
            "condition,seed,pass_at_1,latency_s,api_cost_usd,status\n"
            "baseline,1,0.60,2.0,1.0,ok\nbaseline,2,0.61,2.0,1.0,ok\nbaseline,3,0.59,2.0,1.0,ok\n"
            "agent,1,0.90,4.0,1.0,ok\nagent,2,0.91,4.0,1.0,ok\nagent,3,0.89,4.0,1.0,ok\n"
            "agent,4,0.00,0.0,1.0,timeout\n"
        )
        rep_gr = json.loads(
            self._run_file(
                gr_csv, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--guardrail-col", "latency_s", "--guardrail-direction", "lower", "--guardrail-max-regression", "10", "--fail-value", "0.0", "--json"],
            ).stdout
        )
        self.assertAlmostEqual(rep_gr["guardrail_means"]["agent"], 4.0, places=3)
        self.assertTrue(rep_gr["summary"]["agent"]["guardrail_regressed"])

        # 2. JSON with subgroup=0 (falsy int), explicit --baseline-label beating is_baseline, and control-only HOLD_NO_TREATMENT
        js_rows = [
            {"condition": "old_base", "is_baseline": True, "tier": 0, "score": 0.40},
            {"condition": "old_base", "is_baseline": True, "tier": 0, "score": 0.41},
            {"condition": "old_base", "is_baseline": True, "tier": 0, "score": 0.39},
            {"condition": "strong_base", "is_baseline": False, "tier": 0, "score": 0.78},
            {"condition": "strong_base", "is_baseline": False, "tier": 0, "score": 0.79},
            {"condition": "strong_base", "is_baseline": False, "tier": 0, "score": 0.77},
            {"condition": "dummy", "is_baseline": False, "tier": 0, "score": 0.78},
        ]
        rep_js = json.loads(
            self._run_file(
                json.dumps(js_rows), ".json",
                ["--metric", "score", "--direction", "higher", "--baseline-label", "strong_base", "--control-labels", "dummy", "--subgroup-col", "tier", "--json"],
            ).stdout
        )
        self.assertAlmostEqual(rep_js["baseline_mean"], 0.78, places=2)
        self.assertEqual(rep_js["best_condition"], "old_base")  # old_base becomes non-baseline when strong_base explicit

        ctrl_only = [r for r in js_rows if r["condition"] != "old_base"]
        rep_co = json.loads(
            self._run_file(
                json.dumps(ctrl_only), ".json",
                ["--metric", "score", "--direction", "higher", "--baseline-label", "strong_base", "--control-labels", "dummy", "--json"],
            ).stdout
        )
        self.assertEqual(rep_co["iteration_branch"], "HOLD_NO_TREATMENT")

        # 3. Truncated CSV row MUST fail cleanly with exit 2 (not silently default status='ok')
        trunc_csv = "condition,seed,accuracy,status\nbaseline,1,0.60,ok\nagent,1,0.80\n"
        res_tr = self._run_file(trunc_csv, ".csv", ["--metric", "accuracy", "--direction", "higher"])
        self.assertEqual(res_tr.returncode, 2)
        self.assertIn("truncated row", res_tr.stderr)

        # 4. --min-effect, --cost-budget overrun, and --deterministic-eval paired CI enforcement
        det_tsv = "condition\tseed\tpass_at_1\tapi_cost_usd\tstatus\nbaseline\t1\t0.60\t10.0\tok\nagent\t1\t0.63\t10.5\tok\n"
        rep_min = json.loads(
            self._run_file(
                det_tsv, ".tsv",
                ["--metric", "pass_at_1", "--direction", "higher", "--deterministic-eval", "--paired-ci-lower", "0.01", "--min-effect", "0.05", "--cost-col", "api_cost_usd", "--cost-budget", "15", "--json"],
            ).stdout
        )
        self.assertEqual(rep_min["iteration_branch"], "BLOCKED_AUDIT_ERRORS")
        self.assertTrue(any("Budget overrun" in e for e in rep_min["errors"]))
        self.assertTrue(any("below pre-registered --min-effect" in w for w in rep_min["warnings"]))

        # Without --paired-ci-lower or --item-col, --deterministic-eval MUST NOT certify STRONG_SUPPORT
        rep_det_noci = json.loads(
            self._run_file(
                det_tsv, ".tsv",
                ["--metric", "pass_at_1", "--direction", "higher", "--deterministic-eval", "--min-effect", "0.02", "--cost-col", "api_cost_usd", "--cost-budget", "25", "--json"],
            ).stdout
        )
        self.assertEqual(rep_det_noci["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        rep_det_ok = json.loads(
            self._run_file(
                det_tsv, ".tsv",
                ["--metric", "pass_at_1", "--direction", "higher", "--deterministic-eval", "--paired-ci-lower", "0.01", "--min-effect", "0.02", "--cost-col", "api_cost_usd", "--cost-budget", "25", "--json"],
            ).stdout
        )
        self.assertEqual(rep_det_ok["iteration_branch"], "STRONG_SUPPORT")

    def test_v311_results_auditor_statistical_and_integrity_fixes(self):
        # 1. Equivalence + --control-labels succeeds; decisively falsified equivalence returns NULL_OR_NEGATIVE; non_superiority passes worse refutation
        eq_ctrl = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.620,ok\nbaseline,2,0.622,ok\nbaseline,3,0.618,ok\n"
            "dummy,1,0.620,ok\ndummy,2,0.621,ok\ndummy,3,0.619,ok\n"
            "debate,1,0.621,ok\ndebate,2,0.619,ok\ndebate,3,0.620,ok\n"
        )
        rep_eqc = json.loads(
            self._run_file(
                eq_ctrl, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--control-labels", "dummy", "--equivalence-margin", "0.02", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_eqc["iteration_branch"], "STRONG_SUPPORT_EQUIVALENCE")

        eq_fals = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.61,ok\nbaseline,3,0.59,ok\n"
            "treat,1,0.90,ok\ntreat,2,0.91,ok\ntreat,3,0.89,ok\n"
        )
        rep_eqf = json.loads(
            self._run_file(
                eq_fals, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--equivalence-margin", "0.02", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_eqf["iteration_branch"], "NULL_OR_NEGATIVE")

        ns_csv = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.62,ok\nbaseline,2,0.63,ok\nbaseline,3,0.61,ok\n"
            "debate,1,0.52,ok\ndebate,2,0.53,ok\ndebate,3,0.51,ok\n"
        )
        rep_ns = json.loads(
            self._run_file(
                ns_csv, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--equivalence-margin", "0.03", "--expected-outcome", "non_superiority", "--json"],
            ).stdout
        )
        self.assertEqual(rep_ns["iteration_branch"], "STRONG_SUPPORT_EQUIVALENCE")

        # 2. Gelman & Stern fix: global STRONG_SUPPORT with 1 strongly positive + 1 mildly positive subgroup stays STRONG_SUPPORT
        gs_csv = (
            "condition,domain,seed,score,status\n"
            "baseline,d1,1,0.50,ok\nbaseline,d1,2,0.51,ok\nbaseline,d1,3,0.49,ok\n"
            "baseline,d2,1,0.50,ok\nbaseline,d2,2,0.53,ok\nbaseline,d2,3,0.47,ok\n"
            "treat,d1,1,0.70,ok\ntreat,d1,2,0.71,ok\ntreat,d1,3,0.69,ok\n"
            "treat,d2,1,0.56,ok\ntreat,d2,2,0.59,ok\ntreat,d2,3,0.53,ok\n"
        )
        rep_gs = json.loads(self._run_file(gs_csv, ".csv", ["--metric", "score", "--direction", "higher", "--subgroup-col", "domain", "--json"]).stdout)
        self.assertEqual(rep_gs["iteration_branch"], "STRONG_SUPPORT")

        # 3. Spend parity NOT evaded by $0 discard rows, AND guardrail/cost takes precedence over PARTIAL_OR_REGIME_SPECIFIC
        dilute_csv = (
            "condition,domain,seed,pass_at_1,api_cost_usd,status\n"
            "baseline,coding,1,0.50,1.0,ok\nbaseline,coding,2,0.51,1.0,ok\nbaseline,coding,3,0.49,1.0,ok\n"
            "baseline,math,1,0.50,1.0,ok\nbaseline,math,2,0.51,1.0,ok\nbaseline,math,3,0.49,1.0,ok\n"
            "agent,coding,1,0.85,2.0,ok\nagent,coding,2,0.86,2.0,ok\nagent,coding,3,0.84,2.0,ok\n"
            "agent,math,1,0.45,2.0,ok\nagent,math,2,0.46,2.0,ok\nagent,math,3,0.44,2.0,ok\n"
            "agent,math,4,0.00,0.0,discard\nagent,math,5,0.00,0.0,discard\nagent,math,6,0.00,0.0,discard\n"
            "agent,math,7,0.00,0.0,discard\nagent,math,8,0.00,0.0,discard\nagent,math,9,0.00,0.0,discard\n"
        )
        rep_dil = json.loads(
            self._run_file(
                dilute_csv, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--subgroup-col", "domain", "--cost-col", "api_cost_usd", "--json"],
            ).stdout
        )
        self.assertEqual(rep_dil["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        # 4. --fail-value 0.0 on lower-is-better loss MUST hard-error; explicit --status-col typo hard-errors; log_bpb negative passes
        fv_bad = "condition,seed,loss,status\nbaseline,1,1.50,ok\nbaseline,2,1.51,ok\nbaseline,3,1.49,ok\ntreat,1,0.0,crash\ntreat,2,0.0,crash\ntreat,3,0.0,crash\n"
        res_fvb = self._run_file(fv_bad, ".csv", ["--metric", "loss", "--direction", "lower", "--fail-value", "0.0", "--json"])
        self.assertEqual(res_fvb.returncode, 1)
        self.assertIn("Invalid --fail-value=0.0", " | ".join(json.loads(res_fvb.stdout)["errors"]))

        res_st_typo = self._run_file(fv_bad, ".csv", ["--metric", "loss", "--direction", "lower", "--status-col", "run_stat", "--json"])
        self.assertEqual(res_st_typo.returncode, 1)
        self.assertIn("Explicit --status-col 'run_stat' not found", " | ".join(json.loads(res_st_typo.stdout)["errors"]))

        log_bpb_csv = "condition,seed,log_bpb,status\nbaseline,1,-0.10,ok\nbaseline,2,-0.11,ok\nbaseline,3,-0.09,ok\ntreat,1,-0.30,ok\ntreat,2,-0.31,ok\ntreat,3,-0.29,ok\n"
        rep_lb = json.loads(self._run_file(log_bpb_csv, ".csv", ["--metric", "log_bpb", "--direction", "lower", "--json"]).stdout)
        self.assertEqual(rep_lb["iteration_branch"], "STRONG_SUPPORT")

        # 5. --item-col paired bootstrap CI certifies deterministic eval & --target-arm selects specific arm (with Bonferroni!)
        paired_rows = []
        for i in range(1, 21):
            paired_rows.append({"condition": "baseline", "item_id": f"q{i}", "score": 0.0 if i <= 12 else 1.0, "status": "ok"})
            paired_rows.append({"condition": "arm_a", "item_id": f"q{i}", "score": 1.0 if i <= 18 else 0.0, "status": "ok"})
            paired_rows.append({"condition": "arm_b", "item_id": f"q{i}", "score": 0.0 if i <= 12 else 1.0, "status": "ok"})
        rep_pb = json.loads(
            self._run_file(
                json.dumps(paired_rows), ".json",
                ["--metric", "score", "--direction", "higher", "--deterministic-eval", "--item-col", "item_id", "--target-arm", "arm_a", "--json"],
            ).stdout
        )
        self.assertEqual(rep_pb["best_condition"], "arm_a")
        self.assertIsNotNone(rep_pb["paired_ci_95"])
        self.assertGreater(rep_pb["paired_ci_95"][0], 0.0)
        self.assertEqual(rep_pb["iteration_branch"], "STRONG_SUPPORT")

    def test_v316_results_auditor_stats_and_parity_fixes(self):
        # 1. Borderline TOST (delta > margin but noisy, p_out >= 0.05) MUST return INCONCLUSIVE_LOW_POWER (NOT NULL_OR_NEGATIVE!)
        tost_border = (
            "condition,seed,score,status\n"
            "baseline,1,0.50,ok\nbaseline,2,0.58,ok\nbaseline,3,0.42,ok\n"
            "treat,1,0.53,ok\ntreat,2,0.61,ok\ntreat,3,0.45,ok\n"
        )
        rep_tb = json.loads(
            self._run_file(
                tost_border, ".csv",
                ["--metric", "score", "--direction", "higher", "--equivalence-margin", "0.02", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_tb["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        # 2. --deterministic-eval --item-col --expected-outcome equivalence uses paired bootstrap CI
        eq_items = []
        for i in range(1, 25):
            eq_items.append({"condition": "baseline", "item_id": f"i{i}", "score": 0.50 + 0.001 * (i % 2), "status": "ok"})
            eq_items.append({"condition": "treat", "item_id": f"i{i}", "score": 0.50 + 0.001 * ((i + 1) % 2), "status": "ok"})
        rep_det_eq = json.loads(
            self._run_file(
                json.dumps(eq_items), ".json",
                ["--metric", "score", "--direction", "higher", "--deterministic-eval", "--item-col", "item_id", "--equivalence-margin", "0.02", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_det_eq["iteration_branch"], "STRONG_SUPPORT_EQUIVALENCE")
        self.assertTrue(rep_det_eq["tost_equivalent"])

        # 3. $0-cost crashes + --fail-value CANNOT dilute spend parity, and warning reports true violating ratio (~2.00x)
        crash_cost = (
            "condition,seed,score,api_cost_usd,status\n"
            "baseline,1,0.50,1.0,ok\nbaseline,2,0.51,1.0,ok\nbaseline,3,0.49,1.0,ok\n"
            "agent,1,0.80,2.0,ok\nagent,2,0.81,2.0,ok\nagent,3,0.79,2.0,ok\n"
            "agent,4,0.00,0.0,crash\nagent,5,0.00,0.0,crash\nagent,6,0.00,0.0,crash\n"
        )
        rep_cc = json.loads(
            self._run_file(
                crash_cost, ".csv",
                ["--metric", "score", "--direction", "higher", "--cost-col", "api_cost_usd", "--fail-value", "0.0", "--json"],
            ).stdout
        )
        self.assertEqual(rep_cc["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")
        self.assertTrue(any("(2.00x;" in w for w in rep_cc["warnings"]))

        # 4. Missing baseline guardrail/cost flags incomplete coverage
        miss_base = (
            "condition,seed,score,lat,api_cost_usd,status\n"
            "baseline,1,0.50,,1.0,ok\nbaseline,2,0.51,1.0,,ok\nbaseline,3,0.49,1.0,1.0,ok\n"
            "agent,1,0.80,1.0,1.0,ok\nagent,2,0.81,1.0,1.0,ok\nagent,3,0.79,1.0,1.0,ok\n"
        )
        rep_mb = json.loads(
            self._run_file(
                miss_base, ".csv",
                ["--metric", "score", "--direction", "higher", "--guardrail-col", "lat", "--guardrail-direction", "lower", "--cost-col", "api_cost_usd", "--json"],
            ).stdout
        )
        self.assertTrue(rep_mb["summary"]["agent"]["guardrail_regressed"])
        self.assertTrue(rep_mb["summary"]["agent"]["cost_parity_violated"])
        self.assertTrue(any("Incomplete/missing guardrail" in w for w in rep_mb["warnings"]))
        self.assertTrue(any("Incomplete/missing cost" in w for w in rep_mb["warnings"]))
        self.assertEqual(rep_mb["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        # 5. --deterministic-eval + --control-labels uses paired bootstrap CI (blocks fake +0.0001 win over control!)
        det_ctrl_noci = (
            "condition,seed,score,status\n"
            "baseline,1,0.50,ok\ndummy,1,0.7999,ok\nagent,1,0.8000,ok\n"
        )
        rep_dcn = json.loads(
            self._run_file(
                det_ctrl_noci, ".csv",
                ["--metric", "score", "--direction", "higher", "--deterministic-eval", "--paired-ci-lower", "0.10", "--control-labels", "dummy", "--json"],
            ).stdout
        )
        self.assertEqual(rep_dcn["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        # 6. Multi-arm equivalence without --target-arm checks worst-case arm (catches collapsed arm2!)
        multi_eq = (
            "condition,seed,score,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.61,ok\nbaseline,3,0.59,ok\n"
            "arm_eq,1,0.60,ok\narm_eq,2,0.61,ok\narm_eq,3,0.59,ok\n"
            "arm_far,1,0.90,ok\narm_far,2,0.91,ok\narm_far,3,0.89,ok\n"
        )
        rep_meq = json.loads(
            self._run_file(
                multi_eq, ".csv",
                ["--metric", "score", "--direction", "higher", "--equivalence-margin", "0.02", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_meq["best_condition"], "arm_far")
        self.assertEqual(rep_meq["iteration_branch"], "NULL_OR_NEGATIVE")

        # 7. --target-arm on 100%-crashed arm returns INCONCLUSIVE_LOW_POWER (NOT HOLD_NO_TREATMENT)
        crashed_target = (
            "condition,seed,score,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.61,ok\nbaseline,3,0.59,ok\n"
            "broken,1,0.0,crash\nbroken,2,0.0,crash\nbroken,3,0.0,crash\n"
        )
        rep_ct = json.loads(
            self._run_file(
                crashed_target, ".csv",
                ["--metric", "score", "--direction", "higher", "--target-arm", "broken", "--json"],
            ).stdout
        )
        self.assertEqual(rep_ct["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        # 8. n=2 underpowered control with delta > 0 returns INCONCLUSIVE_LOW_POWER (NOT NULL_OR_NEGATIVE)
        underpow_ctrl = (
            "condition,seed,score,status\n"
            "baseline,1,0.50,ok\nbaseline,2,0.51,ok\nbaseline,3,0.49,ok\n"
            "dummy,1,0.50,ok\ndummy,2,0.62,ok\n"
            "agent,1,0.72,ok\nagent,2,0.74,ok\nagent,3,0.70,ok\n"
        )
        rep_upc = json.loads(
            self._run_file(
                underpow_ctrl, ".csv",
                ["--metric", "score", "--direction", "higher", "--control-labels", "dummy", "--json"],
            ).stdout
        )
        self.assertEqual(rep_upc["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        # 9. n=2 paired items rejected (<5 items), and global --paired-ci-lower does NOT bleed into n=1 deterministic subgroups
        tiny_items = [
            {"condition": "baseline", "item_id": "q1", "score": 0.0, "status": "ok"},
            {"condition": "baseline", "item_id": "q2", "score": 0.0, "status": "ok"},
            {"condition": "agent", "item_id": "q1", "score": 1.0, "status": "ok"},
            {"condition": "agent", "item_id": "q2", "score": 1.0, "status": "ok"},
        ]
        rep_ti = json.loads(
            self._run_file(
                json.dumps(tiny_items), ".json",
                ["--metric", "score", "--direction", "higher", "--deterministic-eval", "--item-col", "item_id", "--json"],
            ).stdout
        )
        self.assertEqual(rep_ti["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertIsNone(rep_ti["paired_ci_95"])

        det_sg = (
            "condition,domain,seed,score,status\n"
            "baseline,d1,1,0.50,ok\nbaseline,d2,1,0.50,ok\n"
            "agent,d1,1,0.90,ok\nagent,d2,1,0.40,ok\n"
        )
        rep_dsg = json.loads(
            self._run_file(
                det_sg, ".csv",
                ["--metric", "score", "--direction", "higher", "--deterministic-eval", "--paired-ci-lower", "0.05", "--subgroup-col", "domain", "--json"],
            ).stdout
        )
        self.assertFalse(rep_dsg["subgroup_summary"]["d1"]["significant_win"])
        self.assertNotEqual(rep_dsg["iteration_branch"], "PARTIAL_OR_REGIME_SPECIFIC")

    def test_v410_results_auditor_crash_subgroup_and_paired_ci_fixes(self):
        # 1. C1: --subgroup-col + --item-col + --deterministic-eval executes cleanly (no NameError!),
        #    honors crashed/discarded rows & "unspecified" bucket, and NEVER lets unpaired Welch override paired bootstrap!
        sg_items = []
        for i in range(1, 21):
            sg_items.append({"condition": "baseline", "domain": "coding", "item_id": f"c{i}", "score": 0.0 if i <= 12 else 1.0, "status": "ok"})
            sg_items.append({"condition": "agent", "domain": "coding", "item_id": f"c{i}", "score": 1.0 if i <= 18 else 0.0, "status": "ok"})
            sg_items.append({"condition": "baseline", "domain": "math", "item_id": f"m{i}", "score": 0.5, "status": "ok"})
            sg_items.append({"condition": "agent", "domain": "math", "item_id": f"m{i}", "score": 0.5, "status": "ok"})
        # Add discarded row with fake score=100 in math (must be excluded!) + missing-domain row -> "unspecified"
        sg_items.append({"condition": "agent", "domain": "math", "item_id": "m1", "score": 100.0, "status": "discard"})
        sg_items.append({"condition": "baseline", "domain": "", "item_id": "u1", "score": 0.5, "status": "ok"})
        sg_items.append({"condition": "agent", "domain": "", "item_id": "u1", "score": 0.5, "status": "ok"})
        res_c1 = self._run_file(
            json.dumps(sg_items), ".json",
            ["--metric", "score", "--direction", "higher", "--subgroup-col", "domain", "--item-col", "item_id", "--deterministic-eval", "--json"],
        )
        self.assertEqual(res_c1.returncode, 0, res_c1.stderr)
        rep_c1 = json.loads(res_c1.stdout)
        self.assertIn("coding", rep_c1["subgroup_summary"])
        self.assertIn("unspecified", rep_c1["subgroup_summary"])
        self.assertTrue(rep_c1["subgroup_summary"]["coding"]["significant_win"])
        self.assertFalse(rep_c1["subgroup_summary"]["math"]["significant_win"])

        # Non-JSON CLI stdout prints Paired Bootstrap CI with exact alpha% (L3)
        res_cli = self._run_file(
            json.dumps(sg_items), ".json",
            ["--metric", "score", "--direction", "higher", "--item-col", "item_id", "--deterministic-eval"],
        )
        self.assertEqual(res_cli.returncode, 0, res_cli.stderr)
        self.assertIn("Paired Bootstrap 95.0% CI", res_cli.stdout)

        # 2. C2: 100%-crashed baseline OR 100%-crashed control with --fail-value 0.0 MUST trigger survivorship_risk (NOT STRONG_SUPPORT!)
        crashed_base = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.0,timeout\nbaseline,2,0.0,timeout\nbaseline,3,0.0,timeout\n"
            "agent,1,0.80,ok\nagent,2,0.81,ok\nagent,3,0.79,ok\n"
        )
        rep_cb = json.loads(
            self._run_file(crashed_base, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--fail-value", "0.0", "--json"]).stdout
        )
        self.assertEqual(rep_cb["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertTrue(any("100% crash rate on baseline" in w for w in rep_cb["warnings"]))

        crashed_ctrl = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.50,ok\nbaseline,2,0.51,ok\nbaseline,3,0.49,ok\n"
            "dummy_ctrl,1,0.0,crash\ndummy_ctrl,2,0.0,crash\ndummy_ctrl,3,0.0,crash\n"
            "agent,1,0.80,ok\nagent,2,0.81,ok\nagent,3,0.79,ok\n"
        )
        rep_cc = json.loads(
            self._run_file(
                crashed_ctrl, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--control-labels", "dummy_ctrl", "--fail-value", "0.0", "--json"],
            ).stdout
        )
        self.assertEqual(rep_cc["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertTrue(any("100% crash rate on negative control 'dummy_ctrl'" in w for w in rep_cc["warnings"]))

        # 3. H9: --target-arm still applies Bonferroni across m_treatments >= 2; unpaired mismatch warns; stochastic --item-col enforces paired CI > 0
        border_rows = []
        for i in range(1, 21):
            border_rows.append({"condition": "baseline", "item_id": f"q{i}", "score": 0.0 if i <= 12 else 1.0, "status": "ok"})
            border_rows.append({"condition": "arm_a", "item_id": f"q{i}", "score": 1.0 if i <= 16 else 0.0, "status": "ok"})
            border_rows.append({"condition": "arm_b", "item_id": f"q{i}", "score": 0.0 if i <= 12 else 1.0, "status": "ok"})
        rep_bonf = json.loads(
            self._run_file(
                json.dumps(border_rows), ".json",
                ["--metric", "score", "--direction", "higher", "--deterministic-eval", "--item-col", "item_id", "--target-arm", "arm_a", "--json"],
            ).stdout
        )
        self.assertLessEqual(rep_bonf["paired_ci_95"][0], 0.0)
        self.assertEqual(rep_bonf["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        stoch_paired = []
        for i in range(1, 11):
            stoch_paired.append({"condition": "baseline", "item_id": f"q{i}", "score": 0.50, "status": "ok"})
            stoch_paired.append({"condition": "agent", "item_id": f"q{i}", "score": 0.52 if i <= 6 else 0.49, "status": "ok"})
        for i in range(11, 21):
            stoch_paired.append({"condition": "baseline", "item_id": f"b_only_{i}", "score": 0.10, "status": "ok"})
            stoch_paired.append({"condition": "agent", "item_id": f"a_only_{i}", "score": 0.90, "status": "ok"})
        rep_sp = json.loads(
            self._run_file(
                json.dumps(stoch_paired), ".json",
                ["--metric", "score", "--direction", "higher", "--item-col", "item_id", "--json"],
            ).stdout
        )
        self.assertTrue(any("only 10/20 items overlap" in w for w in rep_sp["warnings"]))
        self.assertEqual(rep_sp["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        # 4. M7: Missing cost on crashed rows triggers cost_parity_violated (GUARDRAIL_OR_COST_REGRESSION)
        miss_err_cost = (
            "condition,seed,pass_at_1,api_cost_usd,status\n"
            "baseline,1,0.50,1.0,ok\nbaseline,2,0.51,1.0,ok\nbaseline,3,0.49,1.0,ok\n"
            "agent,1,0.85,1.0,ok\nagent,2,0.86,1.0,ok\nagent,3,0.84,1.0,ok\n"
            "agent,4,0.00,,crash\n"
        )
        rep_mec = json.loads(
            self._run_file(
                miss_err_cost, ".csv",
                ["--metric", "pass_at_1", "--direction", "higher", "--cost-col", "api_cost_usd", "--fail-value", "0.0", "--json"],
            ).stdout
        )
        self.assertTrue(rep_mec["summary"]["agent"]["cost_parity_violated"])
        self.assertEqual(rep_mec["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        # 5. M8: Global equivalence masked by opposite-sign subgroup divergence -> PARTIAL_OR_REGIME_SPECIFIC!
        sg_cancel_rows = []
        for s in range(1, 11):
            jit = 0.002 * ((s % 3) - 1)
            sg_cancel_rows.append({"condition": "baseline", "domain": "d1", "seed": s, "score": 0.50 + jit, "status": "ok"})
            sg_cancel_rows.append({"condition": "baseline", "domain": "d2", "seed": s, "score": 0.50 + jit, "status": "ok"})
            sg_cancel_rows.append({"condition": "agent", "domain": "d1", "seed": s, "score": 0.60 + jit, "status": "ok"})
            sg_cancel_rows.append({"condition": "agent", "domain": "d2", "seed": s, "score": 0.40 + jit, "status": "ok"})
        rep_sc = json.loads(
            self._run_file(
                json.dumps(sg_cancel_rows), ".json",
                ["--metric", "score", "--direction", "higher", "--subgroup-col", "domain", "--equivalence-margin", "0.08", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_sc["iteration_branch"], "PARTIAL_OR_REGIME_SPECIFIC")
        self.assertTrue(any("Subgroup heterogeneity" in w and "equivalence" in w for w in rep_sc["warnings"]))

        # 6. M9: Explicit --group-col typo hard-errors
        res_gc = self._run_file(
            crashed_base, ".csv",
            ["--metric", "pass_at_1", "--direction", "higher", "--group-col", "nonexistent_col", "--json"],
        )
        self.assertEqual(res_gc.returncode, 1)
        self.assertIn("Explicit --group-col 'nonexistent_col' not found", " | ".join(json.loads(res_gc.stdout)["errors"]))


    def test_v500_power_check_cli_and_three_new_experiment_templates(self):
        # 1. --power-check CLI catches underpowered kendall_pairs N=60 (exit 1) and passes paired_binary N=250 (exit 0)
        res_u = subprocess.run(
            [sys.executable, str(AUDITOR), "--power-check", "--power-unit", "kendall_pairs", "--sample-size", "60", "--expected-effect", "0.08", "--num-arms", "2", "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(res_u.returncode, 1)
        self.assertTrue(json.loads(res_u.stdout)["underpowered"])

        res_ok = subprocess.run(
            [sys.executable, str(AUDITOR), "--power-check", "--power-unit", "paired_binary", "--sample-size", "250", "--expected-effect", "0.14", "--baseline-rate", "0.6", "--num-arms", "2", "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout)
        self.assertFalse(json.loads(res_ok.stdout)["underpowered"])

        # 2. pareto_efficiency_tost: 2x faster latency + non-inferior accuracy -> STRONG_SUPPORT; -0.05 accuracy drop -> GUARDRAIL_OR_COST_REGRESSION!
        pareto_ok = (
            "condition,seed,latency_ms,accuracy,status\n"
            "baseline,1,100.0,0.800,ok\nbaseline,2,101.0,0.802,ok\nbaseline,3,99.0,0.798,ok\n"
            "fast_kern,1,48.0,0.799,ok\nfast_kern,2,49.0,0.801,ok\nfast_kern,3,47.0,0.800,ok\n"
        )
        rep_po = json.loads(
            self._run_file(
                pareto_ok, ".csv",
                ["--template", "pareto_efficiency_tost", "--metric", "latency_ms", "--direction", "lower", "--quality-col", "accuracy", "--quality-direction", "higher", "--non-inferiority-margin", "0.015", "--json"],
            ).stdout
        )
        self.assertEqual(rep_po["iteration_branch"], "STRONG_SUPPORT")
        self.assertTrue(rep_po["quality_non_inferiority"]["tost_non_inferior"])

        pareto_bad = (
            "condition,seed,latency_ms,accuracy,status\n"
            "baseline,1,100.0,0.800,ok\nbaseline,2,101.0,0.802,ok\nbaseline,3,99.0,0.798,ok\n"
            "fast_bad,1,48.0,0.740,ok\nfast_bad,2,49.0,0.742,ok\nfast_bad,3,47.0,0.738,ok\n"
        )
        rep_pb = json.loads(
            self._run_file(
                pareto_bad, ".csv",
                ["--template", "pareto_efficiency_tost", "--metric", "latency_ms", "--direction", "lower", "--quality-col", "accuracy", "--quality-direction", "higher", "--non-inferiority-margin", "0.015", "--json"],
            ).stdout
        )
        self.assertEqual(rep_pb["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        # 3. scaling_extrapolation: 4 train scales + holdout MAE <= 0.02 -> STRONG_SUPPORT; bad MAE -> NULL_OR_NEGATIVE
        sc_csv = (
            "params_m,val_loss,pred_loss,status\n"
            "10,3.20,3.19,ok\n30,2.85,2.86,ok\n100,2.50,2.51,ok\n300,2.20,2.19,ok\n"
            "1000,1.95,1.96,ok\n"
        )
        rep_sc = json.loads(
            self._run_file(
                sc_csv, ".csv",
                ["--template", "scaling_extrapolation", "--metric", "val_loss", "--scale-col", "params_m", "--pred-col", "pred_loss", "--holdout-scale", "1000", "--max-extrap-error", "0.02", "--json"],
            ).stdout
        )
        self.assertEqual(rep_sc["iteration_branch"], "STRONG_SUPPORT")
        self.assertLessEqual(rep_sc["holdout_mae"], 0.02)

        # 4. mechanistic_intervention: 5-dose monotonic causal curve + flat negative control -> STRONG_SUPPORT; shifting control -> NULL_OR_NEGATIVE!
        mech_ok = (
            "condition,alpha,logit_diff,status\n"
            "intervention,0.0,2.0,ok\nintervention,0.25,1.5,ok\nintervention,0.5,1.0,ok\nintervention,0.75,0.5,ok\nintervention,1.0,0.1,ok\n"
            "rand_ctrl,0.0,2.0,ok\nrand_ctrl,0.5,1.95,ok\nrand_ctrl,1.0,1.92,ok\n"
        )
        rep_mo = json.loads(
            self._run_file(
                mech_ok, ".csv",
                ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--expected-monotonicity", "decreasing", "--control-labels", "rand_ctrl", "--json"],
            ).stdout
        )
        self.assertEqual(rep_mo["iteration_branch"], "STRONG_SUPPORT")
        self.assertAlmostEqual(rep_mo["spearman_rho"], -1.0, places=3)

        mech_ctrl_fail = (
            "condition,alpha,logit_diff,status\n"
            "intervention,0.0,2.0,ok\nintervention,0.3,1.4,ok\nintervention,0.6,0.8,ok\nintervention,1.0,0.1,ok\n"
            "rand_ctrl,0.0,2.0,ok\nrand_ctrl,0.5,1.2,ok\nrand_ctrl,1.0,0.3,ok\n"
        )
        rep_mcf = json.loads(
            self._run_file(
                mech_ctrl_fail, ".csv",
                ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--expected-monotonicity", "decreasing", "--control-labels", "rand_ctrl", "--json"],
            ).stdout
        )
        self.assertEqual(rep_mcf["iteration_branch"], "NULL_OR_NEGATIVE")

    def test_v520_power_mde_noncentral_t_paired_binary_kendall_and_min_n(self):
        mod = _load_module("audit_v520", AUDITOR)

        # C1: paired_binary low p0=0.02, eff=0.10, N=60 uses reachable p0*(1-p0)+p1*(1-p1) >= eff*(1-eff) (never bogus 94.4%!)
        pb_low = mod.compute_power_mde("paired_binary", 60, 0.10, baseline_rate=0.02, num_treatment_arms=1)
        self.assertLess(pb_low["estimated_power"], 0.65)
        self.assertTrue(pb_low["underpowered"])
        with self.assertRaises(ValueError):
            mod.compute_power_mde("paired_binary", 60, 1.0, baseline_rate=0.5)
        with self.assertRaises(ValueError):
            mod.compute_power_mde("paired_binary", 60, 0.60, baseline_rate=0.50)
        with self.assertRaises(ValueError):
            mod.compute_power_mde("paired_binary", 60, 0.10, expected_sd=1.5)

        # C2: Exact noncentral-t quadrature matches alpha at ncp=0, fixes shifted central-t's -21.7 pp error at ncp=3.0,
        # and fixes its +5.3 pp overestimation in the >80% power regime at df=2, ncp=6.0 (verified against 200k Monte Carlo!)
        tc2 = mod.student_t_crit_two_sided(2.0, 0.05)
        self.assertAlmostEqual(mod.noncentral_t_two_sided_power(tc2, 2.0, 0.0), 0.05, places=3)
        exact_p3 = mod.noncentral_t_two_sided_power(tc2, 2.0, 3.0)
        shifted_p3 = (1.0 - mod.student_t_cdf(tc2 - 3.0, 2.0)) + mod.student_t_cdf(-tc2 - 3.0, 2.0)
        self.assertAlmostEqual(exact_p3, 0.3874, places=3)
        self.assertGreater(exact_p3, shifted_p3 + 0.20)
        exact_p6 = mod.noncentral_t_two_sided_power(tc2, 2.0, 6.0)
        shifted_p6 = (1.0 - mod.student_t_cdf(tc2 - 6.0, 2.0)) + mod.student_t_cdf(-tc2 - 6.0, 2.0)
        self.assertAlmostEqual(exact_p6, 0.8357, places=3)
        self.assertLess(exact_p6, shifted_p6 - 0.05)

        # H3: min_n searches downward when over-powered, returns None when >100k, rejects NaN baseline_rate
        over_p = mod.compute_power_mde("paired_binary", 2000, 0.14, baseline_rate=0.6, num_treatment_arms=2)
        self.assertFalse(over_p["underpowered"])
        self.assertIsNotNone(over_p["min_n_for_80_power"])
        self.assertLess(over_p["min_n_for_80_power"], 400)
        huge_n = mod.compute_power_mde("paired_items", 10, 0.0001, expected_sd=10.0)
        self.assertIsNone(huge_n["min_n_for_80_power"])
        with self.assertRaises(ValueError):
            mod.compute_power_mde("paired_binary", 100, 0.10, baseline_rate=float("nan"))

        # H5: kendall_pairs rejects eff > 2.0 and uses asymptotic normal df=1e6 (bounded MDE even at N=3)
        with self.assertRaises(ValueError):
            mod.compute_power_mde("kendall_pairs", 50, 2.5)
        kp3 = mod.compute_power_mde("kendall_pairs", 3, 0.5)
        self.assertLess(kp3["mde_80"], 3.0)

    def test_v520_pareto_lossless_subgroup_tost_bonferroni_and_pseudoreplication(self):
        # C3 + H6: Lossless speedup (stochastic latency + exact delta=0.0 quality) passes with --quality-deterministic & prints Quality Non-Inferiority
        lossless_csv = (
            "condition,seed,latency_ms,accuracy,status\n"
            "baseline,1,100.0,0.850,ok\nbaseline,2,102.0,0.850,ok\nbaseline,3,98.0,0.850,ok\n"
            "flash_attn,1,49.0,0.850,ok\nflash_attn,2,51.0,0.850,ok\nflash_attn,3,50.0,0.850,ok\n"
        )
        res_ll = self._run_file(
            lossless_csv, ".csv",
            ["--template", "pareto_efficiency_tost", "--metric", "latency_ms", "--direction", "lower", "--quality-col", "accuracy", "--quality-direction", "higher", "--non-inferiority-margin", "0.01", "--quality-deterministic", "--json"],
        )
        self.assertEqual(res_ll.returncode, 0, res_ll.stderr)
        rep_ll = json.loads(res_ll.stdout)
        self.assertEqual(rep_ll["iteration_branch"], "STRONG_SUPPORT")
        self.assertTrue(rep_ll["quality_non_inferiority"]["tost_non_inferior"])

        res_ll_txt = self._run_file(
            lossless_csv, ".csv",
            ["--template", "pareto_efficiency_tost", "--metric", "latency_ms", "--direction", "lower", "--quality-col", "accuracy", "--quality-direction", "higher", "--non-inferiority-margin", "0.01", "--quality-deterministic"],
        )
        self.assertIn("Quality Non-Inferiority (accuracy", res_ll_txt.stdout)

        # C4: pareto_efficiency_tost forwards --subgroup-col and catches -8 pp subgroup quality collapse!
        sg_q_rows = []
        for s in range(1, 6):
            jit = 0.001 * ((s % 3) - 1)
            sg_q_rows.append({"condition": "baseline", "domain": "easy", "seed": s, "latency_ms": 100.0 + s, "accuracy": 0.80 + jit, "status": "ok"})
            sg_q_rows.append({"condition": "baseline", "domain": "hard", "seed": s, "latency_ms": 100.0 + s, "accuracy": 0.80 + jit, "status": "ok"})
            sg_q_rows.append({"condition": "fast_prune", "domain": "easy", "seed": s, "latency_ms": 50.0 + s, "accuracy": 0.88 + jit, "status": "ok"})
            sg_q_rows.append({"condition": "fast_prune", "domain": "hard", "seed": s, "latency_ms": 50.0 + s, "accuracy": 0.72 + jit, "status": "ok"})
        rep_sgq = json.loads(
            self._run_file(
                json.dumps(sg_q_rows), ".json",
                ["--template", "pareto_efficiency_tost", "--metric", "latency_ms", "--direction", "lower", "--quality-col", "accuracy", "--quality-direction", "higher", "--non-inferiority-margin", "0.04", "--subgroup-col", "domain", "--json"],
            ).stdout
        )
        self.assertEqual(rep_sgq["iteration_branch"], "PARTIAL_OR_REGIME_SPECIFIC")
        self.assertTrue(any("subgroup quality violation" in w for w in rep_sgq["warnings"]))

        # H1: Subgroup equivalence tests H0: |delta| <= margin (NOT delta == 0!)
        # delta ~ 0.011 > margin 0.010, but SE ~ 0.004 so (0.011-0.010)/0.004 = 0.25 -> NOT a significant margin violation!
        h1_rows = []
        base_d1 = [0.500, 0.505, 0.495, 0.504, 0.496, 0.502, 0.498, 0.501, 0.499, 0.500]
        treat_d1 = [v + 0.0108 for v in base_d1]
        for idx_s, (bv, tv) in enumerate(zip(base_d1, treat_d1), start=1):
            h1_rows.append({"condition": "baseline", "domain": "d1", "seed": idx_s, "score": bv, "status": "ok"})
            h1_rows.append({"condition": "agent", "domain": "d1", "seed": idx_s, "score": tv, "status": "ok"})
            h1_rows.append({"condition": "baseline", "domain": "d2", "seed": idx_s, "score": bv, "status": "ok"})
            h1_rows.append({"condition": "agent", "domain": "d2", "seed": idx_s, "score": bv + 0.0001, "status": "ok"})
        rep_h1 = json.loads(
            self._run_file(
                json.dumps(h1_rows), ".json",
                ["--metric", "score", "--direction", "higher", "--subgroup-col", "domain", "--equivalence-margin", "0.01", "--expected-outcome", "equivalence", "--json"],
            ).stdout
        )
        self.assertEqual(rep_h1["iteration_branch"], "STRONG_SUPPORT_EQUIVALENCE")

        # H2: Stochastic TOST enforces Bonferroni 0.05/m across m=3 arms
        h2_csv = (
            "condition,seed,score,status\n"
            "baseline,1,0.500,ok\nbaseline,2,0.505,ok\nbaseline,3,0.495,ok\n"
            "arm1,1,0.500,ok\narm1,2,0.505,ok\narm1,3,0.495,ok\n"
            "arm2,1,0.500,ok\narm2,2,0.505,ok\narm2,3,0.495,ok\n"
            "arm3,1,0.500,ok\narm3,2,0.505,ok\narm3,3,0.495,ok\n"
        )
        rep_h2_m1 = json.loads(self._run_file(h2_csv.splitlines()[0] + "\n" + "\n".join(h2_csv.splitlines()[1:7]) + "\n", ".csv", ["--metric", "score", "--direction", "higher", "--equivalence-margin", "0.010", "--expected-outcome", "equivalence", "--json"]).stdout)
        rep_h2_m3 = json.loads(self._run_file(h2_csv, ".csv", ["--metric", "score", "--direction", "higher", "--equivalence-margin", "0.010", "--expected-outcome", "equivalence", "--json"]).stdout)
        self.assertTrue(rep_h2_m1["tost_equivalent"])
        self.assertFalse(rep_h2_m3["tost_equivalent"])

        # M8, M9, L3 & pseudoreplication guard
        disc_miss_cost = (
            "condition,seed,score,api_cost_usd,status\n"
            "baseline,1,0.50,1.0,ok\nbaseline,2,0.51,1.0,ok\nbaseline,3,0.49,1.0,ok\n"
            "agent,1,0.85,1.0,ok\nagent,2,0.86,1.0,ok\nagent,3,0.84,1.0,ok\n"
            "agent,4,0.80,,discard\n"
        )
        rep_dmc = json.loads(self._run_file(disc_miss_cost, ".csv", ["--metric", "score", "--direction", "higher", "--cost-col", "api_cost_usd", "--json"]).stdout)
        self.assertEqual(rep_dmc["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        all_disc = (
            "condition,seed,score,status\n"
            "baseline,1,0.50,ok\nbaseline,2,0.51,ok\nbaseline,3,0.49,ok\n"
            "disc_arm,1,0.80,discard\ndisc_arm,2,0.81,discard\n"
        )
        rep_ad = json.loads(self._run_file(all_disc, ".csv", ["--metric", "score", "--direction", "higher", "--target-arm", "disc_arm", "--json"]).stdout)
        self.assertTrue(any("--include-discarded" in w for w in rep_ad["warnings"]))

        # Pseudoreplication guard aggregates repeated items per seed before Welch
        pseudo_rows = []
        for s in (1, 2, 3):
            for i in range(1, 11):
                pseudo_rows.append({"condition": "baseline", "seed": s, "item_id": f"q{i}", "score": 0.50 + 0.01 * (s - 2), "status": "ok"})
                pseudo_rows.append({"condition": "agent", "seed": s, "item_id": f"q{i}", "score": 0.70 + 0.01 * (s - 2), "status": "ok"})
        rep_pr = json.loads(self._run_file(json.dumps(pseudo_rows), ".json", ["--metric", "score", "--direction", "higher", "--item-col", "item_id", "--json"]).stdout)
        self.assertLessEqual(rep_pr["welch_df"], 4.5)
        self.assertTrue(any("pseudoreplication" in w for w in rep_pr["warnings"]))

    def test_v520_mechanistic_and_scaling_hardening(self):
        # C5: n=1 at 3 doses MUST NOT certify STRONG_SUPPORT (16.7% FPR!); replicated 3-dose endpoints DO pass!
        mech_3_n1 = (
            "condition,alpha,logit_diff,status\n"
            "intervention,0.0,2.0,ok\nintervention,0.5,1.0,ok\nintervention,1.0,0.1,ok\n"
        )
        rep_3n1 = json.loads(
            self._run_file(mech_3_n1, ".csv", ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--expected-monotonicity", "decreasing", "--json"]).stdout
        )
        self.assertEqual(rep_3n1["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        mech_3_rep = (
            "condition,alpha,logit_diff,status\n"
            "intervention,0.0,2.00,ok\nintervention,0.0,2.05,ok\nintervention,0.0,1.95,ok\n"
            "intervention,0.5,1.00,ok\nintervention,0.5,1.05,ok\nintervention,0.5,0.95,ok\n"
            "intervention,1.0,0.10,ok\nintervention,1.0,0.15,ok\nintervention,1.0,0.05,ok\n"
        )
        rep_3r = json.loads(
            self._run_file(mech_3_rep, ".csv", ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--expected-monotonicity", "decreasing", "--json"]).stdout
        )
        self.assertEqual(rep_3r["iteration_branch"], "STRONG_SUPPORT")

        # C6: Missing control label hard-errors; opposite controls don't cancel; non-monotonic control spike falsifies specificity; flat curve -> NULL_OR_NEGATIVE
        res_mc = self._run_file(mech_3_rep, ".csv", ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--control-labels", "missing_ctrl", "--json"])
        self.assertEqual(res_mc.returncode, 1)
        self.assertEqual(json.loads(res_mc.stdout)["iteration_branch"], "BLOCKED_AUDIT_ERRORS")

        mech_spike = (
            "condition,alpha,logit_diff,status\n"
            "intervention,0.0,2.0,ok\nintervention,0.25,1.5,ok\nintervention,0.5,1.0,ok\nintervention,0.75,0.5,ok\nintervention,1.0,0.0,ok\n"
            "ctrl_a,0.0,2.0,ok\nctrl_a,0.5,0.2,ok\nctrl_a,1.0,2.0,ok\n"
        )
        rep_sp = json.loads(
            self._run_file(mech_spike, ".csv", ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--expected-monotonicity", "decreasing", "--control-labels", "ctrl_a", "--json"]).stdout
        )
        self.assertEqual(rep_sp["iteration_branch"], "NULL_OR_NEGATIVE")

        mech_flat = (
            "condition,alpha,logit_diff,status\n"
            "intervention,0.0,1.0,ok\nintervention,0.25,1.0,ok\nintervention,0.5,1.0,ok\nintervention,0.75,1.0,ok\nintervention,1.0,1.0,ok\n"
        )
        rep_fl = json.loads(
            self._run_file(mech_flat, ".csv", ["--template", "mechanistic_intervention", "--metric", "logit_diff", "--dose-col", "alpha", "--expected-monotonicity", "decreasing", "--json"]).stdout
        )
        self.assertEqual(rep_fl["iteration_branch"], "NULL_OR_NEGATIVE")

        # C7 + H6: scaling_extrapolation catches OOM survivorship, NaN active rows, competing baseline law, and prints warnings in CLI
        sc_oom = (
            "params_m,val_loss,pred_loss,base_pred,status\n"
            "10,3.20,3.19,3.25,ok\n30,2.85,2.86,2.90,ok\n100,2.50,2.51,2.60,ok\n300,2.20,2.19,2.30,ok\n"
            "1000,1.95,1.96,1.955,ok\n1000,0.0,0.0,0.0,oom\n1000,0.0,0.0,0.0,oom\n"
        )
        rep_oom = json.loads(
            self._run_file(sc_oom, ".csv", ["--template", "scaling_extrapolation", "--metric", "val_loss", "--scale-col", "params_m", "--pred-col", "pred_loss", "--baseline-pred-col", "base_pred", "--holdout-scale", "1000", "--max-extrap-error", "0.02", "--json"]).stdout
        )
        self.assertEqual(rep_oom["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertTrue(any("Survivorship bias" in w for w in rep_oom["warnings"]))

        sc_lose_base = (
            "params_m,val_loss,pred_loss,base_pred,status\n"
            "10,3.20,3.19,3.20,ok\n30,2.85,2.86,2.85,ok\n100,2.50,2.51,2.50,ok\n300,2.20,2.19,2.20,ok\n"
            "1000,1.95,1.965,1.951,ok\n"
        )
        res_lb_txt = self._run_file(sc_lose_base, ".csv", ["--template", "scaling_extrapolation", "--metric", "val_loss", "--scale-col", "params_m", "--pred-col", "pred_loss", "--baseline-pred-col", "base_pred", "--holdout-scale", "1000", "--max-extrap-error", "0.02"])
        self.assertIn("NULL_OR_NEGATIVE", res_lb_txt.stdout)
        self.assertIn("[WARN]", res_lb_txt.stdout)


class TestLitHarvester(unittest.TestCase):
    def test_arxiv_boolean_or_not_prefix_safety_and_bridge_cat_bypass(self):
        mod = _load_module("lit_harvest", LIT_HARVEST)

        # Boolean OR and NOT preserved (NOT turned into AND!)
        q_or = mod.build_arxiv_search_query("multi-agent debate OR deliberation NOT medical", categories=["cs.LG"])
        self.assertIn('all:"multi-agent" AND all:debate OR all:deliberation ANDNOT all:medical', q_or)
        self.assertIn("(cat:cs.LG)", q_or)

        # Ordinary English colons ("OOD vs ID: calibration") must NOT trigger ARXIV_PREFIX_RE!
        q_colon = mod.build_arxiv_search_query("OOD vs ID: calibration under shift", categories=["cs.LG"])
        self.assertIn("all:OOD AND all:vs AND all:ID AND all:calibration", q_colon)

        # Bridge axes automatically bypass global ML --arxiv-cats unless overridden
        self.assertEqual(mod.resolve_query_arxiv_cats("bridge:os_paging", ["cs.LG", "cs.AI"], None), [])
        self.assertEqual(mod.resolve_query_arxiv_cats("bridge:os_paging", ["cs.LG"], ["cs.OS"]), ["cs.OS"])
        self.assertEqual(mod.resolve_query_arxiv_cats("reward_design", ["cs.LG"], None), ["cs.LG"])

        # OpenAlex strips arXiv field prefixes cleanly
        self.assertEqual(mod._clean_openalex_query('ti:"multi-agent debate" ANDNOT abs:medical'), '"multi-agent debate" NOT medical')

        # HTTP-200 arXiv error entry MUST raise ValueError
        err_xml = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/api/errors#bad</id><title>Error</title><summary>bad query</summary></entry></feed>'
        with self.assertRaises(ValueError):
            mod.parse_arxiv_atom(err_xml, "a", "q")

        # Stance precision: RL "Q-value overestimation" and causal "confounder" positive papers are NOT critical
        pos_rl = mod._detect_stance_signals(
            "FastQ: Tackling Q-Value Overestimation in Continuous Control",
            "We propose a new actor-critic algorithm addressing Q-value overestimation and confounder variables to achieve SOTA.",
        )
        self.assertEqual(pos_rl, [])

        neg = mod._detect_stance_signals(
            "Does Multi-Agent Debate Really Beat Sampling?",
            "Debate fails to outperform matched-budget best-of-N due to verbosity bias.",
        )
        self.assertTrue(len(neg) >= 2)

    def test_dedup_preserves_conflicting_dois_and_audits_meta_axes_and_jaccard(self):
        mod = _load_module("lit_harvest", LIT_HARVEST)

        # Two distinct papers with identical title but different DOIs/arXiv IDs MUST NOT collapse into 1!
        same_title = [
            {"title": "Rethinking Attention Mechanisms", "arxiv_id": "2101.00001", "doi": "10.1000/paper1", "year": 2021, "matched_axes": ["b1"], "sources": ["openalex"]},
            {"title": "Rethinking Attention Mechanisms", "arxiv_id": "2505.99999", "doi": "10.1000/paper2", "year": 2025, "matched_axes": ["b2"], "sources": ["arxiv"]},
        ]
        merged = mod.merge_and_deduplicate(same_title, current_year=2026)
        self.assertEqual(len(merged), 2)

        # Meta-axes ("critique", "bridge") must NOT inflate distinct_basins in wide_scan!
        cur_yr = datetime.date.today().year
        meta_inflated = [
            {"title": f"Paper {i} unique title long enough", "year": cur_yr if i % 2 == 0 else cur_yr - 5, "abstract": "Method fails to beat baseline.", "matched_axes": [["only_one_basin", "critique", "bridge:os_paging"][i % 3]], "sources": ["openalex"]}
            for i in range(36)
        ]
        rep_meta = mod.audit_corpus_diversity(mod.merge_and_deduplicate(meta_inflated, current_year=cur_yr), mode="wide_scan")
        self.assertEqual(rep_meta["distinct_basins"], 1)
        self.assertEqual(rep_meta["bridge_papers"], 12)
        self.assertTrue(any("Low basin diversity" in w for w in rep_meta["warnings"]))

        # Two basins with 100% overlapping papers count as 1 effective basin (not 2)
        overlap_papers = [
            {"title": f"Shared Paper Number {i} Analysis", "year": cur_yr, "abstract": "Fails to beat baseline.", "matched_axes": ["basin_a", "basin_b"], "sources": ["openalex"]}
            for i in range(6)
        ]
        rep_ov = mod.audit_corpus_diversity(mod.merge_and_deduplicate(overlap_papers, current_year=cur_yr), mode="wide_scan")
        self.assertEqual(rep_ov["distinct_basins"], 1)
        self.assertTrue(any("High basin overlap" in w for w in rep_ov["warnings"]))

        # _parse_query_specs rejects None/dict junk in dict-list values and unwraps {"queries": [...]}
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_qf = Path(tmpdir) / "bad.json"
            bad_qf.write_text(json.dumps({"b1": [None, "valid"]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                mod._parse_query_specs([], str(bad_qf))

            good_qf = Path(tmpdir) / "good.json"
            good_qf.write_text(json.dumps({"queries": [{"axis": "bridge:os", "query": "virtual memory paging", "arxiv_cats": ["cs.OS"]}]}), encoding="utf-8")
            parsed_specs = mod._parse_query_specs([], str(good_qf))
            self.assertEqual(parsed_specs, [("bridge:os", "virtual memory paging", ["cs.OS"])])

        # Markdown escapes '[' and ']' in paper titles
        md = mod.render_markdown_table([{"title": "[Re] Study", "url": "https://example.com", "year": 2025, "matched_axes": ["b1"]}], rep_ov, limit=1)
        self.assertIn(r"[\[Re\] Study](https://example.com)", md)
        self.assertNotIn("| Concept Primitives |", md)

    def test_concept_primitive_and_target_assumption_search_pipeline(self):
        mod = _load_module("lit_harvest_cp", LIT_HARVEST)

        with tempfile.TemporaryDirectory() as tmpdir:
            # 1. Parses concept_primitive and target_assumption across list wrapper & dict-of-objects
            list_qf = Path(tmpdir) / "list_queries.json"
            list_qf.write_text(
                json.dumps({
                    "queries": [
                        {
                            "axis": "agent_coordination",
                            "concept_primitive": "correlated failure under shared inductive bias",
                            "target_assumption": "Multi-agent deliberation yields independent error cancellation",
                            "query": "correlated errors ensemble diversity same base model",
                        },
                        {
                            "axis": "bridge:distributed_systems",
                            "concept_primitive": "common-mode failure in replicated fault tolerance",
                            "target_assumption": "Replicating one implementation prevents correlated crashes",
                            "query": "N-version programming correlated software failures",
                            "arxiv_cats": ["cs.DC"],
                        },
                    ]
                }),
                encoding="utf-8",
            )
            entries = mod._parse_query_entries([], str(list_qf))
            self.assertEqual(len(entries), 2)
            self.assertEqual(entries[0]["concept_primitive"], "correlated failure under shared inductive bias")
            self.assertEqual(entries[0]["target_assumption"], "Multi-agent deliberation yields independent error cancellation")
            self.assertEqual(entries[1]["arxiv_cats"], ["cs.DC"])
            # Backwards-compatible tuple wrapper still returns 3-tuples
            self.assertEqual(
                mod._parse_query_specs([], str(list_qf))[1],
                ("bridge:distributed_systems", "N-version programming correlated software failures", ["cs.DC"]),
            )

            dict_qf = Path(tmpdir) / "dict_queries.json"
            dict_qf.write_text(
                json.dumps({
                    "inference_scaling": [
                        {
                            "query": "compute-matched parallel sampling vs sequential refinement",
                            "concept_primitive": "serial vs parallel inference variance reduction",
                            "target_assumption": "Sequential revision beats independent resampling at fixed FLOPs",
                        },
                        "plain legacy query string",
                    ]
                }),
                encoding="utf-8",
            )
            dict_entries = mod._parse_query_entries([], str(dict_qf))
            self.assertEqual(len(dict_entries), 2)
            self.assertEqual(dict_entries[0]["concept_primitive"], "serial vs parallel inference variance reduction")
            self.assertIsNone(dict_entries[1]["concept_primitive"])

            # 2. Rejects non-string concept_primitive / target_assumption
            bad_meta_qf = Path(tmpdir) / "bad_meta.json"
            bad_meta_qf.write_text(
                json.dumps([{"axis": "b1", "query": "valid query", "concept_primitive": 42}]),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                mod._parse_query_entries([], str(bad_meta_qf))

        # 3. Dedup merges matched_concepts & matched_assumptions, diversity report counts distinct primitives, Markdown shows column
        cur_yr = datetime.date.today().year
        raw_papers = [
            {
                "title": "Shared Inductive Bias Limits Committee Diversity",
                "arxiv_id": "2501.12345",
                "year": cur_yr,
                "url": "https://arxiv.org/abs/2501.12345",
                "abstract": "Identical-model ensembles fail to cancel correlated errors.",
                "matched_axes": ["agent_coordination"],
                "matched_concepts": ["correlated failure under shared inductive bias"],
                "matched_assumptions": ["Deliberation yields independent error cancellation"],
                "sources": ["arxiv"],
            },
            {
                "title": "Shared Inductive Bias Limits Committee Diversity",
                "arxiv_id": "2501.12345",
                "year": cur_yr,
                "url": "https://arxiv.org/abs/2501.12345",
                "abstract": "Identical-model ensembles fail to cancel correlated errors.",
                "matched_axes": ["bridge:distributed_systems"],
                "matched_concepts": ["common-mode failure in replicated fault tolerance"],
                "matched_assumptions": ["Replicating one implementation prevents correlated crashes"],
                "sources": ["openalex"],
            },
            {
                "title": "Common-Mode Failures in N-Version Fault-Tolerant Systems",
                "doi": "10.1000/nversion1986",
                "year": 1986,
                "url": "https://doi.org/10.1000/nversion1986",
                "abstract": "Empirical study showing independent teams make correlated bugs.",
                "matched_axes": ["bridge:distributed_systems"],
                "matched_concepts": ["Common-Mode Failure in Replicated Fault Tolerance"],
                "matched_assumptions": ["Replicating one implementation prevents correlated crashes"],
                "sources": ["openalex"],
            },
        ]
        merged = mod.merge_and_deduplicate(raw_papers, current_year=cur_yr)
        self.assertEqual(len(merged), 2)
        p_merged = next(p for p in merged if p.get("arxiv_id") == "2501.12345")
        self.assertEqual(len(p_merged["matched_concepts"]), 2)
        self.assertEqual(len(p_merged["matched_assumptions"]), 2)

        rep = mod.audit_corpus_diversity(merged, mode="wide_scan")
        self.assertEqual(rep["concept_primitives_covered"], 2)
        self.assertEqual(rep["concept_counts"]["common-mode failure in replicated fault tolerance"], 2)
        self.assertEqual(rep["concept_counts"]["correlated failure under shared inductive bias"], 1)

        md = mod.render_markdown_table(merged, rep, limit=10)
        self.assertIn("**Concept primitives:** 2", md)
        self.assertIn("| Concept Primitives |", md)
        self.assertIn("correlated failure under shared inductive bias", md)

    def test_v311_lit_harvest_booleans_synonym_bypass_bridge_mode_and_dedup(self):
        mod = _load_module("lit_harvest_v311", LIT_HARVEST)

        # 1. Lowercase 'not'/'or' stay search terms (NOT ANDNOT/OR!), balanced parens preserved, leading NOT raises ValueError
        q_not = mod.build_arxiv_search_query("multi-agent debate does not improve reasoning")
        self.assertNotIn("ANDNOT", q_not)
        self.assertIn("all:not", q_not)
        self.assertIn("all:improve", q_not)

        q_paren = mod.build_arxiv_search_query("(debate OR deliberation) AND verification")
        self.assertIn("(all:debate OR all:deliberation) AND all:verification", q_paren)

        with self.assertRaises(ValueError):
            mod.build_arxiv_search_query("NOT medical")

        # 2. Both bridge:* (incl. 3-segment) AND *:synonym auto-bypass global --arxiv-cats
        self.assertEqual(mod.resolve_query_arxiv_cats("eval_validity:synonym", ["cs.LG", "cs.CL"], None), [])
        self.assertEqual(mod.resolve_query_arxiv_cats("agent_coord:bridge:consensus", ["cs.LG"], None), [])

        # 3. Preprint arXiv DOI + publisher DOI merge cleanly; old-style arXiv DOI extracts full category/id
        self.assertEqual(mod._extract_arxiv_id("10.48550/arXiv.cs.LG/0601001"), "cs.lg/0601001")
        preprint_vs_venue = [
            {"title": "Correlated Errors in Peer Consensus Systems", "arxiv_id": "2401.12345", "doi": "10.48550/arxiv.2401.12345", "published_date": "2024-01-15", "matched_axes": ["b1"], "sources": ["arxiv"]},
            {"title": "Correlated Errors in Peer Consensus Systems", "doi": "10.18653/v1/2024.acl-long.1", "year": 2024, "matched_axes": ["b2"], "sources": ["openalex"]},
        ]
        m_pv = mod.merge_and_deduplicate(preprint_vs_venue, current_year=2026)
        self.assertEqual(len(m_pv), 1)
        self.assertEqual(m_pv[0]["doi"], "10.18653/v1/2024.acl-long.1")
        self.assertEqual(m_pv[0]["year"], 2024)

        # 4. Jaccard catches identical 1-paper overlap, scoop_check preserves sub-axes, bridge mode & missing concepts warn cleanly
        one_ov = [{"title": "Only Paper Shared Across Three Basins", "year": 2026, "matched_axes": ["b1", "b2", "b3"], "sources": ["arxiv"]}]
        rep_one_ov = mod.audit_corpus_diversity(mod.merge_and_deduplicate(one_ov, current_year=2026), mode="wide_scan")
        self.assertEqual(rep_one_ov["distinct_basins"], 1)
        self.assertTrue(any("Weak concept-space decomposition" in w for w in rep_one_ov["warnings"]))

        sc_sub = [
            {"title": "Direct Paper One Long Enough", "year": 2026, "matched_axes": ["eval:direct"], "matched_concepts": ["c1"], "sources": ["arxiv"]},
            {"title": "Synonym Paper Two Long Enough", "year": 2026, "matched_axes": ["eval:synonym"], "matched_concepts": ["c2"], "sources": ["openalex"]},
        ]
        rep_sc = mod.audit_corpus_diversity(mod.merge_and_deduplicate(sc_sub, current_year=2026), mode="scoop_check")
        self.assertEqual(rep_sc["distinct_basins"], 2)

        br_rep = mod.audit_corpus_diversity(
            mod.merge_and_deduplicate(
                [{"title": f"Donor Paper {i} Long Enough Title", "year": 2022, "matched_axes": ["bridge:psychometrics"], "matched_concepts": ["nuisance confounding"], "sources": ["openalex"]} for i in range(5)],
                current_year=2026,
            ),
            mode="bridge",
        )
        self.assertEqual(br_rep["warnings"], [])

        # 5. _parse_query_entries rejects empty-after-::, honors nested axis, unwraps metadata wrapper, deduplicates
        with self.assertRaises(ValueError):
            mod._parse_query_entries(["basin_a::   "], None)
        with tempfile.TemporaryDirectory() as tmpdir:
            meta_qf = Path(tmpdir) / "meta.json"
            meta_qf.write_text(
                json.dumps({"topic": "agents", "queries": [{"axis": "b1", "query": "foo"}, {"axis": "b1", "query": "foo"}]}),
                encoding="utf-8",
            )
            parsed = mod._parse_query_entries([], str(meta_qf))
            self.assertEqual(len(parsed), 1)
            nested_qf = Path(tmpdir) / "nested.json"
            nested_qf.write_text(
                json.dumps({"b1": [{"axis": "b1:critique", "query": "debate fails"}]}),
                encoding="utf-8",
            )
            self.assertEqual(mod._parse_query_entries([], str(nested_qf))[0]["axis"], "b1:critique")

    def test_v312_grey_lit_blogs_reports_openreview_repos_pipeline(self):
        mod = _load_module("lit_harvest_v312", LIT_HARVEST)

        with tempfile.TemporaryDirectory() as tmpdir:
            grey_p = Path(tmpdir) / "grey_lit.json"
            grey_p.write_text(
                json.dumps({
                    "sources": [
                        {
                            "title": "Why Multi-Agent Loops Plateau in Production",
                            "url": "https://example.org/blog/agent-plateau/?utm_source=twitter",
                            "source_type": "blog_post",
                            "year": 2026,
                            "venue": "Engineering Blog",
                            "axis": "agent_coordination:critique",
                            "concept_primitive": "correlated replica error amplification",
                            "abstract": "Multi-agent loops fail to beat matched-budget sampling.",
                            "full_text_read": True,
                        },
                        {
                            "title": "Why Multi-Agent Loops Plateau in Production",
                            "url": "https://www.example.org/blog/agent-plateau",
                            "source_type": "blog",
                            "year": 2026,
                            "venue": "Engineering Blog",
                            "axis": "inference_scaling",
                            "concept_primitive": "compute-matched parallel sampling",
                        },
                        {
                            "title": "Frontier Reasoning System Card",
                            "url": "https://lab.example.org/reports/system-card-2026",
                            "source_type": "system_card",
                            "year": 2026,
                            "venue": "Frontier Lab",
                            "axis": "inference_scaling",
                            "concept_primitive": "compute-matched parallel sampling",
                        },
                        {
                            "title": "OpenReview Meta-Review on Judge Verbosity",
                            "url": "https://openreview.net/forum?id=xyz123",
                            "source_type": "openreview",
                            "year": 2026,
                            "venue": "ICLR 2026",
                            "axis": "evaluation_validity:critique",
                            "concept_primitive": "nuisance-covariate confounding",
                            "abstract": "Evaluation flaw due to length bias.",
                        },
                        {
                            "title": "SWE-bench Harness Audit Issue #42",
                            "url": "https://github.com/example/swe-audit/issues/42",
                            "source_type": "github",
                            "year": 2026,
                            "venue": "GitHub",
                            "axis": "evaluation_validity",
                            "concept_primitive": "nuisance-covariate confounding",
                        },
                    ]
                }),
                encoding="utf-8",
            )
            loaded = mod._load_extra_sources([str(grey_p)])
            self.assertEqual(len(loaded), 5)

            # Invalid explicit source_type raises ValueError
            bad_st = Path(tmpdir) / "bad_st.json"
            bad_st.write_text(json.dumps([{"title": "Valid Title", "source_type": "podcast_typo"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                mod._load_extra_sources([str(bad_st)])

            # URL dedup merges identical blog URL (ignoring www & utm_source) while keeping distinct URLs separate
            merged = mod.merge_and_deduplicate(loaded, current_year=2026)
            self.assertEqual(len(merged), 4)
            rep = mod.audit_corpus_diversity(merged, mode="scoop_check")
            self.assertEqual(rep["non_paper_sources"], 4)
            self.assertEqual(rep["paper_sources"], 0)
            self.assertEqual(rep["source_type_counts"]["blog"], 1)
            self.assertEqual(rep["source_type_counts"]["tech_report"], 1)
            self.assertEqual(rep["source_type_counts"]["openreview"], 1)
            self.assertEqual(rep["source_type_counts"]["repo_or_benchmark"], 1)
            self.assertFalse(any("No non-paper sources" in w for w in rep["warnings"]))

            md = mod.render_markdown_table(merged, rep, limit=10)
            self.assertIn("[BLOG]", md)
            self.assertIn("[REPORT]", md)
            self.assertIn("[OPENREVIEW]", md)
            self.assertIn("[REPO]", md)
            self.assertIn("blogs/reports/other=4", md)

            # audit-corpus CLI cleanly merges --extra-sources into existing corpus and emits JSON
            base_corpus = Path(tmpdir) / "base.json"
            base_corpus.write_text(
                json.dumps([{"title": "Academic Paper One Long Enough", "arxiv_id": "2501.00001", "year": 2025, "matched_axes": ["agent_coordination"], "matched_concepts": ["c1"]}]),
                encoding="utf-8",
            )
            cli_res = subprocess.run(
                [sys.executable, str(LIT_HARVEST), "audit-corpus", "--input", str(base_corpus), "--extra-sources", str(grey_p), "--mode", "scoop_check", "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(cli_res.returncode, 0, cli_res.stderr)
            cli_rep = json.loads(cli_res.stdout)
            self.assertEqual(cli_rep["paper_sources"], 1)
            self.assertEqual(cli_rep["non_paper_sources"], 4)

    def test_v314_unanchored_wide_scan_and_emergent_basins_clustering(self):
        mod = _load_module("lit_harvest_v314", LIT_HARVEST)
        cur_yr = datetime.date.today().year

        # 1. Pure unanchored Turn-0 retrieval probes (probe:*) pass wide_scan without pre-invented basins!
        probes = ["probe:landscape", "probe:bleeding_edge", "probe:critique", "probe:synonym", "probe:reports_blogs"]
        unanchored = []
        for i in range(35):
            ax = probes[i % len(probes)]
            is_grey = ax == "probe:reports_blogs"
            unanchored.append({
                "title": f"Unanchored Frontier Source Number {i} Analysis",
                "url": f"https://example.org/src/{i}",
                "source_type": "blog" if is_grey else "paper",
                "year": cur_yr if i % 3 == 0 else (cur_yr - 5 if i % 3 == 1 else cur_yr - 2),
                "abstract": "Method fails to outperform baseline under matched compute." if i % 5 == 0 else "Empirical study.",
                "matched_axes": [ax],
                "matched_concepts": [f"concept_primitive_{i % 3}"],
                "sources": ["web_grey_lit"] if is_grey else ["openalex"],
            })
        merged_u = mod.merge_and_deduplicate(unanchored, current_year=cur_yr)
        rep_u = mod.audit_corpus_diversity(merged_u, mode="wide_scan")
        self.assertEqual(rep_u["clustering_stage"], "unanchored_wide_scan")
        self.assertEqual(rep_u["distinct_retrieval_probes"], 5)
        self.assertEqual(rep_u["warnings"], [])

        # 2. Raw probe:* labels CANNOT spoof Turn-1 --mode emergent_basins!
        rep_unclustered = mod.audit_corpus_diversity(merged_u, mode="emergent_basins")
        self.assertTrue(any("No bottom-up emergent basins tagged" in w for w in rep_unclustered["warnings"]))

        # 3. Bottom-up corpus-emergent basins pass --mode emergent_basins cleanly when Jaccard < 0.7,
        #    and warn when two emergent clusters collapse to the exact same sources!
        for idx, rec in enumerate(merged_u):
            rec["emergent_basins"] = [f"corpus_cluster_{idx % 3}"]
        rep_eb = mod.audit_corpus_diversity(merged_u, mode="emergent_basins")
        self.assertEqual(rep_eb["clustering_stage"], "bottom_up_emergent_basins")
        self.assertEqual(rep_eb["distinct_basins"], 3)
        self.assertEqual(rep_eb["warnings"], [])

        collapsed = json.loads(json.dumps(merged_u[:10]))
        for rec in collapsed:
            rec["emergent_basins"] = ["fake_split_a", "fake_split_b"]
        rep_col = mod.audit_corpus_diversity(collapsed, mode="emergent_basins")
        self.assertEqual(rep_col["distinct_basins"], 1)
        self.assertTrue(any("High basin overlap" in w for w in rep_col["warnings"]))
        self.assertTrue(any("Low emergent basin separation" in w for w in rep_col["warnings"]))

    def test_v316_lit_harvest_clustering_dedup_and_probe_hardening(self):
        mod = _load_module("lit_harvest_v316", LIT_HARVEST)
        cur_yr = datetime.date.today().year

        # 1. _axis_base normalizes dashes/underscores; _is_probe_axis rejects empty suffix; NOT after '(' raises ValueError
        self.assertEqual(mod._axis_base("agent-coordination:critique"), "agent_coordination")
        self.assertFalse(mod._is_probe_axis("probe:"))
        self.assertFalse(mod._is_probe_axis("probe:   "))
        self.assertTrue(mod._is_probe_axis("probe:landscape"))
        with self.assertRaises(ValueError):
            mod.build_arxiv_search_query("agents AND (NOT medical)")

        # 2. _load_extra_sources preserves emergent_basins + parses string "false" safely
        with tempfile.TemporaryDirectory() as tmpdir:
            ex_p = Path(tmpdir) / "extra.json"
            ex_p.write_text(
                json.dumps([
                    {
                        "title": "Blog With Emergent Basin And String False",
                        "url": "https://blog.example.org/post1",
                        "source_type": "blog",
                        "axis": "probe:reports_blogs",
                        "emergent_basins": ["eval_bias"],
                        "full_text_read": "false",
                        "is_critical_or_negative": "false",
                    }
                ]),
                encoding="utf-8",
            )
            loaded = mod._load_extra_sources([str(ex_p)])
            self.assertEqual(loaded[0]["matched_axes"], ["probe:reports_blogs"])
            self.assertEqual(loaded[0]["emergent_basins"], ["eval_bias"])
            self.assertFalse(loaded[0]["full_text_read"])
            self.assertFalse(loaded[0]["is_critical_or_negative"])

        # 3. Same-title arXiv paper and OpenReview thread / blog MUST stay distinct (not merged/erased!)
        paper_vs_or = [
            {"title": "Multi-Agent Debate Fails Without Verification", "arxiv_id": "2502.00001", "source_type": "paper", "url": "https://arxiv.org/abs/2502.00001", "year": cur_yr, "matched_axes": ["probe:landscape"]},
            {"title": "Multi-Agent Debate Fails Without Verification", "source_type": "openreview", "url": "https://openreview.net/forum?id=abc", "year": cur_yr, "matched_axes": ["probe:openreview_repos"]},
            {"title": "Multi-Agent Debate Fails Without Verification", "source_type": "blog", "url": "https://blog.example.org/debate", "year": cur_yr, "matched_axes": ["probe:reports_blogs"]},
        ]
        m_po = mod.merge_and_deduplicate(paper_vs_or, current_year=cur_yr)
        self.assertEqual(len(m_po), 3)
        self.assertEqual({r["source_type"] for r in m_po}, {"paper", "openreview", "blog"})

        # 4. mixed_wide_scan warns and does NOT inflate distinct_basins by unioning probes + basins
        mixed = [
            {"title": f"Mixed Paper {i} Long Enough Title", "url": f"https://example.org/m/{i}", "year": cur_yr, "matched_axes": ["only_basin", "probe:landscape", "probe:critique"], "matched_concepts": ["c1", "c2"]}
            for i in range(6)
        ]
        rep_mix = mod.audit_corpus_diversity(mod.merge_and_deduplicate(mixed, current_year=cur_yr), mode="wide_scan")
        self.assertEqual(rep_mix["clustering_stage"], "mixed_wide_scan")
        self.assertEqual(rep_mix["distinct_basins"], 1)
        self.assertTrue(any("Mixed Stage-1 axes detected" in w for w in rep_mix["warnings"]))

        # 5. emergent_basins: NO silent matched_axes fallback; blocks bridge:/critique:/probe: prefixes; checks >=70% coverage & >=3 micro-clusters
        pretagged_only = [
            {"title": f"Pretagged Paper {i} Long Enough", "url": f"https://example.org/p/{i}", "year": cur_yr, "matched_axes": ["basin_a" if i % 2 == 0 else "basin_b"]}
            for i in range(10)
        ]
        rep_no_eb = mod.audit_corpus_diversity(mod.merge_and_deduplicate(pretagged_only, current_year=cur_yr), mode="emergent_basins")
        self.assertEqual(rep_no_eb["distinct_basins"], 0)
        self.assertTrue(any("No bottom-up emergent basins tagged" in w for w in rep_no_eb["warnings"]))

        sparse_eb = []
        for i in range(12):
            rec = {"title": f"Clustered Source {i} Long Enough", "url": f"https://example.org/c/{i}", "year": cur_yr, "source_type": "blog" if i == 0 else "paper", "abstract": "Method fails to beat baseline." if i < 4 else "Study.", "matched_axes": ["probe:landscape"]}
            if i < 4:
                rec["emergent_basins"] = ["lever_alpha"]
            elif i < 6:
                rec["emergent_basins"] = ["lever_beta", "bridge:control", "critique:foo"]
            sparse_eb.append(rec)
        rep_sp = mod.audit_corpus_diversity(mod.merge_and_deduplicate(sparse_eb, current_year=cur_yr), mode="emergent_basins")
        self.assertEqual(set(rep_sp["emergent_basin_counts"].keys()), {"lever_alpha", "lever_beta"})
        self.assertTrue(any("Sparse emergent-basin clustering" in w for w in rep_sp["warnings"]))
        self.assertTrue(any("Micro-cluster risk" in w for w in rep_sp["warnings"]))

        # 6. scoop_check strips snowball suffixes; basin_jump accepts bridge:* and warns when grey-lit == 0
        sb_scoop = [
            {"title": "Seed Paper One Long Enough", "year": cur_yr, "matched_axes": ["eval:direct"], "matched_concepts": ["c1", "c2"]},
            {"title": "Forward Cite Paper Two Long Enough", "year": cur_yr, "matched_axes": ["eval:direct:forward_cite"], "matched_concepts": ["c1", "c2"]},
        ]
        rep_sbsc = mod.audit_corpus_diversity(mod.merge_and_deduplicate(sb_scoop, current_year=cur_yr), mode="scoop_check")
        self.assertEqual(rep_sbsc["distinct_basins"], 1)

        bj_bridge = [
            {"title": f"Bridge Jump Paper {i} Long Enough", "year": cur_yr, "abstract": "Fails to beat baseline.", "matched_axes": ["bridge:control_theory"], "matched_concepts": ["lyapunov stability"]}
            for i in range(10)
        ]
        rep_bj = mod.audit_corpus_diversity(mod.merge_and_deduplicate(bj_bridge, current_year=cur_yr), mode="basin_jump")
        self.assertEqual(rep_bj["distinct_basins"], 1)
        self.assertFalse(any("No real problem basin" in w for w in rep_bj["warnings"]))
        self.assertTrue(any("No non-paper frontier sources" in w for w in rep_bj["warnings"]))

        # 7. render_markdown_table displays Emergent Basins column and escapes '|' in URLs
        md_eb = mod.render_markdown_table(
            [{"title": "Paper With Pipe URL", "url": "https://example.org/a|b", "year": cur_yr, "matched_axes": [], "emergent_basins": ["lever_alpha"]}],
            rep_sp,
            limit=5,
        )
        self.assertIn("| Emergent Basins |", md_eb)
        self.assertIn("`lever_alpha`", md_eb)
        self.assertIn("https://example.org/a%7Cb", md_eb)
        self.assertNotIn("``", md_eb)

    def test_v400_lit_harvest_longitudinal_trajectory_and_era_span(self):
        mod = _load_module("lit_harvest_v400", LIT_HARVEST)
        cur_yr = datetime.date.today().year

        # 1. Recent-only wide_scan (era_span < 4, foundational < 2) MUST trigger longitudinal trajectory warnings!
        recent_only = [
            {
                "title": f"Recent Only Arxiv Paper Number {i}",
                "url": f"https://example.org/r/{i}",
                "source_type": "blog" if i == 0 else "paper",
                "year": cur_yr if i % 2 == 0 else cur_yr - 1,
                "abstract": "Fails to beat baseline." if i < 4 else "Empirical study.",
                "matched_axes": [["probe:landscape", "probe:critique", "probe:reports_blogs"][i % 3]],
                "matched_concepts": [f"concept_{i % 2}"],
            }
            for i in range(32)
        ]
        rep_ro = mod.audit_corpus_diversity(mod.merge_and_deduplicate(recent_only, current_year=cur_yr), mode="wide_scan")
        self.assertLess(rep_ro["era_span_years"], 4)
        self.assertTrue(any("Shallow historical trajectory" in w for w in rep_ro["warnings"]))
        self.assertTrue(any("Narrow time horizon" in w for w in rep_ro["warnings"]))

        # 2. Multi-era wide_scan with probe:trajectory + >=2 foundational + >=4 yr span passes cleanly & renders Era span
        multi_era = []
        for i in range(32):
            yr = cur_yr - 6 if i < 6 else (cur_yr - 2 if i < 16 else cur_yr)
            ax = "probe:trajectory" if i < 6 else ["probe:landscape", "probe:critique", "probe:reports_blogs"][i % 3]
            multi_era.append({
                "title": f"Multi Era Source Number {i} Analysis",
                "url": f"https://example.org/me/{i}",
                "source_type": "blog" if ax == "probe:reports_blogs" else "paper",
                "year": yr,
                "paradigm_era": "Era 1" if i < 6 else "Era 3",
                "abstract": "Fails to beat baseline." if i % 5 == 0 else "Empirical study.",
                "matched_axes": [ax],
                "matched_concepts": [f"concept_prim_{i % 3}"],
            })
        merged_me = mod.merge_and_deduplicate(multi_era, current_year=cur_yr)
        rep_me = mod.audit_corpus_diversity(merged_me, mode="wide_scan")
        self.assertEqual(rep_me["era_span_years"], 6)
        self.assertGreaterEqual(rep_me["trajectory_sources"], 6)
        self.assertEqual(rep_me["warnings"], [])
        self.assertEqual(next(p for p in merged_me if p["year"] == cur_yr - 6)["paradigm_era"], "Era 1")
        md_me = mod.render_markdown_table(merged_me, rep_me, limit=5)
        self.assertIn("**Era span:** 6 yrs", md_me)

    def test_v410_lit_harvest_dead_end_since_year_arxiv_and_dedup_fixes(self):
        mod = _load_module("lit_harvest_v410", LIT_HARVEST)
        cur_yr = datetime.date.today().year

        # 1. C5: Per-query since_year override (null bypasses global --since-year; *:dead_end & probe:trajectory auto-bypass!)
        self.assertIsNone(mod.resolve_query_since_year("scoop:dead_end", 2025, False, None))
        self.assertIsNone(mod.resolve_query_since_year("probe:trajectory", 2025, False, None))
        self.assertIsNone(mod.resolve_query_since_year("scoop:historical", 2025, False, None))
        self.assertIsNone(mod.resolve_query_since_year("scoop:direct", 2025, True, None))
        self.assertEqual(mod.resolve_query_since_year("scoop:direct", 2025, True, 2018), 2018)
        self.assertEqual(mod.resolve_query_since_year("scoop:direct", 2025, False, None), 2025)

        with tempfile.TemporaryDirectory() as tmpdir:
            sy_qf = Path(tmpdir) / "sy.json"
            sy_qf.write_text(
                json.dumps({
                    "queries": [
                        {"axis": "scoop:direct", "query": "multi agent debate", "since_year": None},
                        {"axis": "scoop:old", "query": "ensemble correlation", "since_year": 2015},
                    ]
                }),
                encoding="utf-8",
            )
            parsed_sy = mod._parse_query_entries([], str(sy_qf))
            self.assertTrue(parsed_sy[0]["since_year_set"])
            self.assertIsNone(parsed_sy[0]["since_year"])
            self.assertEqual(parsed_sy[1]["since_year"], 2015)

            bad_sy = Path(tmpdir) / "bad_sy.json"
            bad_sy.write_text(json.dumps([{"axis": "a", "query": "q", "since_year": "abc"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                mod._parse_query_entries([], str(bad_sy))

        # 2. H6 + H7: query_arxiv catches ValueError instead of crashing; top-level (a OR b) OR (c OR d) gets outer parens!
        items_err, err_msg = mod.query_arxiv("NOT invalid", "a", max_results=2)
        self.assertEqual(items_err, [])
        self.assertIsNotNone(err_msg)
        self.assertIn("arXiv query failed", err_msg)

        q_multi_or = mod.build_arxiv_search_query("(debate OR deliberation) OR (voting OR consensus)", categories=["cs.LG"])
        self.assertTrue(q_multi_or.startswith("((all:debate OR all:deliberation) OR (all:voting OR all:consensus)) AND (cat:cs.LG)"))

        # 3. H8 + H10: Out-of-range future year 2099 warns & does NOT spoof era_span_years; "March 2022" sorts below "2026-05-01"
        weird_dates = [
            {"title": "Future Typo Paper Long Enough Title", "year": 2099, "published_date": "2099-01-01", "matched_axes": ["probe:landscape"], "matched_concepts": ["c1"]},
            {"title": "March Text Date Paper Long Enough", "year": 2022, "published_date": "March 2022", "matched_axes": ["probe:landscape"], "matched_concepts": ["c1"]},
            {"title": "Valid Recent ISO Paper Long Enough", "year": cur_yr, "published_date": f"{cur_yr}-05-01", "matched_axes": ["probe:critique"], "matched_concepts": ["c2"]},
        ]
        m_wd = mod.merge_and_deduplicate(weird_dates, current_year=cur_yr)
        rep_wd = mod.audit_corpus_diversity(m_wd, mode="scoop_check", current_year=cur_yr)
        self.assertLessEqual(rep_wd["era_span_years"], cur_yr - 2022)
        self.assertTrue(any("Out-of-range publication year" in w for w in rep_wd["warnings"]))
        m_rec = mod.merge_and_deduplicate(weird_dates[1:], current_year=cur_yr, sort_mode="recent")
        self.assertEqual(m_rec[0]["title"], "Valid Recent ISO Paper Long Enough")

        # 4. M1 + M2: Underscored trajectory axis & paradigm_era counted; 3-record same-title (paper + 2 openreview, 2nd with no URL) merges only the 2 openreview via multi-slot alias_to_keys!
        tri_rec = [
            {"title": "Shared Title Three Way Dedup Test", "arxiv_id": "2501.00001", "source_type": "paper", "url": "https://arxiv.org/abs/2501.00001", "year": cur_yr, "matched_axes": ["probe_trajectory"]},
            {"title": "Shared Title Three Way Dedup Test", "source_type": "openreview", "url": "https://openreview.net/forum?id=aaa", "year": cur_yr, "paradigm_era": "Era 2", "matched_axes": ["probe:openreview_repos"]},
            {"title": "Shared Title Three Way Dedup Test", "source_type": "openreview", "url": None, "year": cur_yr, "matched_axes": ["probe:critique"]},
        ]
        m_tri = mod.merge_and_deduplicate(tri_rec, current_year=cur_yr)
        self.assertEqual(len(m_tri), 2)
        rep_tri = mod.audit_corpus_diversity(m_tri, mode="scoop_check", current_year=cur_yr)
        self.assertEqual(rep_tri["trajectory_sources"], 2)

        # 5. M4: basin_jump with BOTH a real basin AND bridge:* counts both!
        bj_both = [
            {"title": f"Real Basin Paper {i} Long Enough", "year": cur_yr, "matched_axes": ["new_basin"], "matched_concepts": ["c1"]}
            for i in range(4)
        ] + [
            {"title": f"Donor Bridge Paper {i} Long Enough", "year": cur_yr - 3, "matched_axes": ["bridge:psychometrics"], "matched_concepts": ["c2"]}
            for i in range(4)
        ]
        rep_bjb = mod.audit_corpus_diversity(mod.merge_and_deduplicate(bj_both, current_year=cur_yr), mode="basin_jump", current_year=cur_yr)
        self.assertEqual(rep_bjb["distinct_basins"], 2)

        # 6. M3 & --strict: audit-corpus non-JSON stdout prints Era span & trajectory; --strict exits 1 on warnings!
        with tempfile.TemporaryDirectory() as tmpdir:
            corp_p = Path(tmpdir) / "corp.json"
            corp_p.write_text(json.dumps(m_tri), encoding="utf-8")
            res_txt = subprocess.run(
                [sys.executable, str(LIT_HARVEST), "audit-corpus", "--input", str(corp_p), "--mode", "wide_scan"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_txt.returncode, 0, res_txt.stderr)
            self.assertIn("Era span:", res_txt.stdout)
            self.assertIn("trajectory=", res_txt.stdout)

            res_strict = subprocess.run(
                [sys.executable, str(LIT_HARVEST), "audit-corpus", "--input", str(corp_p), "--mode", "wide_scan", "--strict"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_strict.returncode, 1)


    def test_v500_fast_track_mode_audits_lean_targeted_corpus_cleanly(self):
        mod = _load_module("lit_harvest_v500", LIT_HARVEST)
        cur_yr = datetime.date.today().year
        ft_corpus = [
            {
                "title": f"Fast Track Targeted Source {i} Analysis",
                "url": f"https://example.org/ft/{i}",
                "source_type": "blog" if i == 0 else "paper",
                "year": cur_yr - 5 if i == 1 else cur_yr,
                "abstract": "Fails to beat matched-compute baseline." if i == 2 else "Empirical study.",
                "matched_axes": ["scoop:dead_end" if i == 1 else "sota_eval"],
                "matched_concepts": ["verifier-guided parallel pruning"],
            }
            for i in range(10)
        ]
        rep_ft = mod.audit_corpus_diversity(mod.merge_and_deduplicate(ft_corpus, current_year=cur_yr), mode="fast_track", current_year=cur_yr)
        self.assertEqual(rep_ft["warnings"], [])

        rep_thin = mod.audit_corpus_diversity(mod.merge_and_deduplicate(ft_corpus[:4], current_year=cur_yr), mode="fast_track", current_year=cur_yr)
        self.assertTrue(any("Thin fast-track scan" in w for w in rep_thin["warnings"]))

    def test_v520_lit_harvest_hardening_axes_dedup_dates_openalex_and_scoop_dead_end(self):
        mod = _load_module("lit_harvest_v520", LIT_HARVEST)
        cur_yr = datetime.date.today().year

        # H13: fast_track & bridge distinct_basins count sub-axes accurately
        br_multi = [
            {"title": f"Bridge Control Theory Paper {i}", "year": cur_yr - 2, "matched_axes": ["bridge:control_theory"], "matched_concepts": ["lyapunov"], "sources": ["openalex"]}
            for i in range(3)
        ] + [
            {"title": f"Bridge Psychometrics Paper {i}", "year": cur_yr - 2, "matched_axes": ["bridge:psychometrics"], "matched_concepts": ["dif"], "sources": ["openalex"]}
            for i in range(3)
        ]
        rep_brm = mod.audit_corpus_diversity(mod.merge_and_deduplicate(br_multi, current_year=cur_yr), mode="bridge", current_year=cur_yr)
        self.assertEqual(rep_brm["distinct_basins"], 2)

        # H14: _parse_query_entries preserves distinct since_year overrides on same (axis, query)
        with tempfile.TemporaryDirectory() as tmpdir:
            q_dup = Path(tmpdir) / "q_dup.json"
            q_dup.write_text(
                json.dumps([
                    {"axis": "scoop:direct", "query": "test time compute", "since_year": 2025},
                    {"axis": "scoop:direct", "query": "test time compute", "since_year": None},
                ]),
                encoding="utf-8",
            )
            ents = mod._parse_query_entries([], str(q_dup))
            self.assertEqual(len(ents), 2)

            # M12: _load_extra_sources with basin only defaults matched_axes to probe:grey_lit (no mixed_wide_scan!)
            ex_b = Path(tmpdir) / "ex_b.json"
            ex_b.write_text(json.dumps([{"title": "Blog With Basin Only", "url": "https://example.org/b1", "source_type": "blog", "basin": "eval_validity"}]), encoding="utf-8")
            loaded_b = mod._load_extra_sources([str(ex_b)])
            self.assertEqual(loaded_b[0]["matched_axes"], ["probe:grey_lit"])
            self.assertEqual(loaded_b[0]["emergent_basins"], ["eval_validity"])

        # H15: URL dedup merges arxiv_id+url with url-only record; invalid month/day rejected; future 2099 doesn't sort #1
        url_pair = [
            {"title": "Exact Arxiv Paper Long Enough Title", "arxiv_id": "2501.00001", "url": "https://arxiv.org/abs/2501.00001", "year": cur_yr, "matched_axes": ["probe:landscape"]},
            {"title": "Short Blog Mirror Title", "url": "https://arxiv.org/abs/2501.00001/", "source_type": "paper", "year": cur_yr, "matched_axes": ["probe:critique"]},
        ]
        self.assertEqual(len(mod.merge_and_deduplicate(url_pair, current_year=cur_yr)), 1)
        self.assertIsNone(mod._iso_date_key("2026-13-45"))
        fut_sort = mod.merge_and_deduplicate([
            {"title": "Bogus Future 2099 Paper Long Enough", "year": 2099, "published_date": "2099-01-01", "matched_axes": ["a"]},
            {"title": "Valid Current Year Paper Long Enough", "year": cur_yr, "published_date": f"{cur_yr}-04-01", "matched_axes": ["b"]},
        ], current_year=cur_yr, sort_mode="recent")
        self.assertEqual(fut_sort[0]["title"], "Valid Current Year Paper Long Enough")

        # M11: _clean_openalex_query strips cat:cs.LG without leaving dangling operators
        self.assertEqual(mod._clean_openalex_query("(all:debate AND cat:cs.LG)"), "(debate)")
        self.assertEqual(mod._clean_openalex_query("cat:cs.LG AND ti:reasoning"), "reasoning")

        # L5 + scoop dead-end warning: scoop_check warns if trajectory_sources == 0; foundational axis counts as trajectory
        sc_no_hist = [
            {"title": f"Recent Scoop Paper {i} Long Enough", "year": cur_yr, "source_type": "blog" if i == 0 else "paper", "matched_axes": ["scoop:direct" if i % 2 == 0 else "scoop:synonym"], "matched_concepts": [f"c{i % 2}"]}
            for i in range(10)
        ]
        rep_snh = mod.audit_corpus_diversity(mod.merge_and_deduplicate(sc_no_hist, current_year=cur_yr), mode="scoop_check", current_year=cur_yr)
        self.assertTrue(any("No historical dead-end" in w for w in rep_snh["warnings"]))
        sc_no_hist[0]["matched_axes"] = ["scoop:foundational"]
        rep_sh = mod.audit_corpus_diversity(mod.merge_and_deduplicate(sc_no_hist, current_year=cur_yr), mode="scoop_check", current_year=cur_yr)
        self.assertGreaterEqual(rep_sh["trajectory_sources"], 1)
        self.assertEqual(rep_sh["warnings"], [])


if __name__ == "__main__":
    unittest.main()
