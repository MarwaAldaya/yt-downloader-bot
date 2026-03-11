"""Shared utilities for presentation layer."""

import re

from crul_youtube.domain.entities import AUDIO_QUALITIES


def extract_youtube_url(text: str) -> str | None:
    """Extract YouTube URL from message text."""
    patterns = [
        r"(https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+(?:\?\S+)?)",
        r"(https?://youtu\.be/[\w-]+(?:\?\S+)?)",
        r"(https?://(?:www\.)?youtube\.com/shorts/[\w-]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    return None


def is_valid_youtube_url(url: str) -> bool:
    """Check if string contains a valid YouTube URL."""
    return "youtube.com" in url or "youtu.be" in url


def parse_quality_from_message(text: str, url: str | None) -> tuple[bool, str, str]:
    """Parse audio_only, audio_quality, video_quality from message.

    Format: /audio [high|medium|low] url | /video [1080|720|480|360] url | url
    Returns: (audio_only, audio_quality, video_quality)
    """
    text = text.strip()
    audio_only = False
    audio_quality = "medium"
    video_quality = "best"

    # Get part before URL (command + optional quality)
    before_url = text
    if url:
        before_url = text[: text.find(url)].strip()

    if before_url.startswith("/audio"):
        audio_only = True
        rest = before_url[6:].strip()
        for q in ("high", "medium", "low"):
            if rest.lower() == q or rest.lower().startswith(q + " "):
                audio_quality = q
                break
    elif before_url.startswith("/video"):
        rest = before_url[6:].strip()
        for q in ("1080", "720", "480", "360"):
            if rest == q or rest.startswith(q + " "):
                video_quality = q
                break
    return audio_only, audio_quality, video_quality
