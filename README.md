# 🛡️ PhishGuard AI — AI-Powered Phishing Detection Assistant

A cybersecurity awareness tool that uses the **Groq API (LLaMA 3)** to analyze emails and messages for phishing indicators. Built with Python and Streamlit.

🔗 **Live App:** [phishing-detector.streamlit.app](https://phishing-detector.streamlit.app)

---

## Features

- 🔍 AI-powered analysis using LLaMA 3.3 (via Groq API)
- 🚨 Three-tier verdict: **Phishing / Suspicious / Safe**
- 📊 Risk score (1–10) with visual progress bar
- 🔁 Fallback keyword analysis when AI is unavailable
- 📋 Analysis history in the sidebar
- 📚 Educational "Learn to Spot Phishing" tab

---

## Tech Stack

- **Python** — core language
- **Streamlit** — web interface
- **Groq API** — AI inference (LLaMA 3.3 70B model)
- **python-dotenv** — environment variable management

---

## Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/joymunyivaa/phishing-detector.git
cd phishing-detector
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a free Groq API key
Sign up at [console.groq.com](https://console.groq.com) — no credit card needed.

### 4. Create a `.env` file
```
GROQ_API_KEY=gsk_your_key_here
```

### 5. Run the app
```bash
streamlit run phishing_detector.py
```

---

## Project Structure

```
phishing-detector/
├── phishing_detector.py   # Main application
├── requirements.txt       # Dependencies
├── .env                   # API key (never commit this)
├── .gitignore             # Excludes .env from Git
└── README.md
```

---

## Requirements

```
streamlit
groq
python-dotenv
```

---

## How It Works

1. User pastes an email or message into the text area
2. The app sends it to the Groq API with a structured cybersecurity prompt
3. LLaMA 3 analyzes it for phishing indicators
4. The app parses and displays the verdict, risk score, reasons, and advice
5. If the API is unavailable, a weighted keyword fallback runs instead

---

## Security Note

Never hardcode your API key in your code. Always use a `.env` file and make sure `.env` is listed in `.gitignore`.

---

Built for the Moringa School AI Capstone Project · 2026
