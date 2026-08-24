import pytest
from pathlib import Path
from utils.youtube_service import (
    validate_youtube_url,
    sanitize_filename,
    is_valid_audio_content,
)


def test_validate_youtube_url_valid():
    """Test valid YouTube video URL formats."""
    valid_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://youtube.com/shorts/dQw4w9WgXcQ",
    ]
    for url in valid_urls:
        is_valid, err_msg = validate_youtube_url(url)
        assert is_valid is True
        assert err_msg == ""


def test_validate_youtube_url_invalid():
    """Test invalid YouTube video URL formats."""
    invalid_urls = [
        "",
        "https://google.com",
        "not_a_url",
        "https://youtube.com/invalid_path",
    ]
    for url in invalid_urls:
        is_valid, err_msg = validate_youtube_url(url)
        assert is_valid is False
        assert "Invalid" in err_msg or "empty" in err_msg


def test_sanitize_filename_cleaning():
    """Test YouTube video title sanitization into safe audio filenames."""
    raw_title = "My Amazing Video: Episode 1! / <Test>"
    clean_name = sanitize_filename(raw_title, extension=".mp3")
    assert clean_name == "My Amazing Video Episode 1 ! Test.mp3" or "My Amazing Video Episode 1" in clean_name
    assert ":" not in clean_name
    assert "/" not in clean_name
    assert "<" not in clean_name
    assert clean_name.endswith(".mp3")
    assert not clean_name.endswith(".mp3.mp3")


def test_sanitize_filename_no_duplicate_extension():
    """Test prevention of duplicate extensions like video.mp3.mp3."""
    clean_name = sanitize_filename("Video_Title.mp3", extension=".mp3")
    assert clean_name == "Video_Title.mp3"


def test_is_valid_audio_content_rejects_apk(tmp_path):
    """Test that APK/ZIP archive magic header PK\\x03\\x04 is rejected."""
    apk_file = tmp_path / "fake_app.apk"
    apk_file.write_bytes(b"PK\x03\x04\x14\x00\x00\x00\x00\x00installer_data")

    is_valid, err_msg = is_valid_audio_content(apk_file, extension=".mp3")
    assert is_valid is False
    assert "APK/ZIP" in err_msg


def test_is_valid_audio_content_rejects_html(tmp_path):
    """Test that HTML error document <!DOCTYPE html is rejected."""
    html_file = tmp_path / "error.html"
    html_file.write_bytes(b"<!DOCTYPE html><html><body>Error 404 Not Found</body></html>")

    is_valid, err_msg = is_valid_audio_content(html_file, extension=".mp3")
    assert is_valid is False
    assert "HTML" in err_msg


def test_is_valid_audio_content_rejects_json(tmp_path):
    """Test that JSON error response is rejected."""
    json_file = tmp_path / "error.json"
    json_file.write_bytes(b'{"error": "Video unavailable", "code": 403}')

    is_valid, err_msg = is_valid_audio_content(json_file, extension=".mp3")
    assert is_valid is False
    assert "JSON" in err_msg
