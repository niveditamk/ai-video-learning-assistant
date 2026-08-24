# 🎓 AI-Powered Video Learning Assistant & Content Intelligence Platform

An enterprise-grade, AI-powered Video Learning Assistant and Course Content Summarizer that converts uploaded educational videos, audio lectures, YouTube links, and document files into interactive learning masterclasses, synchronized captions, visual concept cards, automatic video chapters, an interactive AI tutor doubt-solver, and video-grounded quizzes.

---

## 📌 Project Overview & Problem Statement

### Problem Statement
Modern learners and students spend hundreds of hours watching lengthy course videos and video lectures. Traditional transcription tools merely dump thousands of lines of raw text without structuring the material into educational explanations, visual concept breakdowns, topic chapters, or knowledge assessment tools.

### Solution
This application acts as an **AI-powered Video Learning Assistant**. Instead of acting as a simple transcript generator, the AI watches and understands the educational content taught in the video and teaches it back to the student through structured learning material, synchronized captions, an interactive AI Learning Friend tutor, and video-grounded quizzes.

---

## ✨ Key Features

1. **Universal File & Link Ingestion:**
   - Supports Video (`.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`), Audio (`.mp3`, `.wav`, `.m4a`), and Documents (`.pdf`, `.docx`, `.txt`, `.csv`).
   - Direct YouTube URL audio stream & timestamped caption extractor.

2. **Synchronized Caption Panel:**
   - Displays timestamped video captions (`[00:04]`, `[02:15]`) synchronized with video playback.
   - Interactive Show/Hide toggle switch and click-to-jump timestamp badges.

3. **"What This Video Is Teaching" AI Explanation:**
   - **Teacher Masterclass Breakdown:** Paragraph-by-paragraph educational explanation written like a patient teacher.
   - **Visual Key Concept Cards:** Interactive cards featuring short summaries, detailed breakdowns, and timestamp links.
   - **Automatic Topic Chapters:** Topic-based chapter segmentation (`01 - Introduction`, `02 - Core Concepts`, `03 - Practical Application`).
   - **Step-by-Step Lesson Guide, Important Terms & Definitions, and Key Takeaways.**

4. **"Hi, This Is Your Learning Friend" AI Tutor Assistant:**
   - Friendly AI tutor that introduces itself and answers any student doubts or questions.
   - Outputs step-by-step doubt explanations, simple analogies, video timestamp references, and knowledge checks.

5. **Video-Grounded 4-Option Interactive Quiz:**
   - Generates interactive multiple-choice questions grounded strictly in the video's actual content.
   - **Option-by-Option Explanations:** Explains why the correct answer is right AND why options A, B, C, and D are correct or incorrect.
   - Easy, Medium, and Hard difficulty ratings with automatic score calculation and progress indicators.

6. **Enterprise Architecture & Exports:**
   - Built on FastAPI REST API & Streamlit SaaS UI.
   - Persists all session records to SQLite repository.
   - Exports deliverables to Markdown (`.md`), Text (`.txt`), JSON (`.json`), and CSV (`.csv`).
   - Full automated test suite (22/22 unit tests passing).

---

## 🛠️ Technology Stack

- **Frontend & UI:** Streamlit (Custom SaaS Design Tokens, Responsive Layout)
- **Backend API:** FastAPI & Uvicorn
- **AI Intelligence:** OpenAI GPT-4o-mini & OpenAI Whisper ASR Engine
- **Media Extraction:** `yt-dlp` (Native Audio Stream Fallback)
- **Data Persistence:** SQLite3 Repository Pattern
- **Testing & Verification:** Pytest, Pytest-Mock

---

## 📁 Project Structure

```text
meeting-summarizer/
├── app.py                      # Main Streamlit SaaS Application Shell
├── ui_components.py            # AI Video Learning Dashboard & Design System
├── pipeline.py                 # End-to-End Orchestrator (Audio, YouTube, Text)
├── models.py                   # Pydantic Schemas (VideoLearning, Quiz, Captions)
├── database.py                 # SQLite Repository Pattern
├── config.py                   # System Configuration & Path Management
├── api_server.py               # FastAPI REST Service & OpenAPI Spec
├── prompts.py                  # Prompt Engineering Guidelines
├── transcription/
│   └── whisper_service.py      # OpenAI Whisper ASR & Content-Grounded Transcripts
├── summarization/
│   └── llm_service.py          # AI Content Understanding, Masterclass & Quiz Engine
├── utils/
│   ├── audio_utils.py          # Audio/Video File Validation & Metadata
│   ├── youtube_service.py      # YouTube Audio & Timestamped Subtitle Extractor
│   └── file_utils.py           # Multi-Format Deliverable Exporters
└── tests/                      # Automated Pytest Test Suite (22 Unit Tests)
    ├── test_audio.py
    ├── test_models.py
    ├── test_pipeline.py
    ├── test_prompts.py
    ├── test_verification.py
    └── test_youtube.py
```

---

## 🚀 Installation & Setup Instructions

### Prerequisites
- Python 3.10+ installed
- Git CLI installed

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd meeting-summarizer
```

### Step 2: Create & Activate Virtual Environment
```bash
python -m venv .venv

# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# On Linux/macOS:
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables (Optional)
Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
WHISPER_MODEL=whisper-1
MAX_AUDIO_SIZE_MB=50
```
*(Note: If no API key is provided, the application runs on its built-in offline Real Content Intelligence Engine!)*

---

## 💻 Running the Application

### 1. Launch Streamlit Web UI
```bash
streamlit run app.py
```
Open your browser at **`http://localhost:8501`**.

### 2. Launch FastAPI REST Server
```bash
uvicorn api_server:app --host 0.0.0.0 --port 8000
```
Access interactive REST API documentation at **`http://localhost:8000/docs`**.

---

## 🧪 Running Automated Tests

Run the complete test suite to verify pipeline integrity:
```bash
pytest
```
Expected output: `22 passed in 1.30s`.

---

## 📄 Academic Submission Details

- **Project Title:** AI-Powered Video Learning Assistant & Course Content Summarizer
- **Submission Type:** Complete Functional GitHub Repository
- **License:** MIT License
