"""Domain entities."""

from dataclasses import dataclass
from pathlib import Path


# Quality presets (used by downloader)
AUDIO_QUALITIES = {"high": "192", "medium": "128", "low": "96"}  # kbps
VIDEO_QUALITIES = ["best", "1080", "720", "480", "360"]  # resolution


@dataclass(frozen=True)
class DownloadResult:
    """Result of a YouTube download operation."""

    file_path: Path
    video_id: str
    is_audio: bool


@dataclass(frozen=True)
class DownloadRequest:
    """Input for a download request."""

    url: str
    output_dir: Path
    audio_only: bool = False
    audio_quality: str = "medium"  # high|medium|low (kbps)
    video_quality: str = "best"  # best|1080|720|480|360
