# Explainer Video

Turn a question into a narrated Manim animation. The included two-scene example shows why doubling a square’s side quadruples its area.

## Install the agent skill

There are two setup steps. Install the skill so your agent can discover it, then [set up the renderer](#set-up-the-renderer) in the environment where the agent runs commands. A chat client without shell access can help draft the storyboard but cannot run this pipeline.

### Option 1 — Skills CLI

With Node.js and npm available, run this from your project root and select your agent and installation scope when prompted.

```sh
npx skills add snehalvartak/explainer-video --skill explainer-video
```

The [Skills CLI](https://github.com/vercel-labs/skills) can install into a shared skills directory. Use the installed path it reports for the renderer setup. Skip the manual install if you used the CLI.

### Option 2 — Manual installation

Pick one row. The paths are relative to the root of the project where you want to use the skill. Each directory must contain `SKILL.md`, `scripts/`, `example/` and the other repository files directly.

| Agent and official guide | Project directory | How to try it |
| --- | --- | --- |
| [OpenAI Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/explainer-video` | Type `$explainer-video` followed by your request |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/explainer-video` | Type `/explainer-video` followed by your request |
| [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills/explainer-video` | In Agent chat, ask to use the explainer-video skill |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills/explainer-video` | Run `/skills list`, then request the skill by name |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | `.github/skills/explainer-video` | In Agent mode, ask to use the explainer-video skill |

For example, to install for Codex in one project, run the following command. Substitute the directory in your row for another agent.

```sh
git clone https://github.com/snehalvartak/explainer-video.git .agents/skills/explainer-video
```

For a personal installation across projects, use `~/.agents/skills/explainer-video` for Codex, `~/.claude/skills/explainer-video` for Claude Code or `~/.gemini/skills/explainer-video` for Gemini CLI. To share a project installation through source control, copy the contents of the [source ZIP](https://github.com/snehalvartak/explainer-video/archive/refs/heads/main.zip) into the target directory to avoid nesting Git repositories.

### First request

Open a new agent session in the project. Try this before installing any speech provider.

> Use the explainer-video skill to explain binary search in 90 seconds for a beginner. Show how to find 23 in a sorted list of 15 numbers. Show me the takeaway, narration and visual plan for each scene. Wait for my approval before generating audio or rendering.

Expect a storyboard first. After approval, specify your narration provider and ask for a 480p draft. Review the pacing before requesting 1080p. Keep each video in its own working directory so builds do not overwrite each other.

## Set up the renderer

Run the following commands **inside the installed skill directory**. For the Codex project example, first run `cd .agents/skills/explainer-video`. For terminal-only use, clone this repository anywhere and open its root. Only render trusted Python files.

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

If your agent starts a fresh shell for each command, tell it to activate the same virtual environment each time. This also puts the Piper executable on PATH. A remote agent needs its own installation on the remote machine.

### Check the renderer without a speech provider

Run this from the skill directory with the environment activated. It creates a separate draft with five seconds per scene and a silent audio track. No captions are added.

```sh
python scripts/silent_demo.py
```

Open `build/demo/final.mp4` and check the four stills in `build/demo/l/frames/`. You should see one square become four tiles. For a narrated version, continue below.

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

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Agent cannot find the skill | Check the exact case of `SKILL.md`, remove any extra extracted folder level and restart the session. Check that the workspace is trusted and supports agent skills. |
| Agent finds the instructions but cannot run scripts | Check shell access and the installed folder. If the installer copied only the instructions, use the full repository. |
| Manim fails to install with a pangocairo error | Install the system development packages above, then retry pip in the activated environment. |
| Doctor reports missing FFprobe | Install the full FFmpeg distribution and reopen the terminal so PATH refreshes. |
| Voice generation fails | Check the selected provider, network or local model pair. Run `python scripts/doctor.py` in the agent's shell. Provider detection alone does not verify credentials. |
| Animation runs past the narration | Shorten animation run times and keep `self.finish()` last. For an isolated edit, repeat the build with the same quality and `--only s02_count`. |

## Updates and removal

For a manual Git installation, run `git pull --ff-only` inside the installed directory and reinstall requirements in the active environment. For a CLI installation use `npx skills update` to check installed skills or `npx skills remove explainer-video` to uninstall. Back up any projects kept inside the installation before removing it. For a manual installation remove only the skill directory you installed, then restart the agent.

## Test

Run `python -m unittest discover -s tests` with FFmpeg installed. The test uses synthetic video and audio, exercises provider fallback and offline selection, and checks real muxing, joining, frame extraction and partial rebuilds. It makes no provider requests.
