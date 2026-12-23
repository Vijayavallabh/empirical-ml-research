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

EXPECTED_VERSION = "4.1.0"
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
            ["ml-basin-ideator.md", "ml-devils-advocate.md", "ml-frontier-scout.md", "ml-sac-reviewer.md"],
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
            self.assertIn("forbid file edits, shell execution, and `.env` access", text)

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
            "ml-basin-ideator": ["Read", "Grep", "Glob"],
            "ml-devils-advocate": ["Read", "Grep", "Glob"],
            "ml-sac-reviewer": ["Read", "Grep", "Glob"],
        }
        for agent_name, exp_tools in expected_agent_tools.items():
            agent_text = (ROOT / "agents" / f"{agent_name}.md").read_text(encoding="utf-8")
            self.assertTrue(agent_text.startswith("---\n"), f"{agent_name}.md missing YAML frontmatter")
            self.assertIn(f"name: {agent_name}", agent_text)
            self.assertIn(".env", agent_text, f"{agent_name}.md must explicitly forbid reading .env")
            tools_match = re.search(r"^tools:\s*(.+)$", agent_text, re.M)
            self.assertIsNotNone(tools_match, f"{agent_name}.md missing tools list")
            self.assertEqual([t.strip() for t in tools_match.group(1).split(",")], exp_tools)

        pt_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "references" / "prompt-templates.md").read_text(encoding="utf-8")
        self.assertNotIn("evaluation_validity, agent_coordination", pt_text)
        self.assertNotIn("lit_harvest.py --mode", pt_text)

        ip_text = (ROOT / "skills" / "ml-result-iteration" / "references" / "iteration-playbooks.md").read_text(encoding="utf-8")
        self.assertNotIn("lit_harvest.py --mode", ip_text)
        self.assertNotIn("lit_harvest.py --sort", ip_text)

        # v3.14.0 anti-static-taxonomy checks: ZERO pre-baked domain basin lookup tables or hardcoded --arxiv-cats defaults
        ar_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "references" / "archetypes-and-resources.md").read_text(encoding="utf-8")
        for static_slug in (
            "reward_and_verifier_design",
            "sim_to_real_and_embodiment_transfer",
            "symmetry_and_physical_inductive_bias",
            "feature_geometry_and_superposition",
            "Illustrative Examples",
        ):
            self.assertNotIn(static_slug, ar_text, f"Static pre-baked basin list '{static_slug}' must not appear in archetypes-and-resources.md")
        sk1_text = (ROOT / "skills" / "ml-spotlight-hypothesis" / "SKILL.md").read_text(encoding="utf-8")
        sk2_text = (ROOT / "skills" / "ml-result-iteration" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("--arxiv-cats cs.LG", sk1_text, "Stage-1 wide_scan must stay unchained without hardcoded ML --arxiv-cats")
        self.assertIn("emergent_basins.md", sk1_text)
        self.assertIn("emergent_basins.md", sk2_text)

        # v4.1.0 schema polarity & consistency checks
        s1 = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        a2 = next(a for a in s1["hypotheses"][0]["first_principles_assumptions"] if a["id"] == "A2")
        self.assertEqual(a2["kind"], "unspoken_era_axiom")
        self.assertNotIn("cannot", a2["assumption"].lower())
        s2_raw = NEXT_ROUND_SCHEMA.read_text(encoding="utf-8")
        self.assertNotIn("AlpacaEval 2.0", s2_raw)
        s2 = json.loads(s2_raw)
        self.assertEqual(s2["hypotheses"][0]["evolutionary_role"], "foundational_diagnostic")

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

    def test_rejects_empty_numeric_nan_enum_and_missing_required_audits(self):
        self.assertEqual(self._run({}, ["--json"]).returncode, 1)
        self.assertEqual(self._run_raw("{bad json").returncode, 2)

        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["model_access"] = "blackbox_typo"
        spec["grounding_mode"] = "abstract-only"
        spec["first_experiment"]["experiment_stage"] = "stage-b"
        spec["first_experiment"]["one_sentence_hypothesis"] = 123
        spec["first_experiment"]["key_control"] = {}
        spec["first_experiment"]["resource_estimate"]["api_cost_usd"] = "NaN"
        del spec["lit_review_audit"]
        del spec["devils_advocate_audit"]
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        errs = " | ".join(json.loads(res.stdout)["errors"])
        self.assertIn("Invalid model_access", errs)
        self.assertIn("Invalid grounding_mode", errs)
        self.assertIn("experiment_stage='stage-b' invalid", errs)
        self.assertIn("one_sentence_hypothesis is missing or empty", errs)
        self.assertIn("key_control is missing or empty", errs)
        self.assertIn("api_cost_usd must be a non-negative finite number", errs)
        self.assertIn("lit_review_audit is required", errs)
        self.assertIn("devils_advocate_audit is required", errs)

    def test_cumulative_stage_a_plus_stage_b_budget_timeline_and_stage_b_no_double_count(self):
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["user_resources"]["api_budget_usd"] = 150
        spec["first_experiment"]["resource_estimate"]["api_cost_usd"] = 30
        spec["stage_b_spotlight_plan"]["resource_estimate"]["api_cost_usd"] = 140
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        self.assertIn("Cumulative API budget violation", " | ".join(json.loads(res.stdout)["errors"]))

        # Timeline infeasibility: 300 GPU-hours on 1 GPU in 7 days (> 168h)
        tl = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        tl["model_access"] = "open-weights"
        tl["user_resources"] = {"gpu_count": 1, "max_vram_gb": 24, "gpu_hours_budget": 400, "disk_budget_gb": 100, "api_budget_usd": 200, "timeline_days": 7, "available_apis": ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]}
        tl["stage_b_spotlight_plan"]["resource_estimate"]["gpu_hours"] = 200
        tl["stage_b_spotlight_plan"]["resource_estimate"]["min_vram_gb"] = 16
        res_tl = self._run(tl, ["--json"])
        self.assertEqual(res_tl.returncode, 1)
        self.assertIn("Timeline infeasibility", " | ".join(json.loads(res_tl.stdout)["errors"]))

        # experiment_stage="stage_b" with stale stage_b_spotlight_plan MUST NOT double-count as Stage A + Stage B!
        sb_stale = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        sb_stale["user_resources"]["api_budget_usd"] = 150
        sb_stale["hypotheses"][0]["resource_estimate"]["api_cost_usd"] = 120
        sb_stale["first_experiment"]["experiment_stage"] = "stage_b"
        sb_stale["first_experiment"]["resource_estimate"]["api_cost_usd"] = 120
        sb_stale["stage_b_spotlight_plan"]["resource_estimate"]["api_cost_usd"] = 120
        res_sb = self._run(sb_stale, ["--json"])
        self.assertEqual(res_sb.returncode, 0, res_sb.stdout)
        rep_sb = json.loads(res_sb.stdout)
        self.assertEqual(rep_sb["errors"], [])
        self.assertTrue(any("omit stale 'stage_b_spotlight_plan'" in w for w in rep_sb["warnings"]))

    def test_lit_review_impossible_counts_grounding_contradiction_and_split_snooping(self):
        spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        spec["lit_review_audit"] = {
            "wide_scan_papers": 10,
            "full_text_papers_read": 0,
            "critical_negative_papers": -1,
            "basins_covered": ["inference_scaling"],
            "scoop_check_done": True,
            "scoop_check_queries": ["TBD", "tbd"],
        }
        spec["first_experiment"]["evaluation_split_id"] = "stage2_discovery_probe_50"
        res = self._run(spec, ["--json"])
        self.assertEqual(res.returncode, 1)
        rep = json.loads(res.stdout)
        errs = " | ".join(rep["errors"])
        warns = " | ".join(rep["warnings"])
        self.assertIn("grounding_mode='full_text' but lit_review_audit.full_text_papers_read == 0", errs)
        self.assertIn("critical_negative_papers=-1", errs)
        self.assertIn("placeholder token", errs)
        self.assertIn("Split-snooping violation", errs)
        self.assertIn("Uncovered hypothesis basin 'agent_coordination'", warns)

    def test_blackbox_negation_x_free_fix_and_compound_negations(self):
        ok = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ok["model_access"] = "blackbox"  # accepted synonym!
        ok["hypotheses"][0]["mechanism"] = "Uses gradient-free zeroth-order sampling without accessing internal activations or computing gradients, and never requires computing backpropagation."
        res_ok = self._run(ok, ["--json"])
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout)
        self.assertEqual(json.loads(res_ok.stdout)["errors"], [])

        # X-free must NOT negate downstream white-box terms!
        bad1 = json.loads(json.dumps(ok))
        bad1["hypotheses"][0]["mechanism"] = "Uses gradient-free sampling with LoRA adapters and activation patching."
        res_b1 = self._run(bad1, ["--json"])
        self.assertEqual(res_b1.returncode, 1)
        self.assertIn("Model-access contradiction", " | ".join(json.loads(res_b1.stdout)["errors"]))

        bad2 = json.loads(json.dumps(ok))
        bad2["hypotheses"][0]["mechanism"] = "Uses noise-free hidden states for reranking."
        res_b2 = self._run(bad2, ["--json"])
        self.assertEqual(res_b2.returncode, 1)
        self.assertIn("Model-access contradiction", " | ".join(json.loads(res_b2.stdout)["errors"]))

        # Unrelated negation ("With no extra tokens we extract hidden states") MUST still fail!
        bad3 = json.loads(json.dumps(ok))
        bad3["hypotheses"][0]["mechanism"] = "With no extra tokens we extract hidden states from layer 12."
        res_b3 = self._run(bad3, ["--json"])
        self.assertEqual(res_b3.returncode, 1)
        self.assertIn("Model-access contradiction", " | ".join(json.loads(res_b3.stdout)["errors"]))

    def test_anti_tunneling_bypasses_closed_and_stage_a_win_streak_reset(self):
        # 1. Separator rename ("agent-coordination"), non-string basin, and cross-basin pivot leak ALL blocked!
        bad_sep = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        bad_sep["hypotheses"][0]["basin"] = "agent-coordination"
        res_sep = self._run(bad_sep, ["--json"])
        self.assertEqual(res_sep.returncode, 1)
        self.assertIn("re-entered abandoned local-minimum basin 'agent_coordination'", " | ".join(json.loads(res_sep.stdout)["errors"]))

        bad_type = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        bad_type["hypotheses"][0]["basin"] = ["agent_coordination"]
        res_type = self._run(bad_type, ["--json"])
        self.assertEqual(res_type.returncode, 1)
        self.assertIn("basin must be a string", " | ".join(json.loads(res_type.stdout)["errors"]))

        # consensus_refutation_pivot on parent_basin must NOT unlock OTHER older abandoned_basins!
        bad_leak = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        bad_leak["iteration_context"]["parent_basin"] = "inference_scaling"
        bad_leak["iteration_context"]["abandoned_basins"] = ["old_dead_basin"]
        bad_leak["iteration_context"]["consensus_refutation_pivot"] = True
        bad_leak["hypotheses"][0]["basin"] = "old_dead_basin"
        bad_leak["hypotheses"][0]["archetype"] = "consensus_refutation"
        res_leak = self._run(bad_leak, ["--json"])
        self.assertEqual(res_leak.returncode, 1)
        self.assertIn("re-entered abandoned local-minimum basin 'old_dead_basin'", " | ".join(json.loads(res_leak.stdout)["errors"]))

        # Deleting hypotheses on test spec MUST error (cannot bypass Section 1!)
        no_hyps = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        del no_hyps["hypotheses"]
        res_nh = self._run(no_hyps, ["--json"])
        self.assertEqual(res_nh.returncode, 1)
        self.assertIn("must also include 'hypotheses'", " | ".join(json.loads(res_nh.stdout)["errors"]))

        # Stage-A confirmed win resets consecutive_non_confirmed_same_basin_rounds -> 1 non-confirmed Stage-B snag stays allowed!
        r3_ok = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        r3_ok["iteration_context"]["parent_basin"] = "evaluation_validity"
        r3_ok["iteration_context"]["consecutive_non_confirmed_same_basin_rounds"] = 1
        r3_ok["iteration_context"]["observed_outcome"] = "guardrail_or_cost_regression"
        r3_ok["iteration_context"]["abandoned_basins"] = []
        res_r3 = self._run(r3_ok, ["--json"])
        self.assertEqual(res_r3.returncode, 0, res_r3.stdout)
        self.assertEqual(json.loads(res_r3.stdout)["errors"], [])

    def test_cross_domain_synthesis_regex_fix_qualifier_english_and_turn3_portfolio(self):
        # 1. Refutes/Unifies/Bridges (no cross_domain_bridge) MUST exempt "combining X and Y"
        spec_unif = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del spec_unif["hypotheses"][0]["cross_domain_bridge"]
        spec_unif["hypotheses"][0]["sac_significance_pitch"] = (
            "Unifies classical control theory and generative policies by combining Lyapunov bounds and flow matching."
        )
        res_u = self._run(spec_unif, ["--json"])
        self.assertEqual(res_u.returncode, 0, res_u.stdout)
        self.assertEqual(json.loads(res_u.stdout)["warnings"], [])

        # 2. Sentinel cross_domain_bridge ("none" / 123) MUST error and NOT exempt lazy mashup!
        bad_br = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_br["hypotheses"][0]["cross_domain_bridge"] = "none"
        bad_br["hypotheses"][0]["archetype"] = "minimal_mechanism"
        bad_br["hypotheses"][0]["sac_significance_pitch"] = "Combines LoRA and cosine scheduling for small gains and minor tweaks."
        res_br = self._run(bad_br, ["--json"])
        self.assertEqual(res_br.returncode, 1)
        rep_br = json.loads(res_br.stdout)
        self.assertTrue(any("cross_domain_bridge must be a substantive" in e for e in rep_br["errors"]))
        self.assertTrue(any("incremental/poster-ceiling" in w for w in rep_br["warnings"]))

        # 3. Plain English "are driven ... not guided ... poorly informed" must NOT false-trigger QUALIFIER_SUFFIX_RE!
        plain_eng = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        plain_eng["hypotheses"][0]["sac_significance_pitch"] = (
            "Shows models are driven by length, not guided by logic, and remain poorly informed across tasks."
        )
        res_pe = self._run(plain_eng, ["--json"])
        self.assertEqual(res_pe.returncode, 0, res_pe.stdout)
        self.assertEqual(json.loads(res_pe.stdout)["warnings"], [])

        # 4. Turn-3 ideation portfolio with 0 cross-domain candidates triggers variation lock-in warning;
        # workshop_oral missing workshop_justification / devils_advocate_audit / why_natural_in_hindsight MUST error!
        t3_no_bridge = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {"id": "H1", "name": "Idea one", "basin": "b1", "archetype": "minimal_mechanism", "hallway_pitch": "Clean pitch one.", "sac_significance_pitch": "Broad impact one.", "mechanism": "M1", "predictions": {"t1": "up", "t2": "up"}},
                {"id": "H2", "name": "Idea two", "basin": "b2", "archetype": "evaluation_expose", "hallway_pitch": "Clean pitch two.", "sac_significance_pitch": "Broad impact two.", "mechanism": "M2", "predictions": {"t1": "up", "t2": "down"}},
                {"id": "H3", "name": "Idea three", "basin": "b3", "archetype": "consensus_refutation", "hallway_pitch": "Clean pitch three.", "sac_significance_pitch": "Broad impact three.", "mechanism": "M3", "predictions": {"t1": "down", "t2": "up"}},
                {"id": "H4", "is_mundane_baseline": True, "mechanism": "M4", "predictions": {"t1": "flat", "t2": "flat"}},
            ],
        }
        res_t3 = self._run(t3_no_bridge, ["--json"])
        self.assertEqual(res_t3.returncode, 0, res_t3.stdout)
        self.assertTrue(any("Variation lock-in risk" in w for w in json.loads(res_t3.stdout)["warnings"]))

        ws_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ws_bad["target_track"] = "workshop_oral"
        del ws_bad["devils_advocate_audit"]
        del ws_bad["first_experiment"]["anti_niche_audit"]["why_natural_in_hindsight"]
        res_ws = self._run(ws_bad, ["--json"])
        self.assertEqual(res_ws.returncode, 1)
        ws_errs = " | ".join(json.loads(res_ws.stdout)["errors"])
        self.assertIn("requires non-empty 'workshop_justification'", ws_errs)
        self.assertIn("devils_advocate_audit is required", ws_errs)
        self.assertIn("why_natural_in_hindsight is missing or empty", ws_errs)

    def test_first_principles_assumptions_and_distilled_title_enforcement(self):
        # 1. Missing distilled_title or <2 first_principles_assumptions on test spec MUST error
        missing = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del missing["hypotheses"][0]["distilled_title"]
        missing["hypotheses"][0]["first_principles_assumptions"] = [missing["hypotheses"][0]["first_principles_assumptions"][0]]
        res_m = self._run(missing, ["--json"])
        self.assertEqual(res_m.returncode, 1)
        errs_m = " | ".join(json.loads(res_m.stdout)["errors"])
        self.assertIn("missing 'distilled_title'", errs_m)
        self.assertIn("only 1 item(s)", errs_m)

        # 2. Invalid assumption kind, missing if_false, or placeholder MUST error
        bad_a = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_a["hypotheses"][0]["first_principles_assumptions"] = [
            {"id": "A1", "assumption": "Core premise", "kind": "guess", "if_false": ""},
            {"id": "A2", "assumption": "TBD", "kind": "untested_linchpin", "if_false": "Fails."},
        ]
        res_ba = self._run(bad_a, ["--json"])
        self.assertEqual(res_ba.returncode, 1)
        errs_ba = " | ".join(json.loads(res_ba.stdout)["errors"])
        self.assertIn("kind='guess' invalid", errs_ba)
        self.assertIn("if_false is missing or empty", errs_ba)
        self.assertIn("placeholder token", errs_ba)

        # 3. Bloated/qualifier-stacked distilled_title warns; all-verified assumptions (0 linchpins) on test spec MUST error
        bloated = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bloated["hypotheses"][0]["distilled_title"] = (
            "Adaptive Entropy-Gated Cost-Aware Multi-Persona Deliberation With Verified Reranking For Complex Multi-Step Code And Mathematical Reasoning Benchmarks"
        )
        bloated["hypotheses"][0]["first_principles_assumptions"] = [
            {"id": "A1", "assumption": "Models share errors.", "kind": "invariant", "if_false": "Independent errors cancel."},
            {"id": "A2", "assumption": "Prior work measured costs.", "kind": "verified", "if_false": "Costs unmeasured."},
        ]
        res_bl = self._run(bloated, ["--json"])
        self.assertEqual(res_bl.returncode, 1)
        rep_bl = json.loads(res_bl.stdout)
        warns_bl = " | ".join(rep_bl["warnings"])
        errs_bl = " | ".join(rep_bl["errors"])
        self.assertIn("distilled_title has", warns_bl)
        self.assertIn("distilled_title contains stacked qualifiers", warns_bl)
        self.assertIn("marks every assumption as invariant/verified", errs_bl)

    def test_lit_review_concept_primitives_searched_validation(self):
        # 1. Omitted on main_spotlight_oral -> ERROR; omitted on workshop_oral -> WARN
        no_cp = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del no_cp["lit_review_audit"]["concept_primitives_searched"]
        res_ncp = self._run(no_cp, ["--json"])
        self.assertEqual(res_ncp.returncode, 1)
        rep_ncp = json.loads(res_ncp.stdout)
        self.assertTrue(any("concept_primitives_searched is required" in e for e in rep_ncp["errors"]))

        ws_ncp = json.loads(json.dumps(no_cp))
        ws_ncp["target_track"] = "workshop_oral"
        ws_ncp["workshop_justification"] = "Targeting an explicit workshop oral on controlled inference diagnostics."
        ws_ncp["sac_review_audit"]["verdict"] = "WORKSHOP ORAL CONTENDER — READY TO TEST"
        res_ws = self._run(ws_ncp, ["--json"])
        self.assertEqual(res_ws.returncode, 0, res_ws.stdout)
        self.assertTrue(any("concept_primitives_searched missing" in w for w in json.loads(res_ws.stdout)["warnings"]))

        # 2. Fewer than 2 distinct concept primitives (case-insensitive duplicate) & 1-word acronym -> warnings
        one_cp = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        one_cp["lit_review_audit"]["concept_primitives_searched"] = [
            "correlated error across identically trained estimators",
            "Correlated Error Across Identically Trained Estimators",
        ]
        res_one = self._run(one_cp, ["--json"])
        self.assertEqual(res_one.returncode, 0, res_one.stdout)
        self.assertTrue(any("fewer than 2 distinct concept primitives" in w for w in json.loads(res_one.stdout)["warnings"]))

        acro_cp = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        acro_cp["lit_review_audit"]["concept_primitives_searched"] = ["LoRA", "RAG"]
        res_ac = self._run(acro_cp, ["--json"])
        self.assertEqual(res_ac.returncode, 0, res_ac.stdout)
        self.assertTrue(any("1-word term(s)" in w for w in json.loads(res_ac.stdout)["warnings"]))

        # 3. Non-string / placeholder / empty-sentinel entries -> hard error
        bad_cp = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_cp["lit_review_audit"]["concept_primitives_searched"] = ["TBD", 123]
        res_bad = self._run(bad_cp, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        self.assertIn("must be a list of non-empty concept-primitive strings", " | ".join(json.loads(res_bad.stdout)["errors"]))

        bad_ph = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_ph["lit_review_audit"]["concept_primitives_searched"] = ["none", "N/A"]
        res_ph = self._run(bad_ph, ["--json"])
        self.assertEqual(res_ph.returncode, 1)
        self.assertIn("empty sentinel", " | ".join(json.loads(res_ph.stdout)["errors"]))

    def test_v311_validator_hardening_bypasses_and_false_positive_fixes(self):
        # 1. strong_support_equivalence accepted cleanly & resets non-confirmed brake
        eq_ok = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        eq_ok["iteration_context"]["observed_outcome"] = "strong_support_equivalence"
        eq_ok["iteration_context"]["consecutive_non_confirmed_same_basin_rounds"] = 0
        eq_ok["iteration_context"]["parent_basin"] = "evaluation_validity"
        eq_ok["iteration_context"]["abandoned_basins"] = []
        res_eq = self._run(eq_ok, ["--json"])
        self.assertEqual(res_eq.returncode, 0, res_eq.stdout)
        self.assertEqual(json.loads(res_eq.stdout)["errors"], [])

        # 2. All-mundane bypass, missing evaluation_split_id, missing sac_review_audit, missing target_assumption_ids, EMPTY_SENTINELS ALL error
        bypass = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bypass["hypotheses"][0]["is_mundane_baseline"] = True
        del bypass["first_experiment"]["evaluation_split_id"]
        del bypass["sac_review_audit"]
        del bypass["first_experiment"]["target_assumption_ids"]
        bypass["devils_advocate_audit"]["strongest_kill_argument"] = "none"
        bypass["first_experiment"]["key_control"] = "N/A"
        res_bp = self._run(bypass, ["--json"])
        self.assertEqual(res_bp.returncode, 1)
        errs_bp = " | ".join(json.loads(res_bp.stdout)["errors"])
        self.assertIn("0 non-mundane hypotheses", errs_bp)
        self.assertIn("evaluation_split_id is required", errs_bp)
        self.assertIn("sac_review_audit is required", errs_bp)
        self.assertIn("empty sentinel", errs_bp)

        # 3. consensus_refutation_pivot allows polarity inversion on falsified hypothesis, blocks non-inverted repeat & consec==0
        piv = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        piv["iteration_context"]["consensus_refutation_pivot"] = True
        piv["iteration_context"]["abandoned_basins"] = []
        piv["iteration_context"]["abandoned_concept_primitives"] = []
        piv["hypotheses"][0]["basin"] = "agent_coordination"
        piv["hypotheses"][0]["archetype"] = "consensus_refutation"
        piv["hypotheses"][0]["name"] = "Unverified 3-agent debate fails to beat matched-budget best-of-N"
        piv["hypotheses"][0]["distilled_title"] = "Unverified Debate Fails to Beat Matched-Budget Sampling"
        piv["hypotheses"][0]["hallway_pitch"] = "Unverified 3-agent debate fails to beat dollar-matched best-of-N sampling."
        piv["first_experiment"]["one_sentence_hypothesis"] = "At matched API dollars, unverified 3-agent debate fails to beat best-of-N sampling."
        res_piv = self._run(piv, ["--json"])
        self.assertEqual(res_piv.returncode, 0, res_piv.stdout)
        self.assertEqual(json.loads(res_piv.stdout)["errors"], [])

        bad_consec = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        bad_consec["iteration_context"]["consecutive_non_confirmed_same_basin_rounds"] = 0
        res_bc = self._run(bad_consec, ["--json"])
        self.assertEqual(res_bc.returncode, 1)
        self.assertIn("contradicts non-confirmed", " | ".join(json.loads(res_bc.stdout)["errors"]))

        # 4. abandoned_concept_primitives & falsified_assumptions enforcement + fuzzy basin-rename overlap
        launder = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        launder["hypotheses"][0]["basin"] = "multi_agent_coordination"
        launder["hypotheses"][0]["concept_primitive"] = "unverified peer deliberation across identical replicas"
        launder["hypotheses"][0]["first_principles_assumptions"][0]["assumption"] = (
            "Unverified peer deliberation extracts independent error cancellation beyond matched-dollar sampling"
        )
        launder["devils_advocate_audit"]["round"] = 1  # stale Round-1 DA on Round 3!
        res_la = self._run(launder, ["--json"])
        self.assertEqual(res_la.returncode, 1)
        rep_la = json.loads(res_la.stdout)
        errs_la = " | ".join(rep_la["errors"])
        warns_la = " | ".join(rep_la["warnings"])
        self.assertIn("re-enters abandoned concept primitive", errs_la)
        self.assertIn("marks previously falsified assumption", errs_la)
        self.assertIn("does not match iteration_context.round=3", errs_la)
        self.assertIn("closely resembles abandoned basin", warns_la)

        # 5. Same-Test <2 shared keys, black-box "never-before-seen LoRA" vs "rather than LoRA", and "mirage"/"data-driven" false-positive fixes
        st_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        st_bad["hypotheses"][0]["predictions"] = {"t1": "up", "t2": "up"}
        st_bad["hypotheses"][1]["predictions"] = {"t1": "flat", "t3": "flat"}
        res_st = self._run(st_bad, ["--json"])
        self.assertEqual(res_st.returncode, 1)
        self.assertIn("share only 1 common test key", " | ".join(json.loads(res_st.stdout)["errors"]))

        bb_neg = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bb_neg["hypotheses"][0]["mechanism"] = "Uses never-before-seen LoRA fine-tuning."
        self.assertEqual(self._run(bb_neg, ["--json"]).returncode, 1)

        fp_fix = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        fp_fix["hypotheses"][0]["distilled_title"] = "Data-Driven Physics-Informed Mirage Audit of Agent Debate"
        fp_fix["hypotheses"][0]["name"] = fp_fix["hypotheses"][0]["distilled_title"]
        fp_fix["hypotheses"][0]["mechanism"] = "Uses black-box API prompting rather than activation patching or LoRA."
        res_fp = self._run(fp_fix, ["--json"])
        self.assertEqual(res_fp.returncode, 0, res_fp.stdout)
        self.assertEqual(json.loads(res_fp.stdout)["errors"], [])
        self.assertEqual(json.loads(res_fp.stdout)["warnings"], [])

    def test_v312_grey_lit_sources_checked_validation(self):
        # 1. Missing or 0 grey_lit_sources_checked on main_spotlight_oral -> WARN
        no_gl = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del no_gl["lit_review_audit"]["grey_lit_sources_checked"]
        res_ngl = self._run(no_gl, ["--json"])
        self.assertEqual(res_ngl.returncode, 0, res_ngl.stdout)
        self.assertTrue(any("grey_lit_sources_checked is missing or 0" in w for w in json.loads(res_ngl.stdout)["warnings"]))

        # 2. Negative or non-int -> hard ERROR
        bad_gl = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_gl["lit_review_audit"]["grey_lit_sources_checked"] = -2
        res_bgl = self._run(bad_gl, ["--json"])
        self.assertEqual(res_bgl.returncode, 1)
        self.assertIn("grey_lit_sources_checked=-2", " | ".join(json.loads(res_bgl.stdout)["errors"]))

    def test_v313_subagent_coverage_panel_size_and_unanimous_sac(self):
        # 1. Missing subagent_coverage_audit on main_spotlight_oral -> ERROR; on workshop_oral -> WARN
        no_sub = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del no_sub["subagent_coverage_audit"]
        res_ns = self._run(no_sub, ["--json"])
        self.assertEqual(res_ns.returncode, 1)
        self.assertIn("subagent_coverage_audit is required", " | ".join(json.loads(res_ns.stdout)["errors"]))

        ws_ns = json.loads(json.dumps(no_sub))
        ws_ns["target_track"] = "workshop_oral"
        ws_ns["workshop_justification"] = "Targeting an explicit workshop oral on controlled agent verification."
        ws_ns["sac_review_audit"]["verdict"] = "WORKSHOP ORAL CONTENDER — READY TO TEST"
        res_ws = self._run(ws_ns, ["--json"])
        self.assertEqual(res_ws.returncode, 0, res_ws.stdout)
        self.assertTrue(any("subagent_coverage_audit is missing" in w for w in json.loads(res_ws.stdout)["warnings"]))

        # 2. Thin single-thread fan-out counts on main_spotlight_oral -> WARN
        thin = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        thin["devils_advocate_audit"]["panel_size"] = 1
        thin["sac_review_audit"]["panel_size"] = 1
        thin["subagent_coverage_audit"] = {
            "parallel_scouts_spawned": 2,
            "parallel_ideators_spawned": 1,
            "parallel_da_panel_size": 1,
            "parallel_sac_panel_size": 1,
            "subagent_roles_summary": ["Stage 1: 2 scouts across lenses", "Stage 4: 1 DA + 1 SAC check"],
        }
        res_thin = self._run(thin, ["--json"])
        self.assertEqual(res_thin.returncode, 0, res_thin.stdout)
        warns_t = " | ".join(json.loads(res_thin.stdout)["warnings"])
        self.assertIn("Thin parallel frontier scouting", warns_t)
        self.assertIn("Thin parallel isolated ideation", warns_t)
        self.assertIn("Single-lens DA review", warns_t)
        self.assertIn("Single-chair SAC review", warns_t)
        self.assertIn("lists fewer than 3 distinct entries", warns_t)

        # 3. Non-unanimous SAC, zero DA/SAC panels, panel mismatch, and placeholder roles -> hard ERROR
        bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad["devils_advocate_audit"]["panel_size"] = 3
        bad["sac_review_audit"]["unanimous_contender"] = False
        bad["subagent_coverage_audit"] = {
            "parallel_scouts_spawned": 8,
            "parallel_ideators_spawned": 4,
            "parallel_da_panel_size": 2,
            "parallel_sac_panel_size": 0,
            "subagent_roles_summary": ["TBD"],
        }
        res_bad = self._run(bad, ["--json"])
        self.assertEqual(res_bad.returncode, 1)
        errs_b = " | ".join(json.loads(res_bad.stdout)["errors"])
        self.assertIn("unanimous_contender=false", errs_b)
        self.assertIn("is less than devils_advocate_audit.panel_size", errs_b)
        self.assertIn("parallel_sac_panel_size must be >= 1", errs_b)
        self.assertIn("placeholder token", errs_b)

        # 4. Round >= 2 allows >= 2 isolated ideators with 0 warnings, while 1 warns
        r3_ok = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        r3_ok["subagent_coverage_audit"]["parallel_ideators_spawned"] = 2
        res_r3_ok = self._run(r3_ok, ["--json"])
        self.assertEqual(res_r3_ok.returncode, 0, res_r3_ok.stdout)
        self.assertEqual(json.loads(res_r3_ok.stdout)["warnings"], [])

        r3_thin = json.loads(json.dumps(r3_ok))
        r3_thin["subagent_coverage_audit"]["parallel_ideators_spawned"] = 1
        res_r3_t = self._run(r3_thin, ["--json"])
        self.assertEqual(res_r3_t.returncode, 0, res_r3_t.stdout)
        self.assertTrue(any("Thin parallel isolated ideation" in w for w in json.loads(res_r3_t.stdout)["warnings"]))

    def test_v316_validator_hardening_bypasses_and_stage3_orthogonality(self):
        # 1. Empty/whitespace strings on verdict, evaluation_split_id, distilled_title, concept_primitive, and enums ALL error
        empty_spec = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        empty_spec["target_track"] = "   "
        empty_spec["model_access"] = ""
        empty_spec["grounding_mode"] = ""
        empty_spec["sac_review_audit"]["verdict"] = "   "
        empty_spec["first_experiment"]["evaluation_split_id"] = "---"
        empty_spec["first_experiment"]["experiment_stage"] = ""
        empty_spec["hypotheses"][0]["distilled_title"] = "   "
        empty_spec["hypotheses"][0]["concept_primitive"] = ""
        res_e = self._run(empty_spec, ["--json"])
        self.assertEqual(res_e.returncode, 1)
        errs_e = " | ".join(json.loads(res_e.stdout)["errors"])
        self.assertIn("target_track cannot be empty", errs_e)
        self.assertIn("model_access cannot be empty", errs_e)
        self.assertIn("grounding_mode cannot be empty", errs_e)
        self.assertIn("sac_review_audit.verdict is missing or empty", errs_e)
        self.assertIn("contains no alphanumeric identifier", errs_e)
        self.assertIn("experiment_stage cannot be empty", errs_e)
        self.assertIn("missing 'distilled_title'", errs_e)
        self.assertIn("concept_primitive cannot be empty", errs_e)

        # 2. Negated SAC verdict, omitted unanimous_contender on main track, placeholder da_adjudication, and missing Round>=2 sac.round
        neg_sac = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        neg_sac["sac_review_audit"]["verdict"] = "NOT a SPOTLIGHT/ORAL CONTENDER — READY TO TEST"
        del neg_sac["sac_review_audit"]["unanimous_contender"]
        neg_sac["sac_review_audit"]["da_adjudication"] = "TBD"
        del neg_sac["sac_review_audit"]["round"]
        res_ns = self._run(neg_sac, ["--json"])
        self.assertEqual(res_ns.returncode, 1)
        rep_ns = json.loads(res_ns.stdout)
        errs_ns = " | ".join(rep_ns["errors"])
        warns_ns = " | ".join(rep_ns["warnings"])
        self.assertIn("does not clear main_spotlight_oral", errs_ns)
        self.assertIn("unanimous_contender is required", errs_ns)
        self.assertIn("placeholder token", errs_ns)
        self.assertIn("sac_review_audit.round missing", warns_ns)

        # 3. Stage-3 orthogonal multi-basin candidates.json does NOT force cross-basin shared tests, while same-basin <2 keys still errors
        orth_cands = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Mechanism A",
                    "distilled_title": "Mechanism A Simplifies Control",
                    "basin": "basin_alpha",
                    "archetype": "minimal_mechanism",
                    "hallway_pitch": "Clean pitch A.",
                    "sac_significance_pitch": "Broad impact A.",
                    "cross_domain_bridge": {
                        "donor_field": "Control Theory",
                        "imported_invariant": "Lyapunov margin stabilizes rollouts",
                        "deleted_complexity": "Deletes heuristic step clipping",
                        "donor_implied_prediction": "Predicts drift collapses when gain stays bounded",
                    },
                    "first_principles_assumptions": [
                        {"id": "A1", "assumption": "Rollout error compounds multiplicatively.", "kind": "verified", "if_false": "Error stays additive."},
                        {"id": "A2", "assumption": "Bounded gain stabilizes horizon rollouts.", "kind": "untested_linchpin", "if_false": "Drift persists."},
                    ],
                    "mechanism": "Bounded gain stabilizes rollouts.",
                    "predictions": {"alpha_t1": "up", "alpha_t2": "up"},
                },
                {
                    "id": "H2",
                    "name": "Mechanism B",
                    "distilled_title": "Mechanism B Fixes Evaluation",
                    "basin": "basin_beta",
                    "archetype": "evaluation_expose",
                    "hallway_pitch": "Clean pitch B.",
                    "sac_significance_pitch": "Broad impact B.",
                    "first_principles_assumptions": [
                        {"id": "B1", "assumption": "Judge scores covary with token count.", "kind": "verified", "if_false": "Length independent."},
                        {"id": "B2", "assumption": "Stratifying length removes rank flips.", "kind": "untested_linchpin", "if_false": "Flips remain."},
                    ],
                    "mechanism": "Length stratification removes bias.",
                    "predictions": {"beta_t1": "up", "beta_t2": "down"},
                },
                {
                    "id": "H3",
                    "name": "Mundane null",
                    "is_mundane_baseline": True,
                    "mechanism": "No effect across either basin.",
                    "predictions": {"alpha_t1": "flat", "alpha_t2": "flat", "beta_t1": "flat", "beta_t2": "flat"},
                },
            ],
        }
        res_orth = self._run(orth_cands, ["--json"])
        self.assertEqual(res_orth.returncode, 0, res_orth.stdout)
        self.assertEqual(json.loads(res_orth.stdout)["errors"], [])

        same_basin_bad = json.loads(json.dumps(orth_cands))
        same_basin_bad["hypotheses"][1]["basin"] = "basin_alpha"
        res_sbb = self._run(same_basin_bad, ["--json"])
        self.assertEqual(res_sbb.returncode, 1)
        self.assertIn("share no common test keys", " | ".join(json.loads(res_sbb.stdout)["errors"]))

        # 4. min_basins=2 alignment, probe:*/meta-axis rejection, zero scouts/ideators hard error, sac panel mismatch, duplicate/terse summary
        two_basins = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        two_basins["lit_review_audit"]["basins_covered"] = ["agent_coordination", "evaluation_validity"]
        res_2b = self._run(two_basins, ["--json"])
        self.assertEqual(res_2b.returncode, 0, res_2b.stdout)
        self.assertEqual(json.loads(res_2b.stdout)["warnings"], [])

        meta_sub = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        meta_sub["lit_review_audit"]["basins_covered"] = ["probe:landscape", "bridge:control"]
        meta_sub["lit_review_audit"]["scoop_check_queries"] = []
        meta_sub["lit_review_audit"]["full_text_papers_read"] = 999
        meta_sub["hypotheses"][0]["basin"] = "probe:critique"
        meta_sub["subagent_coverage_audit"]["parallel_scouts_spawned"] = 0
        meta_sub["subagent_coverage_audit"]["parallel_ideators_spawned"] = 0
        meta_sub["subagent_coverage_audit"]["parallel_sac_panel_size"] = 1
        meta_sub["subagent_coverage_audit"]["subagent_roles_summary"] = ["ok", "ok", "Stage 4: verified panel coverage"]
        res_ms = self._run(meta_sub, ["--json"])
        self.assertEqual(res_ms.returncode, 1)
        rep_ms = json.loads(res_ms.stdout)
        errs_ms = " | ".join(rep_ms["errors"])
        warns_ms = " | ".join(rep_ms["warnings"])
        self.assertIn("Stage-1 probe/meta-axis", errs_ms)
        self.assertIn("requires non-empty 'scoop_check_queries'", errs_ms)
        self.assertIn("total scanned sources", errs_ms)
        self.assertIn("parallel_scouts_spawned must be >= 1", errs_ms)
        self.assertIn("parallel_ideators_spawned must be >= 1", errs_ms)
        self.assertIn("is less than sac_review_audit.panel_size", errs_ms)
        self.assertIn("duplicate entries", warns_ms)
        self.assertIn("terse (<3-word) entries", warns_ms)

        # 5. falsified_assumptions re-entered as untested_linchpin, resource_estimate: null, timeline_days: 0, hyphenated white-box leak in pitch
        linch_bad = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        linch_bad["hypotheses"][0]["first_principles_assumptions"][1]["assumption"] = (
            "Unverified peer deliberation extracts independent error cancellation beyond matched-dollar sampling"
        )
        linch_bad["hypotheses"][0]["hallway_pitch"] = "LoRA-tuned gradient-based adapter flips LLM judge leaderboards."
        linch_bad["first_experiment"]["resource_estimate"] = None
        linch_bad["first_experiment"]["target_assumption_ids"] = ["A2", "A2"]
        linch_bad["user_resources"]["timeline_days"] = 0
        res_lb = self._run(linch_bad, ["--json"])
        self.assertEqual(res_lb.returncode, 1)
        rep_lb = json.loads(res_lb.stdout)
        errs_lb = " | ".join(rep_lb["errors"])
        warns_lb = " | ".join(rep_lb["warnings"])
        self.assertIn("marks previously falsified assumption", errs_lb)
        self.assertIn("Model-access contradiction", errs_lb)
        self.assertIn("resource_estimate must be a JSON object", errs_lb)
        self.assertIn("duplicate", warns_lb)
        self.assertIn("timeline_days", warns_lb)

    def test_v400_field_evolution_trajectory_method_blinded_and_mashup_guards(self):
        # 1. Missing field_evolution_audit, evolutionary_role, and era_axiom_or_bottleneck hard-error on main_spotlight_oral
        miss_fe = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del miss_fe["field_evolution_audit"]
        del miss_fe["hypotheses"][0]["evolutionary_role"]
        del miss_fe["hypotheses"][0]["era_axiom_or_bottleneck"]
        res_mfe = self._run(miss_fe, ["--json"])
        self.assertEqual(res_mfe.returncode, 1)
        errs_mfe = " | ".join(json.loads(res_mfe.stdout)["errors"])
        self.assertIn("field_evolution_audit is required", errs_mfe)
        self.assertIn("missing 'evolutionary_role'", errs_mfe)
        self.assertIn("missing 'era_axiom_or_bottleneck'", errs_mfe)

        # Workshop oral warns (does not hard-error) on missing field_evolution_audit when evolutionary_role & era_axiom_or_bottleneck are present
        ws_fe = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        del ws_fe["field_evolution_audit"]
        ws_fe["target_track"] = "workshop_oral"
        ws_fe["workshop_justification"] = "Targeting an explicit workshop oral on controlled inference diagnostics."
        ws_fe["sac_review_audit"]["verdict"] = "WORKSHOP ORAL CONTENDER — READY TO TEST"
        res_wsfe = self._run(ws_fe, ["--json"])
        self.assertEqual(res_wsfe.returncode, 0, res_wsfe.stdout)
        self.assertTrue(any("field_evolution_audit is missing" in w for w in json.loads(res_wsfe.stdout)["warnings"]))

        # 2. Invalid evolutionary_role, <2 eras, empty core_problem_physics, non-bool method_blinded, and recent-paper mashup smell
        bad_fe = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        bad_fe["field_evolution_audit"] = {
            "core_problem_physics": "   ",
            "paradigm_arc": ["Only one era"],
            "bitter_lesson_survivors": "",
            "unspoken_era1_axioms": [],
            "method_blinded_ideation_used": "yes",
        }
        bad_fe["hypotheses"][0]["evolutionary_role"] = "paper_remix"
        bad_fe["hypotheses"][0]["era_axiom_or_bottleneck"] = "Combines 5 recent papers to address future work of recent benchmarks."
        res_bfe = self._run(bad_fe, ["--json"])
        self.assertEqual(res_bfe.returncode, 1)
        rep_bfe = json.loads(res_bfe.stdout)
        errs_bfe = " | ".join(rep_bfe["errors"])
        warns_bfe = " | ".join(rep_bfe["warnings"])
        self.assertIn("core_problem_physics is missing or empty", errs_bfe)
        self.assertIn("paradigm_arc must document >=2 distinct historical eras", errs_bfe)
        self.assertIn("bitter_lesson_survivors is missing or empty", errs_bfe)
        self.assertIn("unspoken_era1_axioms must be a non-empty list", errs_bfe)
        self.assertIn("method_blinded_ideation_used must be a boolean", errs_bfe)
        self.assertIn("evolutionary_role='paper_remix' invalid", errs_bfe)
        self.assertIn("recent-paper recombination", warns_bfe)

        # 3. method_blinded_ideation_used=false and 2-era arc emit warnings on main_spotlight_oral; Stage-3 without natural_progression/paradigm_shift warns
        warn_fe = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        warn_fe["field_evolution_audit"]["method_blinded_ideation_used"] = False
        warn_fe["field_evolution_audit"]["paradigm_arc"] = warn_fe["field_evolution_audit"]["paradigm_arc"][:2]
        res_wfe = self._run(warn_fe, ["--json"])
        self.assertEqual(res_wfe.returncode, 0, res_wfe.stdout)
        warns_wfe = " | ".join(json.loads(res_wfe.stdout)["warnings"])
        self.assertIn("method_blinded_ideation_used=false", warns_wfe)
        self.assertIn("lists fewer than 3 eras", warns_wfe)

        # 4. unspoken_era_axiom blocked when re-assuming falsified_assumptions; missing/empty trajectory_update on Round >= 2
        nr_bad = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        nr_bad["hypotheses"][0]["first_principles_assumptions"][2]["assumption"] = (
            "Unverified peer deliberation extracts independent error cancellation beyond matched-dollar sampling"
        )
        nr_bad["iteration_context"]["trajectory_update"] = "   "
        res_nrb = self._run(nr_bad, ["--json"])
        self.assertEqual(res_nrb.returncode, 1)
        errs_nrb = " | ".join(json.loads(res_nrb.stdout)["errors"])
        self.assertIn("marks previously falsified assumption", errs_nrb)
        self.assertIn("trajectory_update cannot be empty", errs_nrb)

        nr_warn = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        del nr_warn["iteration_context"]["trajectory_update"]
        res_nrw = self._run(nr_warn, ["--json"])
        self.assertEqual(res_nrw.returncode, 0, res_nrw.stdout)
        self.assertTrue(any("trajectory_update is missing" in w for w in json.loads(res_nrw.stdout)["warnings"]))

    def test_v410_validator_bugfixes_and_hardening(self):
        # 1. C4: 3-hypothesis multi-basin Stage-3 portfolio MUST still error when 2 same-basin hypotheses share 0 test keys!
        mb_same_zero = {
            "target_track": "main_spotlight_oral",
            "hypotheses": [
                {
                    "id": "H1",
                    "name": "Alpha mechanism one",
                    "distilled_title": "Alpha Mechanism One Deletes Heuristics",
                    "basin": "basin_alpha",
                    "archetype": "minimal_mechanism",
                    "evolutionary_role": "natural_progression",
                    "era_axiom_or_bottleneck": "Deletes Era-2 heuristic gating in sequential policy rollouts.",
                    "hallway_pitch": "Clean pitch one.",
                    "sac_significance_pitch": "Broad impact one.",
                    "first_principles_assumptions": [
                        {"id": "A1", "assumption": "Rollout variance compounds across steps.", "kind": "verified", "if_false": "Variance stays constant."},
                        {"id": "A2", "assumption": "Bounded gain stabilizes horizon rollouts.", "kind": "untested_linchpin", "if_false": "Drift persists."},
                    ],
                    "mechanism": "Bounded gain stabilizes horizon rollouts.",
                    "predictions": {"alpha_t1": "up", "alpha_t2": "up"},
                },
                {
                    "id": "H2",
                    "name": "Alpha mechanism two",
                    "distilled_title": "Alpha Mechanism Two Replaces Scheduling",
                    "basin": "basin_alpha",
                    "archetype": "minimal_mechanism",
                    "evolutionary_role": "natural_progression",
                    "era_axiom_or_bottleneck": "Replaces Era-2 cosine step schedules with adaptive trust bounds.",
                    "hallway_pitch": "Clean pitch two.",
                    "sac_significance_pitch": "Broad impact two.",
                    "first_principles_assumptions": [
                        {"id": "B1", "assumption": "Rollout variance compounds across steps.", "kind": "verified", "if_false": "Variance stays constant."},
                        {"id": "B2", "assumption": "Adaptive trust bounds prevent collapse.", "kind": "untested_linchpin", "if_false": "Collapse persists."},
                    ],
                    "mechanism": "Adaptive trust bounds prevent collapse.",
                    "predictions": {"alpha_other_1": "up", "alpha_other_2": "down"},
                },
                {
                    "id": "H3",
                    "name": "Beta evaluation expose",
                    "distilled_title": "Beta Stratification Removes Judge Bias",
                    "basin": "basin_beta",
                    "archetype": "evaluation_expose",
                    "evolutionary_role": "foundational_diagnostic",
                    "era_axiom_or_bottleneck": "Exposes Era-1 nuisance covariate confounding in automated evaluation.",
                    "hallway_pitch": "Clean pitch three.",
                    "sac_significance_pitch": "Broad impact three.",
                    "first_principles_assumptions": [
                        {"id": "C1", "assumption": "Judge scores covary with token count.", "kind": "verified", "if_false": "Length independent."},
                        {"id": "C2", "assumption": "Stratifying length removes rank flips.", "kind": "untested_linchpin", "if_false": "Flips remain."},
                    ],
                    "mechanism": "Length stratification removes bias.",
                    "predictions": {"beta_t1": "up", "beta_t2": "down"},
                },
                {
                    "id": "H4",
                    "name": "Mundane baseline",
                    "is_mundane_baseline": True,
                    "mechanism": "No effect across basins.",
                    "predictions": {"alpha_t1": "flat", "alpha_t2": "flat", "alpha_other_1": "flat", "alpha_other_2": "flat", "beta_t1": "flat", "beta_t2": "flat"},
                },
            ],
        }
        res_c4 = self._run(mb_same_zero, ["--json"])
        self.assertEqual(res_c4.returncode, 1)
        self.assertIn("share no common test keys", " | ".join(json.loads(res_c4.stdout)["errors"]))

        # 2. H1: Oxford-comma negated white-box list passes cleanly; ", we extract hidden states" still fails!
        ox_ok = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ox_ok["hypotheses"][0]["mechanism"] = (
            "Relies strictly on external verifier exit codes without accessing model weights, internal activations, or gradients."
        )
        res_ox = self._run(ox_ok, ["--json"])
        self.assertEqual(res_ox.returncode, 0, res_ox.stdout)
        self.assertEqual(json.loads(res_ox.stdout)["errors"], [])

        ox_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ox_bad["hypotheses"][0]["mechanism"] = "With no extra tokens, we extract hidden states from intermediate layers."
        res_oxb = self._run(ox_bad, ["--json"])
        self.assertEqual(res_oxb.returncode, 1)
        self.assertIn("Model-access contradiction", " | ".join(json.loads(res_oxb.stdout)["errors"]))

        # 3. H2: falsified_assumptions re-entered as fragile_convention MUST hard-error!
        fc_bad = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        fc_bad["hypotheses"][0]["first_principles_assumptions"].append({
            "id": "A4",
            "assumption": "Unverified peer deliberation extracts independent error cancellation beyond matched-dollar sampling",
            "kind": "fragile_convention",
            "if_false": "Deleting deliberation saves tokens.",
        })
        res_fc = self._run(fc_bad, ["--json"])
        self.assertEqual(res_fc.returncode, 1)
        self.assertIn("marks previously falsified assumption", " | ".join(json.loads(res_fc.stdout)["errors"]))

        # 4. H3 + H4: Punctuation-only placeholders ("---", "..."), "tba", duplicate/terse field_evolution_audit, & expanded PAPER_MASHUP_PATTERNS
        mash = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        mash["field_evolution_audit"]["paradigm_arc"] = [
            "Era 1: static single-pass prompting",
            "Era 2: iterative peer debate loops",
            "Era 1: static single-pass prompting",
        ]
        mash["field_evolution_audit"]["bitter_lesson_survivors"] = "---"
        mash["field_evolution_audit"]["unspoken_era1_axioms"] = ["..."]
        mash["hypotheses"][0]["era_axiom_or_bottleneck"] = "Stitches together five recent papers and builds on recent work to borrow routing from A and pruning from B."
        mash["devils_advocate_audit"]["how_addressed"] = "tba"
        res_mash = self._run(mash, ["--json"])
        self.assertEqual(res_mash.returncode, 1)
        rep_mash = json.loads(res_mash.stdout)
        errs_m = " | ".join(rep_mash["errors"])
        warns_m = " | ".join(rep_mash["warnings"])
        self.assertIn("empty sentinel '---'", errs_m)
        self.assertIn("empty sentinel '...'", errs_m)
        self.assertIn("empty sentinel 'tba'", errs_m)
        self.assertIn("duplicate era entries", warns_m)
        self.assertIn("multi-paper patchwork", warns_m)

        # 5. H5: consensus_refutation_pivot=true jumping away while omitting parent_basin from abandoned_basins MUST hard-error!
        piv_jump = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        piv_jump["iteration_context"]["consensus_refutation_pivot"] = True
        piv_jump["iteration_context"]["abandoned_basins"] = []
        # H1 is in evaluation_validity while parent_basin is agent_coordination!
        res_pj = self._run(piv_jump, ["--json"])
        self.assertEqual(res_pj.returncode, 1)
        self.assertIn("skipped retiring 'agent_coordination', but no hypothesis stays in 'agent_coordination'", " | ".join(json.loads(res_pj.stdout)["errors"]))

        # 6. M5: trajectory_update null -> error; non-string -> single clean error; verbatim key_lesson -> warn
        tu_null = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        tu_null["iteration_context"]["trajectory_update"] = None
        res_tun = self._run(tu_null, ["--json"])
        self.assertEqual(res_tun.returncode, 1)
        self.assertIn("trajectory_update cannot be null", " | ".join(json.loads(res_tun.stdout)["errors"]))

        tu_int = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        tu_int["iteration_context"]["trajectory_update"] = 42
        res_tui = self._run(tu_int, ["--json"])
        self.assertEqual(res_tui.returncode, 1)
        tu_errs = [e for e in json.loads(res_tui.stdout)["errors"] if "trajectory_update" in e]
        self.assertEqual(len(tu_errs), 1)

        tu_dup = json.loads(NEXT_ROUND_SCHEMA.read_text(encoding="utf-8"))
        tu_dup["iteration_context"]["trajectory_update"] = tu_dup["iteration_context"]["key_lesson"]
        res_tud = self._run(tu_dup, ["--json"])
        self.assertEqual(res_tud.returncode, 0, res_tud.stdout)
        self.assertTrue(any("verbatim copies key_lesson" in w for w in json.loads(res_tud.stdout)["warnings"]))

        # 7. L1 + L4: Cumulative SAC retries (4 >= 2) pass cleanly; paradigm_shift with 0 unspoken_era_axiom warns;
        #    Stage-3 portfolio with 0 natural_progression/paradigm_shift warns; mundane invalid evolutionary_role errors
        cum_sac = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        cum_sac["subagent_coverage_audit"]["parallel_sac_panel_size"] = 4
        res_cs = self._run(cum_sac, ["--json"])
        self.assertEqual(res_cs.returncode, 0, res_cs.stdout)
        self.assertEqual(json.loads(res_cs.stdout)["errors"], [])

        ps_no_ax = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        ps_no_ax["hypotheses"][0]["evolutionary_role"] = "paradigm_shift"
        ps_no_ax["hypotheses"][0]["first_principles_assumptions"][1]["kind"] = "untested_linchpin"
        res_pna = self._run(ps_no_ax, ["--json"])
        self.assertEqual(res_pna.returncode, 0, res_pna.stdout)
        self.assertTrue(any("lists 0 'unspoken_era_axiom'" in w for w in json.loads(res_pna.stdout)["warnings"]))

        s3_diag_only = json.loads(json.dumps(mb_same_zero))
        s3_diag_only["hypotheses"] = [s3_diag_only["hypotheses"][0], s3_diag_only["hypotheses"][2], s3_diag_only["hypotheses"][3]]
        s3_diag_only["hypotheses"][0]["evolutionary_role"] = "foundational_diagnostic"
        res_s3d = self._run(s3_diag_only, ["--json"])
        self.assertEqual(res_s3d.returncode, 0, res_s3d.stdout)
        self.assertTrue(any("0 'natural_progression' or 'paradigm_shift'" in w for w in json.loads(res_s3d.stdout)["warnings"]))

        mund_bad = json.loads(SPEC_SCHEMA.read_text(encoding="utf-8"))
        mund_bad["hypotheses"][1]["evolutionary_role"] = "bogus_role"
        res_mb = self._run(mund_bad, ["--json"])
        self.assertEqual(res_mb.returncode, 1)
        self.assertIn("evolutionary_role='bogus_role' invalid", " | ".join(json.loads(res_mb.stdout)["errors"]))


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

        # Non-JSON CLI stdout prints Paired Bootstrap CI (L3)
        res_cli = self._run_file(
            json.dumps(sg_items), ".json",
            ["--metric", "score", "--direction", "higher", "--item-col", "item_id", "--deterministic-eval"],
        )
        self.assertEqual(res_cli.returncode, 0, res_cli.stderr)
        self.assertIn("Paired Bootstrap CI:", res_cli.stdout)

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
        self.assertTrue(any("Subgroup heterogeneity masks global equivalence" in w for w in rep_sc["warnings"]))

        # 6. M9: Explicit --group-col typo hard-errors
        res_gc = self._run_file(
            crashed_base, ".csv",
            ["--metric", "pass_at_1", "--direction", "higher", "--group-col", "nonexistent_col", "--json"],
        )
        self.assertEqual(res_gc.returncode, 1)
        self.assertIn("Explicit --group-col 'nonexistent_col' not found", " | ".join(json.loads(res_gc.stdout)["errors"]))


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


if __name__ == "__main__":
    unittest.main()
