"""
MeetingIQ Enterprise Data Access Repository.
Implements Repository Pattern over SQLite with evidence persistence, health metrics, and auto-migration.
"""

import json
import sqlite3
import logging
from enum import Enum
from typing import List, Optional, Dict, Any

from pathlib import Path
from config import DB_PATH
from models import (
    MeetingRecord,
    MeetingSummary,
    Decision,
    ActionItem,
    TranscriptSegment,
    MeetingHealthMetrics,
    PriorityEnum,
    DecisionTypeEnum,
    ConfidenceLevelEnum,
    ReadinessStateEnum,
    MeetingCategoryEnum,
)

logger = logging.getLogger("MeetingIQ.Database")


class MeetingRepository:
    """Repository class encapsulating SQLite access, evidence indexing, and statistics queries."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or DB_PATH
        self.init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Create tuned SQLite connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn

    def init_db(self) -> None:
        """Initialize SQLite database schema and perform auto-migration for missing columns."""
        conn = self._get_connection()
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meetings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    meeting_id TEXT UNIQUE NOT NULL,
                    filename TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    transcript TEXT NOT NULL,
                    executive_summary TEXT NOT NULL,
                    key_points TEXT NOT NULL,
                    decisions TEXT NOT NULL,
                    suggestions TEXT DEFAULT '[]',
                    action_items TEXT NOT NULL,
                    open_questions TEXT NOT NULL,
                    topics TEXT DEFAULT '[]',
                    segments TEXT DEFAULT '[]',
                    health_metrics TEXT DEFAULT '{}',
                    category TEXT DEFAULT 'Project Planning',
                    sentiment TEXT DEFAULT 'Positive / Productive',
                    keywords TEXT DEFAULT '[]',
                    execution_time_ms REAL DEFAULT 0.0,
                    file_size_bytes INTEGER DEFAULT 0
                );
                """
            )
            # Automatic schema migration for existing databases
            cursor = conn.execute("PRAGMA table_info(meetings);")
            existing_cols = [row[1] for row in cursor.fetchall()]

            new_columns = {
                "category": "TEXT DEFAULT 'Project Planning'",
                "sentiment": "TEXT DEFAULT 'Positive / Productive'",
                "keywords": "TEXT DEFAULT '[]'",
                "suggestions": "TEXT DEFAULT '[]'",
                "topics": "TEXT DEFAULT '[]'",
                "segments": "TEXT DEFAULT '[]'",
                "health_metrics": "TEXT DEFAULT '{}'",
                "execution_time_ms": "REAL DEFAULT 0.0",
                "file_size_bytes": "INTEGER DEFAULT 0",
            }

            for col, col_def in new_columns.items():
                if col not in existing_cols:
                    conn.execute(f"ALTER TABLE meetings ADD COLUMN {col} {col_def};")

            # Indexes for search optimization
            conn.execute("CREATE INDEX IF NOT EXISTS idx_meetings_timestamp ON meetings(timestamp);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_meetings_meeting_id ON meetings(meeting_id);")
        conn.close()

    def save(self, record: MeetingRecord) -> int:
        """Save a MeetingRecord instance into database."""
        conn = self._get_connection()
        summary = record.summary

        key_points_json = json.dumps(summary.key_points)
        decisions_json = json.dumps([d.model_dump() for d in summary.decisions])
        suggestions_json = json.dumps([s.model_dump() for s in summary.suggestions])
        action_items_json = json.dumps([a.model_dump() for a in summary.action_items])
        open_questions_json = json.dumps(summary.open_questions)
        topics_json = json.dumps(summary.topics)
        segments_json = json.dumps([seg.model_dump() for seg in summary.segments])
        health_metrics_json = json.dumps(summary.health_metrics.model_dump())
        keywords_json = json.dumps(summary.keywords)

        with conn:
            cursor = conn.execute(
                """
                INSERT OR REPLACE INTO meetings (
                    meeting_id, filename, timestamp, transcript,
                    executive_summary, key_points, decisions, suggestions,
                    action_items, open_questions, topics, segments,
                    health_metrics, category, sentiment, keywords,
                    execution_time_ms, file_size_bytes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    record.meeting_id,
                    record.filename,
                    record.timestamp,
                    record.transcript,
                    summary.executive_summary,
                    key_points_json,
                    decisions_json,
                    suggestions_json,
                    action_items_json,
                    open_questions_json,
                    topics_json,
                    segments_json,
                    health_metrics_json,
                    summary.category.value if hasattr(summary.category, 'value') else str(summary.category),
                    summary.sentiment,
                    keywords_json,
                    record.execution_time_ms,
                    record.file_size_bytes,
                ),
            )
            row_id = cursor.lastrowid
        conn.close()
        logger.info(f"Saved meeting record {record.meeting_id} (row id: {row_id})")
        return row_id

    def get_by_id(self, meeting_id: str) -> Optional[MeetingRecord]:
        """Retrieve single MeetingRecord by meeting_id."""
        conn = self._get_connection()
        cursor = conn.execute("SELECT * FROM meetings WHERE meeting_id = ?;", (meeting_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return self._row_to_record(row)

    def list_all(self, search_query: Optional[str] = None) -> List[dict]:
        """List summary metadata for sidebar and history view."""
        conn = self._get_connection()
        if search_query:
            query = """
            SELECT id, meeting_id, filename, timestamp, category, health_metrics, execution_time_ms 
            FROM meetings 
            WHERE filename LIKE ? OR transcript LIKE ? OR executive_summary LIKE ?
            ORDER BY id DESC;
            """
            pattern = f"%{search_query}%"
            cursor = conn.execute(query, (pattern, pattern, pattern))
        else:
            query = """
            SELECT id, meeting_id, filename, timestamp, category, health_metrics, execution_time_ms 
            FROM meetings 
            ORDER BY id DESC;
            """
            cursor = conn.execute(query)
        rows = cursor.fetchall()
        conn.close()

        results = []
        for row in rows:
            item = dict(row)
            if item.get("health_metrics"):
                try:
                    hm = json.loads(item["health_metrics"])
                    item["health_score"] = hm.get("health_score", 85)
                    item["followup_readiness"] = hm.get("followup_readiness", "READY")
                except Exception:
                    item["health_score"] = 85
                    item["followup_readiness"] = "READY"
            results.append(item)
        return results

    def delete(self, meeting_id: str) -> bool:
        """Delete a meeting record by meeting_id."""
        conn = self._get_connection()
        with conn:
            cursor = conn.execute("DELETE FROM meetings WHERE meeting_id = ?;", (meeting_id,))
            count = cursor.rowcount
        conn.close()
        return count > 0

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Compute system-wide dashboard metrics."""
        conn = self._get_connection()
        cursor = conn.execute("SELECT COUNT(*), AVG(execution_time_ms) FROM meetings;")
        total_meetings, avg_latency = cursor.fetchone()

        cursor = conn.execute("SELECT decisions, action_items, health_metrics FROM meetings;")
        rows = cursor.fetchall()
        conn.close()

        total_decisions = 0
        total_action_items = 0
        sum_health = 0
        ready_count = 0

        for row in rows:
            decs = json.loads(row["decisions"])
            acts = json.loads(row["action_items"])
            total_decisions += len(decs)
            total_action_items += len(acts)

            if row["health_metrics"]:
                try:
                    hm = json.loads(row["health_metrics"])
                    sum_health += hm.get("health_score", 85)
                    if hm.get("followup_readiness") == "READY":
                        ready_count += 1
                except Exception:
                    sum_health += 85

        count = total_meetings or 1
        return {
            "total_meetings": total_meetings or 0,
            "total_decisions": total_decisions,
            "total_action_items": total_action_items,
            "avg_health_score": round(sum_health / count),
            "ready_count": ready_count,
            "avg_latency_ms": round(avg_latency or 0.0, 1),
        }

    def _row_to_record(self, row: sqlite3.Row) -> MeetingRecord:
        """Convert SQLite row to MeetingRecord model."""
        decisions = [Decision(**d) for d in json.loads(row["decisions"])]
        suggestions = [Decision(**s) for s in json.loads(row["suggestions"])] if row["suggestions"] else []
        action_items = [ActionItem(**a) for a in json.loads(row["action_items"])]
        segments = [TranscriptSegment(**seg) for seg in json.loads(row["segments"])] if row["segments"] else []
        
        health_metrics = (
            MeetingHealthMetrics(**json.loads(row["health_metrics"]))
            if row["health_metrics"] and row["health_metrics"] != "{}"
            else MeetingHealthMetrics()
        )

        summary = MeetingSummary(
            executive_summary=row["executive_summary"],
            key_points=json.loads(row["key_points"]),
            decisions=decisions,
            suggestions=suggestions,
            action_items=action_items,
            open_questions=json.loads(row["open_questions"]),
            topics=json.loads(row["topics"]) if row["topics"] else [],
            segments=segments,
            health_metrics=health_metrics,
            category=MeetingCategoryEnum(row["category"]) if row["category"] in MeetingCategoryEnum._value2member_map_ else MeetingCategoryEnum.PLANNING,
            sentiment=row["sentiment"] or "Positive / Productive",
            keywords=json.loads(row["keywords"]) if row["keywords"] else [],
        )

        return MeetingRecord(
            id=row["id"],
            meeting_id=row["meeting_id"],
            filename=row["filename"],
            timestamp=row["timestamp"],
            transcript=row["transcript"],
            summary=summary,
            execution_time_ms=row["execution_time_ms"] or 0.0,
            file_size_bytes=row["file_size_bytes"] or 0,
        )


db = MeetingRepository()

def init_db(db_path: Optional[Path] = None) -> None:
    MeetingRepository(db_path)

def save_meeting_record(record: MeetingRecord, db_path: Optional[Path] = None) -> int:
    repo = MeetingRepository(db_path) if db_path else db
    return repo.save(record)

def get_meeting_record(meeting_id: str, db_path: Optional[Path] = None) -> Optional[MeetingRecord]:
    repo = MeetingRepository(db_path) if db_path else db
    return repo.get_by_id(meeting_id)

def list_all_meetings(db_path: Optional[Path] = None) -> List[dict]:
    repo = MeetingRepository(db_path) if db_path else db
    return repo.list_all()

def delete_meeting_record(meeting_id: str, db_path: Optional[Path] = None) -> bool:
    repo = MeetingRepository(db_path) if db_path else db
    return repo.delete(meeting_id)
