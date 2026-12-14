# Explainer Video

Turn a question into a narrated Manim animation. The included two-scene example shows why doubling a square’s side quadruples its area.

## Install

Extract the explainer-video folder into your agent’s skills directory, or use it directly from a terminal. The agent needs shell access. Run commands below from the extracted folder for a first trial. For other projects, invoke the scripts by absolute path from a separate project directory. Only render trusted Python files.

Use Python 3.12 for the simplest setup. Python 3.10 users may need Manim 0.19.0. Install FFmpeg with ffprobe, libx264 and AAC support.

- Debian or Ubuntu — install ffmpeg, python3-venv, python3-dev, build-essential, pkg-config, libcairo2-dev and libpango1.0-dev with apt.
- macOS — run `brew install ffmpeg cairo pango pkg-config`.
- Windows — install Python and FFmpeg, add both to PATH and use a Python version with prebuilt Manim dependencies. Use WSL with the Linux instructions if native builds fail.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/doctor.py
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. Use python3 or py in place of python when creating the environment if needed.

## Narration

Choose one command. Online services receive the narration text. ElevenLabs may incur charges. Never commit credentials.

```sh
# Local after installation. Supply voice.onnx and voice.onnx.json together.
python -m pip install piper-tts
python scripts/tts.py example/script.json --offline --piper-model voice.onnx

# Online with Edge
python -m pip install edge-tts
python scripts/tts.py example/script.json --engine edge --voice en-US-GuyNeural

# Online with ELEVENLABS_API_KEY set in the environment
python scripts/tts.py example/script.json --engine elevenlabs
```

Find local models in [Piper voices](https://huggingface.co/rhasspy/piper-voices). Check the individual model license. Default auto mode tries ElevenLabs when configured, then Edge, then Piper if --piper-model was supplied. A failure restarts the entire script with the next provider and can send text to multiple services. Specify a single provider for control. Failed synthesis can leave a previous successful run in place. Only build after a successful narration command.

## Render the example

```sh
python scripts/build.py example/script.json example/scenes.py --quality l
python scripts/build.py example/script.json example/scenes.py --quality h
```

Each successful join replaces build/final.mp4. Quality l, m and h correspond to 480p, 720p and 1080p. Review PNGs under build/<quality>/frames. Use --build to change the output root and --audio to select a custom narration directory matching tts.py --out. Regenerate narration after script changes. Partial builds check script and audio changes but cannot detect changes to shared Python code. Use a separate build directory for each project.

## Test

Run `python -m unittest discover -s tests` with FFmpeg installed. The test uses synthetic video and audio, exercises provider fallback and offline selection, and checks real muxing, joining, frame extraction and partial rebuilds. It makes no provider requests.
