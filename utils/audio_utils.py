import os
from typing import Tuple, Dict, Any
from config import ALLOWED_AUDIO_EXTENSIONS, MAX_AUDIO_SIZE_BYTES, MAX_AUDIO_SIZE_MB


def validate_audio_file(file_name: str, file_size_bytes: int) -> Tuple[bool, str]:
    """
    Validate uploaded audio file extension and size.

    Returns:
        (is_valid: bool, error_message: str)
    """
    if not file_name:
        return False, "File name cannot be empty."

    _, ext = os.path.splitext(file_name)
    ext = ext.lower()

    if ext not in ALLOWED_AUDIO_EXTENSIONS:
        allowed_str = ", ".join(ALLOWED_AUDIO_EXTENSIONS).upper()
        return (
            False,
            f"Unsupported audio format '{ext}'. Allowed formats: {allowed_str}.",
        )

    if file_size_bytes <= 0:
        return False, "The uploaded audio file is empty (0 bytes)."

    if file_size_bytes > MAX_AUDIO_SIZE_BYTES:
        size_mb = file_size_bytes / (1024 * 1024)
        return (
            False,
            f"File size ({size_mb:.2f} MB) exceeds maximum allowed size of {MAX_AUDIO_SIZE_MB} MB.",
        )

    return True, ""


def format_file_size(size_bytes: int) -> str:
    """Format bytes into human-readable string (KB or MB)."""
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def get_file_info(file_name: str, file_size_bytes: int) -> Dict[str, Any]:
    """Extract metadata for UI display."""
    _, ext = os.path.splitext(file_name)
    return {
        "filename": file_name,
        "extension": ext.lower(),
        "size_bytes": file_size_bytes,
        "formatted_size": format_file_size(file_size_bytes),
    }
