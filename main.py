import base64
import cv2
from openai import OpenAI
import config as cfg
import utils
import json

videoFile = "video.webm"
audioFile = utils.extract_audio(videoFile)
frameTime = 30 # read a frame every 20s

# API setup
client = OpenAI(
    base_url=cfg.API_ENDPOINT,
    api_key=cfg.API_KEY
)
transcription = utils.transcribe_audio(client, audioFile, cfg.AUDIO_MODEL)
# calculate length of the video 
video = cv2.VideoCapture(videoFile)
frameCount = video.get(cv2.CAP_PROP_FRAME_COUNT)
fps = video.get(cv2.CAP_PROP_FPS)
length = frameCount / fps
AnalyzeFrameCount = int(length / frameTime)
frames = []
frame_texts = []
for i in range(AnalyzeFrameCount):
    print(f"Analyzing frame {i+1}/{AnalyzeFrameCount}")
    success, frame = video.read()
    video.set(cv2.CAP_PROP_POS_MSEC, i*frameTime*1000)
    success, frame = video.read()
    if success:
        _, buffer = cv2.imencode('.jpg', frame)
    else:
        print("ERROR: Could not read frame.\n skipping...")
        continue
    framex = utils.frame(i*frameTime, buffer)
    framex.parse(client, cfg.VISION_MODEL)
    frames.append(framex)
    textframe={
        "timestamp" : framex.timestamp,
        "content" : framex.content
    }
    frame_texts.append(textframe)
response = client.chat.completions.create(
    model = cfg.TEXT_MODEL,
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "Condensate the videos content in a well structured format.",
                },
                {
                    "type": "text",
                    "text": json.dumps(frame_texts),
                },
                {
                    "type": "text",
                    "text": json.dumps(transcription),
                },
            ],
        }
    ],
)
with open("output.md", "w") as f:
    f.write(response.choices[0].message.content)