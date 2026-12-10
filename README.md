# AI Video summarizer

This is a small tool for summarizing Videos. It can use any OpenAI compatible API supporting Image and Text on the completions endpoint and has a transcription endpoint.

## How it works
- First we extract the audio with ffmpeg and transcribe it using the `tts_model` on the transcription endpoint.
- Then we get a frame every `processing_frametime` and generate a description of it using the `vision_model`.
- Now we just pass our extracted texts to the `text_model` and get the summary.

## dependencies
ffmpeg(also for the binaries)


## Usage
Use `-h` or `--help` for more information. You can find an example config file in `config.yaml.example`.
### nix flake
Just run `nix run ./#AI-vid -- <args>` .
### uv
Just run `uv run ai_video_summarizer <args>` .
