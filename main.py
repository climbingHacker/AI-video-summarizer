import base64
import cv2
from openai import OpenAI
import config as cfg

videoFile = "video.mp4"
frameTime = "20" # read a frame every 20s

# API setup
client = OpenAI(
    base_url=cfg.API_ENDPOINT,
    api_key=cfg.API_KEY
)

# calculate length of a video
video = cv2.VideoCapture(videoFile)
frames = video.get(cv2.CAP_PROP_FRAME_COUNT)
fps = video.get(cv2.CAP_PROP_FPS)
length = frames / fps

for i in range(10):
    success, frame = video.read()
    video.set(cv2.CAP_PROP_POS_MSEC, 10000*i)
    success, frame = video.read()

    _, buffer = cv2.imencode('.jpg', frame)
    base64_image = base64.b64encode(buffer).decode('utf-8')
