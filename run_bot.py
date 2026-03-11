#!/usr/bin/env python3
"""Entry point for Telegram bot - run from project root: python run_bot.py"""

import sys
from pathlib import Path

# Add src to path for editable/development run
sys.path.insert(0, str(Path(__file__).parent / "src"))

from crul_youtube.presentation.telegram_bot import run

if __name__ == "__main__":
    run()
