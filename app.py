import streamlit as st
import google.generativeai as genai
import pypdf
import whisper
import sounddevice as sd
import scipy.io.wavfile as wav
import numpy as np
import tempfile
import os
import time
import json

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Interview Sensei",
    page_icon="🥋",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── GLOBAL CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Syne:wght@400;500;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: #080B12 !important;
    color: #E8EAF0 !important;
}

.stApp {
    background: #080B12 !important;
}

/* ── Hide Streamlit Cruft ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
[data-testid="stToolbar"] { display: none; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0E1220; }
::-webkit-scrollbar-thumb { background: #2A3050; border-radius: 3px; }

/* ── Hero Header ── */
.sensei-header {
    text-align: center;
    padding: 3.5rem 2rem 2rem;
    position: relative;
}

.sensei-header::before {
    content: '';
    position: absolute;
    top: 0; left: 50%; transform: translateX(-50%);
    width: 600px; height: 300px;
    background: radial-gradient(ellipse at center, rgba(99, 102, 241, 0.12) 0%, transparent 70%);
    pointer-events: none;
}

.badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #818CF8;
    background: rgba(99, 102, 241, 0.12);
    border: 1px solid rgba(99, 102, 241, 0.25);
    padding: 0.35rem 0.9rem;
    border-radius: 100px;
    margin-bottom: 1.5rem;
}

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, #E8EAF0 30%, #818CF8 70%, #C4B5FD 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 1rem;
}

.hero-sub {
    font-size: 1.05rem;
    color: #6B7280;
    font-weight: 400;
    max-width: 520px;
    margin: 0 auto 0.5rem;
    line-height: 1.7;
}

/* ── Divider ── */
.divider {
    width: 100%;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.3), transparent);
    margin: 2.5rem 0;
}

/* ── Cards ── */
.card {
    background: rgba(14, 18, 32, 0.8);
    border: 1px solid rgba(42, 48, 80, 0.8);
    border-radius: 16px;
    padding: 2rem;
    backdrop-filter: blur(12px);
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s ease;
}

.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.4), transparent);
}

.card:hover {
    border-color: rgba(99, 102, 241, 0.4);
}

.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #818CF8;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ── Step Indicators ── */
.step-flow {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    padding: 2rem 0;
    flex-wrap: wrap;
}

.step-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.6rem;
    position: relative;
}

.step-num {
    width: 44px; height: 44px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.9rem;
    font-weight: 500;
    transition: all 0.3s ease;
}

.step-num.active {
    background: linear-gradient(135deg, #6366F1, #8B5CF6);
    color: white;
    box-shadow: 0 0 20px rgba(99, 102, 241, 0.4);
}

.step-num.done {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.4);
    color: #10B981;
}

.step-num.pending {
    background: rgba(42, 48, 80, 0.5);
    border: 1px solid rgba(42, 48, 80, 0.8);
    color: #4B5563;
}

.step-label {
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #6B7280;
    text-align: center;
    max-width: 80px;
}

.step-connector {
    width: 60px; height: 1px;
    background: rgba(42, 48, 80, 0.8);
    margin: 0 0.5rem;
    margin-bottom: 1.8rem;
}

/* ── Question Box ── */
.question-box {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.06), rgba(139, 92, 246, 0.06));
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 16px;
    padding: 2rem 2.2rem;
    position: relative;
    margin: 1.5rem 0;
}

.question-box::before {
    content: '"';
    position: absolute;
    top: -0.5rem; left: 1.5rem;
    font-size: 4rem;
    color: rgba(99, 102, 241, 0.2);
    font-family: 'Syne', sans-serif;
    line-height: 1;
}

.question-text {
    font-size: 1.15rem;
    line-height: 1.75;
    color: #C7D2FE;
    font-weight: 400;
    padding-top: 0.5rem;
}

/* ── Recording UI ── */
.rec-indicator {
    display: inline-flex;
    align-items: center;
    gap: 0.6rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    color: #EF4444;
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid rgba(239, 68, 68, 0.3);
    padding: 0.4rem 1rem;
    border-radius: 100px;
}

.rec-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #EF4444;
    animation: pulse-rec 1s infinite;
}

@keyframes pulse-rec {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}

/* ── Scorecard ── */
.scorecard-header {
    text-align: center;
    padding: 2rem 0 1rem;
}

