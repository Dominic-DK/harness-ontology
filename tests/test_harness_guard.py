import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD_PY = ROOT / "harness_guard.py"


class TestHarnessGuard(unittest.TestCase):
    def test_healthy_home_emits_zero_bytes_and_fast_latency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            repo = home / "Documents" / "github" / "demo-clean"
            (repo / ".git").mkdir(parents=True)
            (repo / "CLAUDE.md").write_text("# demo-clean\nClean rules.\n", encoding="utf-8")
            (home / ".claude").mkdir(parents=True)
            (home / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
            state_f = home / ".agents" / ".state" / "hso-guard-state.json"

            r1 = subprocess.run(
                [sys.executable, str(GUARD_PY), "refresh", "--home", str(home), "--workspace", str(repo), "--state-file", str(state_f)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(r1.returncode, 0)
            st = json.loads(state_f.read_text(encoding="utf-8"))
            self.assertEqual(st["alerts"], [])

            t0 = time.monotonic()
            r2 = subprocess.run(
                [sys.executable, str(GUARD_PY), "hook-context", "--home", str(home), "--state-file", str(state_f), "--no-spawn"],
                capture_output=True,
                text=True,
                check=True,
            )
            elapsed_ms = (time.monotonic() - t0) * 1000.0
            self.assertEqual(r2.stdout, "")
            self.assertLess(elapsed_ms, 500.0)

    def test_rotten_home_emits_concise_alert(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            (home / ".harnist" / "registry").mkdir(parents=True)
            (home / ".agents" / "skills" / "demo-skill").mkdir(parents=True)
            (home / ".agents" / "skills" / "demo-skill" / "SKILL.md").write_text("# v2 canonical\n", encoding="utf-8")
            repo = home / "Documents" / "github" / "demo-rot"
            (repo / ".git").mkdir(parents=True)
            (repo / ".claude" / "skills" / "demo-skill").mkdir(parents=True)
            (repo / ".claude" / "skills" / "demo-skill" / "SKILL.md").write_text("# v1 stale\n", encoding="utf-8")
            (home / ".claude.json").write_text(
                json.dumps({"mcpServers": {"dead-srv": {"command": "/nonexistent/dead-bin", "args": []}}}),
                encoding="utf-8",
            )
            state_f = home / ".agents" / ".state" / "hso-guard-state.json"

            subprocess.run(
                [sys.executable, str(GUARD_PY), "refresh", "--home", str(home), "--workspace", str(repo), "--state-file", str(state_f)],
                capture_output=True,
                text=True,
                check=True,
            )
            r2 = subprocess.run(
                [sys.executable, str(GUARD_PY), "hook-context", "--home", str(home), "--state-file", str(state_f), "--no-spawn"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("[HSO v3.2 상시 부패 경보]", r2.stdout)
            self.assertIn("O1 로컬 섀도 부패", r2.stdout)
            self.assertIn("물리 무결성 회로 FAIL", r2.stdout)
            self.assertIn("운영 파이프라인 중단", r2.stdout)


if __name__ == "__main__":
    unittest.main()
