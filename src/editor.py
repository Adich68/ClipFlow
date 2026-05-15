"""
editor.py — Transcribe with Whisper, burn subtitles with FFmpeg.
"""

import os
import subprocess
import logging
import whisper
from src.config import Config

log = logging.getLogger(__name__)


def transcribe_to_srt(video_path: str, srt_path: str, model_name: str = "base") -> str:
    """
    Transcribes audio from video_path using Whisper and writes an .srt file.
    Returns path to the .srt file.
    """
    log.info(f"Transcribing {video_path} with Whisper ({model_name})...")
    model = whisper.load_model(model_name)
    result = model.transcribe(video_path)

    with open(srt_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(result["segments"], start=1):
            start = format_timestamp(seg["start"])
            end = format_timestamp(seg["end"])
            text = seg["text"].strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")

    log.info(f"Transcript saved: {srt_path}")
    return srt_path


def format_timestamp(seconds: float) -> str:
    """Convert float seconds to SRT timestamp format: HH:MM:SS,mmm"""
    ms = int((seconds % 1) * 1000)
    s = int(seconds) % 60
    m = int(seconds // 60) % 60
    h = int(seconds // 3600)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def burn_subtitles(video_path: str, srt_path: str, output_path: str) -> str:
    """
    Uses FFmpeg to burn the .srt subtitles into the video.
    Styled: white text, black outline, centered, slightly above bottom.
    Returns path to the output video.
    """
    log.info(f"Burning subtitles into {video_path}...")

    # Escape the srt path for FFmpeg's subtitles filter (Windows-safe)
    escaped_srt = srt_path.replace("\\", "/").replace(":", "\\:")

    subtitle_style = (
        "FontName=Arial,"
        "FontSize=16,"
        "PrimaryColour=&H00FFFFFF,"   # white
        "OutlineColour=&H00000000,"   # black outline
        "BorderStyle=1,"
        "Outline=2,"
        "Alignment=2,"                # centered bottom
        "MarginV=30"
    )

    result = subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", f"subtitles={escaped_srt}:force_style='{subtitle_style}'",
        "-c:a", "copy",
        output_path
    ], capture_output=True, text=True)

    if result.returncode != 0:
        log.error(f"FFmpeg subtitle burn failed:\n{result.stderr}")
        raise RuntimeError(f"FFmpeg failed: {result.stderr}")

    log.info(f"Captioned video saved: {output_path}")
    return output_path


def add_captions(video_path: str, output_dir: str = "edited") -> str:
    """
    Full caption pipeline: transcribe → .srt → burn into video.
    Returns path to the final captioned video.
    """
    cfg = Config()
    base = os.path.splitext(os.path.basename(video_path))[0]
    srt_path = os.path.join(output_dir, f"{base}.srt")
    output_path = os.path.join(output_dir, f"{base}_captioned.mp4")

    if os.path.exists(output_path):
        log.info(f"Already captioned: {output_path}")
        return output_path

    transcribe_to_srt(video_path, srt_path, model_name=cfg.WHISPER_MODEL)
    burn_subtitles(video_path, srt_path, output_path)

    return output_path
