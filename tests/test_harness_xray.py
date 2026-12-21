import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIVE_SCAN = ROOT / "docs" / "live-scan.json"
ATLAS_HTML = ROOT / "docs" / "index.html"
ONTOLOGY_MD = ROOT / "ONTOLOGY.md"
SUITE_MD = ROOT / "SUITE_ALIGNMENT.md"
READMES = (
    ROOT / "README.md",
    ROOT / "README.ko.md",
    ROOT / "README.ja.md",
    ROOT / "README.zh-CN.md",
)

SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{16,}|sk-proj-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|Bearer\s+[A-Za-z0-9._-]{20,})"
)
UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.IGNORECASE)


class TestHarnessOntologyV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.scan = json.loads(LIVE_SCAN.read_text(encoding="utf-8"))
        cls.html = ATLAS_HTML.read_text(encoding="utf-8")

    def test_ontology_v2_completeness(self) -> None:
        schema = json.loads((ROOT / "schema" / "hso-v2.schema.json").read_text(encoding="utf-8"))
        self.assertIn(self.scan["schema_version"], schema["properties"]["schema_version"]["enum"])
        self.assertEqual(self.scan["schema_version"], "hso-v3.2")
        for req_key in schema["required"]:
            self.assertIn(req_key, self.scan, f"Missing schema-required top-level key: {req_key}")
        ont = self.scan["ontology"]
        self.assertEqual([v["id"] for v in ont["vessels"]], ["V1", "V2", "V3", "V4", "V5"])
        self.assertEqual([c["id"] for c in ont["corpus_axes"]], ["C1", "C2", "C3", "C4", "C5", "C6", "C7"])
        self.assertEqual([s["id"] for s in ont["epistemic_states"]], ["S1", "S2", "S3", "S4"])
        self.assertEqual([p["id"] for p in ont["spawn_propagations"]], ["P1", "P2", "P3", "P4"])
        self.assertEqual([o["id"] for o in ont["operators"]], ["O1", "O2", "O3", "O4", "O5", "O6", "O7"])
        self.assertEqual([p["id"] for p in ont["lifecycle_phases"]], ["T0", "T1", "T2", "T3", "T4", "T5", "T6", "T7"])
        self.assertEqual(len(self.scan["suite_projects"]), 6)
        self.assertGreaterEqual(len(self.scan["rosetta_stone"]), 10)
        self.assertEqual(set(self.scan["spawn_rules_matrix"].keys()), {"main", "fork", "subagent", "teammate", "headless"})
        self.assertGreaterEqual(len(self.scan["vessel_profiles"]), 10)

    def test_stage2_app_vs_cli_dissection(self) -> None:
        avc = self.scan["app_vs_cli"]
        vendors = {v["vendor"]: v for v in avc["vendors"]}
        self.assertEqual(set(vendors.keys()), {"anthropic", "openai", "google"})
        anth_subs = {sv["id"] for sv in vendors["anthropic"]["sub_vessels"]}
        self.assertEqual(anth_subs, {"claude-desktop-chat", "claude-cowork-vm", "claude-desktop-code-tab"})
        self.assertEqual(len(avc["dimension_matrix"]), 5)

    def test_stage2_empirical_s3_s4_and_funnel(self) -> None:
        emp = self.scan["empirical_s3_s4"]
        self.assertEqual(set(emp.keys()) >= {"claude", "codex", "agy", "top_skills", "top_mcps"}, True)
        funnel = self.scan["epistemic_funnel"]
        stages = {st["id"]: st["count"] for st in funnel["stages"]}
        self.assertGreaterEqual(stages["S1"], stages["S2"])
        self.assertGreaterEqual(stages["S2"], stages["S3"])
        self.assertGreaterEqual(stages["S3"], stages["S4"])
        self.assertGreater(stages["S4"], 0)
        for art in self.scan["artifacts"]:
            self.assertIn(art["evidence_tier"], ("empirical_observed", "static_derived", "heuristic_fallback"))
            if art["axis"] == "C3" and art["kind"] in ("skill", "harnist_stub"):
                self.assertIn("s4_usage", art.get("meta") or {})
        self.assertLess(self.scan["summary"]["scan_duration_ms"], 5000)

    def test_stage3_control_plane_and_isolated_apply_rollback(self) -> None:
        import sys
        sys.path.insert(0, str(ROOT))
        import harness_control

        cp = self.scan["control_plane"]
        dp = cp["diet_plan"]
        self.assertIn("cross_runtime_protected", dp)
        self.assertIn("safe_global_slim_candidates", dp)
        self.assertEqual(set(dp["patches"].keys()), {"claude", "agy", "codex"})
        self.assertEqual(len(cp["role_profiles"]), 3)
        self.assertEqual(cp["telemetry_bridge"]["schema_version"], "hso-telemetry-v3.0")

        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            bdir = Path(tmp) / "backup"
            (fake_home / ".claude").mkdir(parents=True)
            (fake_home / ".gemini" / "config").mkdir(parents=True)
            orig_cl = '{"skillOverrides": {"existing": "name-only"}}\n'
            orig_agy = '{"entries": [{"path": "~/.agents/skills"}]}\n'
            (fake_home / ".claude" / "settings.json").write_text(orig_cl, encoding="utf-8")
            (fake_home / ".gemini" / "config" / "skills.json").write_text(orig_agy, encoding="utf-8")

            res = harness_control.apply_diet_to_home(dp, fake_home, bdir)
            self.assertEqual(res["status"], "applied")
            rb = harness_control.rollback_diet(Path(res["backup_manifest"]))
            self.assertEqual(rb["status"], "rolled_back")
            self.assertEqual((fake_home / ".claude" / "settings.json").read_text(encoding="utf-8"), orig_cl)
            self.assertEqual((fake_home / ".gemini" / "config" / "skills.json").read_text(encoding="utf-8"), orig_agy)

    def test_skill_drift_and_zero_broken_stubs(self) -> None:
        drift = self.scan["skill_drift"]
        expected_keys = {
            "linked_shared",
            "stubbed_by_harnist",
            "duplicated_identical",
            "drifted_copies",
            "vendor_builtin_variants",
            "broken_stubs",
        }
        self.assertEqual(set(drift.keys()), expected_keys)
        self.assertEqual(len(drift["drifted_copies"]), 0)
        self.assertEqual(len(drift["duplicated_identical"]), 0)
        self.assertEqual(len(drift["broken_stubs"]), 0)
        self.assertGreater(len(drift["linked_shared"]) + len(drift["stubbed_by_harnist"]), 0)

    def test_public_nda_safe_invariants(self) -> None:
        self.assertTrue(self.scan["summary"]["nda_safe"])
        raw_json = LIVE_SCAN.read_text(encoding="utf-8")
        self.assertNotIn("/Users/", raw_json)
        self.assertNotIn("/Users/", self.html)
        self.assertIsNone(UUID_RE.search(raw_json), "Raw UUID leaked in NDA-safe live-scan.json")

    def test_zero_secret_invariant(self) -> None:
        for path in (LIVE_SCAN, ATLAS_HTML, ONTOLOGY_MD, SUITE_MD, *READMES):
            self.assertTrue(path.exists(), f"Missing file: {path.name}")
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(SECRET_RE.search(text), f"Secret-like pattern found in {path.name}")

    def test_spawn_amputation_reduces_tokens(self) -> None:
        sims = {s["id"]: s for s in self.scan["spawn_simulations"]}
        self.assertGreater(sims["interactive-full"]["kept_inline_tokens"], sims["claude-bare"]["kept_inline_tokens"])
        self.assertGreater(sims["claude-bare"]["amputated_count"], 0)

    def test_no_tilde_in_markdown_prose(self) -> None:
        for path in (ONTOLOGY_MD, SUITE_MD, *READMES):
            in_code = False
            for idx, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if ln.strip().startswith("```"):
                    in_code = not in_code
                    continue
                if not in_code:
                    cleaned = re.sub(r"`[^`]*`", "", ln)
                    self.assertNotIn("~", cleaned, f"Tilde found in prose at {path.name}:{idx}")

    def test_personal_integrity_detects_broken_circuits_and_nda_safe(self) -> None:
        import sys
        sys.path.insert(0, str(ROOT))
        import harness_xray

        pi = self.scan["personal_integrity"]
        self.assertIn(pi["overall_status"], ("healthy", "degraded", "broken"))
        self.assertEqual(len(pi["circuits"]), 6)
        self.assertEqual(pi["failures"], 0)

        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            (fake_home / ".claude").mkdir(parents=True)
            (fake_home / ".claude" / "settings.json").write_text(
                json.dumps({
                    "extraKnownMarketplaces": {
                        "dead-mk": {"source": {"source": "directory", "path": "/nonexistent/dead-mk"}}
                    }
                }),
                encoding="utf-8",
            )
            (fake_home / ".claude" / "wiki-ledger.json").write_text(
                json.dumps({"enabled": True, "wiki": str(fake_home / "missing-wiki")}),
                encoding="utf-8",
            )
            (fake_home / ".claude.json").write_text(
                json.dumps({"mcpServers": {"dead-mcp": {"command": "/nonexistent/mcp-bin", "args": []}}}),
                encoding="utf-8",
            )
            res = harness_xray.probe_personal_integrity(fake_home, fake_home)
            self.assertEqual(res["overall_status"], "broken")
            self.assertGreaterEqual(res["failures"], 3)

    def test_fleet_health_multi_axis_and_nda_safe(self) -> None:
        fh = self.scan["fleet_health"]
        self.assertGreaterEqual(len(fh["repositories"]), 50)
        self.assertEqual(len(fh["pipelines"]), 6)
        self.assertEqual(len(fh["axis_space_matrix"]["cells"]), 35)
        self.assertEqual(len(fh["spawn_matrix"]["modes"]), 7)
        self.assertEqual(len(fh["epistemic_heatmaps"]["state_by_axis"]["all"]), 28)
        self.assertEqual(len(fh["epistemic_heatmaps"]["state_by_axis"]["global"]), 28)
        self.assertEqual(len(fh["epistemic_heatmaps"]["state_by_axis"]["local"]), 28)
        self.assertEqual(len(fh["epistemic_heatmaps"]["state_by_space"]), 20)
        raw_fh = json.dumps(fh, ensure_ascii=False)
        for private_repo in ("erno_mobile", "daemyung", "readlate", "persona-lightsim"):
            self.assertNotIn(private_repo, raw_fh)

    def test_html_has_live_data_and_valid_js(self) -> None:
        self.assertIn("/*__HSO_DATA_START__*/", self.html)
        self.assertNotIn("/*__HSO_DATA_START__*/{}/*__HSO_DATA_END__*/", self.html)
        for banned in ("Lorem ipsum", "TODO", "placeholder"):
            self.assertNotIn(banned, self.html)
        m = re.search(r'<script type="text/javascript">(.*?)</script>', self.html, re.DOTALL)
        self.assertIsNotNone(m)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as tf:
            tf.write(m.group(1))
            js_path = tf.name
        try:
            res = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"JS syntax check failed: {res.stderr}")
        finally:
            Path(js_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
