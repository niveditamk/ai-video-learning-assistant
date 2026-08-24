import pytest
from models import (
    MeetingSummary,
    Decision,
    ActionItem,
    PriorityEnum,
    DecisionTypeEnum,
    ReadinessStateEnum,
)
from summarization.llm_service import (
    segment_transcript,
    calculate_meeting_health,
    verify_and_calibrate_evidence,
)


def test_transcript_segmentation():
    """Test transcript segmentation into SEG-001, SEG-002 block tags."""
    sample = "Paragraph 1 text.\n\nParagraph 2 text.\n\nParagraph 3 text."
    segments = segment_transcript(sample)

    assert len(segments) == 3
    assert segments[0].segment_id == "SEG-001"
    assert segments[1].segment_id == "SEG-002"
    assert segments[2].segment_id == "SEG-003"
    assert "Paragraph 1" in segments[0].text


def test_meeting_health_score_calculation():
    """Test transparent Meeting Health score and readiness calculation."""
    summary = MeetingSummary(
        executive_summary="Team agreed on project deliverables.",
        decisions=[
            Decision(
                decision="Adopt PostgreSQL",
                decision_type=DecisionTypeEnum.CONFIRMED,
                evidence="We decided to use PostgreSQL.",
                segment_id="SEG-001",
            )
        ],
        action_items=[
            ActionItem(
                task="Write project report",
                owner="John",
                due_date="Friday",
                priority=PriorityEnum.HIGH,
                evidence="John will prepare the report by Friday.",
                segment_id="SEG-001",
            ),
            ActionItem(
                task="Review project report",
                owner="Priya",
                due_date="Next Monday",
                priority=PriorityEnum.MEDIUM,
                evidence="Priya will review the report.",
                segment_id="SEG-001",
            ),
        ],
        open_questions=[],
    )

    metrics = calculate_meeting_health(summary)
    assert metrics.owner_coverage_pct == 100.0
    assert metrics.deadline_coverage_pct == 100.0
    assert metrics.decision_clarity_pct == 100.0
    assert metrics.health_score >= 80
    assert metrics.followup_readiness == ReadinessStateEnum.READY


def test_followup_readiness_needs_clarification():
    """Test follow-up readiness state when owners or deadlines are missing."""
    summary = MeetingSummary(
        executive_summary="Discussed task backlog.",
        action_items=[
            ActionItem(
                task="Prepare design draft",
                owner="Not specified",
                due_date="Not specified",
                evidence="Someone should prepare design draft.",
                segment_id="SEG-001",
            )
        ],
        open_questions=["What is the budget?"],
    )

    metrics = calculate_meeting_health(summary)
    assert metrics.owner_coverage_pct == 0.0
    assert metrics.deadline_coverage_pct == 0.0
    assert metrics.followup_readiness in [ReadinessStateEnum.NEEDS_CLARIFICATION, ReadinessStateEnum.INCOMPLETE]


def test_evidence_verification_and_calibration():
    """Test Stage 2 evidence calibration and quote verification."""
    sample_text = "John will prepare the project report by Friday."
    segments = segment_transcript(sample_text)

    summary = MeetingSummary(
        executive_summary="Discussion overview.",
        action_items=[
            ActionItem(
                task="Prepare project report",
                owner="John",
                due_date="Friday",
                evidence="John will prepare the project report by Friday.",
                segment_id="SEG-001",
            )
        ],
    )

    calibrated = verify_and_calibrate_evidence(summary, segments)
    assert calibrated.action_items[0].confidence >= 0.85
    assert calibrated.action_items[0].confidence_level.value == "High"
