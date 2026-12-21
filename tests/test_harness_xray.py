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
README_MD = ROOT / "README.md"

SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{16,}|sk-proj-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|Bearer\s+[A-Za-z0-9._-]{20,})"
)


class TestHarnessOntology(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.scan = json.loads(LIVE_SCAN.read_text(encoding="utf-8"))
        cls.html = ATLAS_HTML.read_text(encoding="utf-8")

    def test_ontology_completeness(self) -> None:
        ont = self.scan["ontology"]
        self.assertEqual([v["id"] for v in ont["vessels"]], ["V1", "V2", "V3", "V4", "V5"])
        self.assertEqual([c["id"] for c in ont["corpus_axes"]], ["C1", "C2", "C3", "C4", "C5", "C6", "C7"])
        self.assertEqual([o["id"] for o in ont["operators"]], ["O1", "O2", "O3", "O4", "O5", "O6"])
        self.assertEqual([p["id"] for p in ont["lifecycle_phases"]], ["T0", "T1", "T2", "T3", "T4", "T5", "T6", "T7"])
        self.assertGreaterEqual(len(self.scan["vessel_profiles"]), 8)
        self.assertGreaterEqual(len(self.scan["spawn_simulations"]), 5)
        self.assertEqual(len(self.scan["cli_comparison"]), 3)

    def test_zero_secret_invariant(self) -> None:
        for path in (LIVE_SCAN, ATLAS_HTML, ONTOLOGY_MD, README_MD):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(SECRET_RE.search(text), f"Secret-like pattern found in {path.name}")

    def test_spawn_amputation_reduces_tokens(self) -> None:
        sims = {s["id"]: s for s in self.scan["spawn_simulations"]}
        full = sims["interactive-full"]
        bare = sims["claude-bare"]
        self.assertGreater(full["kept_inline_tokens"], bare["kept_inline_tokens"])
        self.assertGreater(bare["amputated_count"], 0)
        self.assertEqual(full["amputated_count"], 0)

    def test_no_tilde_in_markdown_prose(self) -> None:
        for path in (ONTOLOGY_MD, README_MD):
            in_code = False
            for idx, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if ln.strip().startswith("```"):
                    in_code = not in_code
                    continue
                if not in_code:
                    cleaned = re.sub(r"`[^`]*`", "", ln)
                    self.assertNotIn("~", cleaned, f"Tilde found in prose at {path.name}:{idx}")

    def test_html_has_live_data_no_dummy_and_valid_js(self) -> None:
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
