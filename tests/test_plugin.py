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

EXPECTED_VERSION = "3.7.0"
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


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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
        self.assertEqual(actual_agents, ["ml-devils-advocate.md", "ml-sac-reviewer.md"])

        for md in ROOT.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            for removed in REMOVED_NAMES:
                self.assertNotIn(removed, text, f"Stale reference '{removed}' found in {md}")

        # Verify SKILL.md CLI blocks are single-line (no bash '\' continuations or hardcoded ${CLAUDE_PLUGIN_ROOT})
        for skill_name in EXPECTED_SKILLS:
            text = (ROOT / "skills" / skill_name / "SKILL.md").read_text(encoding="utf-8")
            self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", text, f"Hardcoded ${{CLAUDE_PLUGIN_ROOT}} breaks PowerShell/Antigravity in {skill_name}")
            self.assertNotRegex(text, r"\\\s*\n\s*--", f"Backslash line continuation breaks PowerShell in {skill_name}")

    def test_skills_rules_and_readonly_sac_agent(self):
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

        for agent_name in ("ml-devils-advocate", "ml-sac-reviewer"):
            agent_text = (ROOT / "agents" / f"{agent_name}.md").read_text(encoding="utf-8")
            self.assertTrue(agent_text.startswith("---\n"), f"{agent_name}.md missing YAML frontmatter")
            self.assertIn(f"name: {agent_name}", agent_text)
            tools_match = re.search(r"^tools:\s*(.+)$", agent_text, re.M)
            self.assertIsNotNone(tools_match, f"{agent_name}.md missing tools list")
            self.assertEqual([t.strip() for t in tools_match.group(1).split(",")], ["Read", "Grep", "Glob"])

        # Ensure prompt-templates.md does not hardcode old global LLM basins in Jump B
        pt_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "references" / "prompt-templates.md").read_text(encoding="utf-8")
        self.assertNotIn("evaluation_validity, agent_coordination", pt_text)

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

    def test_rejects_empty_list_dict_nan_bypasses_and_missing_lit_audit(self):
        self.assertEqual(self._run({}, ["--json"]).returncode, 1)
        self.assertEqual(self._run_raw("{bad json").returncode, 2)

        # Empty list/dict must NOT pass required fields, and NaN must NOT pass budgets
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["first_experiment"]["one_sentence_hypothesis"] = []
        spec["first_experiment"]["key_control"] = {}
        spec["first_experiment"]["resource_estimate"]["api_cost_usd"] = "NaN"
        del spec["lit_review_audit"]
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("one_sentence_hypothesis is missing or empty", errs)
        self.assertIn("key_control is missing or empty", errs)
        self.assertIn("api_cost_usd must be a non-negative finite number", errs)
        self.assertIn("lit_review_audit is required", errs)

    def test_cumulative_stage_a_plus_stage_b_budget_and_stage_b_flag(self):
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["user_resources"]["api_budget_usd"] = 150
        spec["first_experiment"]["resource_estimate"]["api_cost_usd"] = 30
        spec["stage_b_spotlight_plan"]["resource_estimate"]["api_cost_usd"] = 140
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("Cumulative API budget violation", errs)

        # experiment_stage="stage_b" must NOT emit Oversized Stage A warning
        stage_b_run = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del stage_b_run["stage_b_spotlight_plan"]
        stage_b_run["first_experiment"]["experiment_stage"] = "stage_b"
        stage_b_run["first_experiment"]["resource_estimate"]["api_cost_usd"] = 120
        res_sb = self._run(stage_b_run, ["--json"])
        self.assertEqual(res_sb.returncode, 0, res_sb.stdout)
        warns = " | ".join(json.loads(res_sb.stdout)["warnings"])
        self.assertNotIn("Oversized Stage A", warns)

    def test_lit_review_impossible_counts_and_non_string_queries(self):
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["lit_review_audit"] = {
            "wide_scan_papers": 10,
            "full_text_papers_read": 25,
            "critical_negative_papers": -1,
            "basins_covered": [None, 123],
            "scoop_check_done": True,
            "scoop_check_queries": ["same", "SAME"],
        }
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        rep = json.loads(res.stdout)
        errs = " | ".join(rep["errors"])
        warns = " | ".join(rep["warnings"])
        self.assertIn("impossible counts: full_text_papers_read", errs)
        self.assertIn("critical_negative_papers=-1", errs)
        self.assertIn("basins_covered must be a list of non-empty basin strings", errs)
        self.assertIn("fewer than 2 distinct queries", warns)

    def test_blackbox_gradient_free_and_unrelated_negation_and_bool_gpu(self):
        # gradient-free must NOT trigger hard error
        ok = {
            "target_track": "main_spotlight_oral",
            "model_access": "black-box",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Gradient-free black-box search law",
                    "basin": "inference_scaling",
                    "archetype": "scaling_or_structural_law",
                    "hallway_pitch": "Gradient-free search follows a predictable scaling law across black-box APIs.",
                    "sac_significance_pitch": "Establishes a clean scaling law for gradient-free search across black-box models.",
                    "mechanism": "Uses gradient-free zeroth-order sampling on text outputs.",
                    "predictions": {"t1": "up", "t2": "flat"},
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Random restarts.", "predictions": {"t1": "flat", "t2": "flat"}},
            ],
        }
        res_ok = self._run(ok, ["--json"])
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout)
        self.assertEqual(json.loads(res_ok.stdout)["errors"], [])

        # Unrelated negation ("no extra tokens we extract hidden states") MUST still fail!
        bad = json.loads(json.dumps(ok))
        bad["hypotheses"][0]["mechanism"] = "With no extra tokens we extract hidden states from layer 12."
        res_bad = self._run(bad, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        self.assertTrue(any("Model-access contradiction" in e for e in json.loads(res_bad.stdout)["errors"]))

        # gpu_count=False must error as invalid gpu_count (not silently coerce to 0)
        bad_bool = json.loads(json.dumps(ok))
        del bad_bool["model_access"]
        bad_bool["user_resources"] = {"gpu_count": False, "available_apis": ["OPENAI_API_KEY"]}
        res_bool = self._run(bad_bool, ["--json"])
        self.assertEqual(res_bool.returncode, 1)
        self.assertTrue(any("gpu_count=False" in e for e in json.loads(res_bool.stdout)["errors"]))

    def test_strict_directions_fuzzy_falsified_and_consensus_refutation_pivot(self):
        # Reject null and unrecognized direction strings
        bad_dir = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {
                    "id": "H1",
                    "basin": "inference_scaling",
                    "archetype": "minimal_mechanism",
                    "hallway_pitch": "Clean pitch.",
                    "sac_significance_pitch": "Broad impact.",
                    "mechanism": "M1",
                    "predictions": {"t1": "modest_gain", "t2": None},
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "M2", "predictions": {"t1": "strong_gain", "t2": "flat"}},
            ],
        }
        res_dir = self._run(bad_dir, ["--json"])
        self.assertEqual(res_dir.returncode, 1)
        errs = " | ".join(json.loads(res_dir.stdout)["errors"])
        self.assertIn("unrecognized direction 'modest_gain'", errs)
        self.assertIn("must be a non-empty directional string", errs)

        # Fuzzy falsified repetition & missing basin bypass caught; consensus_refutation_pivot=true allowed!
        pivot_spec = {
            "target_track": "main_spotlight_oral",
            "iteration_context": {
                "round": 3,
                "parent_hypothesis": "Unverified multi-agent debate beats sampling",
                "parent_basin": "agent_coordination",
                "consecutive_same_basin_rounds": 2,
                "observed_outcome": "null_or_negative",
                "consensus_refutation_pivot": True,
                "key_lesson": "Two clean nulls prove debate fails at equal budget.",
                "falsified_hypotheses": ["Unverified multi-agent debate beats matched sampling"],
                "abandoned_basins": [],
            },
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Published multi-agent debate claims collapse under dollar parity",
                    "basin": "agent_coordination",
                    "archetype": "consensus_refutation",
                    "hallway_pitch": "Multi-agent debate collapses under exact dollar parity across two model families.",
                    "sac_significance_pitch": "Refutes a widely cited multi-agent paradigm across benchmarks via exact matched-dollar evaluation.",
                    "mechanism": "Matched-budget best-of-N equals debate across verifiable tasks.",
                    "predictions": {"matched_usd_gap": "flat", "unmatched_usd_gap": "up"},
                },
                {"id": "H2", "is_mundane_baseline": True, "mechanism": "Prompt sensitivity.", "predictions": {"matched_usd_gap": "up", "unmatched_usd_gap": "up"}},
            ],
        }
        res_piv = self._run(pivot_spec, ["--json"])
        self.assertEqual(res_piv.returncode, 0, res_piv.stdout)
        self.assertEqual(json.loads(res_piv.stdout)["errors"], [])

        # Without consensus_refutation_pivot=True, staying in parent_basin OR fuzzy-repeating falsified title errors!
        bad_tun = json.loads(json.dumps(pivot_spec))
        bad_tun["iteration_context"]["consensus_refutation_pivot"] = False
        bad_tun["hypotheses"][0]["name"] = "Adaptive unverified multi-agent debate beats matched sampling"
        res_bad = self._run(bad_tun, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        errs2 = " | ".join(json.loads(res_bad.stdout)["errors"])
        self.assertIn("closely repeats falsified hypothesis", errs2)
        self.assertIn("local-minimum tunneling violation", errs2)

    def test_devils_advocate_audit_and_interest_area_custom_basins(self):
        # 1. fresh_subagent_used=False or missing kill fields MUST error; omitted on main_spotlight_oral MUST warn
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["devils_advocate_audit"] = {
            "fresh_subagent_used": False,
            "strongest_kill_argument": "",
            "how_addressed": "TBD",
        }
        res_bad = self._run(spec, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        errs = " | ".join(json.loads(res_bad.stdout)["errors"])
        self.assertIn("fresh_subagent_used must be true", errs)
        self.assertIn("strongest_kill_argument is missing or empty", errs)
        self.assertIn("placeholder token", errs)

        spec_no_da = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del spec_no_da["devils_advocate_audit"]
        res_warn = self._run(spec_no_da, ["--json"])
        self.assertEqual(res_warn.returncode, 0, res_warn.stdout)
        warns = " | ".join(json.loads(res_warn.stdout)["warnings"])
        self.assertIn("devils_advocate_audit missing", warns)

        # 2. Domain-specific orthogonal basins derived from non-LLM interest_areas pass cleanly with 0 errors & 0 warnings
        bio_spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bio_spec["interest_areas"] = ["de novo protein design", "biophysical oracle evaluation"]
        bio_spec["lit_review_audit"]["basins_covered"] = [
            "symmetry_and_physical_inductive_bias",
            "oracle_and_surrogate_shift",
            "in_silico_vs_wet_lab_eval_validity",
        ]
        bio_spec["hypotheses"][0]["basin"] = "oracle_and_surrogate_shift"
        res_bio = self._run(bio_spec, ["--json"])
        self.assertEqual(res_bio.returncode, 0, res_bio.stdout)
        rep_bio = json.loads(res_bio.stdout)
        self.assertEqual(rep_bio["errors"], [])
        self.assertEqual(rep_bio["warnings"], [])

    def test_cross_domain_synthesis_and_hindsight_obviousness_checks(self):
        # 1. Cross-domain synthesis ("Combines X and Y" with cross_domain_bridge) must NOT trigger incremental warning
        synth = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        synth["hypotheses"][0]["cross_domain_bridge"] = "OS virtual-memory paging -> non-contiguous KV-cache block allocation"
        synth["hypotheses"][0]["sac_significance_pitch"] = (
            "Combines OS virtual-memory paging and LLM KV-cache management to eliminate memory fragmentation across serving engines."
        )
        res_synth = self._run(synth, ["--json"])
        self.assertEqual(res_synth.returncode, 0, res_synth.stdout)
        rep_synth = json.loads(res_synth.stdout)
        self.assertEqual(rep_synth["errors"], [])
        self.assertEqual(rep_synth["warnings"], [])

        # 2. Lazy same-subfield "Combines X and Y" mashup MUST still trigger incremental warning
        mashup = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        mashup["hypotheses"][0]["archetype"] = "minimal_mechanism"
        mashup["hypotheses"][0]["sac_significance_pitch"] = "Combines LoRA and cosine temperature scheduling for small gains on one dataset."
        res_mash = self._run(mashup, ["--json"])
        self.assertEqual(res_mash.returncode, 0, res_mash.stdout)
        self.assertTrue(any("incremental/poster-ceiling" in w for w in json.loads(res_mash.stdout)["warnings"]))

        # 3. why_natural_in_hindsight: omitted warns, empty errors; missing anti_niche_audit on workshop_oral warns
        no_hindsight = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del no_hindsight["first_experiment"]["anti_niche_audit"]["why_natural_in_hindsight"]
        res_nh = self._run(no_hindsight, ["--json"])
        self.assertEqual(res_nh.returncode, 0)
        self.assertTrue(any("why_natural_in_hindsight missing" in w for w in json.loads(res_nh.stdout)["warnings"]))

        empty_hindsight = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        empty_hindsight["first_experiment"]["anti_niche_audit"]["why_natural_in_hindsight"] = ""
        res_eh = self._run(empty_hindsight, ["--json"])
        self.assertEqual(res_eh.returncode, 1)
        self.assertTrue(any("why_natural_in_hindsight is empty" in e for e in json.loads(res_eh.stdout)["errors"]))

        ws_no_audit = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ws_no_audit["target_track"] = "workshop_oral"
        ws_no_audit["workshop_justification"] = "Targeting ICLR Evaluation Workshop Oral."
        del ws_no_audit["first_experiment"]["anti_niche_audit"]
        res_ws = self._run(ws_no_audit, ["--json"])
        self.assertEqual(res_ws.returncode, 0)
        self.assertTrue(any("anti_niche_audit missing on workshop_oral" in w for w in json.loads(res_ws.stdout)["warnings"]))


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

    def test_exact_welch_df_small_sample_and_holm_bonferroni_and_zero_variance(self):
        # n=3 with t=2.205 (df=4, true two-sided p=0.0921 > 0.05) MUST NOT be STRONG_SUPPORT!
        small_n = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.62,ok\nbaseline,3,0.58,ok\n"
            "treat,1,0.636,ok\ntreat,2,0.656,ok\ntreat,3,0.616,ok\n"
        )
        res = self._run_file(small_n, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res.returncode, 0, res.stdout)
        rep = json.loads(res.stdout)
        self.assertAlmostEqual(rep["welch_df"], 4.0, places=1)
        self.assertGreater(rep["t_crit_05"], 2.75)
        self.assertGreater(rep["p_value"], 0.08)
        self.assertEqual(rep["iteration_branch"], "INCONCLUSIVE_LOW_POWER")

        # Zero variance (std=0) must NOT silently return STRONG_SUPPORT without --deterministic-eval
        zero_var = (
            "condition,seed,accuracy,status\n"
            "baseline,1,0.600,ok\nbaseline,2,0.600,ok\nbaseline,3,0.600,ok\n"
            "treat,1,0.601,ok\ntreat,2,0.601,ok\ntreat,3,0.601,ok\n"
        )
        res_zv = self._run_file(zero_var, ".csv", ["--metric", "accuracy", "--direction", "higher", "--json"])
        self.assertEqual(res_zv.returncode, 0)
        rep_zv = json.loads(res_zv.stdout)
        self.assertEqual(rep_zv["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertTrue(any("Zero variance" in w for w in rep_zv["warnings"]))

    def test_survivorship_bias_negative_controls_subgroups_and_tost(self):
        # Survivorship bias: 50% timeouts dropped -> warning & NOT STRONG_SUPPORT; with --fail-value 0.0 -> NULL_OR_NEGATIVE
        surv_csv = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.61,ok\nbaseline,3,0.59,ok\nbaseline,4,0.60,ok\nbaseline,5,0.60,ok\nbaseline,6,0.60,ok\n"
            "agent,1,0.80,ok\nagent,2,0.81,ok\nagent,3,0.79,ok\nagent,4,0.00,timeout\nagent,5,0.00,timeout\nagent,6,0.00,timeout\n"
        )
        res_drop = self._run_file(surv_csv, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--json"])
        rep_drop = json.loads(res_drop.stdout)
        self.assertEqual(rep_drop["iteration_branch"], "INCONCLUSIVE_LOW_POWER")
        self.assertTrue(any("Survivorship bias" in w for w in rep_drop["warnings"]))

        res_itt = self._run_file(surv_csv, ".csv", ["--metric", "pass_at_1", "--direction", "higher", "--fail-value", "0.0", "--json"])
        self.assertEqual(json.loads(res_itt.stdout)["iteration_branch"], "NULL_OR_NEGATIVE")

        # Negative control matching treatment falsifies mechanism -> NULL_OR_NEGATIVE
        ctrl_csv = (
            "condition,seed,pass_at_1,status\n"
            "baseline,1,0.60,ok\nbaseline,2,0.61,ok\nbaseline,3,0.59,ok\n"
            "dummy_control,1,0.72,ok\ndummy_control,2,0.73,ok\ndummy_control,3,0.71,ok\n"
            "verified_agent,1,0.73,ok\nverified_agent,2,0.74,ok\nverified_agent,3,0.72,ok\n"
        )
        res_ctrl = self._run_file(
            ctrl_csv, ".csv",
            ["--metric", "pass_at_1", "--direction", "higher", "--control-labels", "dummy_control", "--json"],
        )
        rep_ctrl = json.loads(res_ctrl.stdout)
        self.assertEqual(rep_ctrl["iteration_branch"], "NULL_OR_NEGATIVE")
        self.assertTrue(any("Negative-control failure" in w for w in rep_ctrl["warnings"]))

        # Subgroup heterogeneity -> PARTIAL_OR_REGIME_SPECIFIC
        sg_csv = (
            "condition,domain,seed,pass_at_1,status\n"
            "baseline,coding,1,0.50,ok\nbaseline,coding,2,0.51,ok\nbaseline,coding,3,0.49,ok\n"
            "baseline,math,1,0.50,ok\nbaseline,math,2,0.51,ok\nbaseline,math,3,0.49,ok\n"
            "agent,coding,1,0.80,ok\nagent,coding,2,0.81,ok\nagent,coding,3,0.79,ok\n"
            "agent,math,1,0.45,ok\nagent,math,2,0.46,ok\nagent,math,3,0.44,ok\n"
        )
        res_sg = self._run_file(
            sg_csv, ".csv",
            ["--metric", "pass_at_1", "--direction", "higher", "--subgroup-col", "domain", "--json"],
        )
        rep_sg = json.loads(res_sg.stdout)
        self.assertEqual(rep_sg["iteration_branch"], "PARTIAL_OR_REGIME_SPECIFIC")
        self.assertTrue(rep_sg["subgroup_summary"]["coding"]["significant_win"])
        self.assertFalse(rep_sg["subgroup_summary"]["math"]["significant_win"])

    def test_zero_baseline_cost_parity_and_malformed_csv_overflow(self):
        # Zero baseline metric (rel_pct=None, no bogus small-gain warning) + zero baseline cost vs $5 treatment
        zero_base = (
            "condition,seed,score,api_cost_usd,status\n"
            "baseline,1,0.0,0.0,ok\nbaseline,2,0.0,0.0,ok\nbaseline,3,0.0,0.0,ok\n"
            "agent,1,0.48,5.0,ok\nagent,2,0.50,5.0,ok\nagent,3,0.52,5.0,ok\n"
        )
        res_zb = self._run_file(
            zero_base, ".csv",
            ["--metric", "score", "--direction", "higher", "--cost-col", "api_cost_usd", "--json"],
        )
        rep_zb = json.loads(res_zb.stdout)
        self.assertIsNone(rep_zb["summary"]["agent"]["rel_pct"])
        self.assertFalse(any("gain is small" in w for w in rep_zb["warnings"]))
        self.assertTrue(any("zero-cost baseline" in w for w in rep_zb["warnings"]))
        self.assertEqual(rep_zb["iteration_branch"], "GUARDRAIL_OR_COST_REGRESSION")

        # Extra unquoted comma in CSV row must fail cleanly with exit 2 (not silently shift columns)
        bad_csv = "condition,seed,accuracy,status\nbaseline,1,0.60,ok\nmethod, v2,1,0.80,ok\n"
        res_bad = self._run_file(bad_csv, ".csv", ["--metric", "accuracy", "--direction", "higher"])
        self.assertEqual(res_bad.returncode, 2)
        self.assertIn("extra unquoted delimiter", res_bad.stderr)


class TestLitHarvester(unittest.TestCase):
    def test_arxiv_query_builder_error_entry_and_stance_precision(self):
        mod = _load_module("lit_harvest", LIT_HARVEST)

        q = mod.build_arxiv_search_query("multi-agent LLM debate", since_year=2025, categories=["cs.LG", "cs.AI"])
        self.assertIn('all:"multi-agent"', q)
        self.assertIn(" AND all:LLM AND all:debate", q)
        self.assertIn("(cat:cs.LG OR cat:cs.AI)", q)
        self.assertIn("submittedDate:[202501010000 TO 999912312359]", q)

        # HTTP-200 arXiv error entry MUST raise ValueError
        err_xml = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/api/errors#bad</id><title>Error</title><summary>bad query</summary></entry></feed>'
        with self.assertRaises(ValueError):
            mod.parse_arxiv_atom(err_xml, "a", "q")

        # Stance precision: positive paper with "without", "limitations", "challenging", "inductive bias" is NOT critical
        pos = mod._detect_stance_signals(
            "FastNet: SOTA Vision Transformer",
            "We achieve SOTA without fine-tuning on challenging benchmarks, overcoming prior limitations and inductive bias.",
        )
        self.assertEqual(pos, [])

        # True critical paper IS flagged
        neg = mod._detect_stance_signals(
            "Does Multi-Agent Debate Really Beat Sampling?",
            "Debate fails to outperform matched-budget best-of-N due to verbosity bias.",
        )
        self.assertTrue(len(neg) >= 2)

    def test_transitive_dedup_recency_sort_and_null_author_safety(self):
        mod = _load_module("lit_harvest", LIT_HARVEST)

        # Null author display_name in OpenAlex must not crash
        oa_null = {
            "results": [{
                "id": "https://openalex.org/W1",
                "display_name": "Paper One",
                "publication_year": 2024,
                "doi": "https://doi.org/10.1000/xyz",
                "cited_by_count": 500,
                "authorships": [{"author": {"display_name": None}}],
                "abstract_inverted_index": {"Simple": [0], "test.": [1]},
            }]
        }
        parsed = mod.parse_openalex_works(oa_null, "b1", "q1")
        self.assertEqual(parsed[0]["authors"], [])

        # 3-way transitive dedup: A{arxiv_v1} + B{doi} + C{arxiv_v2, doi} -> 1 merged paper!
        raw = [
            {"title": "Study A", "arxiv_id": "2501.12345v1", "year": 2025, "published_date": "2025-01-10", "sources": ["arxiv"], "matched_axes": ["b1"]},
            {"title": "Study A (Camera Ready)", "doi": "https://doi.org/10.1234/abc", "year": 2025, "cited_by_count": 50, "sources": ["openalex"], "matched_axes": ["b2"]},
            {"title": "Study A", "arxiv_id": "2501.12345v2", "doi": "10.1234/abc", "year": 2025, "sources": ["arxiv"], "matched_axes": ["b3"]},
            {"title": "Brand New Uncited Preprint", "arxiv_id": "2601.99999v1", "year": 2026, "published_date": "2026-01-15", "cited_by_count": None, "sources": ["arxiv"], "matched_axes": ["b1"]},
        ]
        merged = mod.merge_and_deduplicate(raw, current_year=2026, sort_mode="recent")
        self.assertEqual(len(merged), 2)
        # In recency/scoop mode, uncited 2026 arXiv preprint MUST rank FIRST (ahead of 50-cite 2025 paper)
        self.assertEqual(merged[0]["arxiv_id"], "2601.99999")
        study_a = merged[1]
        self.assertEqual(set(study_a["matched_axes"]), {"b1", "b2", "b3"})
        self.assertEqual(study_a["cited_by_count"], 50)

    def test_audit_corpus_cli_dynamic_years_and_invalid_sources(self):
        cur_yr = datetime.date.today().year
        basins = ["agent_coordination", "inference_scaling", "evaluation_validity"]
        good_papers = []
        for i in range(36):
            yr = cur_yr if i % 3 == 0 else (cur_yr - 2 if i % 3 == 1 else cur_yr - 6)
            crit_text = "Method fails to outperform baseline due to verbosity bias." if i % 5 == 0 else "Method improves accuracy."
            good_papers.append({
                "title": f"Paper {i} on {basins[i % 3]}",
                "year": yr,
                "abstract": crit_text,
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

        # Invalid --sources typo must exit 2
        res_src = subprocess.run(
            [sys.executable, str(LIT_HARVEST), "search", "--query", "b1::test", "--sources", "arvix"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res_src.returncode, 2)
        self.assertIn("invalid --sources", res_src.stderr)


if __name__ == "__main__":
    unittest.main()
