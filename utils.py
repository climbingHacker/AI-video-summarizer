import base64
from pathlib import Path
import subprocess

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


class frame:
    content = ""
    timestamp = 0
    image = None

    def __init__(self, timestamp, imagedata):
        self.timestamp = timestamp
        self.image = imagedata

    def parse(self, client, model):
        base64_image = base64.b64encode(buffer).decode("utf-8")

        response = client.chat.completions.create(
            model = model,
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Extract and transcribe any code block or terminal commands visible in this screenshot. Format as markdown code blocks.",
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
