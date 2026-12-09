import base64
import cv2
from openai import OpenAI
import ai_video_summarizer.utils
import json
import argparse
import yaml


def main():
    parser = argparse.ArgumentParser()
    parser = argparse.ArgumentParser(description="This is a small tool for summarizing Videos. It can use any OpenAI compatible API supporting Image, Text, and Audio.")
    parser.add_argument("-e", "--endpoint", help="OpenAI compatible endpoint defaults to http://localhost:8080/v1", default="http://localhost:8080/v1")
    parser.add_argument("-k", "--apikey", help="Api key if needed by endpoint", default="placeholder")
    parser.add_argument("-v", "--vision_model", help="Vision model defaults to gemma4:e2b", default="gemma4:e2b")
    parser.add_argument("-a", "--stt_model", help="stt model defaults to whisper-base-en", default="whisper-base-en")
    parser.add_argument("-t", "--text_model", help="Text model defaults to gemma4:e4b", default="gemma4:e4b")
    parser.add_argument("-f", "--file", help="Input file defaults to video.mp4", default="video.mp4")
    parser.add_argument("-r", "--processing_frametime", help="Time between frames to process with AI.", default="video.mp4")   
    parser.add_argument("-o", "--output", help="output file defaults to output.md", default="output.md")
    parser.add_argument("-c", "--config", help="config file to read if config. This overrides arguments!")
    parser.add_argument("-l", "--link", help="Video link, replaces file.(requieres yt-dlp)")
    args = parser.parse_args()

    endpoint = args.endpoint
    api_key = args.apikey
    vision_model = args.vision_model
    text_model = args.text_model
    stt_model = args.stt_model
    frameTime = args.processing_frametime
    if args.config:
        print("WARNING: values from the config file override cli arguments!")
        config = yaml.safe_load(open(args.config))
        endpoint = config["API_ENDPOINT"]
        api_key = config["API_KEY"]
        vision_model = config["VISION_MODEL"]
        text_model = config["TEXT_MODEL"]
        stt_model = config["AUDIO_MODEL"]
        frameTime = config["FRAME_TIME"]
    videoFile = args.file
    audioFile = utils.extract_audio(videoFile)

    # API setup
    client = OpenAI(
        base_url=endpoint,
        api_key=api_key
    )
    transcription = utils.transcribe_audio(client, audioFile, stt_model)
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
        framex.parse(client, vision_model)
        frames.append(framex)
        textframe={
            "timestamp" : framex.timestamp,
            "content" : framex.content
        }
        frame_texts.append(textframe)
    response = client.chat.completions.create(
        model = text_model,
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
if __name__ == "__main__":
    main()