.score-grade {
    font-family: 'Syne', sans-serif;
    font-size: 5rem;
    font-weight: 800;
    line-height: 1;
}

.score-grade.A { color: #10B981; text-shadow: 0 0 40px rgba(16, 185, 129, 0.3); }
.score-grade.B { color: #818CF8; text-shadow: 0 0 40px rgba(129, 140, 248, 0.3); }
.score-grade.C { color: #F59E0B; text-shadow: 0 0 40px rgba(245, 158, 11, 0.3); }
.score-grade.D { color: #EF4444; text-shadow: 0 0 40px rgba(239, 68, 68, 0.3); }

.score-bar-wrap {
    background: rgba(42, 48, 80, 0.4);
    border-radius: 100px;
    height: 8px;
    overflow: hidden;
    margin: 0.8rem 0 0.3rem;
}

.score-bar {
    height: 100%;
    border-radius: 100px;
    transition: width 1s ease;
}

.score-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6B7280;
    margin-bottom: 0.3rem;
}

.score-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.6rem;
    font-weight: 500;
    color: #E8EAF0;
}

/* ── Model Answer ── */
.model-answer {
    background: rgba(10, 13, 22, 0.9);
    border: 1px solid rgba(42, 48, 80, 0.8);
    border-left: 3px solid #818CF8;
    border-radius: 0 12px 12px 0;
    padding: 1.5rem 1.8rem;
    font-size: 0.95rem;
    line-height: 1.8;
    color: #C7D2FE;
    margin-top: 1rem;
}

/* ── Transcript Box ── */
.transcript-box {
    background: rgba(10, 13, 22, 0.7);
    border: 1px solid rgba(42, 48, 80, 0.6);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    line-height: 1.7;
    color: #9CA3AF;
    margin: 1rem 0;
    white-space: pre-wrap;
}

/* ── Feedback Pills ── */
.feedback-good {
    display: inline-block;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #34D399;
    padding: 0.25rem 0.8rem;
    border-radius: 100px;
    font-size: 0.8rem;
    font-weight: 500;
    margin: 0.2rem;
}

.feedback-improve {
    display: inline-block;
    background: rgba(245, 158, 11, 0.1);
    border: 1px solid rgba(245, 158, 11, 0.3);
    color: #FCD34D;
    padding: 0.25rem 0.8rem;
    border-radius: 100px;
    font-size: 0.8rem;
    font-weight: 500;
    margin: 0.2rem;
}

/* ── Streamlit Widget Overrides ── */
[data-testid="stFileUploader"] {
    background: rgba(14, 18, 32, 0.8) !important;
    border: 2px dashed rgba(99, 102, 241, 0.3) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    transition: border-color 0.3s ease !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: rgba(99, 102, 241, 0.6) !important;
}

.stButton > button {
    width: 100% !important;
    background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2rem !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.02em !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3) !important;
}

.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 28px rgba(99, 102, 241, 0.45) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
}

