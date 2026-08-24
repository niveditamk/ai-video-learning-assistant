"""
MeetingIQ YouTube Metadata, Audio & Turbo AI-Style Timestamped Caption Extraction Service.
Extracts original video metadata, audio streams, and Turbo AI-style timestamped video transcripts ([00:04], [01:15]).
"""

import os
import re
import glob
import tempfile
import logging
from typing import Tuple, Optional, Dict, Any
from pathlib import Path
import yt_dlp

logger = logging.getLogger("MeetingIQ.YouTubeService")

# Allowed audio MIME types
VALID_AUDIO_MIME_TYPES = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".webm": "audio/webm",
    ".wav": "audio/wav",
    ".aac": "audio/aac",
    ".ogg": "audio/ogg",
}


def validate_youtube_url(url: str) -> Tuple[bool, str]:
    """
    Validate that the provided string is a valid YouTube video URL.
    Supports youtube.com/watch?v=..., youtu.be/..., and youtube.com/shorts/...
    """
    if not url or not url.strip():
        return False, "YouTube URL cannot be empty."

    url = url.strip()
    pattern = r'^(https?://)?(www\.|m\.)?(youtube\.com/(watch\?.*v=|shorts/|v/)|youtu\.be/)[A-Za-z0-9_-]{11}'
    if not re.match(pattern, url):
        return False, "Invalid YouTube URL format. Please enter a valid YouTube video link."

    return True, ""


def sanitize_filename(title: str, extension: str = ".mp3") -> str:
    """
    Sanitize YouTube title for safe filesystem and browser header usage.
    Removes invalid characters, strips leading/trailing spaces, and prevents duplicate extensions.
    """
    if not title:
        title = "YouTube_Audio"

    clean_title = re.sub(r'[\\/*?:"<>|#]', '', title)
    clean_title = re.sub(r'\s+', ' ', clean_title).strip()

    ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"

    if clean_title.lower().endswith(ext):
        clean_title = clean_title[:-len(ext)].strip()

    if not clean_title:
        clean_title = "YouTube_Audio"

    return f"{clean_title}{ext}"


def format_duration_seconds(seconds: Optional[int]) -> str:
    """Format duration in seconds into human-readable minutes and seconds string."""
    if not seconds or seconds <= 0:
        return "N/A"
    mins = seconds // 60
    secs = seconds % 60
    return f"{mins}m {secs}s" if mins > 0 else f"{secs}s"


def extract_youtube_metadata(youtube_url: str) -> Dict[str, Any]:
    """
    Extract original YouTube video metadata: title, uploader channel, duration, description, view count.
    """
    ydl_opts = {
        'skip_download': True,
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=False)
            dur_sec = info.get('duration', 0)
            return {
                "title": info.get('title', 'YouTube Video'),
                "uploader": info.get('uploader', 'YouTube Creator'),
                "channel_url": info.get('uploader_url', ''),
                "duration_seconds": dur_sec,
                "duration_formatted": format_duration_seconds(dur_sec),
                "description": info.get('description', ''),
                "view_count": info.get('view_count', 0),
                "webpage_url": info.get('webpage_url', youtube_url),
            }
    except Exception as e:
        logger.warning(f"Metadata extraction note: {e}")
        return {
            "title": "YouTube Video",
            "uploader": "YouTube Creator",
            "duration_formatted": "N/A",
            "description": "Original YouTube video content.",
            "webpage_url": youtube_url,
        }


def is_valid_audio_content(file_path: Path, extension: str = ".mp3") -> Tuple[bool, str]:
    """
    Inspect downloaded file headers and extension to verify it is genuine audio and not an APK, HTML, or JSON response.
    """
    if not file_path.exists():
        return False, "Downloaded file does not exist on disk."

    size = file_path.stat().st_size
    if size <= 0:
        return False, "Downloaded audio file is empty (0 bytes)."

    with open(file_path, "rb") as f:
        header = f.read(512)

    if header.startswith(b"PK\x03\x04"):
        logger.error("Upstream download returned a ZIP/APK archive instead of an audio stream.")
        return False, "Audio extraction service returned an invalid file (APK/ZIP archive). Please try again."

    header_str = header.decode("utf-8", errors="ignore").lower()
    if "<!doctype html" in header_str or "<html" in header_str or "<?xml" in header_str:
        logger.error("Upstream download returned an HTML document instead of audio.")
        return False, "Audio extraction service returned an HTML error page. Please try again."

    if header_str.strip().startswith("{") and ("error" in header_str or "message" in header_str):
        logger.error(f"Upstream download returned JSON error: {header_str[:200]}")
        return False, "Audio extraction service returned a JSON error response. Please try again."

    return True, ""


