from youtube_transcript_api import YouTubeTranscriptApi
from googleapiclient.discovery import build


# def get_video_transcript(youtube, video_id):
#     # List available caption tracks
#     captions_response = youtube.captions().list(
#         part="id,snippet",
#         videoId=video_id
#     ).execute()

#     captions = captions_response.get("items", [])
#     if not captions:
#         print("No captions found for this video.")
#         return None

#     # Use the first available caption track
#     caption_id = captions[0]["id"]

#     # Download the caption track
#     caption_download = youtube.captions().download(
#         id=caption_id
#     ).execute()

#     # The response contains XML or text depending on track type
#     return caption_download


def get_transcript(video_id):
    ytt_api = YouTubeTranscriptApi()
    fetched_transcript = ytt_api.fetch(video_id)

    out = []
    for snippet in fetched_transcript:
        out.append({"start": snippet.start, "duration": snippet.duration, "text": snippet.text})
    return out


def _get_replies(youtube, parent_id):
    """Fetch all replies to a given comment thread recursively."""
    replies = []
    next_page_token = None

    while True:
        reply_request = youtube.comments().list(
            part="snippet",
            parentId=parent_id,
            maxResults=100,
            textFormat="plainText",
            pageToken=next_page_token
        )
        reply_response = reply_request.execute()

        for item in reply_response.get("items", []):
            snippet = item["snippet"]
            replies.append({
                "author": snippet["authorDisplayName"],
                "text": snippet["textDisplay"],
                "published": snippet["publishedAt"],
                # "likeCount": snippet["likeCount"],
                "parentId": parent_id,
            })

        next_page_token = reply_response.get("nextPageToken")
        if not next_page_token:
            break

    return replies


def get_comments(youtube, video_id):
    """Fetch all top-level comments and replies recursively, store hierarchically."""

    all_comments = []
    next_page_token = None

    while True:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,
            textFormat="plainText",
            pageToken=next_page_token
        )
        response = request.execute()

        for item in response.get("items", []):
            top_snippet = item["snippet"]["topLevelComment"]["snippet"]
            top_comment_id = item["id"]

            top_comment = {
                "id": top_comment_id,
                "author": top_snippet["authorDisplayName"],
                "text": top_snippet["textDisplay"],
                "published": top_snippet["publishedAt"],
                # "likeCount": top_snippet["likeCount"],
                "replies": []
            }

            # If there are replies, fetch them
            if item["snippet"]["totalReplyCount"] > 0:
                top_comment["replies"] = _get_replies(youtube, top_comment_id)

            all_comments.append(top_comment)

        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break

    return all_comments
