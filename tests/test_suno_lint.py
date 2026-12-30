"""Regression tests for the bundled Suno prompt linter. Stdlib only."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINTER = ROOT / "scripts" / "suno_lint.py"


class SunoLintRegressionTests(unittest.TestCase):
    def run_lint(self, pack, *extra):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False) as f:
            json.dump(pack, f, ensure_ascii=False)
            path = f.name
        try:
            proc = subprocess.run(
                [sys.executable, str(LINTER), "--file", path, "--json", *extra],
                capture_output=True, encoding="utf-8", check=False,
            )
        finally:
            pathlib.Path(path).unlink(missing_ok=True)
        payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
        return proc.returncode, payload, proc.stderr

    def test_clean_custom_prompt_passes(self):
        code, data, _ = self.run_lint({
            "style": "indie folk, warm intimate mood, breathy female vocal, acoustic guitar, upright bass, brushed drums, analog tape, 92 BPM",
            "lyrics": "[Verse 1]\\nI leave the porch light on\\n[Chorus]\\nThe road remembers home",
        })
        self.assertEqual(code, 0, data)
        self.assertEqual(data["counts"]["error"], 0)
        self.assertEqual(data["counts"]["warn"], 0)

    def test_structure_tag_in_style_is_error(self):
        code, data, _ = self.run_lint({"style": "indie folk, [Chorus], female vocal, acoustic guitar, 92 BPM"})
        self.assertEqual(code, 2)
        self.assertIn("structure_tag_in_style", {x["code"] for x in data["findings"]})

    def test_artist_imitation_phrase_is_error(self):
        code, data, _ = self.run_lint({"style": "indie folk, in the style of Example Artist, female vocal, acoustic guitar, 92 BPM"})
        self.assertEqual(code, 2)
        self.assertIn("artist_reference", {x["code"] for x in data["findings"]})

    def test_vocal_exclude_conflict_is_detected(self):
        code, data, _ = self.run_lint({
            "style": "indie folk, intimate mood, female vocal, acoustic guitar, upright bass, brushed drums, analog tape, 92 BPM",
            "exclude": "vocals",
        })
        self.assertEqual(code, 1)  # conflict is intentionally a warning, not a hard error
        self.assertIn("exclude_conflicts_vocal", {x["code"] for x in data["findings"]})

    def test_strict_escalates_warning(self):
        code, data, _ = self.run_lint({"style": "indie folk, female vocal, acoustic guitar"}, "--strict")
        self.assertEqual(code, 2)
        self.assertGreater(data["counts"]["warn"], 0)


if __name__ == "__main__":
    unittest.main()