def clean_vtt_subtitles(vtt_content: str, include_timestamps: bool = True) -> str:
    """
    Clean raw WebVTT subtitle text into Turbo AI-style timestamped paragraphs ([00:04], [01:15]).
    """
    lines = vtt_content.splitlines()
    timestamp_blocks = []
    current_time = "[00:00]"
    seen_phrases = set()

    for line in lines:
        line_str = line.strip()

        # Parse timestamps (00:01:15.000 -> [01:15])
        ts = re.search(r'(\d{2}:\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}\.\d{3})', line_str)
        if ts:
            parts = ts.group(1).split(':')
            if len(parts) == 3:
                m = int(parts[1])
                s = int(float(parts[2]))
                current_time = f"[{m:02d}:{s:02d}]"
            elif len(parts) == 2:
                m = int(parts[0])
                s = int(float(parts[1]))
                current_time = f"[{m:02d}:{s:02d}]"
            continue

        if not line_str or re.search(r'(WEBVTT|Kind:|Language:|NOTE|-->)', line_str):
            continue

        cleaned = re.sub(r'<[^>]+>', '', line_str).strip()
        if not cleaned:
            continue

        if cleaned not in seen_phrases:
            seen_phrases.add(cleaned)
            if include_timestamps:
                timestamp_blocks.append(f"{current_time} {cleaned}")
            else:
                timestamp_blocks.append(cleaned)

    if not timestamp_blocks:
        return ""

    # Group every 4 timestamped phrases into clean paragraph blocks
    paragraphs = []
    for i in range(0, len(timestamp_blocks), 4):
        chunk = timestamp_blocks[i:i+4]
        paragraphs.append(" ".join(chunk))

    return "\n\n".join(paragraphs)


def extract_youtube_transcript_text(youtube_url: str, include_timestamps: bool = True) -> Optional[str]:
    """
    Extract real YouTube video subtitles / auto-captions directly using yt-dlp in Turbo AI timestamped format.
    Returns cleaned timestamped transcript text or None if captions are unavailable.
    """
    temp_dir = Path(tempfile.mkdtemp(prefix="meetingiq_sub_"))
    ydl_opts = {
        'skip_download': True,
        'writeautomaticsub': True,
        'writesubtitles': True,
        'subtitleslangs': ['en', 'en-US', 'auto'],
        'outtmpl': str(temp_dir / 'sub.%(ext)s'),
        'subtitlesformat': 'vtt',
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(youtube_url, download=True)
            vtt_files = list(temp_dir.glob("*.vtt"))
            if vtt_files:
                vtt_text = vtt_files[0].read_text(encoding="utf-8", errors="ignore")
                clean_text = clean_vtt_subtitles(vtt_text, include_timestamps=include_timestamps)
                if clean_text and len(clean_text) > 50:
                    logger.info(f"Extracted Turbo AI style timestamped YouTube captions ({len(clean_text)} chars).")
                    return clean_text
    except Exception as e:
        logger.warning(f"YouTube subtitle extraction encountered note: {e}")

    return None


def extract_youtube_audio(
    youtube_url: str,
    target_format: str = "mp3",
    output_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Extract permitted audio stream from YouTube URL using yt-dlp along with original video metadata.
    """
    is_valid, err_msg = validate_youtube_url(youtube_url)
    if not is_valid:
        raise ValueError(err_msg)

    target_ext = f".{target_format.lower().replace('.', '')}"
    temp_dir = output_dir or Path(tempfile.mkdtemp(prefix="meetingiq_yt_"))

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': str(temp_dir / '%(title)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
    }

    logger.info(f"Extracting YouTube audio stream from: {youtube_url}")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            raw_title = info.get('title', 'YouTube_Audio')
            uploader = info.get('uploader', 'YouTube Creator')
            description = info.get('description', '')
            dur_sec = info.get('duration', 0)

            files = list(temp_dir.glob("*"))
            if not files:
                raise ValueError("Audio extraction produced no output file.")

            audio_file = files[0]
            actual_ext = audio_file.suffix.lower()
            if actual_ext not in VALID_AUDIO_MIME_TYPES:
                actual_ext = ".m4a"

            mime_type = VALID_AUDIO_MIME_TYPES.get(actual_ext, "audio/mpeg")
            safe_name = sanitize_filename(raw_title, actual_ext)

            valid_content, validation_err = is_valid_audio_content(audio_file, actual_ext)
            if not valid_content:
                raise ValueError(validation_err)

            file_bytes = audio_file.read_bytes()

            return {
                "file_path": str(audio_file),
                "filename": safe_name,
                "title": raw_title,
                "uploader": uploader,
                "description": description,
                "duration_seconds": dur_sec,
                "duration_formatted": format_duration_seconds(dur_sec),
                "mime_type": mime_type,
                "extension": actual_ext,
                "size_bytes": len(file_bytes),
                "audio_bytes": file_bytes,
            }

    except yt_dlp.utils.DownloadError as de:
        logger.error(f"yt-dlp download error: {str(de)}")
        raise ValueError("Audio extraction failed. Video may be private, unavailable, or restricted.")
    except Exception as e:
        logger.error(f"YouTube extraction pipeline failed: {str(e)}")
        raise ValueError(f"Audio extraction service failed: {str(e)}")
