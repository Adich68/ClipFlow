"""
twitch.py — Fetch top clips from HasanAbi's Twitch channel.
"""

import requests
import logging

log = logging.getLogger(__name__)

TWITCH_TOKEN_URL = "https://id.twitch.tv/oauth2/token"
TWITCH_CLIPS_URL = "https://api.twitch.tv/helix/clips"


def get_access_token(client_id: str, client_secret: str) -> str:
    resp = requests.post(TWITCH_TOKEN_URL, params={
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "client_credentials"
    })
    resp.raise_for_status()
    return resp.json()["access_token"]


def fetch_top_clips(
    broadcaster_id: str,
    client_id: str,
    client_secret: str,
    count: int = 20,
    period: str = "day"
) -> list[dict]:
    """
    Returns a list of clip dicts, each containing:
      id, title, url, thumbnail_url, view_count, created_at, duration
    """
    token = get_access_token(client_id, client_secret)
    headers = {
        "Client-ID": client_id,
        "Authorization": f"Bearer {token}"
    }

    # Twitch API supports started_at/ended_at for filtering by time window
    from datetime import datetime, timedelta, timezone
    period_map = {"day": 1, "week": 7, "month": 30, "all": 3650}
    days = period_map.get(period, 7)
    started_at = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()

    params = {
        "broadcaster_id": broadcaster_id,
        "first": min(count, 100),
        "started_at": started_at
    }

    clips = []
    cursor = None

    while len(clips) < count:
        if cursor:
            params["after"] = cursor

        resp = requests.get(TWITCH_CLIPS_URL, headers=headers, params=params)
        resp.raise_for_status()
        data = resp.json()

        batch = data.get("data", [])
        if not batch:
            break

        clips.extend(batch)
        cursor = data.get("pagination", {}).get("cursor")
        if not cursor:
            break

    log.info(f"Fetched {len(clips)} clips from Twitch.")
    return clips[:count]
