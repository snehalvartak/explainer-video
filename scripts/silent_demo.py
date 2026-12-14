"""Exercise the bundled Manim example without a speech provider."""
import json
from pathlib import Path
import subprocess
import sys

from common import load


def main():
    root = Path(__file__).resolve().parents[1]
    script = root / "example/script.json"
    output = Path("build/demo")
    audio = output / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    times = {scene["id"]: 5 for scene in load(script)}
    (audio / "durations.json").write_text(json.dumps(times), encoding="utf-8")
    subprocess.run([sys.executable, root / "scripts/build.py", script,
                    root / "example/scenes.py", "--build", output, "--silent"],
                   check=True)


if __name__ == "__main__":
    main()