[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input,
.stSelectbox select {
    background: rgba(14, 18, 32, 0.9) !important;
    border: 1px solid rgba(42, 48, 80, 0.8) !important;
    border-radius: 10px !important;
    color: #E8EAF0 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

[data-testid="stNumberInput"] label,
[data-testid="stTextInput"] label,
.stSelectbox label,
.stMarkdown p {
    color: #9CA3AF !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

[data-testid="stAlert"] {
    background: rgba(99, 102, 241, 0.08) !important;
    border: 1px solid rgba(99, 102, 241, 0.2) !important;
    border-radius: 12px !important;
    color: #C7D2FE !important;
}

/* Success alert */
[data-testid="stAlert"][kind="success"] {
    background: rgba(16, 185, 129, 0.08) !important;
    border-color: rgba(16, 185, 129, 0.25) !important;
    color: #6EE7B7 !important;
}

div[data-testid="stHorizontalBlock"] {
    gap: 1.5rem;
    align-items: start;
}

/* Spinner */
.stSpinner > div {
    border-top-color: #6366F1 !important;
}

/* Number input */
[data-testid="stNumberInput"] {
    background: rgba(14, 18, 32, 0.6) !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)


# ─── HELPERS ────────────────────────────────────────────────────────────────────

def extract_pdf_text(pdf_file) -> str:
    reader = pypdf.PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def generate_question(resume_text: str, api_key: str) -> str:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""You are a senior technical interviewer at a top AI/ML company.

Analyze this resume and generate ONE challenging, highly specific technical interview question.
Focus especially on the AI/ML internship experience (Infosys Springboard or similar),
projects, and any ML/DL frameworks mentioned.

The question must:
- Be deeply technical and probe real understanding, not surface knowledge
- Reference specific technologies, models, or techniques from their resume
- Require the candidate to explain trade-offs, design decisions, or debugging approaches
- Be answerable in 2-3 minutes verbally

Resume:
{resume_text}

Respond with ONLY the interview question. No preamble, no labels, just the question."""
    response = model.generate_content(prompt)
    return response.text.strip()


def record_audio(duration: int, sample_rate: int = 16000) -> np.ndarray:
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype='float32'
    )
    sd.wait()
    return audio, sample_rate


def transcribe_audio(audio: np.ndarray, sample_rate: int) -> str:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp_path = f.name
        wav.write(tmp_path, sample_rate, audio)
    try:
        model = whisper.load_model("base")
        result = model.transcribe(tmp_path)
        return result["text"].strip()
    finally:
        os.unlink(tmp_path)


def grade_answer(question: str, transcript: str, resume_text: str, api_key: str) -> dict:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        "gemini-2.5-flash",
        generation_config={"response_mime_type": "application/json"},
    )
    prompt = f"""You are an elite technical interview evaluator. Evaluate the candidate's answer below.

QUESTION ASKED:
{question}

CANDIDATE'S ANSWER (transcribed from speech):
{transcript}

CANDIDATE'S RESUME CONTEXT:
{resume_text[:1500]}

Evaluate and return a JSON object with EXACTLY this structure (raw JSON only, no markdown):
{{
  "technical_score": <integer 0-100>,
  "fluency_score": <integer 0-100>,
  "technical_grade": "<A/B/C/D>",
  "fluency_grade": "<A/B/C/D>",
  "overall_grade": "<A/B/C/D>",
  "technical_feedback": "<2-3 sentences on technical accuracy, depth, correctness>",
  "fluency_feedback": "<2-3 sentences on clarity, structure, coherence of speech>",
  "strengths": ["<strength 1>", "<strength 2>"],
  "improvements": ["<area to improve 1>", "<area to improve 2>"],
  "model_answer": "<A concise, expert-level model answer in 150-200 words that would score full marks>"
}}"""
    response = model.generate_content(prompt)
    raw = response.text.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


# ─── SESSION STATE ───────────────────────────────────────────────────────────────

for key, default in [
    ("stage", "upload"),        # upload → question → record → scorecard
    ("resume_text", ""),
    ("question", ""),
    ("transcript", ""),
    ("scorecard", None),
    ("api_key", ""),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ─── HEADER ─────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="sensei-header">
    <div class="badge">🥋 AI-Powered Mock Interviewer</div>
    <div class="hero-title">Interview Sensei</div>
    <div class="hero-sub">
        Upload your resume. Face a real technical question. Get graded by AI.<br>
        <span style="color:#4B5563; font-size:0.9rem;">Powered by Claude · Whisper · Built for serious candidates.</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── STEP PROGRESS BAR ──────────────────────────────────────────────────────────

stage_map = {"upload": 0, "question": 1, "record": 2, "scorecard": 3}
current = stage_map.get(st.session_state.stage, 0)
steps = [("01", "Resume"), ("02", "Question"), ("03", "Record"), ("04", "Scorecard")]

step_html = '<div class="step-flow">'
for i, (num, label) in enumerate(steps):
    if i < current:
        cls = "done"
        icon = "✓"
    elif i == current:
        cls = "active"
        icon = num
    else:
        cls = "pending"
        icon = num
    step_html += f'<div class="step-item"><div class="step-num {cls}">{icon}</div><div class="step-label">{label}</div></div>'
    if i < len(steps) - 1:
        step_html += '<div class="step-connector"></div>'
step_html += '</div>'
st.markdown(step_html, unsafe_allow_html=True)
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)


# ─── STAGE: UPLOAD ──────────────────────────────────────────────────────────────

if st.session_state.stage == "upload":
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">⚙ Configuration</div>', unsafe_allow_html=True)
        
        api_key = st.text_input(
            "Google Gemini API Key",
            type="password",
            placeholder="AIzaSy...",
            value=st.session_state.api_key,
            help="Get your free key at aistudio.google.com. Never stored to disk."
        )
        if api_key:
            st.session_state.api_key = api_key

        st.markdown('<div style="height:1.2rem"></div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📄 Resume Upload</div>', unsafe_allow_html=True)
        
        uploaded = st.file_uploader(
            "Drop your resume PDF here",
            type=["pdf"],
            label_visibility="collapsed"
        )
        
        if uploaded:
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:0.6rem;padding:0.8rem 1rem;
                        background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.25);
                        border-radius:10px;margin:1rem 0;">
                <span style="color:#10B981;font-size:1.1rem">✓</span>
                <span style="color:#6EE7B7;font-size:0.9rem;font-weight:500">{uploaded.name}</span>
                <span style="color:#4B5563;font-size:0.8rem;margin-left:auto">{uploaded.size // 1024} KB</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div style="height:1.2rem"></div>', unsafe_allow_html=True)
        
        can_proceed = bool(api_key and uploaded)
        
        if st.button("🚀  Analyze Resume & Start Interview", disabled=not can_proceed):
            with st.spinner("Reading your resume and crafting a question..."):
                try:
                    text = extract_pdf_text(uploaded)
                    if not text.strip():
                        st.error("Could not extract text from PDF. Ensure it's not a scanned image.")
                        st.stop()
                    st.session_state.resume_text = text
                    question = generate_question(text, api_key)
                    st.session_state.question = question
                    st.session_state.stage = "question"
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

        if not can_proceed:
            st.markdown("""
            <div style="text-align:center;color:#4B5563;font-size:0.8rem;margin-top:1rem">
                Enter your API key and upload a PDF to continue
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)


# ─── STAGE: QUESTION ────────────────────────────────────────────────────────────

elif st.session_state.stage == "question":
    col1, col2, col3 = st.columns([1, 4, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center;margin-bottom:2rem">
            <div class="badge">🎯 Your Interview Question</div>
            <h2 style="font-family:'Syne',sans-serif;font-size:1.8rem;font-weight:700;
                       color:#E8EAF0;margin-top:0.8rem">
                Here's what the interviewer asks you…
            </h2>
            <p style="color:#6B7280;font-size:0.95rem">
                Read carefully. Take a breath. Then click <strong style="color:#818CF8">Start Recording</strong> when you're ready.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="question-box">
            <div class="question-text">{st.session_state.question}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="display:flex;gap:1rem;align-items:center;justify-content:center;
                    padding:1.2rem;background:rgba(14,18,32,0.6);border:1px solid rgba(42,48,80,0.6);
                    border-radius:12px;margin:1.5rem 0">
            <span style="color:#818CF8;font-size:1.2rem">💡</span>
            <span style="color:#9CA3AF;font-size:0.9rem;line-height:1.6">
                <strong style="color:#C7D2FE">Tips:</strong> Structure your answer with Context → Approach → Result. 
                Mention specific tools, metrics, and trade-offs. Aim for 90–120 seconds.
            </span>
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔄  Regenerate Question"):
                with st.spinner("Generating a new question..."):
                    try:
                        q = generate_question(st.session_state.resume_text, st.session_state.api_key)
                        st.session_state.question = q
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
        with c2:
            if st.button("🎙  Ready — Start Recording →"):
                st.session_state.stage = "record"
                st.rerun()


# ─── STAGE: RECORD ──────────────────────────────────────────────────────────────

elif st.session_state.stage == "record":
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center;margin-bottom:1.5rem">
            <div class="badge">🎙 Recording Studio</div>
            <h2 style="font-family:'Syne',sans-serif;font-size:1.8rem;font-weight:700;color:#E8EAF0;margin-top:0.8rem">
                Answer Out Loud
            </h2>
        </div>
        """, unsafe_allow_html=True)

        # Show question reminder
        st.markdown(f"""
        <div style="background:rgba(99,102,241,0.06);border:1px solid rgba(99,102,241,0.2);
                    border-radius:12px;padding:1.2rem 1.5rem;margin-bottom:1.5rem">
            <div style="font-size:0.7rem;letter-spacing:0.15em;text-transform:uppercase;
                        color:#818CF8;margin-bottom:0.5rem">Question</div>
            <div style="color:#C7D2FE;font-size:0.95rem;line-height:1.6">{st.session_state.question}</div>
        </div>
        """, unsafe_allow_html=True)

        duration = st.number_input(
            "Recording duration (seconds)",
            min_value=30, max_value=300, value=120, step=10,
            help="Set how long you want to record. 90-120s is ideal."
        )

        st.markdown('<div style="height:0.5rem"></div>', unsafe_allow_html=True)

        if st.button(f"⏺  Start Recording · {duration}s"):
            placeholder = st.empty()
            for remaining in range(duration, 0, -1):
                mins, secs = divmod(remaining, 60)
                placeholder.markdown(f"""
                <div style="text-align:center;padding:2.5rem;
                            background:rgba(239,68,68,0.05);
                            border:1px solid rgba(239,68,68,0.2);border-radius:16px">
                    <div class="rec-indicator" style="margin:0 auto 1.5rem;width:fit-content">
                        <div class="rec-dot"></div> REC
                    </div>
                    <div style="font-family:'Syne',sans-serif;font-size:3.5rem;font-weight:800;
                                color:#EF4444;letter-spacing:-0.02em">
                        {mins:02d}:{secs:02d}
                    </div>
                    <div style="color:#6B7280;font-size:0.85rem;margin-top:0.5rem">
                        Speak clearly into your microphone
                    </div>
                </div>
                """, unsafe_allow_html=True)
                time.sleep(1)
            
            placeholder.markdown("""
            <div style="text-align:center;padding:2rem;color:#818CF8">
                ⏳ Processing audio…
            </div>
            """, unsafe_allow_html=True)
            
            # Record
            with st.spinner("Recording…"):
                audio, sr = record_audio(duration)

            # Transcribe
            with st.spinner("Transcribing with Whisper…"):
                try:
                    transcript = transcribe_audio(audio, sr)
                    st.session_state.transcript = transcript
                    placeholder.empty()
                    st.success("✓ Recording complete! Transcript ready.")
                    st.markdown(f'<div class="transcript-box">{transcript}</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Transcription failed: {e}")
                    st.stop()

            if st.button("📊  Grade My Answer →"):
                st.session_state.stage = "scorecard"
                st.rerun()

        st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)
        
        # If transcript already exists (re-visit)
        if st.session_state.transcript:
            st.markdown(f"""
            <div style="margin-top:1rem">
                <div style="font-size:0.75rem;letter-spacing:0.12em;text-transform:uppercase;
                            color:#6B7280;margin-bottom:0.5rem">Previous Transcript</div>
                <div class="transcript-box">{st.session_state.transcript}</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("📊  Grade This Answer →"):
                st.session_state.stage = "scorecard"
                st.rerun()


# ─── STAGE: SCORECARD ───────────────────────────────────────────────────────────

elif st.session_state.stage == "scorecard":
    
    if st.session_state.scorecard is None:
        with st.spinner("Gemini is grading your answer…"):
            try:
                result = grade_answer(
                    st.session_state.question,
                    st.session_state.transcript,
                    st.session_state.resume_text,
                    st.session_state.api_key
                )
                st.session_state.scorecard = result
            except Exception as e:
                st.error(f"Grading failed: {e}")
                st.stop()

    sc = st.session_state.scorecard

    # ── Overall Grade Banner ──
    grade = sc.get("overall_grade", "B")
    grade_colors = {"A": "#10B981", "B": "#818CF8", "C": "#F59E0B", "D": "#EF4444"}
    grade_color = grade_colors.get(grade, "#818CF8")
    grade_labels = {"A": "Excellent · Senior-Level Answer", "B": "Good · Shows Solid Foundation",
                    "C": "Average · Needs More Depth", "D": "Needs Work · Keep Practicing"}

    st.markdown(f"""
    <div style="text-align:center;padding:3rem 2rem 2rem;position:relative">
        <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
                    width:400px;height:400px;
                    background:radial-gradient(circle, {grade_color}15 0%, transparent 70%);
                    pointer-events:none"></div>
        <div class="badge">📊 Interview Scorecard</div>
        <div class="score-grade {grade}" style="margin:1rem 0">{grade}</div>
        <div style="color:{grade_color};font-weight:600;font-size:1rem;letter-spacing:0.05em">
            {grade_labels.get(grade, '')}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Score Breakdown ──
    col1, col2 = st.columns(2)
    
    with col1:
        ts = sc.get("technical_score", 70)
        tg = sc.get("technical_grade", "B")
        tc = grade_colors.get(tg, "#818CF8")
        st.markdown(f"""
        <div class="card">
            <div class="card-title">⚡ Technical Accuracy</div>
            <div style="display:flex;align-items:baseline;gap:0.5rem;margin-bottom:0.8rem">
                <div style="font-family:'Syne',sans-serif;font-size:3rem;font-weight:800;color:{tc}">{ts}</div>
                <div style="color:#4B5563;font-size:1rem">/100</div>
                <div style="margin-left:auto;font-family:'Syne',sans-serif;font-size:1.8rem;
                            font-weight:800;color:{tc}">{tg}</div>
            </div>
            <div class="score-bar-wrap">
                <div class="score-bar" style="width:{ts}%;background:linear-gradient(90deg,{tc}88,{tc})"></div>
            </div>
            <p style="color:#9CA3AF;font-size:0.9rem;line-height:1.7;margin-top:1rem">
                {sc.get('technical_feedback','')}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        fs = sc.get("fluency_score", 70)
        fg = sc.get("fluency_grade", "B")
        fc = grade_colors.get(fg, "#818CF8")
        st.markdown(f"""
        <div class="card">
            <div class="card-title">🗣 English Fluency</div>
            <div style="display:flex;align-items:baseline;gap:0.5rem;margin-bottom:0.8rem">
                <div style="font-family:'Syne',sans-serif;font-size:3rem;font-weight:800;color:{fc}">{fs}</div>
                <div style="color:#4B5563;font-size:1rem">/100</div>
                <div style="margin-left:auto;font-family:'Syne',sans-serif;font-size:1.8rem;
                            font-weight:800;color:{fc}">{fg}</div>
            </div>
            <div class="score-bar-wrap">
                <div class="score-bar" style="width:{fs}%;background:linear-gradient(90deg,{fc}88,{fc})"></div>
            </div>
            <p style="color:#9CA3AF;font-size:0.9rem;line-height:1.7;margin-top:1rem">
                {sc.get('fluency_feedback','')}
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="height:1.5rem"></div>', unsafe_allow_html=True)

    # ── Strengths & Improvements ──
    col1, col2 = st.columns(2)
    
    with col1:
        strengths = sc.get("strengths", [])
        pills = "".join(f'<span class="feedback-good">✓ {s}</span>' for s in strengths)
        st.markdown(f"""
        <div class="card">
            <div class="card-title">✨ Strengths</div>
            <div>{pills}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        improvements = sc.get("improvements", [])
        pills2 = "".join(f'<span class="feedback-improve">↑ {s}</span>' for s in improvements)
        st.markdown(f"""
        <div class="card">
            <div class="card-title">📈 Areas to Improve</div>
            <div>{pills2}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="height:1.5rem"></div>', unsafe_allow_html=True)

    # ── Model Answer ──
    st.markdown(f"""
    <div class="card">
        <div class="card-title">🏆 Model Answer — What a Top Candidate Would Say</div>
        <div class="model-answer">{sc.get('model_answer','')}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="height:1.5rem"></div>', unsafe_allow_html=True)

    # ── Your Transcript ──
    with st.expander("📜 View Your Transcript"):
        st.markdown(f'<div class="transcript-box">{st.session_state.transcript}</div>', unsafe_allow_html=True)

    # ── Restart ──
    st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔁  Try Another Question"):
            with st.spinner("Generating a new question…"):
                q = generate_question(st.session_state.resume_text, st.session_state.api_key)
                st.session_state.question = q
                st.session_state.transcript = ""
                st.session_state.scorecard = None
                st.session_state.stage = "question"
                st.rerun()

    c1, c2 = st.columns(2)
    with c1:
        if st.button("⬅  Back to Record"):
            st.session_state.scorecard = None
            st.session_state.stage = "record"
            st.rerun()
    with c2:
        if st.button("🏠  Start Over"):
            for key in ["stage", "resume_text", "question", "transcript", "scorecard"]:
                st.session_state[key] = "upload" if key == "stage" else (None if key == "scorecard" else "")
            st.rerun()


# ─── FOOTER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:3rem 1rem 2rem;margin-top:3rem;
            border-top:1px solid rgba(42,48,80,0.4)">
    <div style="font-family:'JetBrains Mono',monospace;font-size:0.75rem;
                color:#374151;letter-spacing:0.1em">
        INTERVIEW SENSEI · Built with Gemini 2.5 Flash + Whisper + Streamlit
    </div>
</div>
""", unsafe_allow_html=True)
