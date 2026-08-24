import pytest
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from models import MeetingSummary, Decision, ActionItem
from database import init_db, list_all_meetings, get_meeting_record
from pipeline import process_transcript_text_pipeline


@pytest.fixture
def tmp_db(tmp_path):
    """Temporary DB path fixture."""
    db_file = tmp_path / "test_meetings.db"
    init_db(db_file)
    return db_file


def test_text_pipeline_processing(tmp_path, tmp_db):
    """Test text processing pipeline with mocked OpenAI LLM response."""
    mock_summary = MeetingSummary(
        executive_summary="The team agreed on using PostgreSQL and assigned report tasks.",
        key_points=["Discussed database architecture", "Assigned report prep"],
        decisions=[
            Decision(
                decision="Use PostgreSQL for database",
                context="Team decision",
                responsible_person="Not specified",
            )
        ],
        action_items=[
            ActionItem(
                task="Prepare project report",
                owner="John",
                due_date="Friday",
                priority="High",
                context="Project documentation",
            ),
            ActionItem(
                task="Review project report",
                owner="Priya",
                due_date="Next Monday",
                priority="Medium",
                context="Review task",
            ),
        ],
        open_questions=["Deployment date has not been finalized."],
    )

    with patch("pipeline.generate_meeting_summary", return_value=mock_summary), patch(
        "pipeline.save_meeting_record"
    ) as mock_save, patch("pipeline.save_export_files") as mock_export:

        sample_text = (
            "John will prepare the project report by Friday. Priya will review the report next Monday. "
            "The team decided to use PostgreSQL for the database. The deployment date has not yet been finalized."
        )

        record = process_transcript_text_pipeline(
            transcript_text=sample_text,
            filename="sample_transcript.txt",
            api_key="sk-fake-test-key",
        )

        assert record is not None
        assert record.filename == "sample_transcript.txt"
        assert record.summary.executive_summary == mock_summary.executive_summary
        assert len(record.summary.decisions) == 1
        assert record.summary.decisions[0].decision == "Use PostgreSQL for database"
        assert len(record.summary.action_items) == 2
        assert record.summary.action_items[0].owner == "John"
        assert record.summary.action_items[0].due_date == "Friday"
        assert record.summary.action_items[1].owner == "Priya"

        mock_save.assert_called_once()
        mock_export.assert_called_once()
