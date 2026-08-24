import pytest
from pydantic import ValidationError
from models import Decision, ActionItem, MeetingSummary, PriorityEnum, MeetingCategoryEnum


def test_decision_model_defaults():
    """Test Decision model default fallbacks."""
    dec = Decision(decision="Switch to PostgreSQL")
    assert dec.decision == "Switch to PostgreSQL"
    assert dec.context == "Not specified"
    assert dec.responsible_person == "Not specified"


def test_action_item_model_defaults():
    """Test ActionItem model default fallbacks and priority enum."""
    action = ActionItem(task="Prepare project proposal")
    assert action.task == "Prepare project proposal"
    assert action.owner == "Not specified"
    assert action.due_date == "Not specified"
    assert action.priority == PriorityEnum.MEDIUM
    assert action.context == "Not specified"


def test_meeting_summary_model_structure():
    """Test complete MeetingSummary instantiation and validation."""
    summary_data = {
        "executive_summary": "Discussed Q3 strategy and database choices.",
        "key_points": ["Discussed backend options", "Reviewed timelines"],
        "decisions": [
            {
                "decision": "Adopt PostgreSQL",
                "context": "Better JSONB support",
                "responsible_person": "John",
            }
        ],
        "action_items": [
            {
                "task": "Write documentation",
                "owner": "Priya",
                "due_date": "Next Monday",
                "priority": "High",
                "context": "Required for customer onboarding",
            }
        ],
        "open_questions": ["What is the target release date?"],
        "category": "Technical Architecture",
        "keywords": ["PostgreSQL", "Database", "Q3"],
    }

    summary = MeetingSummary(**summary_data)
    assert summary.executive_summary == "Discussed Q3 strategy and database choices."
    assert len(summary.key_points) == 2
    assert len(summary.decisions) == 1
    assert summary.decisions[0].responsible_person == "John"
    assert summary.action_items[0].owner == "Priya"
    assert summary.action_items[0].due_date == "Next Monday"
    assert len(summary.open_questions) == 1
    assert summary.category == MeetingCategoryEnum.TECHNICAL
