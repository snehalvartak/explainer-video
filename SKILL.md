---
name: explainer-video
description: Create a narrated educational MP4 with Manim and FFmpeg. Use for explainer videos, animated explanations, narrated walkthroughs, and watchable demonstrations of algorithms, proofs, architectures or papers.
compatibility: Requires a shell, Python 3.10+, Manim Community Edition, FFmpeg and FFprobe. Narration uses local Piper or an online speech service.
---

# Explainer video

Let the picture carry the argument. Use the voice to direct attention. Show one idea at a time and transform objects so viewers can track what changes.

## Scope

Infer the topic, audience and length where possible. Ask only for missing essentials. Aim for one point in 60–180 seconds. For a larger subject, suggest a series. Verify uncertain claims and state the takeaway in one sentence before scripting.

## Storyboard

Write an ordered JSON array in `script.json`. See [the example](example/script.json). Each scene needs a unique lowercase snake_case id starting with a letter, narration and a visual description. Use one to three short sentences per scene, usually 8–20 seconds.

Open with a concrete question or surprising image. Give each sentence a visible action. Introduce the general rule after the example. Close by restating the takeaway over the final picture. Show the script to the user and get approval before rendering.

## Voice

Read [setup and privacy guidance](README.md). Run the bundled scripts from the video project directory using their actual paths. Keep outputs separate from the installed skill. Choose one voice for the whole project. For private material use local Piper with both model files present.

```sh
python scripts/tts.py script.json --offline --piper-model voice.onnx
```

Use an online engine only when sending the script to that provider is appropriate. Keep keys in the environment. If synthesis fails, explain what is missing and offer a silent version with captions. For that version, write estimated seconds per id in build/audio/durations.json, animate readable captions in each scene and pass --silent to build.py. The flag alone adds silence.

## Animation

Adapt [the timed example](example/scenes.py). Map s01_hook to S01Hook. Match each sid to durations.json. Call self.finish() last for a short hold. Shorten animations that overrun. Check timing at each spoken cue.

Use a dark background and two or three consistent accent colors. Prefer Transform, ReplacementTransform and .animate. Keep positions consistent across cuts. Dim secondary objects with .animate.fade(0.7) to preserve unfilled shapes. Direct attention with Indicate or Circumscribe. Keep labels short, leave margins and scale long text to fit. Use Text when LaTeX is unavailable.

## Render and review

```sh
python scripts/build.py script.json scenes.py --quality l
python scripts/build.py script.json scenes.py --quality h
python scripts/build.py script.json scenes.py --quality h --frames-only
```

Inspect the middle and end frames of every scene in build/l/frames before the final render. Repeat in build/h/frames and watch the joined video for drift, awkward pauses, clipping and abrupt cuts. Fix overlaps, illegible labels and rendering errors. Use --only s01_hook at the same quality for an isolated correction. Rebuild all scenes after shared changes.

Deliver build/final.mp4 with duration, voice engine and any simplifications. Offer the script and scene source for editing.
