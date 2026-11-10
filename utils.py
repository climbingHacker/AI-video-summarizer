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
            "ffprobe", "-v", "error",
            "-select_streams", "a:0",
            "-show_entries", "stream=codec_name",
            "-of", "csv=p=0", video_path,
        ],
        check=True, capture_output=True, text=True,
    ).stdout.strip()

    extension = EXTENSIONS.get(codec, ".m4a")
    output_path = video.with_suffix(extension)

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", video_path,
            "-vn", "-c:a", "copy", output_path,
        ],
        check=True,
    )

    return output_path

