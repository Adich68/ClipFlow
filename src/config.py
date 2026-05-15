"""
config.py — All settings in one place. Fill these in before running.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # --- Twitch ---
    TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
    TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET")
    TWITCH_BROADCASTER_ID = "207813352"

    # --- Anthropic (for title generation) ---
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

    # --- YouTube OAuth ---
    YOUTUBE_CREDENTIALS_PATH = "client_secrets.json"
    YOUTUBE_TOKEN_PATH = "youtube_token.json"

    # --- Pipeline behavior ---
    CLIPS_PER_RUN = 20
    MAX_UPLOADS_PER_RUN = 5
    CLIP_PERIOD = "day"

    # --- Whisper model ---
    WHISPER_MODEL = "base"

    # --- Directories ---
    DOWNLOAD_DIR = "downloads"
    EDITED_DIR = "edited"

    def __init__(self):
        os.makedirs(self.DOWNLOAD_DIR, exist_ok=True)
        os.makedirs(self.EDITED_DIR, exist_ok=True)