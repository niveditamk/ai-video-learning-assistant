"""
MeetingIQ Enterprise REST API Backend Server (FastAPI).
Provides standalone RESTful HTTP endpoints for meeting analysis, transcription, YouTube audio extraction, evidence verification, and database access.
"""

import uuid
import datetime
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Response, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, FileResponse
from pydantic import BaseModel
from database import get_meeting_record, list_all_meetings, MeetingRepository
from pipeline import process_audio_pipeline, process_transcript_text_pipeline, process_youtube_pipeline
from utils.youtube_service import extract_youtube_audio, validate_youtube_url
from models import MeetingRecord, MeetingSummary

# Initialize FastAPI App
app = FastAPI(
    title="MeetingIQ REST API Server",
    description="Standalone Backend REST API for AI Meeting Intelligence, YouTube Audio Extraction & Evidence Verification Engine",
    version="2.4.0-enterprise",
)

# Enable CORS for cross-origin client apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Repository instance
db_repo = MeetingRepository()


class TextAnalysisRequest(BaseModel):
    transcript_text: str
    filename: Optional[str] = "api_transcript.txt"
    api_key: Optional[str] = None


class YouTubeDownloadRequest(BaseModel):
    youtube_url: str
    target_format: Optional[str] = "mp3"


@app.get("/")
def read_root():
    """Root endpoint returning API status and version."""
    return {
        "service": "MeetingIQ REST API Backend Server",
        "status": "Online",
        "version": "2.4.0-enterprise",
        "documentation": "http://localhost:8000/docs",
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.datetime.now().isoformat()}


@app.post("/api/youtube/download")
def download_youtube_audio(request: YouTubeDownloadRequest):
    """
    Backend Endpoint: Extract audio from YouTube URL, validate MIME type & headers, and return binary audio file response.
    Content-Type: audio/mpeg (for MP3) or audio/mp4 (for M4A)
    Content-Disposition: attachment; filename="Sanitized Video Title.mp3"
    """
    is_valid, err_msg = validate_youtube_url(request.youtube_url)
    if not is_valid:
        raise HTTPException(status_code=400, detail=err_msg)

    try:
        format_ext = request.target_format or "mp3"
        yt_data = extract_youtube_audio(request.youtube_url, target_format=format_ext)

        audio_bytes = yt_data["audio_bytes"]
        mime_type = yt_data["mime_type"]
        filename = yt_data["filename"]

        # Ensure filename is URL/header safe
        safe_filename = filename.encode("ascii", "ignore").decode("ascii") if not filename.isascii() else filename
        if not safe_filename:
            safe_filename = f"YouTube_Audio.{format_ext}"

        headers = {
            "Content-Type": mime_type,
            "Content-Disposition": f'attachment; filename="{safe_filename}"',
            "Content-Length": str(len(audio_bytes)),
        }

        return Response(content=audio_bytes, media_type=mime_type, headers=headers)

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"YouTube audio extraction service failed: {str(e)}")


@app.post("/api/youtube/analyze", response_model=MeetingRecord)
def analyze_youtube_video(request: YouTubeDownloadRequest):
    """
    Backend Endpoint: Extract YouTube audio stream, transcribe, execute evidence analysis, and return MeetingIQ record.
    """
    is_valid, err_msg = validate_youtube_url(request.youtube_url)
    if not is_valid:
        raise HTTPException(status_code=400, detail=err_msg)

    try:
        record = process_youtube_pipeline(
            youtube_url=request.youtube_url,
            target_format=request.target_format or "mp3",
        )
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"YouTube analysis pipeline failed: {str(e)}")


@app.post("/api/analyze-text", response_model=MeetingRecord)
def analyze_text(request: TextAnalysisRequest):
    """
    Backend Endpoint: Analyze plain text transcript and return evidence-linked MeetingIQ record.
    """
    if not request.transcript_text.strip():
        raise HTTPException(status_code=400, detail="transcript_text cannot be empty.")

    try:
        record = process_transcript_text_pipeline(
            transcript_text=request.transcript_text,
            filename=request.filename or "api_transcript.txt",
            api_key=request.api_key,
        )
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/api/upload-audio", response_model=MeetingRecord)
async def upload_audio(
    file: UploadFile = File(...),
    api_key: Optional[str] = Form(None),
):
    """
    Backend Endpoint: Upload meeting audio file, transcribe with Whisper, and return MeetingIQ record.
    """
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    try:
        record = process_audio_pipeline(
            audio_bytes=contents,
            filename=file.filename or "uploaded_meeting.mp3",
            api_key=api_key,
        )
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio pipeline failed: {str(e)}")


@app.get("/api/meetings")
def list_meetings(search: Optional[str] = None):
    """Backend Endpoint: List all saved meeting records."""
    return db_repo.list_all(search_query=search)


@app.get("/api/meetings/{meeting_id}", response_model=MeetingRecord)
def get_meeting(meeting_id: str):
    """Backend Endpoint: Retrieve single meeting record by meeting_id."""
    record = get_meeting_record(meeting_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Meeting ID {meeting_id} not found.")
    return record


@app.get("/api/stats")
def get_dashboard_stats():
    """Backend Endpoint: Retrieve platform dashboard statistics."""
    return db_repo.get_dashboard_stats()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
