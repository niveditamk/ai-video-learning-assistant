"""
MeetingIQ Enterprise Data Models & AI Video Learning Assistant Schemas.
Defines video chapters, timestamped captions, interactive quizzes, teacher explanations, health metrics, and Turbo AI models.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class PriorityEnum(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class DecisionTypeEnum(str, Enum):
    CONFIRMED = "Confirmed Decision"
    SUGGESTION = "Proposal / Suggestion"
    DISCUSSION = "Under Discussion"


class ConfidenceLevelEnum(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class ReadinessStateEnum(str, Enum):
    READY = "READY"
    NEEDS_CLARIFICATION = "NEEDS CLARIFICATION"
    INCOMPLETE = "INCOMPLETE"


class MeetingCategoryEnum(str, Enum):
    PLANNING = "Project Planning"
    TECHNICAL = "Technical Architecture"
    REVIEW = "Sprint Review"
    STRATEGY = "Executive Strategy"
    OTHER = "General Sync"


class SentimentEnum(str, Enum):
    COLLABORATIVE = "Collaborative"
    CONSTRUCTIVE = "Constructive"
    URGENT = "Urgent / Critical"
    NEUTRAL = "Neutral"


class TranscriptSegment(BaseModel):
    """Represents a timestamped caption line in the video."""
    segment_id: str = Field(..., description="Unique segment identifier, e.g. SEG-001")
    text: str = Field(..., description="Full text snippet of this caption line")
    start_time: Optional[float] = Field(default=None, description="Start timestamp in seconds")
    timestamp_str: str = Field(default="[00:00]", description="Timestamp string formatted as [mm:ss]")
    speaker: str = Field(default="Speaker", description="Identified speaker tag")
    sentiment: SentimentEnum = Field(default=SentimentEnum.NEUTRAL, description="Analyzed sentiment tone")
    sentiment_score: float = Field(default=0.5, description="Sentiment score 0.0 to 1.0")


class Decision(BaseModel):
    """Represents a key decision linked to transcript evidence."""
    decision: str = Field(..., description="The decision statement")
    decision_type: DecisionTypeEnum = Field(default=DecisionTypeEnum.CONFIRMED, description="Classification of decision")
    context: str = Field(default="Not specified", description="Contextual explanation or rationale")
    responsible_person: str = Field(default="Not specified", description="Person responsible")
    evidence: str = Field(default="Not specified", description="Exact transcript quote")
    segment_id: str = Field(default="SEG-001", description="Transcript segment ID reference")
    confidence: float = Field(default=0.95, description="Numerical confidence score")
    confidence_level: ConfidenceLevelEnum = Field(default=ConfidenceLevelEnum.HIGH, description="High, Medium, or Low confidence rating")


class ActionItem(BaseModel):
    """Represents an actionable task with strict evidence linking."""
    task: str = Field(..., description="Clear task description")
    owner: str = Field(default="Not specified", description="Assigned owner name")
    due_date: str = Field(default="Not specified", description="Deadline or timeline")
    priority: PriorityEnum = Field(default=PriorityEnum.MEDIUM, description="Task priority")
    context: str = Field(default="Not specified", description="Contextual details")
    evidence: str = Field(default="Not specified", description="Exact quote from transcript")
    segment_id: str = Field(default="SEG-001", description="Transcript segment ID reference")
    confidence: float = Field(default=0.90, description="Numerical confidence score")
    confidence_level: ConfidenceLevelEnum = Field(default=ConfidenceLevelEnum.HIGH, description="High, Medium, or Low confidence rating")


class ConceptItem(BaseModel):
    """Represents a core concept card with short and detailed teacher explanations."""
    concept: str = Field(..., description="Name of concept or topic")
    short_explanation: str = Field(..., description="Short summary for visual concept card")
    detailed_explanation: str = Field(..., description="In-depth educational explanation")
    timestamp_ref: str = Field(default="[00:00]", description="Associated video timestamp tag")


class VideoChapter(BaseModel):
    """Represents an automatically identified topic chapter in the video."""
    chapter_number: str = Field(..., description="Chapter number, e.g. '01'")
    timestamp: str = Field(..., description="Timestamp tag, e.g. '[00:00]'")
    timestamp_seconds: float = Field(default=0.0, description="Timestamp in seconds")
    title: str = Field(..., description="Chapter title based on topic change")
    summary: str = Field(..., description="Short overview of what is taught in this chapter")


class QuizQuestion(BaseModel):
    """Represents a video-grounded multiple-choice quiz question."""
    question_id: int = Field(..., description="Question number 1, 2, 3...")
    question: str = Field(..., description="The quiz question text")
    options: List[str] = Field(..., description="List of exactly 4 choices (A, B, C, D)")
    correct_index: int = Field(..., description="Index 0, 1, 2, or 3 of the correct option")
    explanation: str = Field(..., description="Detailed explanation for why the correct answer is right")
    option_explanations: List[str] = Field(default_factory=list, description="Explanations for options 0, 1, 2, 3")
    difficulty: str = Field(default="Medium", description="Easy, Medium, or Hard")
    timestamp_ref: str = Field(default="[00:00]", description="Relevant video timestamp reference")


class VideoLearningModel(BaseModel):
    """Complete Video Learning Assistant Model for a video."""
    video_topic: str = Field(..., description="Main topic taught in the video")
    short_overview: str = Field(..., description="Short high-level overview of the lesson")
    teacher_explanation: str = Field(..., description="In-depth explanation written like a friendly teacher")
    main_concepts: List[ConceptItem] = Field(default_factory=list, description="List of key concept cards")
    examples_mentioned: List[str] = Field(default_factory=list, description="Examples given in the video")
    important_terms: Dict[str, str] = Field(default_factory=dict, description="Term -> Definition dictionary")
    step_by_step_guide: List[str] = Field(default_factory=list, description="Sequential steps or processes taught")
    key_takeaways: List[str] = Field(default_factory=list, description="Core takeaways")
    chapters: List[VideoChapter] = Field(default_factory=list, description="Topic-based video chapters")
    quiz_questions: List[QuizQuestion] = Field(default_factory=list, description="Video-grounded quiz questions")


class MeetingHealthMetrics(BaseModel):
    """Transparent Heuristic Meeting Health Metrics & Sentiment Distribution."""
    health_score: int = Field(default=85, description="Overall health score from 0 to 100")
    owner_coverage_pct: float = Field(default=100.0, description="Percentage of tasks with explicit owners")
    deadline_coverage_pct: float = Field(default=100.0, description="Percentage of tasks with explicit deadlines")
    decision_clarity_pct: float = Field(default=100.0, description="Percentage of confirmed decisions")
    followup_readiness: ReadinessStateEnum = Field(default=ReadinessStateEnum.READY, description="Operational readiness state")
    readiness_reason: str = Field(default="Meeting analysis complete and execution-ready.", description="Explanation of readiness state")
    overall_sentiment: SentimentEnum = Field(default=SentimentEnum.COLLABORATIVE, description="Dominant overall meeting sentiment")
    sentiment_distribution: Dict[str, int] = Field(default_factory=lambda: {"Collaborative": 1, "Constructive": 0, "Urgent / Critical": 0, "Neutral": 0}, description="Breakdown count per sentiment tone")


class MeetingSummary(BaseModel):
    """Complete Evidence-Linked Meeting Intelligence & Video Learning Model."""
    executive_summary: str = Field(..., description="High-level narrative overview")
    detailed_learning_notes: str = Field(default="Detailed educational study guide.", description="In-depth educational study narrative")
    concept_breakdown: List[ConceptItem] = Field(default_factory=list, description="Key concepts mapped to educational explanations")
    step_by_step_guide: List[str] = Field(default_factory=list, description="Sequential workflow or execution steps")
    video_learning: Optional[VideoLearningModel] = Field(default=None, description="AI Video Learning Assistant data")
    key_points: List[str] = Field(default_factory=list, description="Main discussion points")
    decisions: List[Decision] = Field(default_factory=list, description="Confirmed decisions")
    suggestions: List[Decision] = Field(default_factory=list, description="Proposals or suggestions")
    action_items: List[ActionItem] = Field(default_factory=list, description="Tasks")
    open_questions: List[str] = Field(default_factory=list, description="Unresolved questions")
    topics: List[str] = Field(default_factory=list, description="Key topic headers")
    segments: List[TranscriptSegment] = Field(default_factory=list, description="Timestamped caption lines")
    health_metrics: MeetingHealthMetrics = Field(default_factory=MeetingHealthMetrics, description="Meeting health & sentiment metrics")
    category: MeetingCategoryEnum = Field(default=MeetingCategoryEnum.TECHNICAL, description="Meeting category classification")
    sentiment: str = Field(default="Educational / Productive", description="Overall sentiment description")
    keywords: List[str] = Field(default_factory=list, description="Extracted keywords")


class MeetingRecord(BaseModel):
    """Complete Database Record schema stored in SQLite repository."""
    id: Optional[int] = Field(default=None, description="Auto-incremented database ID")
    meeting_id: str = Field(..., description="Unique meeting UUID")
    filename: str = Field(..., description="Source filename")
    timestamp: str = Field(..., description="ISO timestamp")
    transcript: str = Field(..., description="Raw text transcript")
    summary: MeetingSummary = Field(..., description="Structured summary object")
    execution_time_ms: float = Field(default=0.0, description="Processing latency in milliseconds")
    file_size_bytes: int = Field(default=0, description="Audio or transcript file size in bytes")
