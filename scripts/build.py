"""Render, synchronize and join Manim scenes, or extract review frames."""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from common import class_name, duration, load, require, run


def render(args, sid, video):
    with tempfile.TemporaryDirectory(dir=video.parent) as tmp:
        run(sys.executable, "-m", "manim", "render", "-q" + args.quality,
            "--media_dir", str(Path(tmp).resolve()), "-o", video.name,
            args.scenes, class_name(sid))
        files = list(Path(tmp).rglob(video.name))
        if len(files) != 1:
            raise SystemExit(f"Expected one render for {sid}, found {len(files)}")
        shutil.copyfile(files[0], video)


def mux(video, audio, out):
    inputs = ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    length = duration(video)
    if audio and duration(audio) > length:
        raise SystemExit(f"{video.stem} ends before narration. Extend the scene with finish().")
    run("ffmpeg", "-v", "error", "-y", "-i", video, *inputs, "-map", "0:v:0",
        "-map", "1:a:0", "-af", "apad", "-t", str(length), "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", out)


def frames(video, folder):
    length = duration(video)
    for tag, time in (("mid", length / 2), ("end", max(0, length - .1))):
        dest = folder / f"{video.stem}_{tag}.png"
        dest.unlink(missing_ok=True)
        run("ffmpeg", "-v", "error", "-ss", str(time), "-i", video, "-frames:v", "1", dest)
        if not dest.exists():
            raise SystemExit(f"Frame extraction failed for {dest}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script")
    p.add_argument("scenes")
    p.add_argument("--quality", choices="lmh", default="l")
    p.add_argument("--audio", type=Path)
    p.add_argument("--build", type=Path, default=Path("build"))
    p.add_argument("--only")
    p.add_argument("--frames-only", action="store_true")
    p.add_argument("--silent", action="store_true")
    a = p.parse_args()
    require("ffmpeg", "ffprobe")
    scenes = load(a.script)
    ids = [s["id"] for s in scenes]
    if a.only and a.only not in ids:
        p.error("Unknown scene ID")
    audio = a.audio or a.build / "audio"
    os.environ["EXPLAINER_AUDIO"] = str(audio.resolve())
    folder = a.build / a.quality
    review = folder / "frames"
    review.mkdir(parents=True, exist_ok=True)
    if a.frames_only:
        for sid in [a.only] if a.only else ids:
            frames(folder / (sid + ".mp4"), review)
        print(review)
        return

    pending = []
    for scene in scenes:
        sid = scene["id"]
        clips = [audio / (sid + ext) for ext in (".mp3", ".wav")]
        clips = [f for f in clips if f.is_file()]
        if not a.silent and len(clips) != 1:
            p.error(f"Expected one audio file for {sid}. Generate narration or use --silent.")
        clip = None if a.silent else clips[0]
        key = hashlib.sha256(json.dumps(scene, sort_keys=True).encode())
        if clip:
            key.update(clip.read_bytes())
        stamp = folder / (sid + ".sha256")
        out = folder / (sid + ".mp4")
        if a.only and sid != a.only:
            if not out.exists() or not stamp.exists() or stamp.read_text() != key.hexdigest():
                pending.append(sid)
            continue
        print(f"Rendering {sid}")
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            video = Path(tmp) / out.name
            render(a, sid, video)
            stamp.unlink(missing_ok=True)
            mux(video, clip, out)
        frames(out, review)
        stamp.write_text(key.hexdigest())
    if pending:
        raise SystemExit("Join skipped. Rebuild missing or changed scenes: " + ", ".join(pending))
    listing = folder / "concat.txt"
    listing.write_text("".join(f"file '{sid}.mp4'\n" for sid in ids), encoding="utf-8")
    final = a.build / "final.mp4"
    joined = folder / "_joined.mp4"
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", listing,
        "-c", "copy", "-movflags", "+faststart", joined)
    joined.replace(final)
    print(f"{final} ({duration(final):.1f}s). Review {review}")


if __name__ == "__main__":
    main()
