"""Telegram bot presentation."""

import asyncio
import os
from pathlib import Path

from crul_youtube.application.use_cases import DownloadYouTubeUseCase
from crul_youtube.domain.entities import DownloadRequest
from crul_youtube.infrastructure.config import settings
from crul_youtube.infrastructure.downloaders import YtDlpDownloader
from crul_youtube.presentation.utils import extract_youtube_url, parse_quality_from_message

# Temp downloads in project folder (not Desktop)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
TEMP_DOWNLOADS_DIR = PROJECT_ROOT / "temp_downloads"

# user_id -> (file_path, audio_only) - keep file for retry when upload fails
_pending_retries: dict[int, tuple[Path, bool]] = {}

RETRY_CALLBACK = "retry_upload"
UPLOAD_TIMEOUT = 600  # 10 min for slow uploads


def _load_bot_token() -> str | None:
    """Load bot token from env or .env file."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if token:
        return token
    for base in (Path.cwd(), PROJECT_ROOT):
        env_path = base / ".env"
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                if line.startswith("TELEGRAM_BOT_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"\'')
    return None


def _create_use_case() -> DownloadYouTubeUseCase:
    """Composition root - wire dependencies."""
    return DownloadYouTubeUseCase(YtDlpDownloader())


BOT_HELP = """
📥 *YouTube Downloader Bot*

*Download Video*
• Paste link → best quality
• `/video 720` link → 720p (faster upload)
• `/video 480` link → 480p
• `/video 360` link → 360p

*Download Audio (MP3)*
• `/audio` link → 128kbps (default, faster)
• `/audio medium` link → 128kbps
• `/audio high` link → 192kbps (better quality)
• `/audio low` link → 96kbps (smallest)

*Other*
• `/retry` – Resend if upload failed (no re-download)
• `/help` – Show this help

