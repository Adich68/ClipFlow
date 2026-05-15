"""
downloader.py — Download Twitch clips using yt-dlp.
"""

import os
import subprocess
import logging

log = logging.getLogger(__name__)


def download_clip(clip: dict, output_dir: str = "downloads") -> str | None:
    """
    Downloads a Twitch clip using yt-dlp.
    Returns the path to the downloaded .mp4, or None on failure.
    """
    clip_id = clip["id"]
    clip_url = clip["url"]
    output_path = os.path.join(output_dir, f"{clip_id}.mp4")

    if os.path.exists(output_path):
        log.info(f"Already downloaded: {clip_id}")
        return output_path

    log.info(f"Downloading clip {clip_id} from {clip_url}")

    result = subprocess.run([
        "yt-dlp",
        "--quiet",
        "--no-warnings",
        "-f", "mp4",
        "-o", output_path,
        clip_url
    ], capture_output=True, text=True)

    if result.returncode != 0:
        log.error(f"yt-dlp failed for {clip_id}:\n{result.stderr}")
        return None

    log.info(f"Downloaded: {output_path}")
    return output_path
