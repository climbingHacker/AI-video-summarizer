import base64
import cv2
from openai import OpenAI
import config as cfg
import utils

videoFile = "video.mp4"
audioFile = utils.extract_audio(videoFile)
frameTime = "20" # read a frame every 20s

# API setup
client = OpenAI(
    base_url=cfg.API_ENDPOINT,
    api_key=cfg.API_KEY
)

# calculate length of the video 
video = cv2.VideoCapture(videoFile)
frameCount = video.get(cv2.CAP_PROP_FRAME_COUNT)
fps = video.get(cv2.CAP_PROP_FPS)
length = frames / fps
AnalyzeFrameCount = int(length / frameTime)

for i in range(aFrames):
    success, frame = video.read()
    video.set(cv2.CAP_PROP_POS_MSEC, i*frameTime*1000)
    success, frame = video.read()
    if success:
        _, buffer = cv2.imencode('.jpg', frame)
    base64_image = base64.b64encode(buffer).decode('utf-8')
    response = client.chat.completions.create(
        model="moondream2", # Your local vision model
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Extract and transcribe any code block or terminal commands visible in this screenshot. Format as markdown code blocks."},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
    )
    print(response)

