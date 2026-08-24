"""
AI Video Learning Assistant & MeetingIQ Enterprise Web Application.
Features AI Video Content Understanding, Synchronized Captions, Teacher Explanation,
"Hi, This Is Your Learning Friend" AI Tutor Assistant, Video-Grounded 4-Choice Quiz, and Turbo AI Workspaces.
"""

import os
import re
import streamlit as st
from config import BASE_DIR, MAX_AUDIO_SIZE_MB
from utils.audio_utils import get_file_info, validate_audio_file
from utils.youtube_service import validate_youtube_url, extract_youtube_audio, extract_youtube_transcript_text
from transcription.whisper_service import transcribe_audio
from pipeline import process_audio_pipeline, process_transcript_text_pipeline, process_youtube_pipeline
from database import (
    get_meeting_record,
    delete_meeting_record,
    MeetingRepository,
)
from ui_components import (
    inject_custom_css,
    render_top_header,
    render_empty_state,
    render_overview_dashboard,
    render_decisions_screen,
    render_action_items_screen,
    render_transcript_reader,
    render_meetings_history_screen,
    render_insights_screen,
    render_settings_screen,
    render_exports_panel,
)

# Initialize Repository
db_repo = MeetingRepository()

# Streamlit Page Setup
st.set_page_config(
    page_title="AI Video Learning Assistant — Learn from Any Video",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject Custom CSS Design System Tokens
inject_custom_css()


def extract_text_from_file_bytes(file_bytes: bytes, filename: str) -> str:
    """Extract readable text content from uploaded files."""
    try:
        raw_text = file_bytes.decode("utf-8", errors="ignore").strip()
        if raw_text and any(c.isalnum() for c in raw_text[:100]):
            return raw_text
    except Exception:
        pass

    printable = re.findall(r'[A-Za-z0-9\s.,!?:;\'"()-]{4,}', file_bytes.decode("latin1", errors="ignore"))
    clean_text = "\n".join([s.strip() for s in printable if len(s.strip()) > 10])
    return clean_text if clean_text else f"Content extracted from uploaded file {filename}."


def main():
    # Sidebar Navigation & Branding Shell
    st.sidebar.title("🎓 AI Video Learning Assistant")
    st.sidebar.caption("AI watched & understood this lesson — teaching it back to you.")
    st.sidebar.markdown("---")

    nav_option = st.sidebar.radio(
        "Navigation",
        [
            "🎓 Learning Dashboard",
            "📜 Saved Lessons",
            "📄 Captions & Transcript",
            "🤝 Key Takeaways",
            "✅ Action Items",
            "📈 Analytics",
            "⚙️ Settings",
        ],
        index=0,
    )

    st.sidebar.markdown("---")

    # Sample Test Button
    if st.sidebar.button("⚡ Load Sample Video Lesson", use_container_width=True):
        sample_path = BASE_DIR / "sample_data" / "sample_transcript.txt"
        if sample_path.exists():
            sample_text = sample_path.read_text(encoding="utf-8")
            status_placeholder = st.empty()
            record = process_transcript_text_pipeline(
                transcript_text=sample_text,
                filename="sample_devops_lesson.mp4",
                progress_callback=lambda msg: status_placeholder.info(f"⏳ {msg}"),
            )
            status_placeholder.empty()
            st.session_state["current_record"] = record
            st.rerun()

    st.sidebar.markdown("---")

    # Saved Lessons Selector in Sidebar
    st.sidebar.subheader("Recent Lessons")
    history = db_repo.list_all()
    if history:
        for meeting in history[:4]:
            label = f"{meeting['filename']} ({meeting['timestamp'][:10]})"
            if st.sidebar.button(label, key=f"sb_nav_{meeting['meeting_id']}", use_container_width=True):
                rec = get_meeting_record(meeting["meeting_id"])
                if rec:
                    st.session_state["current_record"] = rec
                    st.rerun()
    else:
        st.sidebar.info("No saved lessons.")

    st.sidebar.markdown("---")
    st.sidebar.caption("AI Engine: **Active (AI Video Tutor)**")
    st.sidebar.caption("Version: **v3.0.0-video-learning**")

    # Render Top Header
    search_query = render_top_header("Video Learning Assistant", search_key="app_global_search")

    # Session State Initialization
    if "current_record" not in st.session_state:
        st.session_state["current_record"] = None

    if "selected_history_id" in st.session_state:
        rec = get_meeting_record(st.session_state["selected_history_id"])
        if rec:
            st.session_state["current_record"] = rec
        del st.session_state["selected_history_id"]

    current_record = st.session_state.get("current_record")

    # App Shell Ingestion Area
    if nav_option == "🎓 Learning Dashboard":
        if not current_record:
            def handle_sample_load():
                sample_path = BASE_DIR / "sample_data" / "sample_transcript.txt"
                if sample_path.exists():
                    sample_text = sample_path.read_text(encoding="utf-8")
                    status_placeholder = st.empty()
                    rec = process_transcript_text_pipeline(
                        transcript_text=sample_text,
                        filename="sample_devops_lesson.mp4",
                        progress_callback=lambda msg: status_placeholder.info(f"⏳ {msg}"),
                    )
                    status_placeholder.empty()
                    st.session_state["current_record"] = rec
                    st.rerun()

            render_empty_state(on_sample_click=handle_sample_load)

        # Ingestion Cards
        st.markdown("### 📁 Upload Educational Video, Audio, Document File, or YouTube Link")
        up_tab1, up_tab2, up_tab3 = st.tabs(["Upload Video / Audio / Doc File", "🎥 YouTube Video Link", "Paste Text Lesson"])

        # Tab 1: File Upload
        with up_tab1:
            uploaded_file = st.file_uploader(
                "Upload video (MP4, MKV, AVI, WEBM), audio (MP3, WAV, M4A), or document (.txt, .md, .pdf)",
                type=["mp4", "mkv", "avi", "mov", "webm", "mp3", "wav", "m4a", "aac", "flac", "txt", "md", "json", "csv", "pdf", "docx"],
                help=f"Max file size: {MAX_AUDIO_SIZE_MB}MB",
            )

            if uploaded_file is not None:
                file_bytes = uploaded_file.getvalue()
                ext = uploaded_file.name.rsplit(".", 1)[-1].lower() if "." in uploaded_file.name else ""

                if ext in ["txt", "md", "json", "csv", "pdf", "docx"]:
                    st.success(f"📄 Document File Loaded: `{uploaded_file.name}` ({len(file_bytes)} bytes)")
                    if st.button("🚀 Analyze Video Content & Generate Lesson", type="primary", use_container_width=True):
                        status_placeholder = st.empty()
                        try:
                            text_content = extract_text_from_file_bytes(file_bytes, uploaded_file.name)
                            rec = process_transcript_text_pipeline(
                                transcript_text=text_content,
                                filename=uploaded_file.name,
                                progress_callback=lambda msg: status_placeholder.info(f"⏳ {msg}"),
                            )
                            status_placeholder.empty()
                            st.session_state["current_record"] = rec
                            st.rerun()
                        except Exception as e:
                            status_placeholder.empty()
                            st.error(f"Analysis Error: {str(e)}")

                else:
                    is_valid, err_msg = validate_audio_file(uploaded_file.name, len(file_bytes))
                    if not is_valid:
                        st.error(err_msg)
                    else:
                        if ext in ["mp4", "mkv", "avi", "mov", "webm"]:
                            st.video(file_bytes)
                        else:
                            st.audio(file_bytes, format=f"audio/{ext}")

                        if st.button("🚀 Analyze Video Content & Build AI Lesson Dashboard", type="primary", use_container_width=True):
                            status_placeholder = st.empty()
                            try:
                                rec = process_audio_pipeline(
                                    audio_bytes=file_bytes,
                                    filename=uploaded_file.name,
                                    progress_callback=lambda msg: status_placeholder.info(f"⏳ {msg}"),
                                )
                                status_placeholder.empty()
                                st.session_state["current_record"] = rec
                                st.rerun()
                            except Exception as e:
                                status_placeholder.empty()
                                st.error(f"Analysis Error: {str(e)}")

        # Tab 2: YouTube Video URL
        with up_tab2:
            st.markdown("#### 🎥 YouTube Educational Video Extractor")
            yt_url_input = st.text_input(
                "Enter YouTube Video Link:",
                value="",
                placeholder="https://www.youtube.com/watch?v=...",
            )

            col_fmt, col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 2, 2])
            with col_fmt:
                target_fmt = st.selectbox("Format", ["mp3", "m4a"])

            yt_status = st.empty()

            if yt_url_input.strip():
                is_valid_url, url_err = validate_youtube_url(yt_url_input)
                if not is_valid_url:
                    st.warning(f"⚠️ {url_err}")
                else:
                    with col_btn1:
                        if st.button("📥 Download Audio", type="primary", use_container_width=True):
                            try:
                                yt_status.info("⏳ Extracting Audio Stream...")
                                yt_data = extract_youtube_audio(yt_url_input, target_format=target_fmt)
                                yt_status.success(f"✅ Audio Ready: `{yt_data['filename']}`")

                                st.download_button(
                                    label=f"💾 Save {yt_data['filename']}",
                                    data=yt_data["audio_bytes"],
                                    file_name=yt_data["filename"],
                                    mime=yt_data["mime_type"],
                                    use_container_width=True,
                                )
                            except Exception as e:
                                yt_status.empty()
                                st.error(f"❌ {str(e)}")

                    with col_btn2:
                        if st.button("📝 Extract Captions (.txt)", use_container_width=True):
                            try:
                                yt_status.info("⏳ Fetching video captions...")
                                cap_txt = extract_youtube_transcript_text(yt_url_input, include_timestamps=True)
                                if not cap_txt:
                                    yt_data = extract_youtube_audio(yt_url_input, target_format=target_fmt)
                                    cap_txt = transcribe_audio(yt_data["audio_bytes"], yt_data["filename"])
                                    txt_filename = yt_data["filename"].rsplit(".", 1)[0] + "_captions.txt"
                                else:
                                    txt_filename = "youtube_video_captions.txt"

                                yt_status.success(f"✅ Video Captions Ready: `{txt_filename}`")
                                st.download_button(
                                    label=f"📄 Save {txt_filename}",
                                    data=cap_txt,
                                    file_name=txt_filename,
                                    mime="text/plain",
                                    use_container_width=True,
                                )
                                st.text_area("📄 Video Captions Preview:", value=cap_txt[:1200] + "...", height=180)
                            except Exception as e:
                                yt_status.empty()
                                st.error(f"❌ {str(e)}")

                    with col_btn3:
                        if st.button("🚀 Analyze Video Lesson", use_container_width=True):
                            try:
                                rec = process_youtube_pipeline(
                                    youtube_url=yt_url_input,
                                    target_format=target_fmt,
                                    progress_callback=lambda msg: yt_status.info(f"⏳ {msg}"),
                                )
                                yt_status.empty()
                                st.session_state["current_record"] = rec
                                st.rerun()
                            except Exception as e:
                                yt_status.empty()
                                st.error(f"❌ {str(e)}")

        # Tab 3: Text Paste
        with up_tab3:
            text_input = st.text_area("Paste lesson text:", height=140, placeholder="Paste transcript or lesson text here...")
            if st.button("⚡ Analyze & Build AI Lesson", use_container_width=True):
                if text_input.strip():
                    status_placeholder = st.empty()
                    try:
                        rec = process_transcript_text_pipeline(
                            transcript_text=text_input,
                            filename="custom_lesson.txt",
                            progress_callback=lambda msg: status_placeholder.info(f"⏳ {msg}"),
                        )
                        status_placeholder.empty()
                        st.session_state["current_record"] = rec
                        st.rerun()
                    except Exception as e:
                        status_placeholder.empty()
                        st.error(f"Analysis Error: {str(e)}")

        if current_record:
            st.markdown("---")
            render_overview_dashboard(current_record)
            render_exports_panel(current_record)

    elif nav_option == "📜 Saved Lessons":
        render_meetings_history_screen(db_repo, search_query=search_query)

    elif nav_option == "📄 Captions & Transcript":
        if current_record:
            render_transcript_reader(current_record.summary, search_term=search_query)
            render_exports_panel(current_record)
        else:
            st.info("No active lesson loaded. Select a lesson from Learning Dashboard or Saved Lessons.")

    elif nav_option == "🤝 Key Takeaways":
        if current_record:
            render_decisions_screen(current_record.summary)
            render_exports_panel(current_record)
        else:
            st.info("No active lesson loaded.")

    elif nav_option == "✅ Action Items":
        if current_record:
            render_action_items_screen(current_record.summary)
            render_exports_panel(current_record)
        else:
            st.info("No active lesson loaded.")

    elif nav_option == "📈 Analytics":
        render_insights_screen(db_repo)

    elif nav_option == "⚙️ Settings":
        render_settings_screen()


if __name__ == "__main__":
    main()
