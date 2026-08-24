import pytest
from utils.audio_utils import validate_audio_file, format_file_size, get_file_info
from config import MAX_AUDIO_SIZE_BYTES


def test_supported_audio_formats():
    """Test validation of allowed audio and video file extensions."""
    valid_files = ["meeting.mp3", "recording.wav", "session.m4a", "note.aac", "track.flac", "video.mp4", "doc.txt"]
    dummy_bytes_len = 1024 * 1024  # 1 MB

    for filename in valid_files:
        is_valid, err = validate_audio_file(filename, dummy_bytes_len)
        assert is_valid is True
        assert err == ""


def test_unsupported_audio_formats():
    """Test validation rejection of unsupported file extensions."""
    invalid_files = ["script.py", "archive.zip", "installer.exe", "image.png"]
    dummy_bytes_len = 1024 * 1024  # 1 MB

    for filename in invalid_files:
        is_valid, err = validate_audio_file(filename, dummy_bytes_len)
        assert is_valid is False
        assert "Unsupported" in err


def test_empty_audio_file():
    """Test rejection of 0 byte audio files."""
    is_valid, err = validate_audio_file("meeting.mp3", 0)
    assert is_valid is False
    assert "empty" in err


def test_exceed_max_file_size():
    """Test rejection of files exceeding maximum size limit."""
    oversized_bytes = MAX_AUDIO_SIZE_BYTES + 1024
    is_valid, err = validate_audio_file("huge_recording.mp3", oversized_bytes)
    assert is_valid is False
    assert "exceeds maximum allowed size" in err


def test_format_file_size_and_metadata():
    """Test human readable file size formatting."""
    assert format_file_size(500 * 1024) == "500.00 KB"
    assert format_file_size(5 * 1024 * 1024) == "5.00 MB"

    info = get_file_info("test.mp3", 2 * 1024 * 1024)
    assert info["filename"] == "test.mp3"
    assert info["extension"] == ".mp3"
    assert info["formatted_size"] == "2.00 MB"
