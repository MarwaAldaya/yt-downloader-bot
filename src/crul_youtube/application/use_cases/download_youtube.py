"""Use case: Download YouTube video or audio."""

from crul_youtube.application.ports.downloader import YouTubeDownloaderPort
from crul_youtube.domain.entities import DownloadRequest, DownloadResult


class DownloadYouTubeUseCase:
    """Orchestrates downloading YouTube content.

    Depends only on the downloader port - infrastructure can be swapped easily.
    """

    def __init__(self, downloader: YouTubeDownloaderPort) -> None:
        self._downloader = downloader

    def execute(self, request: DownloadRequest) -> DownloadResult | None:
        """Execute the download.

        Args:
            request: URL, output dir, and audio-only flag

        Returns:
            DownloadResult on success, None on failure
        """
        return self._downloader.download(
            url=request.url,
            output_dir=request.output_dir,
            audio_only=request.audio_only,
            audio_quality=request.audio_quality,
            video_quality=request.video_quality,
        )
