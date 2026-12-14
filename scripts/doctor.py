import importlib.util
import os
import shutil
import sys

checks = {
    "Python 3.10+": sys.version_info >= (3, 10),
    "Manim": importlib.util.find_spec("manim"),
    "ffmpeg": shutil.which("ffmpeg"),
    "ffprobe": shutil.which("ffprobe"),
}
for name, ok in checks.items():
    print(name, "OK" if ok else "missing")
print("Optional narration providers detected (credentials and models unverified)")
print("Edge", bool(importlib.util.find_spec("edge_tts")))
print("Piper", bool(shutil.which("piper")))
print("ElevenLabs", bool(os.getenv("ELEVENLABS_API_KEY")))
sys.exit(0 if all(checks.values()) else 1)
