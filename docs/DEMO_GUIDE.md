# AI Meeting Summarizer — Demo Video Recording Guide

This guide provides step-by-step instructions for recording an effective demo video for the AI Meeting Summarizer submission.

---

## Recording Checklist & Prerequisites

- [ ] Screen recorder tool ready (e.g., OBS Studio, Loom, Zoom, or Windows Game Bar `Win + Alt + R`).
- [ ] Environment file `.env` configured with valid `OPENAI_API_KEY`.
- [ ] Virtual environment activated and Streamlit app running (`streamlit run app.py`).
- [ ] A sample audio file (`.mp3`, `.wav`, or `.m4a`) or use the built-in Sample Transcript tester mode.

---

## Recommended Video Script & Flow (2–3 Minutes)

### 1. Introduction & Application Launch (0:00 - 0:30)
- **Action:** Open your web browser showing the Streamlit application (`http://localhost:8501`).
- **Narrate:**
  > "Welcome to the AI Meeting Summarizer demonstration. This application automatically transcribes meeting audio using OpenAI's Whisper API and leverages GPT-4 LLM to extract key decisions, action items, executive summaries, and open questions."

### 2. Audio File Upload & Metadata Display (0:30 - 0:50)
- **Action:** In the main file uploader section, upload your meeting recording (`meeting_audio.mp3` or `.wav`).
- **Showcase:** Point out the file metadata displayed (File Name, File Type, File Size).
- **Narrate:**
  > "I will select a meeting audio recording. The system validates the audio extension and file size before processing."

### 3. Execution & Processing Status (0:50 - 1:15)
- **Action:** Click the **"Generate Meeting Summary"** button.
- **Showcase:** Highlight the live status updates:
  - `Uploading audio & validating file format...`
  - `Transcribing meeting with OpenAI Whisper ASR...`
  - `Generating executive summary, decisions, and action items with OpenAI LLM...`
- **Narrate:**
  > "Clicking 'Generate Meeting Summary' triggers our backend pipeline, sending audio to Whisper ASR for transcription and feeding the transcript to our Pydantic-validated LLM service."

### 4. Results Walkthrough across Tabs (1:15 - 2:15)
- **Action:** Navigate through the 6 structured result tabs:
  1. **Summary Tab:** Point out the Executive Summary.
  2. **Transcript Tab:** Show the expandable Full Transcript text.
  3. **Key Points Tab:** Show bullet points of discussion highlights.
  4. **Decisions Tab:** Point out the decisions table displaying *Decision | Context | Responsible Person*.
  5. **Action Items Tab:** Highlight the tasks table featuring *Task | Owner | Due Date | Priority | Context*.
  6. **Open Questions Tab:** Display unresolved questions extracted from the meeting.
- **Narrate:**
  > "Notice how the LLM accurately assigns owners, due dates, and priorities without inventing non-existent details. Unstated items default strictly to 'Not specified'."

### 5. Downloading Deliverables & Persistence (2:15 - 2:45)
- **Action:** Scroll to the Download section and click:
  - **Download Transcript (`meeting_transcript.txt`)**
  - **Download Summary (`meeting_summary.md`)**
  - **Download JSON (`meeting_summary.json`)**
- **Action:** Show the Sidebar history listing previous meetings retrieved automatically from the SQLite database (`meeting_summarizer.db`).
- **Narrate:**
  > "Finally, we can download formatted outputs in TXT, Markdown, or structured JSON format. All meeting sessions are automatically stored in SQLite for historical tracking."

---

## Tips for a High-Scoring Demo

1. **Clear Audio:** Ensure your microphone is clear and background noise is minimized.
2. **Smooth Flow:** Practice the steps once before doing the final recording.
3. **Keep it under 3–5 minutes:** Focus on showcasing key features cleanly.
