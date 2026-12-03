# vidscribe

Turns a screen video into text with times, plus screen frames. Claude Code reads the result.
It runs on your Mac (Apple Silicon or Intel; Linux works too). Nothing is sent anywhere.

## One-time install (about 1.7 GB download)
```sh
brew install ffmpeg whisper.cpp
git clone https://github.com/YoraiLeviAIAgentBot/vidscribe.git && cd vidscribe
mkdir -p models
curl -L -o models/ivrit-turbo.bin https://huggingface.co/ivrit-ai/whisper-large-v3-turbo-ggml/resolve/main/ggml-model.bin
curl -L -o models/large-v3.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3.bin
```
Models go in `models/` next to the script. To keep them elsewhere, set `VIDSCRIBE_MODELS` or pass `--models-dir`.

## Run
```sh
python3 vidscribe.py my_recording.mov --prompt "Product names: Figma, Linear"
```
It makes a folder `my_recording_vidscribe` with `bundle.md`, `transcript.json` and `frames/`.

Options:
- `--step 5`: seconds between frames.
- `--no-keep-stutters`: collapse repeated words. Default keeps them.
- `--models-dir`: where the two model files are.
- `--whisper-bin`: path to whisper-cli if it is not found.

## Use with Claude Code
```sh
mkdir -p ~/.claude/skills/vidscribe
cp SKILL.md ~/.claude/skills/vidscribe/SKILL.md
```
Then tell Claude Code: "Use vidscribe on my_recording.mov and tell me what I did."

## Notes
- Each piece of speech (split at pauses) runs through both models. The Hebrew model is marked unless the English model scores clearly better. Hebrew text is never dropped; the other text is always shown.
- Speed, measured on a 12-core CPU without a GPU: 8 seconds of audio took 57 s with the two models (126 s on a busy machine). A Mac with Metal should be faster. Not measured. Time your first 2-minute clip.
- Check the text by ear on the first run. Not yet tested on a Mac.
- Tests: `python3 test_vidscribe.py`.
