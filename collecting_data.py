from googleapiclient.discovery import build
import pandas as pd
import time
from langdetect import detect
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")

youtube = build("youtube", "v3", developerKey=api_key)

PLAYLIST_ID = "PL4o0RERysDGhBH8Znkh81GU9MNJDLMBCy"

OUTPUT_FILE = "going_seventeen_comments.csv"
PROGRESS_FILE = "processed_videos.txt"


def get_all_videos_from_playlist(playlist_id):
    videos = []

    request = youtube.playlistItems().list(
        part="snippet",
        playlistId=playlist_id,
        maxResults=50
    )

    while request:
        response = request.execute()

        for item in response["items"]:
            snippet = item["snippet"]

            if "resourceId" not in snippet:
                continue

            videos.append({
                "video_id": snippet["resourceId"]["videoId"],
                "title": snippet["title"]
            })

        request = youtube.playlistItems().list_next(request, response)

    return videos


def get_comments(video_id):
    comments = []

    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,
            textFormat="plainText"
        )

        while request:
            response = request.execute()

            for item in response["items"]:
                snippet = item["snippet"]["topLevelComment"]["snippet"]

                text = snippet["textDisplay"]

                try:
                    if detect(text) != "en":
                        continue
                except:
                    continue

                comments.append({
                    "video_id": video_id,
                    "text": text,
                    "likes": snippet["likeCount"],
                    "date": snippet["publishedAt"]
                })

            request = youtube.commentThreads().list_next(request, response)

    except Exception as e:
        print(f"ERROR for {video_id}: {e}")

    return comments


processed_videos = set()

if os.path.exists(PROGRESS_FILE):
    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        processed_videos = set(line.strip() for line in f)

print(f"Already processed: {len(processed_videos)} videos")


videos = get_all_videos_from_playlist(PLAYLIST_ID)

for idx, video in enumerate(videos):

    video_id = video["video_id"]
    title = video["title"]

    if video_id in processed_videos:
        print(f"SKIPPING: {title}")
        continue

    print(f"\n[{idx+1}/{len(videos)}] {title}")

    comments = get_comments(video_id)

    for c in comments:
        c["video_title"] = title

    df = pd.DataFrame(comments)

    if not df.empty:
        if os.path.exists(OUTPUT_FILE):
            df.to_csv(
                OUTPUT_FILE,
                mode="a",
                header=False,
                index=False,
                encoding="utf-8-sig"
            )
        else:
            df.to_csv(
                OUTPUT_FILE,
                index=False,
                encoding="utf-8-sig"
            )

    with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
        f.write(video_id + "\n")

    print(f"Saved {len(comments)} comments")

    time.sleep(1)


print("\nDONE")