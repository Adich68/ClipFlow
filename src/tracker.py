"""
tracker.py — Keeps track of which Twitch clip IDs have already been uploaded.
Uses a simple flat file so no database needed.
"""

import os
import logging

log = logging.getLogger(__name__)
TRACKER_FILE = "uploaded_clips.txt"


def load_uploaded() -> set[str]:
    """Load the set of already-uploaded clip IDs."""
    if not os.path.exists(TRACKER_FILE):
        return set()
    with open(TRACKER_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())


def save_uploaded(uploaded: set[str]) -> None:
    """Save the full set of uploaded clip IDs."""
    with open(TRACKER_FILE, "w") as f:
        for clip_id in sorted(uploaded):
            f.write(clip_id + "\n")
    log.info(f"Tracker updated: {len(uploaded)} clips recorded.")
