"""
uploader.py — Upload videos to YouTube via the Data API v3.
"""

import os
import logging
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
import pickle

log = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
API_SERVICE = "youtube"
API_VERSION = "v3"


def get_authenticated_service(credentials_path: str, token_path: str):
    """
    Handles OAuth2 flow. On first run, opens a browser for auth.
    Saves token to token_path for future runs.
    """
    creds = None

    if os.path.exists(token_path):
        with open(token_path, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "wb") as f:
            pickle.dump(creds, f)

    return build(API_SERVICE, API_VERSION, credentials=creds)


def upload_to_youtube(
    video_path: str,
    title: str,
    description: str,
    credentials_path: str,
    token_path: str,
    category_id: str = "24",
    tags: list[str] = None,
    privacy: str = "public"
) -> str | None:
    """
    Uploads a video to YouTube.
    Returns the YouTube video ID on success, None on failure.

    category_id 24 = Entertainment
    privacy: "public" | "private" | "unlisted"
    """
    if not os.path.exists(video_path):
        log.error(f"Video not found: {video_path}")
        return None

    youtube = get_authenticated_service(credentials_path, token_path)

    body = {
        "snippet": {
            "title": title[:100],  # YouTube max title length
            "description": description,
            "tags": tags or [],
            "categoryId": category_id
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        resumable=True,
        chunksize=1024 * 1024 * 5  # 5MB chunks
    )

    log.info(f"Uploading '{title}' to YouTube...")

    try:
        request = youtube.videos().insert(
            part=",".join(body.keys()),
            body=body,
            media_body=media
        )

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                log.info(f"Upload progress: {progress}%")

        video_id = response.get("id")
        log.info(f"Upload complete: https://youtu.be/{video_id}")
        return video_id

    except HttpError as e:
        log.error(f"YouTube API error: {e.resp.status} — {e.content}")
        return None