_Limit: 50MB per file. Use /audio for long videos._
"""


async def _send_help(reply_func):
    """Send help message. reply_func is message.reply_text."""
    await reply_func(BOT_HELP, parse_mode="Markdown")


def _cleanup_old_pending(user_id: int) -> None:
    """Remove and delete any previous pending file for user."""
    if user_id in _pending_retries:
        old_path, _ = _pending_retries.pop(user_id)
        old_path.unlink(missing_ok=True)


async def _handle_message(update, context) -> None:
    """Handle incoming messages with YouTube links."""
    use_case = _create_use_case()
    message = update.message
    if not message or not message.text:
        return

    user_id = message.from_user.id if message.from_user else 0
    text = message.text.strip()
    url = extract_youtube_url(text)
    audio_only, audio_quality, video_quality = parse_quality_from_message(text, url)

    if text.startswith("/") and not text.startswith("/audio") and not text.startswith("/video"):
        return

    if not url:
        await _send_help(message.reply_text)
        return

    # New download - clear any previous pending retry
    _cleanup_old_pending(user_id)

    quality_hint = f" ({audio_quality})" if audio_only else f" ({video_quality}p)" if video_quality != "best" else ""
    status_msg = await message.reply_text(f"⬇️ Downloading{quality_hint}...")
    TEMP_DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

    try:
        loop = asyncio.get_event_loop()
        request = DownloadRequest(
            url=url,
            output_dir=TEMP_DOWNLOADS_DIR,
            audio_only=audio_only,
            audio_quality=audio_quality,
            video_quality=video_quality,
        )
        result = await loop.run_in_executor(
            None,
            lambda: use_case.execute(request),
        )
    except Exception as e:
        await status_msg.edit_text(f"❌ Error: {e}")
        return

    if not result:
        await status_msg.edit_text("❌ Download failed. Try another video.")
        return

    file_path = result.file_path
    file_size = file_path.stat().st_size

    if file_size > settings.telegram_max_file_size:
        file_path.unlink(missing_ok=True)
        await status_msg.edit_text(
            f"❌ File too large ({file_size / 1024 / 1024:.1f} MB). "
            "Telegram limit is 50 MB. Try /audio for a smaller file."
        )
        return

    try:
        await status_msg.edit_text("📤 Uploading...")
        caption = "Tap and hold → Save to Files" if audio_only else "Tap and hold → Save Video"
        if audio_only:
            await message.reply_document(
                document=file_path,
                filename=file_path.name,
                caption=caption,
                write_timeout=UPLOAD_TIMEOUT,
            )
        else:
            await message.reply_video(
                video=file_path,
                filename=file_path.name,
                caption=caption,
                write_timeout=UPLOAD_TIMEOUT,
            )
        await status_msg.edit_text("✓ Done!")
        file_path.unlink(missing_ok=True)  # Success - delete temp file
    except Exception as e:
        # Keep file for retry - don't delete
        _pending_retries[user_id] = (file_path, audio_only)
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [[InlineKeyboardButton("🔄 Retry send", callback_data=RETRY_CALLBACK)]]
        await status_msg.edit_text(
            f"❌ Upload failed: {e}\n\nFile saved. Tap Retry below to try again (no re-download needed).",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )


async def _handle_retry_callback(update, context) -> None:
    """Handle Retry button press - resend file without redownloading."""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup

    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id if query.from_user else 0

    if user_id not in _pending_retries:
        await query.edit_message_text("No file to retry. Send a new YouTube link.")
        return

    file_path, audio_only = _pending_retries.pop(user_id)
    if not file_path.exists():
        await query.edit_message_text("File expired. Send the link again to re-download.")
        return

    try:
        await query.edit_message_text("📤 Uploading...")
        caption = "Tap and hold → Save to Files" if audio_only else "Tap and hold → Save Video"
        if audio_only:
            await context.bot.send_document(
                chat_id=query.message.chat_id,
                document=file_path,
                filename=file_path.name,
                caption=caption,
                write_timeout=UPLOAD_TIMEOUT,
            )
        else:
            await context.bot.send_video(
                chat_id=query.message.chat_id,
                video=file_path,
                filename=file_path.name,
                caption=caption,
                write_timeout=UPLOAD_TIMEOUT,
            )
        await query.edit_message_text("✓ Done!")
        file_path.unlink(missing_ok=True)
    except Exception as e:
        _pending_retries[user_id] = (file_path, audio_only)
        keyboard = [[InlineKeyboardButton("🔄 Retry send", callback_data=RETRY_CALLBACK)]]
        await query.edit_message_text(
            f"❌ Upload failed again: {e}\n\nTap Retry to try again.",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )


async def _handle_retry_command(update, context) -> None:
    """Handle /retry command - same as Retry button."""
    user_id = update.message.from_user.id if update.message.from_user else 0
    if user_id not in _pending_retries:
        await update.message.reply_text("No file to retry. Send a new YouTube link first.")
        return

    file_path, audio_only = _pending_retries.pop(user_id)
    if not file_path.exists():
        await update.message.reply_text("File expired. Send the link again to re-download.")
        return

    try:
        status_msg = await update.message.reply_text("📤 Uploading...")
        caption = "Tap and hold → Save to Files" if audio_only else "Tap and hold → Save Video"
        if audio_only:
            await update.message.reply_document(
                document=file_path,
                filename=file_path.name,
                caption=caption,
                write_timeout=UPLOAD_TIMEOUT,
            )
        else:
            await update.message.reply_video(
                video=file_path,
                filename=file_path.name,
                caption=caption,
                write_timeout=UPLOAD_TIMEOUT,
            )
        await status_msg.edit_text("✓ Done!")
        file_path.unlink(missing_ok=True)
    except Exception as e:
        _pending_retries[user_id] = (file_path, audio_only)
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [[InlineKeyboardButton("🔄 Retry send", callback_data=RETRY_CALLBACK)]]
        await update.message.reply_text(
            f"❌ Upload failed: {e}\n\nTap Retry below to try again.",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )


async def _start_command(update, context) -> None:
    """Handle /start command."""
    await update.message.reply_text("👋 Send a YouTube link or /help for options.")


async def _help_command(update, context) -> None:
    """Handle /help command."""
    await _send_help(update.message.reply_text)


def run() -> None:
    """Run the Telegram bot."""
    try:
        from telegram import Update
        from telegram.ext import Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters
    except ImportError:
        print("Install python-telegram-bot: pip install python-telegram-bot")
        return

    token = _load_bot_token()
    if not token:
        print(
            "Set your bot token:\n"
            "  export TELEGRAM_BOT_TOKEN='your_token'\n"
            "  Or create a .env file with TELEGRAM_BOT_TOKEN=your_token\n\n"
            "Get a token from @BotFather on Telegram."
        )
        return

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", _start_command))
    app.add_handler(CommandHandler("help", _help_command))
    app.add_handler(CommandHandler("retry", _handle_retry_command))
    app.add_handler(CommandHandler("audio", _handle_message))
    app.add_handler(CommandHandler("video", _handle_message))
    app.add_handler(CallbackQueryHandler(_handle_retry_callback, pattern=RETRY_CALLBACK))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, _handle_message))

    print("Bot running! Open Telegram and send a YouTube link to your bot.")
    print(f"Temp downloads: {TEMP_DOWNLOADS_DIR}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)
