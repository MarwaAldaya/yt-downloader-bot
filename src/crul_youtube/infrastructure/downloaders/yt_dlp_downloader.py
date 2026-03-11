"""yt-dlp implementation of YouTubeDownloaderPort."""

import shutil
from pathlib import Path

from crul_youtube.application.ports.downloader import YouTubeDownloaderPort
from crul_youtube.domain.entities import AUDIO_QUALITIES, DownloadResult
from crul_youtube.infrastructure.config import settings


class YtDlpDownloader(YouTubeDownloaderPort):
    """Downloads YouTube content using yt-dlp."""

    def _has_ffmpeg(self) -> bool:
        return shutil.which("ffmpeg") is not None

    def _video_format(self, quality: str, has_ffmpeg: bool) -> str:
        """Get yt-dlp format string for video quality."""
        if quality == "best" or not has_ffmpeg:
            return "bestvideo+bestaudio/best" if has_ffmpeg else "best"
        height = {"1080": 1080, "720": 720, "480": 480, "360": 360}.get(quality)
        if height:
            return f"bestvideo[height<={height}]+bestaudio/best[height<={height}]"
        return "bestvideo+bestaudio/best"

    def _build_ydl_opts(
        self,
        output_dir: Path,
        audio_only: bool,
        audio_quality: str = "medium",
        video_quality: str = "best",
    ) -> dict:
        outtmpl = str(output_dir / "%(title)s.%(ext)s")
        has_ffmpeg = self._has_ffmpeg()
        network_opts = {
            "socket_timeout": settings.socket_timeout,
            "retries": settings.download_retries,
            "retry_sleep": settings.retry_sleep,
            "extractor_retries": settings.extractor_retries,
        }
        base_opts = {
            "outtmpl": outtmpl,
            "restrictfilenames": True,
            "quiet": True,
            **network_opts,
        }

        if audio_only:
            opts = {**base_opts, "format": "bestaudio/best"}
            kbps = AUDIO_QUALITIES.get(audio_quality, AUDIO_QUALITIES["medium"])
            if has_ffmpeg:
                opts["postprocessors"] = [
                    {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": kbps}
                ]
        else:
            opts = {**base_opts}
            opts["format"] = self._video_format(video_quality, has_ffmpeg)
            if has_ffmpeg:
                opts["merge_output_format"] = "mp4"

        return opts

    def download(
        self,
        url: str,
        output_dir: Path,
        audio_only: bool = False,
        audio_quality: str = "medium",
        video_quality: str = "best",
    ) -> DownloadResult | None:
        import yt_dlp

        output_dir.mkdir(parents=True, exist_ok=True)
        ydl_opts = self._build_ydl_opts(
            output_dir, audio_only, audio_quality, video_quality
        )

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
        except Exception:
            return None

        if not info:
            return None

        # Get actual file path (after postprocessing → correct .mp3 path when using FFmpegExtractAudio)
        requested = info.get("requested_downloads", [])
        for req in requested:
            filepath_str = req.get("filepath") or req.get("filename")
            if filepath_str:
                file_path = Path(filepath_str)
                if file_path.exists():
                    return DownloadResult(
                        file_path=file_path,
                        video_id=info.get("id", ""),
                        is_audio=audio_only,
                    )

        # Fallback: file is in output_dir with sanitized title (from restrictfilenames)
        video_id = info.get("id", "")
        media_extensions = {".mp3", ".m4a", ".webm", ".mp4", ".mkv"}
        all_media = [f for f in output_dir.iterdir() if f.suffix.lower() in media_extensions]
        if all_media:
            newest = max(all_media, key=lambda x: x.stat().st_mtime)
            return DownloadResult(file_path=newest, video_id=video_id, is_audio=audio_only)
        return None
