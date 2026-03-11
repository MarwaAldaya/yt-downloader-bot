# crul-youtube

YouTube downloader with CLI and Telegram bot. Built with Clean Architecture.

## Features

- **CLI** – Download videos/audio from the command line
- **Telegram Bot** – Download from your phone; send links, get files
- **Quality Options** – Choose video resolution (1080p, 720p, 480p, 360p) or audio bitrate (high/medium/low)
- **Retry on Fail** – If upload fails, retry without re-downloading
- **Temp Storage** – Files saved in project `temp_downloads/` until successfully sent

## Requirements

- **Python 3.10+**
- **yt-dlp** – `pip install yt-dlp`
- **FFmpeg** (optional) – For MP3 conversion. Without it, audio downloads as M4A/WebM.

### Install FFmpeg

- **macOS**: `brew install ffmpeg`
- **Ubuntu/Debian**: `sudo apt install ffmpeg`
- **Windows**: [ffmpeg.org](https://ffmpeg.org/)

## Setup

```bash
pip install -r requirements.txt
```

## Usage

### CLI

```bash
# Video (best quality)
python run_cli.py "https://youtube.com/watch?v=xxx"

# Video with quality
python run_cli.py "URL" --video-quality 720
python run_cli.py "URL" --video-quality 480

# Audio (MP3, 128kbps default)
python run_cli.py "URL" -a

# Audio with quality
python run_cli.py "URL" -a --audio-quality high   # 192kbps
python run_cli.py "URL" -a --audio-quality medium # 128kbps (default)
python run_cli.py "URL" -a --audio-quality low    # 96kbps

# Custom output folder
python run_cli.py "URL" -o /path/to/folder
```

### Telegram Bot

1. Create a bot via **@BotFather** on Telegram → get token
2. Add to `.env`: `TELEGRAM_BOT_TOKEN=your_token`
3. Run: `python run_bot.py`
4. Send a link to your bot

#### Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/help` | Show all commands and quality options |
| `/retry` | Resend file if upload failed (no re-download) |

#### Download Video

| Input | Quality |
|-------|---------|
| Paste link | Best available |
| `/video 1080` link | 1080p |
| `/video 720` link | 720p (faster upload) |
| `/video 480` link | 480p |
| `/video 360` link | 360p |

#### Download Audio (MP3)

| Input | Quality |
|-------|---------|
| `/audio` link | 128kbps (default, faster upload) |
| `/audio high` link | 192kbps |
| `/audio medium` link | 128kbps |
| `/audio low` link | 96kbps (smallest) |

#### If Upload Fails

- A **Retry** button appears
- Or type `/retry`
- No re-download needed; file is kept in `temp_downloads/`

## Output Locations

| Context | Location |
|---------|----------|
| CLI | `~/Desktop/youtube_downloads` |
| Bot temp | `crul_youtube/temp_downloads/` (deleted after successful send) |

## Project Structure

```
crul_youtube/
├── src/crul_youtube/
│   ├── domain/           # Entities
│   ├── application/      # Use cases, ports
│   ├── infrastructure/   # yt-dlp, config
│   └── presentation/     # CLI, Telegram bot
├── temp_downloads/       # Bot temp files (gitignored)
├── run_cli.py
├── run_bot.py
└── requirements.txt
```

## Limits

- **Telegram**: 50 MB per file. Use `/audio` or lower quality for long videos.
- **Filenames**: Video title is used; special characters are sanitized.

## Documentation

- [How the Telegram Bot Works](docs/HOW_IT_WORKS.md) – Step-by-step flow
