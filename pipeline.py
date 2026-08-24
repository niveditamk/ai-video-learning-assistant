"""
MeetingIQ & Video Learning Assistant Pipeline Orchestrator.
Manages segmentation, Speech-to-Text, Two-Stage AI Verification, YouTube extraction & captioning, telemetry timing, and persistence.
"""

import time
import uuid
import datetime
import logging
from typing import Optional, Callable
from utils.audio_utils import validate_audio_file
from utils.file_utils import save_export_files
from utils.youtube_service import extract_youtube_audio, validate_youtube_url, extract_youtube_transcript_text
from transcription.whisper_service import transcribe_audio
from summarization.llm_service import generate_meeting_summary
from database import save_meeting_record
from models import MeetingRecord

logger = logging.getLogger("MeetingIQ.Pipeline")


def process_audio_pipeline(
    audio_bytes: bytes,
    filename: str,
    api_key: Optional[str] = None,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> MeetingRecord:
    """Execute full pipeline for uploaded audio/video files."""
    start_time = time.perf_counter()

    def report_status(msg: str):
        logger.info(msg)
        if progress_callback:
            progress_callback(msg)

    report_status("Validating video/audio stream parameters...")
    is_valid, err_msg = validate_audio_file(filename, len(audio_bytes))
    if not is_valid:
        raise ValueError(err_msg)

    report_status("Transcribing video audio stream with Speech-to-Text ASR Engine...")
    transcript_text = transcribe_audio(audio_bytes, filename, api_key=api_key)
    report_status("Transcription completed successfully.")

    report_status("Executing AI Video Learning Assistant & Content Extraction Engine...")
    summary = generate_meeting_summary(transcript_text, api_key=api_key, filename=filename)
    report_status("Video content analysis & quiz generation completed.")

    execution_time_ms = (time.perf_counter() - start_time) * 1000.0
    meeting_id = str(uuid.uuid4())[:8]
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    record = MeetingRecord(
        meeting_id=meeting_id,
        filename=filename,
        timestamp=timestamp,
        transcript=transcript_text,
        summary=summary,
        execution_time_ms=execution_time_ms,
        file_size_bytes=len(audio_bytes),
    )

    report_status("Saving session to SQLite Repository and export deliverables...")
    save_meeting_record(record)
    save_export_files(record)

    report_status(f"Video learning analysis finished in {execution_time_ms:.1f} ms!")
    return record


def process_youtube_pipeline(
    youtube_url: str,
    target_format: str = "mp3",
    api_key: Optional[str] = None,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> MeetingRecord:
    """Execute full pipeline for YouTube video URLs."""
    start_time = time.perf_counter()

    def report_status(msg: str):
        logger.info(msg)
        if progress_callback:
            progress_callback(msg)

    report_status("Validating YouTube Video URL parameters...")
    is_valid, err_msg = validate_youtube_url(youtube_url)
    if not is_valid:
        raise ValueError(err_msg)

    report_status("Extracting Audio Stream & Metadata from YouTube...")
    yt_data = extract_youtube_audio(youtube_url, target_format=target_format)
    audio_bytes = yt_data["audio_bytes"]
    filename = yt_data["filename"]
    report_status(f"Audio extracted: {filename} ({yt_data['size_bytes']} bytes).")

    report_status("Fetching real YouTube video captions & timestamped subtitles...")
    caption_text = extract_youtube_transcript_text(youtube_url, include_timestamps=True)

    if caption_text:
        transcript_text = caption_text
        report_status(f"Extracted timestamped captions ({len(transcript_text)} characters).")
    else:
        report_status("Transcribing extracted YouTube audio stream with ASR Engine...")
        transcript_text = transcribe_audio(audio_bytes, filename, api_key=api_key)
        report_status("Transcription completed successfully.")

    report_status("Executing AI Video Learning Assistant & Content Extraction Engine...")
    summary = generate_meeting_summary(transcript_text, api_key=api_key, filename=filename)
    report_status("Video content analysis & quiz generation completed.")

    execution_time_ms = (time.perf_counter() - start_time) * 1000.0
    meeting_id = str(uuid.uuid4())[:8]
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    record = MeetingRecord(
        meeting_id=meeting_id,
        filename=filename,
        timestamp=timestamp,
        transcript=transcript_text,
        summary=summary,
        execution_time_ms=execution_time_ms,
        file_size_bytes=len(audio_bytes),
    )

    report_status("Saving session to SQLite Repository and export deliverables...")
    save_meeting_record(record)
    save_export_files(record)

    report_status(f"YouTube Video Learning analysis finished in {execution_time_ms:.1f} ms!")
    return record


def process_transcript_text_pipeline(
    transcript_text: str,
    filename: str = "sample_transcript.txt",
    api_key: Optional[str] = None,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> MeetingRecord:
    """Execute pipeline directly on text transcripts."""
    start_time = time.perf_counter()

    def report_status(msg: str):
        logger.info(msg)
        if progress_callback:
            progress_callback(msg)

    report_status("Executing AI Video Learning Assistant & Content Extraction Engine...")
    summary = generate_meeting_summary(transcript_text, api_key=api_key, filename=filename)
    report_status("Video content analysis completed.")

    execution_time_ms = (time.perf_counter() - start_time) * 1000.0
    meeting_id = str(uuid.uuid4())[:8]
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    record = MeetingRecord(
        meeting_id=meeting_id,
        filename=filename,
        timestamp=timestamp,
        transcript=transcript_text,
        summary=summary,
        execution_time_ms=execution_time_ms,
        file_size_bytes=len(transcript_text.encode("utf-8")),
    )

    report_status("Saving session to SQLite Repository...")
    save_meeting_record(record)
    save_export_files(record)

    report_status(f"Analysis finished in {execution_time_ms:.1f} ms!")
    return record
