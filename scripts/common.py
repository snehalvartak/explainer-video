import json
import math
import re
import shutil
import subprocess
from pathlib import Path


def class_name(sid):
    return "".join(part.capitalize() for part in sid.split("_"))


def load(path):
    scenes = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(scenes, list) or not scenes:
        raise SystemExit("Expected a nonempty scene list")
    seen = set()
    for scene in scenes:
        if not isinstance(scene, dict):
            raise SystemExit("Expected a scene object")
        sid = scene.get("id")
        if not isinstance(sid, str) or not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", sid):
            raise SystemExit(f"Use lowercase snake_case IDs starting with a letter: {sid!r}")
        if class_name(sid) in seen:
            raise SystemExit(f"Duplicate scene class for {sid}")
        seen.add(class_name(sid))
        if not isinstance(scene.get("narration"), str) or not scene["narration"].strip():
            raise SystemExit(f"Missing narration for {sid}")
    return scenes


def require(*names):
    for name in names:
        if not shutil.which(name):
            raise SystemExit(f"Missing {name}. Install FFmpeg and check PATH.")


def run(*cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if result.returncode:
        raise RuntimeError((result.stdout + result.stderr)[-2500:])
    return result.stdout


def duration(path):
    value = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", path))
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"Invalid duration for {path}")
    return value
