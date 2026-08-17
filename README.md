# 🥋 Interview Sensei — Setup Guide

A premium AI-powered mock interviewer. Upload your resume → face a hard technical question → record your answer → get graded.

---

## ⚡ Quick Start

### 1. Prerequisites

**Python 3.9–3.11** (Whisper works best here)

**ffmpeg** (required by Whisper for audio decoding):
```bash
# macOS
brew install ffmpeg

# Ubuntu / WSL
sudo apt update && sudo apt install ffmpeg -y

# Windows (via Chocolatey)
choco install ffmpeg
```

---

### 2. Install Dependencies

```bash
# Clone / navigate to project folder
cd interview_sensei

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate       # macOS/Linux
# venv\Scripts\activate        # Windows

# Install all packages
pip install -r requirements.txt
```

> ⏱ First run downloads the Whisper `base` model (~145 MB). Subsequent runs are instant.

---

### 3. Get Your Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Create an API key under **API Keys**
3. You'll paste it into the app's UI (it's never saved to disk)

---

### 4. Run the App

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## 🗺 App Flow

```
[ Upload Resume PDF ]
        ↓
[ Claude analyzes resume → generates 1 hard technical question ]
        ↓
[ Read question → click Record → answer out loud ]
        ↓
[ Whisper transcribes locally on your machine ]
        ↓
[ Claude grades: Technical Accuracy + English Fluency ]
        ↓
[ Scorecard: Grades / Scores / Strengths / Areas to Improve / Model Answer ]
```

---

## 🛠 Architecture

| Layer | Technology |
|---|---|
| Frontend | Streamlit (custom dark-theme CSS) |
| AI / LLM | Anthropic Claude claude-sonnet-4-5 |
| Speech-to-Text | OpenAI Whisper (base model, runs locally) |
| Audio Capture | sounddevice + scipy |
| PDF Parsing | pypdf |

---

## 🐛 Troubleshooting

| Issue | Fix |
|---|---|
| `No module named 'whisper'` | `pip install openai-whisper` |
| `PortAudio not found` | `brew install portaudio` (macOS) or `sudo apt install portaudio19-dev` |
| `ffmpeg not found` | See prerequisites above |
| `PDF text empty` | Ensure PDF is not scanned/image-only |
| Microphone not detected | Check system permissions for microphone access |

---

## 📁 File Structure

```
interview_sensei/
├── app.py              # Complete Streamlit application (single file)
├── requirements.txt    # All dependencies
└── README.md           # This file
```
