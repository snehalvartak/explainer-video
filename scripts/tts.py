"""Generate a complete set of narration clips using one voice."""
import argparse
import asyncio
import json
import os
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

from common import duration, load, require


def synth(engine, text, dest, args):
    if engine == "elevenlabs":
        voice = urllib.parse.quote(args.voice or "21m00Tcm4TlvDq8ikWAM", safe="")
        request = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
            data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2"}).encode(),
            headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"],
                     "Content-Type": "application/json", "Accept": "audio/mpeg"})
        with urllib.request.urlopen(request, timeout=90) as response:
            dest.write_bytes(response.read())
    elif engine == "edge":
        import edge_tts
        asyncio.run(edge_tts.Communicate(text, args.voice or "en-US-GuyNeural").save(str(dest)))
    else:
        model = args.piper_model
        if not model or not model.is_file() or not Path(str(model) + ".json").is_file():
            raise FileNotFoundError("Piper model and configuration required")
        subprocess.run(["piper", "--model", str(model.resolve()), "--output_file", str(dest)],
                       input=text.encode("utf-8"), check=True, timeout=300)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script")
    p.add_argument("--out", type=Path, default=Path("build/audio"))
    p.add_argument("--engine", default="auto", choices=["auto", "elevenlabs", "edge", "piper"])
    p.add_argument("--voice")
    p.add_argument("--piper-model", type=Path)
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    if a.offline and a.engine not in ("auto", "piper"):
        p.error("Offline synthesis requires Piper")
    if a.voice and a.engine in ("auto", "piper"):
        p.error("Select --engine edge or elevenlabs for a provider-specific voice")
    require("ffprobe")
    scenes = load(a.script)
    engines = ["elevenlabs"] if os.getenv("ELEVENLABS_API_KEY") else []
    engines.append("edge")
    if a.piper_model:
        engines.append("piper")
    if a.engine != "auto":
        engines = [a.engine]
    if a.offline:
        engines = ["piper"]
    a.out.mkdir(parents=True, exist_ok=True)
    for engine in engines:
        ext = ".wav" if engine == "piper" else ".mp3"
        with tempfile.TemporaryDirectory(dir=a.out) as tmp:
            times = {}
            try:
                for scene in scenes:
                    sid = scene["id"]
                    clip = Path(tmp) / (sid + ext)
                    synth(engine, scene["narration"], clip, a)
                    times[sid] = round(duration(clip), 3)
            except Exception as exc:
                print(f"{engine} failed at {sid} ({type(exc).__name__})")
                continue
            for sid in times:
                name = sid + ext
                (Path(tmp) / name).replace(a.out / name)
                other = ".mp3" if ext == ".wav" else ".wav"
                (a.out / (sid + other)).unlink(missing_ok=True)
            (a.out / "durations.json").write_text(json.dumps(times, indent=2), encoding="utf-8")
            print(f"{engine}: {sum(times.values()):.1f}s")
            return
    raise SystemExit("No narration generated. Check provider credentials, connectivity or Piper model pair.")


if __name__ == "__main__":
    main()
