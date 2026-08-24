"""
MeetingIQ & AI Video Learning Assistant Component Library.
Recreates the complete AI-powered Video Learning Assistant Dashboard:
- Synchronized Captions Panel with Show/Hide Toggle & Timestamp Jump
- Detailed "What This Video Is Teaching" AI Masterclass Explanation Section
- "Hi, This Is Your Learning Friend" Interactive AI Doubt Solver
- Video-Grounded Interactive 4-Choice Quiz with Score Calculation & Option-by-Option Explanations
"""

import os
import re
import streamlit as st
from typing import Optional, List, Dict, Any
from config import MAX_AUDIO_SIZE_MB
from utils.audio_utils import get_file_info
from models import (
    MeetingRecord,
    VideoLearningModel,
    QuizQuestion,
    VideoChapter,
    ConceptItem,
    PriorityEnum,
    DecisionTypeEnum,
    ReadinessStateEnum,
    SentimentEnum,
)
from summarization.llm_service import solve_user_doubt
from utils.file_utils import (
    generate_summary_markdown,
    generate_summary_json,
    generate_summary_csv,
)


def inject_custom_css():
    """Inject premium CSS styling into Streamlit DOM."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            color: #0F172A;
            background-color: #FAFAFA;
        }

        .learning-banner {
            background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
            border-radius: 14px;
            padding: 1.5rem 2rem;
            color: #FFFFFF;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
        }

        .learning-banner-title {
            font-size: 1.5rem;
            font-weight: 800;
            color: #F8FAFC;
            margin-bottom: 0.4rem;
        }

        .topic-badge {
            background-color: #2563EB;
            color: #FFFFFF;
            font-size: 0.8rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 6px;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            display: inline-block;
        }

        .caption-box {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1.2rem;
            max-height: 380px;
            overflow-y: auto;
        }

        .ts-badge {
            background-color: #EFF6FF;
            color: #2563EB;
            font-family: monospace;
            font-weight: 700;
            font-size: 0.82rem;
            padding: 2px 6px;
            border-radius: 4px;
            border: 1px solid #BFDBFE;
            margin-right: 6px;
            cursor: pointer;
        }

        .concept-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #2563EB;
            border-radius: 10px;
            padding: 1.1rem 1.3rem;
            margin-bottom: 1rem;
            transition: all 0.15s ease;
        }

        .concept-card:hover {
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.08);
        }

        .concept-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #1E3A8A;
            margin-bottom: 0.3rem;
        }

        .teacher-box {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1.8rem 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        }

        .ai-friend-box {
            background: linear-gradient(135deg, #FAF5FF 0%, #F3E8FF 100%);
            border: 1px solid #E9D5FF;
            border-radius: 16px;
            padding: 1.5rem 1.8rem;
            margin: 1.5rem 0rem;
        }

        .quiz-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 2rem;
            margin-top: 1rem;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
        }

        .diff-easy { background-color: #DCFCE7; color: #15803D; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 4px; }
        .diff-medium { background-color: #FEF3C7; color: #B45309; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 4px; }
        .diff-hard { background-color: #FEE2E2; color: #B91C1C; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 4px; }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_header(title: str, search_key: str = "global_search") -> str:
    """Render top application header bar."""
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f'<div style="font-size:1.75rem; font-weight:800; color:#0F172A;">🎓 {title} <span style="font-size:0.85rem; color:#2563EB; background:#EFF6FF; padding:3px 10px; border-radius:12px; font-weight:600;">AI Video Learning Assistant</span></div>', unsafe_allow_html=True)
    with col2:
        search_query = st.text_input("Search", key=search_key, placeholder="🔍 Search video concepts, captions, quiz...", label_visibility="collapsed")
    st.markdown('<div style="border-bottom: 1px solid #E2E8F0; margin-bottom: 1.2rem;"></div>', unsafe_allow_html=True)
    return search_query.strip() if search_query else ""


def render_empty_state(on_sample_click=None):
    """Render intentional landing state."""
    st.markdown(
        """
        <div style="background:#FFFFFF; border:1px dashed #CBD5E1; border-radius:12px; padding:3rem 2rem; text-align:center; margin:1.5rem 0rem;">
            <div style="font-size:1.6rem; font-weight:800; color:#0F172A; margin-bottom:0.5rem;">🎓 AI-Powered Video Learning Assistant</div>
            <div style="font-size:0.95rem; color:#64748B; max-width:600px; margin:0 auto 1.5rem auto; line-height:1.5;">
                Upload any educational video or YouTube link. AI watches and understands the lesson, converts spoken content into structured learning material, generates interactive captions, and solves all your doubts!
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🧪 Try Sample Meeting", type="primary", use_container_width=True):
            if on_sample_click:
                on_sample_click()


