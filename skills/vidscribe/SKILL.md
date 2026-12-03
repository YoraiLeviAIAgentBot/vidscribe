---
name: vidscribe
description: Turn a screen recording with Hebrew, English or mixed speech into a bundle of timed text and screen frames. Use when the user gives a video file (.mov, .mp4) and wants to know exactly what was said and when, and what was on the screen.
---

# vidscribe

## When to use
The user records the screen while talking and wants you to understand the speech and the screen together. Speech may be Hebrew, English, mixed, with stutters.

## Steps
1. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vidscribe.py" <video> --prompt "<product names and terms from the user>"`.
   - Add `--step 3` for more frames. Stutters are kept by default. Add `--no-keep-stutters` only if the user wants clean text.
   - If it says ffmpeg or whisper-cli is missing: ask the user, then run `brew install ffmpeg whisper-cpp`.
   - If it says a model is missing: ask the user (about 4.7 GB), then download into `${VIDSCRIBE_MODELS:-$HOME/.cache/vidscribe/models}`:
     `curl -L -o ivrit-turbo.bin https://huggingface.co/ivrit-ai/whisper-large-v3-turbo-ggml/resolve/main/ggml-model.bin` and
     `curl -L -o large-v3.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3.bin`.
2. Read `<video name>_vidscribe/bundle.md`.
3. For each time window, Read the frame file it names. The paths are relative to the bundle folder.
4. Each window has two texts of the same speech. [HE] came from the Hebrew model. [EN] came from the English model. The marked one scored better. The other one may still be right for some words.
5. Build the true words: take Hebrew words from the Hebrew text, English and product words from the English text, and check names against the screen.
6. Mark every guess with `(?)`. Never fill a gap silently.
7. Keep stutters and repeats when the user asked for them. Exact times per word are in `transcript.json` (tokens with t0, t1, p).
8. Answer the user's task, quoting times as mm:ss.
