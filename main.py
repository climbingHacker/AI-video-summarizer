import base64
import cv2
from openai import OpenAI
import config as cfg
import utils

videoFile = "video.mp4"
audioFile = utils.extract_audio(videoFile)
frameTime = 20 # read a frame every 20s

# API setup
client = OpenAI(
    base_url=cfg.API_ENDPOINT,
    api_key=cfg.API_KEY
)

# calculate length of the video 
video = cv2.VideoCapture(videoFile)
frameCount = video.get(cv2.CAP_PROP_FRAME_COUNT)
fps = video.get(cv2.CAP_PROP_FPS)
length = frameCount / fps
AnalyzeFrameCount = int(length / frameTime)
frames = []
for i in range(AnalyzeFrameCount):
    success, frame = video.read()
    video.set(cv2.CAP_PROP_POS_MSEC, i*frameTime*1000)
    success, frame = video.read()
    if success:
        _, buffer = cv2.imencode('.jpg', frame)
    framex = utils.frame(i*frameTime, buffer)
    framex.parse(client, cfg.VISION_MODEL)
    frames.append(framex)