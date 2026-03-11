#!/usr/bin/env python3
"""Entry point for CLI - run from project root: python run_cli.py [url] [-a] [-o dir]"""

import sys
from pathlib import Path

# Add src to path for editable/development run
sys.path.insert(0, str(Path(__file__).parent / "src"))

from crul_youtube.presentation.cli import run

if __name__ == "__main__":
    run()
