import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import harness_fleet


class TestHarnessFleetObservatory(unittest.TestCase):
    def test_synthetic_home_detects_o1_shadow_rot_broken_mcp_and_4state_monotonicity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            gh = home / "Documents" / "github"
            # Canonical global skill
            (home / ".agents" / "skills" / "demo-skill").mkdir(parents=True)
            (home / ".agents" / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: fresh canonical v2\n---\n# Canonical v2\n",
                encoding="utf-8",
            )
            (home / ".claude").mkdir(parents=True)
            (home / ".claude" / "CLAUDE.md").write_text("# Global rules\n", encoding="utf-8")

            # Repo 1: Rotted unmanaged repo with O1 shadow skill + stale /Users/dominic + broken MCP
            r1 = gh / "rotted-app"
            (r1 / ".git").mkdir(parents=True)
            (r1 / "CLAUDE.md").write_text("Old path /Users/dominic/legacy/tool.sh\n", encoding="utf-8")
            (r1 / ".claude" / "skills" / "demo-skill").mkdir(parents=True)
            (r1 / ".claude" / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: stale v1 copy\n---\n# Stale v1\n",
                encoding="utf-8",
            )
            (r1 / ".mcp.json").write_text(
                json.dumps({"mcpServers": {"dead": {"command": "/nonexistent/mcp-bin", "args": []}}}),
                encoding="utf-8",
            )

            # Repo 2: Healthy managed suite repo with role slimming & tests
            r2 = gh / "harness-ontology"
            (r2 / ".git").mkdir(parents=True)
            (r2 / "tests").mkdir(parents=True)
            (r2 / "CLAUDE.md").write_text("# Clean directives\n", encoding="utf-8")
            (r2 / "harness.yaml").write_text("modules: []\n", encoding="utf-8")
            (r2 / ".claude").mkdir(parents=True)
            (r2 / ".claude" / "harnist-runtime.json").write_text(
                json.dumps({"roles": {"Explore": {"skills": [], "mcp": [], "memory": False}}}),
                encoding="utf-8",
            )

            rep = harness_fleet.build_fleet_health_report(
                home,
                r2,
                harnist_scan_cache={"projects": [{"id": str(r2.resolve()), "name": "harness-ontology", "status": "clean"}]},
            )
            by_name = {r["name"]: r for r in rep["repositories"]}
            self.assertIn("rotted-app", by_name)
            self.assertIn("harness-ontology", by_name)

            bad = by_name["rotted-app"]
            good = by_name["harness-ontology"]
            self.assertGreater(bad["decay_score"], good["decay_score"])
            codes = {s["code"] for s in bad["decay_signals"]}
            self.assertIn("o1_shadow_rot", codes)
            self.assertIn("stale_machine_path", codes)
            self.assertIn("broken_mcp_binary", codes)
            self.assertEqual(bad["local_layer"]["shadow_rot_count"], 1)
            self.assertTrue(bad["local_layer"]["unmanaged_claude"])
            self.assertTrue(good["local_layer"]["has_role_slimming"])

            # 4-state monotonicity across all/global/local
            eh = rep["epistemic_heatmaps"]
            for scope_k in ("all", "global", "local"):
                cells = eh["state_by_axis"][scope_k]
                self.assertEqual(len(cells), 28)
                for ax in harness_fleet.AXES:
                    cnts = {c["state_id"]: c["count"] for c in cells if c["axis_id"] == ax}
                    self.assertGreaterEqual(cnts["S1"], cnts["S2"])
                    self.assertGreaterEqual(cnts["S2"], cnts["S3"])
                    self.assertGreaterEqual(cnts["S3"], cnts["S4"])
            self.assertEqual(len(eh["state_by_space"]), 20)

            # 7 spawn topologies ordering (main_cli > bare_amputated)
            modes = {m["id"]: m for m in rep["spawn_matrix"]["modes"]}
            self.assertEqual(len(modes), 7)
            self.assertGreater(modes["main_cli"]["effective_inline_tokens"], modes["bare_amputated"]["effective_inline_tokens"])
            self.assertEqual(modes["bare_amputated"]["rot_exposure"], "blocked")

            # NDA anonymization scrubs private repo name and /Users/ paths
            anon = harness_fleet.anonymize_fleet_health(rep)
            raw_anon = json.dumps(anon, ensure_ascii=False)
            self.assertNotIn("rotted-app", raw_anon)
            self.assertNotIn("/Users/", raw_anon)
            self.assertIn("harness-ontology", raw_anon)

    def test_live_machine_fleet_invariants(self) -> None:
        rep = harness_fleet.build_fleet_health_report(Path.home(), Path.home() / "Documents/github/new-idea/Projects")
        harness_fleet._verify_invariants(rep)
        self.assertLess(rep["scan_duration_ms"], 3500)
        self.assertGreaterEqual(rep["summary"]["shadow_rot_collisions_total"], 1)
        self.assertEqual(len(rep["axis_space_matrix"]["by_space"]), 5)
        self.assertEqual(len(rep["axis_space_matrix"]["by_axis"]), 7)


if __name__ == "__main__":
    unittest.main()
