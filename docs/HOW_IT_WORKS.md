# How Your YouTube Telegram Bot Works – Step by Step

A detailed explanation of what happens when you use the bot.

---

## The Big Picture

```
[Your iPhone]  →  [Telegram Servers]  →  [Your Mac (bot)]  →  [YouTube]  →  [Your Mac]  →  [Telegram]  →  [Your iPhone]
     ↓                    ↓                        ↓              ↓              ↓               ↓
  Send link         Stores message          Bot asks "any       Download      Get file       Send file
                                           new messages?"        video
```

**No one connects directly to your laptop.** Your bot reaches out to Telegram. Your laptop never accepts incoming connections from strangers.

---

## Step-by-Step Process

### 1. You send a message on your iPhone

- Open Telegram → find your bot → type `/audio https://youtube.com/watch?v=xxx`
- Tap Send.
- The message goes to **Telegram's servers** (not your Mac).

### 2. Your bot checks for new messages (polling)

- Your script runs `python run_bot.py` on your Mac.
- About every second it asks Telegram: *"Any new messages for my bot?"*
- This is **polling** – your Mac always starts the connection to Telegram.

### 3. Telegram tells your bot about your message

- Telegram replies: *"Yes, user X sent: /audio https://..."*
- Your Mac receives this in memory. No direct connection from the user to your Mac.

### 4. The bot extracts the YouTube URL

- Your code looks at the text.
- It sees `/audio` → so it will download **audio only**.
- It finds the YouTube URL with a regex.

### 5. The bot downloads from YouTube

- Your Mac connects to **YouTube's servers** (googlevideo.com, etc.).
- yt-dlp downloads the audio (or video) at the chosen quality.
- The file is saved in `crul_youtube/temp_downloads/` (in the project folder).
- This step can be slow on a weak connection.

### 6. The bot sends the file back through Telegram

- Your Mac opens the downloaded file.
- It uploads it to **Telegram's servers**.
- Telegram stores it and delivers it to your iPhone.

### 7. You see the file on your iPhone

- A new message appears in the chat with the file (document or video).
- **To save to your iPhone:**
  - **Tap and hold** the file.
  - Choose **"Save to Files"** or **"Share"** → **"Save to Photos"** (for video).
  - Or tap the file to open it, then use the share button.

---

## Quick Reference: Saving on iPhone

| File Type | How to Save |
|-----------|-------------|
| **Audio (MP3)** | Tap and hold → **Save to Files** or **Share** |
| **Video** | Tap and hold → **Save Video** or **Share** → Save to Photos |

---

## Quality Options

- **Video**: Paste link = best. Or `/video 720` link for 720p (faster upload).
- **Audio**: `/audio` link = 128kbps. `/audio high` link = 192kbps.
- Use `/help` in the bot for full options.

---

## If Upload Fails

- The file is **kept** in `temp_downloads/`.
- A **Retry** button appears – tap it to resend (no re-download).
- Or type `/retry`.
- The file is deleted only after a successful send.

---

## If Download Fails

- **Timeout** – Try a shorter video or use `/audio`.
- **File too big** – Telegram limit is 50 MB. Use `/audio` or lower quality.
- **"Download failed"** – Try another video or a different network.
