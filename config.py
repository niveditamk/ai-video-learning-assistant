"""
Enterprise Configuration Manager for AI Meeting Summarizer.
Handles environment variables, logging setup, path resolution, and system defaults.
"""

import os
import logging
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
SUMMARIES_DIR = DATA_DIR / "summaries"
EXPORTS_DIR = DATA_DIR / "exports"

# Create directories
for directory in [DATA_DIR, TRANSCRIPTS_DIR, SUMMARIES_DIR, EXPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Database Configuration
DB_NAME = os.getenv("DB_NAME", "meeting_summarizer.db")
DB_PATH = BASE_DIR / DB_NAME

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "whisper-1")

# Audio & Media Validation Settings
ALLOWED_AUDIO_EXTENSIONS: List[str] = [
    ".mp3", ".wav", ".m4a", ".aac", ".flac", ".mp4", ".mkv", ".avi", ".mov", ".webm",
    ".txt", ".md", ".json", ".csv", ".pdf", ".docx", ".apk"
]
MAX_AUDIO_SIZE_MB: int = int(os.getenv("MAX_AUDIO_SIZE_MB", "50"))
MAX_AUDIO_SIZE_BYTES: int = MAX_AUDIO_SIZE_MB * 1024 * 1024


# Enterprise Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("MeetingSummarizer")


def is_openai_configured() -> bool:
    """Check if a valid OpenAI API key is set in environment."""
    key = OPENAI_API_KEY
    return bool(key) and key != "your_api_key_here" and len(key) > 10
