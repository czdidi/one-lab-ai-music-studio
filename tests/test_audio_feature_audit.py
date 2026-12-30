import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audio_feature_audit.py"

class AudioFeatureAuditTests(unittest.TestCase):
    def test_synthetic_tone_returns_conservative_metadata(self):
        sr = 22050
        t = np.arange(sr * 12) / sr
        x = (0.1 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
        import uuid,shutil
        td=pathlib.Path(tempfile.gettempdir())/uuid.uuid4().hex
        td.mkdir()
        self.addCleanup(shutil.rmtree,td)
        if td.is_dir():
            p = pathlib.Path(td) / "tone.wav"
            sf.write(p, x, sr)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(p), "--window", "12"],
                capture_output=True, text=True, timeout=120
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["channels"], 1)
            self.assertEqual(data["sample_rate_hz"], sr)
            self.assertEqual(data["metrics_note"], "RMS and sample peak only; not LUFS or true peak.")
            self.assertIn("chroma_key_candidates", data)
            self.assertIn("tempo_windows", data)
            self.assertTrue(any("not guarantee" in item.lower() or "half/double" in item.lower()
                                for item in data["limitations"]))

if __name__ == "__main__":
    unittest.main()

