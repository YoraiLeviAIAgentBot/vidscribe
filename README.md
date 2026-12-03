# vidscribe

A Claude Code plugin. It turns a screen recording with Hebrew, English or mixed speech into word-timed text plus screen frames, so Claude knows what was said at each moment and what was on screen. It runs locally with whisper.cpp. Nothing is uploaded.

## Install (Claude Code)
```
/plugin marketplace add YoraiLeviAIAgentBot/vidscribe
/plugin install vidscribe@vidscribe
```
Then say: "Use vidscribe on my_recording.mov and tell me what I did." On first use Claude asks before it installs ffmpeg and whisper.cpp (Homebrew) and downloads the two models (about 4.7 GB).

## How it works
- Speech is cut at pauses. Each piece runs through two models: ivrit-ai Whisper large-v3 turbo (Hebrew) and Whisper large-v3 (English).
- The Hebrew text is marked unless the English model scores clearly better. Both texts are always kept, with a time for every word.
- One frame every 5 seconds (`--step`). Stutters are kept (`--no-keep-stutters` to clean them).
- Output: `<video>_vidscribe/bundle.md` (each frame with the words said in that window), `transcript.json`, `frames/`.

## Without the plugin
`python3 scripts/vidscribe.py my_recording.mov`. Models folder: `$VIDSCRIBE_MODELS`, else macOS `~/Library/Application Support/vidscribe/models` (Linux `~/.local/share/vidscribe/models`), or `--models-dir`. Downloaded once, kept until you delete it.

## Status
Tested on Linux with a real Hebrew + English clip; not yet on a Mac. Check the text by ear on your first recording.

Tests: `python3 tests/test_vidscribe.py`. License: MIT.
