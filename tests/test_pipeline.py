import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
import build
import tts
from common import run, duration


class Pipeline(unittest.TestCase):
    def test_pipeline(self):
        with tempfile.TemporaryDirectory(prefix="test's project ") as tmp:
            folder = Path(tmp)
            script = str(root / "example/script.json")
            calls = []

            def speak(engine, text, dest, args):
                calls.append(engine)
                if engine == "edge" and len(calls) == 2:
                    raise TimeoutError
                run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=0.5", dest)

            with patch.dict(os.environ, ELEVENLABS_API_KEY=""), patch.object(tts, "synth", speak):
                cmd = ["tts", script, "--out", str(folder / "audio"), "--piper-model", "test"]
                with patch.object(sys, "argv", cmd):
                    tts.main()
                self.assertEqual(calls, ["edge", "edge", "piper", "piper"])
                calls.clear()
                with patch.object(sys, "argv", cmd + ["--offline"]):
                    tts.main()
                self.assertEqual(calls, ["piper", "piper"])

            def render(args, sid, video):
                run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:s=320x180:d=1", video)

            cmd = ["build", script, "scenes.py", "--build", tmp]
            with patch.object(build, "render", render), patch.dict(os.environ):
                for extra in ([], ["--only", "s02_count"], ["--frames-only"]):
                    with patch.object(sys, "argv", cmd + extra):
                        build.main()
            self.assertAlmostEqual(duration(folder / "final.mp4"), 2, delta=.1)
            self.assertEqual(len(list((folder / "l/frames").glob("*.png"))), 4)
