"""
MeetingIQ Export Generator Utilities.
Generates Evidence-Linked Markdown Reports (.md), Data Schema (.json), and Action Matrix (.csv).
"""

import csv
import json
import io
from pathlib import Path
from models import MeetingRecord
from config import TRANSCRIPTS_DIR, SUMMARIES_DIR, EXPORTS_DIR


def generate_summary_markdown(record: MeetingRecord) -> str:
    """Generate comprehensive MeetingIQ Executive Intelligence Report in Markdown format."""
    summary = record.summary
    health = summary.health_metrics

    md = []
    md.append(f"# 🎙️ MeetingIQ Executive Intelligence Report: {record.filename}")
    md.append(f"**Meeting ID:** `{record.meeting_id}` | **Date:** {record.timestamp} | **Category:** {summary.category.value if hasattr(summary.category, 'value') else summary.category}\n")
    
    r_val = health.followup_readiness.value if hasattr(health.followup_readiness, 'value') else str(health.followup_readiness)
    md.append(f"### 📊 Meeting Health Score: {health.health_score}/100 | Follow-up Readiness: **{r_val}**")
    md.append(f"> *{health.readiness_reason}*\n")
    md.append(f"- **Owner Coverage:** {health.owner_coverage_pct:.0f}%")
    md.append(f"- **Deadline Coverage:** {health.deadline_coverage_pct:.0f}%")
    md.append(f"- **Decision Clarity:** {health.decision_clarity_pct:.0f}%\n")

    md.append("## 📋 Executive Summary")
    md.append(f"{summary.executive_summary}\n")

    if summary.keywords:
        md.append("**Core Keywords:** " + ", ".join([f"`{kw}`" for kw in summary.keywords]) + "\n")

    md.append("## 🤝 Confirmed Decisions & Evidence")
    if summary.decisions:
        md.append("| Decision | Type | Rationale / Context | Responsible Person | Confidence | Segment ID | Evidence Quote |")
        md.append("|---|---|---|---|---|---|---|")
        for d in summary.decisions:
            dtype = d.decision_type.value if hasattr(d.decision_type, 'value') else str(d.decision_type)
            conf_str = f"{d.confidence * 100:.0f}% ({d.confidence_level.value if hasattr(d.confidence_level, 'value') else d.confidence_level})"
            md.append(
                f"| **{d.decision}** | `{dtype}` | {d.context} | `{d.responsible_person}` | {conf_str} | `{d.segment_id}` | \"*{d.evidence}*\" |"
            )
    else:
        md.append("No confirmed decisions recorded.\n")
    md.append("")

    md.append("## ✅ Action Items & Task Accountability Matrix")
    if summary.action_items:
        md.append("| Task Title | Assigned Owner | Due Date | Priority | Confidence | Segment ID | Evidence Quote |")
        md.append("|---|---|---|---|---|---|---|")
        for a in summary.action_items:
            p_val = a.priority.value if hasattr(a.priority, 'value') else str(a.priority)
            p_badge = f"🔴 {p_val}" if p_val == "High" else f"🟡 {p_val}" if p_val == "Medium" else f"🔵 {p_val}"
            conf_str = f"{a.confidence * 100:.0f}% ({a.confidence_level.value if hasattr(a.confidence_level, 'value') else a.confidence_level})"
            md.append(
                f"| **{a.task}** | `{a.owner}` | {a.due_date} | {p_badge} | {conf_str} | `{a.segment_id}` | \"*{a.evidence}*\" |"
            )
    else:
        md.append("No action items recorded.\n")
    md.append("")

    md.append("## ❓ Open Questions & Unresolved Issues")
    if summary.open_questions:
        for oq in summary.open_questions:
            md.append(f"- ❓ {oq}")
    else:
        md.append("No unresolved questions identified.")
    md.append("")

    return "\n".join(md)


def generate_summary_json(record: MeetingRecord) -> str:
    """Generate complete MeetingIQ JSON schema export."""
    summary = record.summary
    health = summary.health_metrics

    data = {
        "meeting_id": record.meeting_id,
        "filename": record.filename,
        "timestamp": record.timestamp,
        "execution_time_ms": record.execution_time_ms,
        "category": summary.category.value if hasattr(summary.category, 'value') else str(summary.category),
        "sentiment": summary.sentiment,
        "keywords": summary.keywords,
        "health_metrics": health.model_dump(),
        "transcript": record.transcript,
        "segments": [seg.model_dump() for seg in summary.segments],
        "executive_summary": summary.executive_summary,
        "key_points": summary.key_points,
        "decisions": [d.model_dump() for d in summary.decisions],
        "suggestions": [s.model_dump() for s in summary.suggestions],
        "action_items": [a.model_dump() for a in summary.action_items],
        "open_questions": summary.open_questions,
    }
    return json.dumps(data, indent=2)


def generate_summary_csv(record: MeetingRecord) -> str:
    """Generate evidence-linked Action Item Matrix CSV."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Meeting ID", "Filename", "Timestamp", "Task", "Owner", 
        "Due Date", "Priority", "Confidence %", "Confidence Rating", 
        "Segment ID", "Supporting Evidence Quote", "Context"
    ])

    summary = record.summary
    for a in summary.action_items:
        p_val = a.priority.value if hasattr(a.priority, 'value') else str(a.priority)
        c_val = a.confidence_level.value if hasattr(a.confidence_level, 'value') else str(a.confidence_level)
        writer.writerow([
            record.meeting_id,
            record.filename,
            record.timestamp,
            a.task,
            a.owner,
            a.due_date,
            p_val,
            f"{a.confidence * 100:.0f}%",
            c_val,
            a.segment_id,
            a.evidence,
            a.context
        ])

    return output.getvalue()


def save_export_files(record: MeetingRecord) -> dict:
    """Save export deliverables to disk."""
    transcript_path = TRANSCRIPTS_DIR / f"{record.meeting_id}_transcript.txt"
    summary_md_path = SUMMARIES_DIR / f"{record.meeting_id}_summary.md"
    summary_json_path = SUMMARIES_DIR / f"{record.meeting_id}_summary.json"
    summary_csv_path = EXPORTS_DIR / f"{record.meeting_id}_action_matrix.csv"

    # Write formatted segmented transcript
    transcript_lines = []
    for seg in record.summary.segments:
        transcript_lines.append(f"[{seg.segment_id}]\n{seg.text}\n")
    formatted_transcript = "\n".join(transcript_lines) if transcript_lines else record.transcript

    transcript_path.write_text(formatted_transcript, encoding="utf-8")
    summary_md_path.write_text(generate_summary_markdown(record), encoding="utf-8")
    summary_json_path.write_text(generate_summary_json(record), encoding="utf-8")
    summary_csv_path.write_text(generate_summary_csv(record), encoding="utf-8")

    return {
        "transcript_path": str(transcript_path),
        "summary_md_path": str(summary_md_path),
        "summary_json_path": str(summary_json_path),
        "summary_csv_path": str(summary_csv_path),
    }
