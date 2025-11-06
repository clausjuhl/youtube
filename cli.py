import os
import pickle
import json
import csv
from pprint import pprint
from pathlib import Path
from time import sleep

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv

from video import get_comments, get_transcript


load_dotenv()
API_KEY = os.getenv("API_KEY")
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]


def get_youtube_service(api_key):
    """Create a YouTube API client."""
    return build("youtube", "v3", developerKey=api_key)


def get_authenticated_service():
    creds = None
    # Load saved credentials from file
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)

    # If there are no valid credentials, perform login
    if not creds:
        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json", SCOPES)
        # creds = flow.run_console()
        creds = flow.run_local_server(host='localhost',
                port=8080, 
                authorization_prompt_message='Please visit this URL: {url}', 
                success_message='The auth flow is complete; you may close this window.',
                open_browser=True)

        # Save the credentials for next time
        with open("token.pkl", "wb") as token:
            pickle.dump(creds, token)

    # Build the YouTube service
    return build("youtube", "v3", credentials=creds)


if __name__ == "__main__":
    videos = []
    print("Fetching all channel videos...")
    with open("videos.csv", encoding="utf-8") as i:
        reader = csv.DictReader(i, fieldnames=["id", "title", "url", "description", "thumb", "duration"])
        reader.__next__()
        for dict_ in reader:
            videos.append(dict_)

    youtube = get_youtube_service(API_KEY)

    print(f"Processing {len(videos)} videos...")
    for idx, vid in enumerate(videos):
        if idx % 100 == 0:
            print(f"Processed {idx} videos")

        metadata_file = Path(f"rwa/{vid.get('id')}_metadata.json")
        if not metadata_file.exists():
            with open(metadata_file, "w", encoding="utf-8") as f:
                json.dump(vid, f, indent=2, ensure_ascii=False)

        comments = get_comments(youtube, vid.get('id'))
        comments_file = Path(f"rwa/{vid.get('id')}_comments.json")
        if not comments_file.exists():
            with open(comments_file, "w", encoding="utf-8") as f:
                json.dump(comments, f, indent=2, ensure_ascii=False)

        transcription = get_transcript(vid.get('id'))
        transcription_file = Path(f"rwa/{vid.get('id')}_transcript.csv")
        if not transcription_file.exists():
            with open(transcription_file, "w", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["start", "duration", "text"])
                writer.writeheader()
                writer.writerows(transcription)
        
        sleep(3)