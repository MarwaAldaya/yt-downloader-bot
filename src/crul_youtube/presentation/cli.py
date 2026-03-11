"""CLI presentation - command-line interface."""

import argparse
import sys
from pathlib import Path

from crul_youtube.application.use_cases import DownloadYouTubeUseCase
from crul_youtube.domain.entities import DownloadRequest
from crul_youtube.infrastructure.config import settings
from crul_youtube.infrastructure.downloaders import YtDlpDownloader
from crul_youtube.presentation.utils import is_valid_youtube_url


def _create_use_case() -> DownloadYouTubeUseCase:
    """Composition root - wire dependencies."""
    downloader = YtDlpDownloader()
    return DownloadYouTubeUseCase(downloader)


def run() -> None:
    """Run the CLI application."""
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        print("Error: yt-dlp is not installed. Run: pip install yt-dlp")
        sys.exit(1)

    parser = argparse.ArgumentParser(
        description="Download YouTube videos with optional audio conversion"
    )
    parser.add_argument("url", nargs="?", help="YouTube video URL")
    parser.add_argument("-a", "--audio", action="store_true", help="Download audio only (MP3)")
    parser.add_argument(
        "--audio-quality",
        choices=["high", "medium", "low"],
        default="medium",
        help="Audio quality: high(192kbps), medium(128), low(96) (default: medium)",
    )
    parser.add_argument(
        "--video-quality",
        choices=["best", "1080", "720", "480", "360"],
        default="best",
        help="Video quality: best, 1080, 720, 480, 360 (default: best)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=settings.default_output_dir,
        help=f"Output directory (default: {settings.default_output_dir})",
    )
    args = parser.parse_args()

    url = args.url or input("Enter YouTube URL: ").strip()
    if not url:
        print("Error: No URL provided.")
        sys.exit(1)

    if not is_valid_youtube_url(url):
        print("Error: Please provide a valid YouTube URL.")
        sys.exit(1)

    if args.audio:
        print(f"Downloading as audio ({args.audio_quality})...")
    else:
        print(f"Downloading as video ({args.video_quality})...")

    use_case = _create_use_case()
    request = DownloadRequest(
        url=url,
        output_dir=args.output,
        audio_only=args.audio,
        audio_quality=args.audio_quality,
        video_quality=args.video_quality,
    )

    result = use_case.execute(request)

    if result:
        print(f"\n✓ Downloaded to: {result.file_path.parent}")
    else:
        print("Error: Download failed.")
        sys.exit(1)
