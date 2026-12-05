"""Package tests: the bundled engine builds every example and the viewer generator behaves."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import make_viewer  # noqa: E402


class SmokeTest(unittest.TestCase):
    def test_examples_build_on_every_available_runtime(self) -> None:
        result = subprocess.run(["bash", str(ROOT / "scripts" / "smoke_test.sh")], capture_output=True, text=True, timeout=300)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("FAIL", result.stdout)
        self.assertGreaterEqual(result.stdout.count("PASS paper-plane"), 1)

    def test_strict_failure_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.forma"
            bad.write_text("plate = box(1, 1, 0.1) | shell(0.2)\n", encoding="utf-8")
            result = subprocess.run(["bash", str(ROOT / "scripts" / "forma3d.sh"), "eval", "--strict", str(bad)], capture_output=True, text=True, timeout=60)
            self.assertNotEqual(result.returncode, 0, result.stdout)


class ViewerTest(unittest.TestCase):
    def test_stats_from_paper_plane_obs(self) -> None:
        obs = json.loads((ROOT / "examples" / "paper-plane" / "obs.json").read_text(encoding="utf-8"))
        rows = dict((r[0], r[1]) for r in make_viewer.stats_from_obs(obs, "mm"))
        self.assertEqual(rows["零件"], "2")
        self.assertEqual(rows["水密检查"], "通过")
        self.assertTrue(rows["尺寸 (mm)"].startswith("282.1"))

    def test_rejects_non_glb(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "x.glb"
            fake.write_bytes(b"not a glb")
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "make_viewer.py"), str(fake), "-o", str(Path(tmp) / "o.html")], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)

    def test_page_embeds_model_and_escapes_title(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "index.html"
            subprocess.run([sys.executable, str(ROOT / "scripts" / "make_viewer.py"), str(ROOT / "examples" / "paper-plane" / "paper-plane.glb"),
                            "-o", str(out), "--title", "<b>纸飞机</b>"], check=True, capture_output=True)
            page = out.read_text(encoding="utf-8")
            self.assertIn("&lt;b&gt;纸飞机&lt;/b&gt;", page)
            self.assertNotIn("__GLB__", page)
            self.assertIn('const GLB_B64 = "Z2xURg', page)


if __name__ == "__main__":
    unittest.main()
