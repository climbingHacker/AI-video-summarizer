import base64
from pathlib import Path
import subprocess
from openai import OpenAI

EXTENSIONS = {
    "aac": ".m4a",
    "mp3": ".mp3",
    "opus": ".opus",
    "vorbis": ".ogg",
    "flac": ".flac",
    "ac3": ".ac3",
}

def extract_audio(video_path: str):
    video = Path(video_path)

    codec = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=codec_name",
            "-of",
            "csv=p=0",
            video_path,
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()

    extension = EXTENSIONS.get(codec, ".m4a")
    output_path = video.with_suffix(extension)

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-vn",
            "-c:a",
            "copy",
            output_path,
        ],
        check=True,
    )

    return output_path

def transcribe_audio(client: OpenAI, audio_path: Path, model: str):
    f = audio_path.read_bytes()
    base64_audio = base64.b64encode(f).decode("utf-8")
    transcript = []
    response = client.audio.transcriptions.create(
        model=model,
        file=f,
        response_format="verbose_json",
        timestamp_granularities=["segment"]
    )
    for segment in response.segments:
        skimmed_segment = {
            "start": segment.start,
            "end": segment.end,
            "text": segment.text
        }
        transcript.append(skimmed_segment)
    return transcript

class frame:
    content = ""
    timestamp = 0
    image = None

    def __init__(self, timestamp, imagedata):
        self.timestamp = timestamp
        self.image = imagedata

    def parse(self, client, model):
        base64_image = base64.b64encode(self.image).decode("utf-8")

        response = client.chat.completions.create(
            model = model,
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Extract and transcribe any code block or terminal commands visible in this screenshot. Format as markdown code blocks. Also create a short summary of the screenshot as markdown text.",
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                        },
                    ],
                }
            ],
        )
        self.content = response.choices[0].message.content
