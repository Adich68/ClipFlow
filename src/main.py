"""
Hasan Clips Auto-Pipeline
Fetches top Twitch clips → downloads → adds captions → generates title → uploads to YouTube
"""

import os
import sys
import logging
from datetime import datetime
from src.config import Config
from src.twitch import fetch_top_clips
from src.downloader import download_clip
from src.editor import add_captions
from src.titler import generate_title
from src.uploader import upload_to_youtube
from src.tracker import load_uploaded, save_uploaded

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("pipeline.log")
    ]
)
log = logging.getLogger(__name__)


def run_pipeline():
    cfg = Config()
    uploaded = load_uploaded()

    log.info("Fetching top Twitch clips for HasanAbi...")
    clips = fetch_top_clips(
        broadcaster_id=cfg.TWITCH_BROADCASTER_ID,
        client_id=cfg.TWITCH_CLIENT_ID,
        client_secret=cfg.TWITCH_CLIENT_SECRET,
        count=cfg.CLIPS_PER_RUN,
        period=cfg.CLIP_PERIOD  # "day" | "week" | "all"
    )

    new_clips = [c for c in clips if c["id"] not in uploaded]
    log.info(f"Found {len(new_clips)} new clips to process.")

    if not new_clips:
        log.info("No new clips. Exiting.")
        return

    for clip in new_clips[:cfg.MAX_UPLOADS_PER_RUN]:
        clip_id = clip["id"]
        title_hint = clip["title"]
        log.info(f"Processing clip: {clip_id} — '{title_hint}'")

        try:
            # 1. Download
            raw_path = download_clip(clip, output_dir=cfg.DOWNLOAD_DIR)
            if not raw_path:
                log.warning(f"Skipping {clip_id} — download failed.")
                continue

            # 2. Add captions
            captioned_path = add_captions(raw_path, output_dir=cfg.EDITED_DIR)

            # 3. Generate YouTube title + description
            title, description = generate_title(
                clip_title=title_hint,
                transcript_path=captioned_path.replace(".mp4", ".srt"),
                anthropic_api_key=cfg.ANTHROPIC_API_KEY
            )

            # 4. Upload to YouTube
            video_id = upload_to_youtube(
                video_path=captioned_path,
                title=title,
                description=description,
                credentials_path=cfg.YOUTUBE_CREDENTIALS_PATH,
                token_path=cfg.YOUTUBE_TOKEN_PATH,
                category_id="24",  # Entertainment
                tags=["HasanAbi", "Hasan", "Twitch", "clips", "political commentary"]
            )

            if video_id:
                log.info(f"Uploaded! YouTube ID: {video_id} | Title: {title}")
                uploaded.add(clip_id)
                save_uploaded(uploaded)
            else:
                log.error(f"Upload failed for clip {clip_id}")

        except Exception as e:
            log.exception(f"Error processing clip {clip_id}: {e}")
            continue

    log.info("Pipeline run complete.")


if __name__ == "__main__":
    run_pipeline()
