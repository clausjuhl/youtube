import json
import subprocess
import csv


def get_channel_videos(channel_url):
    """
    Fetches all videos from a YouTube channel using yt-dlp.
    Returns a list of dictionaries with 'id', 'title', and 'url'.
    """
    # Run yt-dlp in flat-playlist mode (list only, no downloads)
    result = subprocess.run(
        ["yt-dlp", "--flat-playlist", "-J", channel_url],
        capture_output=True, text=True, check=True
    )

    data = json.loads(result.stdout)

    videos = []
    for entry_type in data.get("entries", []):
        for entry in entry_type.get("entries", []):
            video_id = entry.get("id")
            title = entry.get("title", "Untitled")
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            description = entry.get("description", "")
            thumb = entry.get("thumbnails")[-1]
            videos.append({"id": video_id, "title": title, "url": video_url, "description": description, "thumb": thumb.get("url"), "duration": entry.get("duration")})

    return videos

if __name__ == "__main__":
    # Example: channel URL can be a username, handle, or channel ID
    channel_url = "https://www.youtube.com/@realworldaudio"  # Replace with any channel
    videos = get_channel_videos(channel_url)

    print(f"Found {len(videos)} videos.\n")

    # Optionally, save to file
    with open("videos.csv", "w", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "title", "url", "description", "thumb", "duration"])
        writer.writerows(videos)

