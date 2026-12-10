"""Run: python3 -m unittest discover -s skills/million-story -p 'test_*.py'."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location("million_pipeline", Path(__file__).with_name("pipeline.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest = self.root / "manifest.json"
        beats = ["hook", "setup", "escalation", "reveal", "payoff"]
        shots = []
        for i in range(25):
            shots.append({"id": f"s{i}", "start": i*84, "end": (i+1)*84,
                          "engine": "skia" if i%2 else "three", "beat": beats[i//5],
                          "continuity": "same character and prop", "file": f"shots/s{i}.mp4"})
        self.data = {"fps": 30, "shots": shots}
        p.write_json(self.manifest, self.data)

    def tearDown(self):
        self.temp.cleanup()

    def test_valid(self):
        self.assertEqual(p.validate(self.manifest)[1], 2100)

    def test_gap(self):
        self.data["shots"][2]["start"] += 1
        p.write_json(self.manifest, self.data)
        with self.assertRaises(ValueError):
            p.validate(self.manifest)

    def test_traversal(self):
        self.data["shots"][0]["file"] = "../outside.mp4"
        p.write_json(self.manifest, self.data)
        with self.assertRaises(ValueError):
            p.validate(self.manifest)

    def test_caption_grouping(self):
        words = self.root / "words.json"
        p.write_json(words, [{"w":"A","s":0,"e":.2},{"w":"story.","s":.21,"e":.6}])
        ass = self.root / "captions.ass"
        p.captions(words, ass, 70)
        self.assertIn("A story.", ass.read_text())
        self.assertIn("0:00:00.60", ass.read_text())

    def test_import_only_production(self):
        archive = self.root / "source.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("outer/skill/templates/bridge/Bridge.tsx", "export {};")
            z.writestr("outer/skill/references/STYLE_BIBLE.md", "private")
        dest = self.root / ".million-local" / "three"
        with patch.object(p, "ROOT", self.root):
            p.import3d(archive, dest)
        self.assertTrue((dest/"src/videos/bridge/Bridge.tsx").exists())
        self.assertFalse(any(dest.rglob("STYLE_BIBLE.md")))

if __name__ == "__main__":
    unittest.main()