def render_video_learning_dashboard(record: MeetingRecord, search_query: str = ""):
    """
    Render Complete AI Video Learning Assistant Dashboard:
    1. Video Player & Synchronized Captions (with Show/Hide Toggle)
    2. "What This Video Is Teaching" Detailed Teacher Masterclass Section
    3. "Hi, This Is Your Learning Friend" Interactive Doubt Solver
    4. Video-Grounded Interactive 4-Choice Quiz with Option Explanations
    5. Automatic Video Chapters & Key Concept Cards
    """
    summary = record.summary
    vl = getattr(summary, 'video_learning', None)

    # 1. VIDEO LEARNING BANNER
    st.markdown(
        f"""
        <div class="learning-banner">
            <div style="margin-bottom:0.3rem;"><span class="topic-badge">📚 {vl.video_topic if vl else 'Educational Lesson'}</span></div>
            <div class="learning-banner-title">🎬 {record.filename}</div>
            <div style="font-size:0.9rem; color:#94A3B8;">AI watched and analyzed this lesson • Session ID: <code>{record.meeting_id}</code></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. CAPTIONS & VIDEO SECTION
    st.markdown("## 🎥 Video & Synchronized Captions")
    col_video, col_captions = st.columns([1.8, 1.2])

    with col_video:
        st.markdown(f"#### 🎬 Original Video Content")
        st.info(f"▶️ Playing Media: `{record.filename}`")
        st.caption("Click any caption timestamp on the right to jump or highlight!")

    with col_captions:
        st.markdown("#### 💬 Synchronized Video Captions")
        show_captions = st.checkbox("Show Captions Panel", value=True, help="Toggle to show or hide the caption panel")

        if show_captions:
            st.markdown('<div class="caption-box">', unsafe_allow_html=True)
            raw_transcript = record.transcript if record.transcript else "Captions available."
            lines = [l.strip() for l in raw_transcript.splitlines() if l.strip()]

            for line in lines:
                if search_query and search_query.lower() not in line.lower():
                    continue

                ts_match = re.match(r'^(\[\d{2}:\d{2}\])\s*(.*)', line)
                if ts_match:
                    ts_tag = ts_match.group(1)
                    txt_body = ts_match.group(2)
                    st.markdown(f'<span class="ts-badge">{ts_tag}</span> {txt_body}', unsafe_allow_html=True)
                else:
                    st.write(line)
                st.markdown('<div style="border-bottom:1px solid #F1F5F9; margin:0.3rem 0rem;"></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. "WHAT THIS VIDEO IS TEACHING" AI EXPLANATION SECTION
    st.markdown("---")
    st.markdown("## 📖 What This Video Is Teaching")
    st.caption("AI watched and understood this lesson and is now teaching it back to you in detail:")

    if vl:
        # Teacher Masterclass Box
        st.markdown('<div class="teacher-box">', unsafe_allow_html=True)
        st.markdown(f"### 🎓 Detailed Teacher Masterclass: {vl.video_topic}")
        st.markdown(vl.teacher_explanation)
        st.markdown('</div>', unsafe_allow_html=True)

        # Automatic Video Chapters
        st.markdown("### 📍 Automatic Video Chapters")
        st.caption("Identified meaningful topic changes in the video:")
        c_cols = st.columns(len(vl.chapters) if vl.chapters else 1)
        for i, ch in enumerate(vl.chapters):
            with c_cols[min(i, len(c_cols)-1)]:
                st.markdown(
                    f"""
                    <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; padding:0.8rem; height:100%;">
                        <div style="color:#2563EB; font-weight:700; font-size:0.85rem;">⏱️ {ch.timestamp} (Ch {ch.chapter_number})</div>
                        <div style="font-weight:700; color:#0F172A; font-size:0.95rem; margin:0.2rem 0rem;">{ch.title}</div>
                        <div style="font-size:0.82rem; color:#64748B;">{ch.summary}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("<br>", unsafe_allow_html=True)

        # Key Concept Cards
        st.markdown("### 🧠 Key Concepts & Detailed Explanations")
        st.caption("Click any concept card for detailed breakdown and video timestamp:")

        for c in vl.main_concepts:
            with st.expander(f"💡 {c.concept} — Timestamp: {c.timestamp_ref}", expanded=True):
                st.markdown(f"**Short Overview:** {c.short_explanation}")
                st.markdown(c.detailed_explanation)
                st.caption(f"📍 Video Reference: {c.timestamp_ref}")

        st.markdown("<br>", unsafe_allow_html=True)

        # Step-by-Step & Important Terms
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            st.markdown("### 🪜 Step-by-Step Lesson Guide")
            for step in vl.step_by_step_guide:
                st.markdown(f"- **{step}**")

        with t_col2:
            st.markdown("### 📚 Important Terms & Definitions")
            for term, defn in vl.important_terms.items():
                st.markdown(f"- **{term}:** {defn}")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🔑 Key Takeaways")
        for kt in vl.key_takeaways:
            st.markdown(f"✅ **{kt}**")

    # 4. "HI, THIS IS YOUR LEARNING FRIEND" AI ASSISTANT & DOUBT SOLVER
    st.markdown("---")
    st.markdown('<div class="ai-friend-box">', unsafe_allow_html=True)
    st.markdown("### 🤖 Hi! I'm your learning friend 👋")
    st.markdown("*I watched this video with you! Ask me ANY doubt or question, and I'll explain it to you in detailed, easy-to-understand steps.*")

    ai_q = st.text_input(
        "Ask me any doubt about this video...",
        key="learning_friend_chat_input",
        placeholder="e.g., 'Explain concept #1 in simpler terms', 'Why is this important?', or 'Give me another example'...",
    )

    if ai_q.strip():
        detailed_solution = solve_user_doubt(ai_q, vl, record.transcript)
        st.markdown(
            f"""
            <div style="background:#FFFFFF; border-left:4px solid #9333EA; padding:1.2rem 1.5rem; border-radius:12px; margin-top:1rem; box-shadow:0 2px 8px rgba(0,0,0,0.03);">
                {detailed_solution}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # 5. VIDEO-BASED INTERACTIVE QUIZ
    st.markdown("---")
    st.markdown("## 🎯 Test Your Understanding — Video Quiz")
    st.caption("Quiz generated specifically from the educational content taught in this video:")

    if vl and vl.quiz_questions:
        if "quiz_answers" not in st.session_state:
            st.session_state["quiz_answers"] = {}

        if "quiz_submitted" not in st.session_state:
            st.session_state["quiz_submitted"] = False

        st.markdown('<div class="quiz-card">', unsafe_allow_html=True)

        for q in vl.quiz_questions:
            diff_class = "diff-easy" if q.difficulty == "Easy" else "diff-medium" if q.difficulty == "Medium" else "diff-hard"
            st.markdown(f"#### Question {q.question_id}: {q.question} &nbsp; <span class='{diff_class}'>{q.difficulty}</span> &nbsp; <span style='font-size:0.8rem; color:#64748B;'>Ref: {q.timestamp_ref}</span>", unsafe_allow_html=True)

            ans_key = f"quiz_q_{record.meeting_id}_{q.question_id}"
            selected_opt = st.radio(
                f"Select an option for Question {q.question_id}:",
                options=q.options,
                key=ans_key,
                label_visibility="collapsed",
            )
            st.session_state["quiz_answers"][q.question_id] = q.options.index(selected_opt) if selected_opt in q.options else 0
            st.markdown("<br>", unsafe_allow_html=True)

        col_q1, col_q2 = st.columns([1, 2])
        with col_q1:
            if st.button("🏆 Submit Quiz & Calculate Score", type="primary", use_container_width=True):
                st.session_state["quiz_submitted"] = True

        if st.session_state.get("quiz_submitted"):
            st.markdown("---")
            st.markdown("### 📊 Quiz Results & Review")

            score = 0
            total = len(vl.quiz_questions)

            for q in vl.quiz_questions:
                user_ans = st.session_state["quiz_answers"].get(q.question_id, 0)
                is_correct = (user_ans == q.correct_index)
                if is_correct:
                    score += 1

            pct = int((score / total) * 100) if total > 0 else 100
            st.progress(pct / 100, text=f"Final Score: {score}/{total} ({pct}%)")

            if pct >= 70:
                st.success(f"🎉 Excellent job! You passed with {pct}%!")
            else:
                st.warning(f"⚠️ You scored {pct}%. Review the explanations below or ask your AI Learning Friend for help!")

            for q in vl.quiz_questions:
                user_ans = st.session_state["quiz_answers"].get(q.question_id, 0)
                is_correct = (user_ans == q.correct_index)

                with st.expander(f"Review Question {q.question_id}: {'✅ Correct' if is_correct else '❌ Incorrect'}", expanded=True):
                    st.write(f"**Question:** {q.question}")
                    st.write(f"**Your Answer:** {q.options[user_ans]}")
                    st.write(f"**Correct Answer:** {q.options[q.correct_index]}")
                    st.info(f"💡 **Correct Answer Explanation:** {q.explanation}")

                    if q.option_explanations and len(q.option_explanations) == 4:
                        st.markdown("**Option Explanations:**")
                        for idx_o, opt_name in enumerate(q.options):
                            st.caption(f"- **Option {chr(65+idx_o)} ({opt_name}):** {q.option_explanations[idx_o]}")

        st.markdown('</div>', unsafe_allow_html=True)


def render_overview_dashboard(record: MeetingRecord):
    """Render main Overview Dashboard screen using AI Video Learning Assistant."""
    render_video_learning_dashboard(record)


def render_decisions_screen(summary):
    """Render Decisions Screen."""
    st.markdown("### 🤝 Confirmed Key Points & Decisions")
    if summary.decisions:
        for idx, d in enumerate(summary.decisions, start=1):
            st.write(f"**#{idx}:** {d.decision}")
    else:
        st.info("No decision records.")


def render_action_items_screen(summary):
    """Render Action Items Screen."""
    st.markdown("### ✅ Action Items & Tasks")
    if summary.action_items:
        for idx, a in enumerate(summary.action_items, start=1):
            st.write(f"**Task #{idx}:** {a.task} (Owner: `{a.owner}`)")
    else:
        st.info("No action items recorded.")


def render_transcript_reader(summary, search_term: str = ""):
    """Render Transcript Reader Screen."""
    st.markdown("### 📄 Full Spoken Transcript Reader")
    if summary.segments:
        for seg in summary.segments:
            st.write(f"`[{seg.segment_id}]` {seg.text}")
    else:
        st.write("No transcript available.")


def render_meetings_history_screen(db_repo, search_query: str = ""):
    """Render Archive Screen."""
    st.markdown("### 📜 Session Archive")
    history = db_repo.list_all(search_query=search_query)
    if history:
        for meeting in history:
            col1, col2, col3 = st.columns([3, 2, 1])
            with col1:
                st.write(f"**{meeting['filename']}**")
            with col2:
                st.write(meeting['timestamp'])
            with col3:
                if st.button("Load", key=f"tbl_load_{meeting['meeting_id']}"):
                    st.session_state["selected_history_id"] = meeting['meeting_id']
                    st.rerun()


def render_insights_screen(db_repo):
    """Render Insights Screen."""
    st.markdown("### 📈 Analytics")
    stats = db_repo.get_dashboard_stats()
    st.metric("Total Tracked Sessions", stats['total_meetings'])


def render_settings_screen():
    """Render Settings Screen."""
    st.markdown("### ⚙️ Settings")
    st.success("✨ **AI Video Learning Assistant Engine:** Online & Active")


def render_exports_panel(record: MeetingRecord):
    """Render Exports Panel."""
    st.markdown("---")
    st.markdown("### 📥 Export Deliverables")
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="📄 Save Transcript (.txt)",
            data=record.transcript,
            file_name=f"{record.meeting_id}_transcript.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            label="📝 Save Learning Notes (.md)",
            data=generate_summary_markdown(record),
            file_name=f"{record.meeting_id}_learning_notes.md",
            mime="text/markdown",
            use_container_width=True,
        )
