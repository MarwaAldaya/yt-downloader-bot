"""Port (interface) for YouTube download functionality."""

from abc import ABC, abstractmethod
from pathlib import Path

from crul_youtube.domain.entities import DownloadResult


class YouTubeDownloaderPort(ABC):
    """Abstract interface for downloading YouTube content.

    Implementations can use yt-dlp, youtube-dl, or any other backend.
    """

    @abstractmethod
    def download(
        self,
        url: str,
        output_dir: Path,
        audio_only: bool = False,
        audio_quality: str = "medium",
        video_quality: str = "best",
    ) -> DownloadResult | None:
        """Download video or audio from YouTube.

        Args:
            url: YouTube video URL
            output_dir: Directory to save the file
            audio_only: If True, download only audio
            audio_quality: high(192)|medium(128)|low(96) kbps
            video_quality: best|1080|720|480|360

        Returns:
            DownloadResult if successful, None on failure
        """
        ...
