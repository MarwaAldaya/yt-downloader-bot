"""Application settings and constants."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Application settings."""

    default_output_dir: Path = Path.home() / "Desktop" / "youtube_downloads"
    telegram_max_file_size: int = 50 * 1024 * 1024  # 50 MB
    socket_timeout: int = 120
    download_retries: int = 15
    retry_sleep: int = 3
    extractor_retries: int = 5

    @property
    def telegram_temp_dir(self) -> Path:
        return self.default_output_dir / "telegram_temp"


settings = Settings()
