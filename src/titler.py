"""
titler.py — Generate YouTube titles and descriptions using Claude.
"""

import os
import logging
import anthropic

log = logging.getLogger(__name__)

TITLE_PROMPT = """You are writing YouTube titles and descriptions for a HasanAbi clips channel called "Peak Hasan".

Twitch clip title: {clip_title}

Transcript excerpt:
{transcript}

Write a YouTube title and description for this clip. Follow these rules:

TITLE:
- Under 60 characters, punchy and opinionated
- Start with an all-caps hook word or phrase
- End with "| Hasanabi Reacts" unless Hasan is the main subject
- Match the energy of the clip — these are political/commentary clips
- Good examples: "THE CHINAMAXXING IS REAL | Hasanabi Reacts", "China Plays Trump Like a Fiddle | Hasanabi Reacts", "\\"Liberal\\" MELTS DOWN Over Hasan Being Anti-Trump"
- Bad examples: "Hasan reacts to interesting political moment", "Funny Hasan clip #47"

DESCRIPTION:
- First line: punchy 1-2 sentence summary of the specific topic, conversational tone
- Then a blank line
- Then these lines exactly:
  Find Hasan Live at: https://www.twitch.tv/hasanabi
  Clip from HasanAbi's Twitch stream.
  #hasanabi #hasanreactions #reacts #PeakHasan

Respond in this exact format:
TITLE: <title here>
DESCRIPTION: <description here>"""


def read_transcript(srt_path: str, max_chars: int = 1500) -> str:
    if not os.path.exists(srt_path):
        return ""
    lines = []
    with open(srt_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.isdigit() or "-->" in line or line == "":
                continue
            lines.append(line)
    return " ".join(lines)[:max_chars]


def generate_title(
    clip_title: str,
    transcript_path: str,
    anthropic_api_key: str
) -> tuple[str, str]:
    transcript = read_transcript(transcript_path)

    if not transcript:
        log.warning("No transcript found, using clip title as YouTube title.")
        return clip_title, "Clip from HasanAbi's Twitch stream.\n\nFind Hasan Live at: https://www.twitch.tv/hasanabi\n#hasanabi #hasanreactions #reacts #PeakHasan"

    prompt = TITLE_PROMPT.format(clip_title=clip_title, transcript=transcript)

    try:
        client = anthropic.Anthropic(api_key=anthropic_api_key)
        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        )
        response = message.content[0].text.strip()
        title, description = parse_response(response, fallback_title=clip_title)
        log.info(f"Generated title: {title}")
        return title, description

    except Exception as e:
        log.error(f"Title generation failed: {e}")
        return clip_title, "Clip from HasanAbi's Twitch stream."


def parse_response(response: str, fallback_title: str) -> tuple[str, str]:
    title = fallback_title
    description_lines = []
    in_description = False

    for line in response.splitlines():
        if line.startswith("TITLE:"):
            title = line.replace("TITLE:", "").strip()
        elif line.startswith("DESCRIPTION:"):
            in_description = True
            first_line = line.replace("DESCRIPTION:", "").strip()
            if first_line:
                description_lines.append(first_line)
        elif in_description:
            description_lines.append(line)

    description = "\n".join(description_lines).strip() if description_lines else "Clip from HasanAbi's Twitch stream."
    return title, description