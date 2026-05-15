# ClipFlow

An automated pipeline that sources top clips from any Twitch channel, adds AI-generated captions, generates SEO-optimized YouTube titles using an LLM, and uploads — fully hands-off once configured.

```
Twitch API → yt-dlp → Whisper → FFmpeg → Claude → YouTube Data API
```

---

## Features

- Fetches top clips from any Twitch channel via the Helix API
- Downloads with yt-dlp, no manual steps
- Transcribes audio with OpenAI Whisper and burns captions with FFmpeg
- Generates YouTube titles and descriptions with Claude
- Uploads via YouTube Data API v3 with resumable upload support
- Deduplication tracker prevents re-uploading across runs

---

## Tech Stack

| Layer | Tool |
|---|---|
| Clip sourcing | Twitch Helix API |
| Downloading | yt-dlp |
| Transcription | OpenAI Whisper |
| Video editing | FFmpeg |
| Title generation | Anthropic Claude API |
| Upload | YouTube Data API v3 |
| Auth | OAuth 2.0 (Google) |

---

## Project Structure

```
clipflow/
├── src/
│   ├── main.py         # Pipeline orchestrator
│   ├── config.py       # Centralized settings
│   ├── twitch.py       # Twitch API client
│   ├── downloader.py   # yt-dlp wrapper
│   ├── editor.py       # Whisper + FFmpeg caption pipeline
│   ├── titler.py       # LLM title/description generation
│   ├── uploader.py     # YouTube OAuth2 + upload
│   └── tracker.py      # Deduplication via flat file
├── tests/
│   ├── test_twitch.py
│   ├── test_titler.py
│   └── test_tracker.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

Install FFmpeg:
- **Mac**: `brew install ffmpeg`
- **Ubuntu**: `sudo apt install ffmpeg`
- **Windows**: [ffmpeg.org](https://ffmpeg.org/download.html) — add to PATH

### 2. Set environment variables

```bash
cp .env.example .env
# fill in your keys
```

### 3. YouTube OAuth

Place `client_secrets.json` (from Google Cloud Console) in the project root. The first run opens a browser for authorization — token is cached automatically after that.

### 4. Run

```bash
python src/main.py
```

---

## Configuration

| Variable | Description |
|---|---|
| `TWITCH_CLIENT_ID` | Twitch app client ID |
| `TWITCH_CLIENT_SECRET` | Twitch app client secret |
| `TWITCH_BROADCASTER_ID` | Target channel's numeric user ID |
| `ANTHROPIC_API_KEY` | Claude API key |
| `WHISPER_MODEL` | `base` / `small` / `medium` / `large` |
| `CLIPS_PER_RUN` | Clips to fetch per run |
| `MAX_UPLOADS_PER_RUN` | Upload cap per run (YouTube quota) |
| `CLIP_PERIOD` | `day` / `week` / `all` |

---

## Scheduling

**Linux/Mac:**
```
0 12,18 * * * cd /path/to/clipflow && python src/main.py >> logs/cron.log 2>&1
```

**Windows:** Task Scheduler pointing to `python src/main.py`

---

## Notes

- YouTube API quota: ~10,000 units/day, ~1,600 per upload (~6/day on a new project). Request a quota increase from Google Cloud Console as needed.
- Whisper `base` is fast enough for most clips. Bump to `small` or `medium` for noisier streams.
- Delete `uploaded_clips.txt` to reprocess all clips from scratch.
