import os
import streamlit as st
from groq import Groq
from datetime import datetime
from dotenv import load_dotenv

# ── Environment ────────────────────────────────────────────────────────────────
load_dotenv()
# ✅ Fix
API_KEY = os.getenv("GROQ_API_KEY", "")
client = Groq(api_key=API_KEY) if API_KEY else None

# ── Constants ──────────────────────────────────────────────────────────────────
MAX_INPUT_LENGTH = 3000

PHISHING_KEYWORDS = {
    "click here": 3,
    "verify your account": 3,
    "confirm your password": 3,
    "suspended": 2,
    "urgent": 2,
    "act now": 2,
    "limited time": 1,
    "winner": 1,
    "claim your prize": 2,
    "update your information": 2,
    "unusual activity": 2,
    "dear customer": 1,
    "reset your password": 2,
    "bank account": 2,
    "social security": 3,
    "credit card": 2,
    "free gift": 1,
    "you have been selected": 2,
}

EXAMPLE_PHISHING = (
    "URGENT: Your PayPal account has been suspended due to unusual activity. "
    "Click here immediately to verify your account and avoid permanent closure: "
    "http://paypa1-secure-login.com. Confirm your password and credit card details within 24 hours."
)

EXAMPLE_SAFE = (
    "Hey! Hope you're doing well. Just wanted to check — are we still on for lunch tomorrow? "
    "I was thinking the Italian place near the office. Let me know!"
)

SYSTEM_PROMPT = """You are an expert cybersecurity analyst specializing in email and message phishing detection.
Your job is to carefully analyze messages for phishing indicators and educate users about online safety.
Be precise, structured, and educational. Always explain your reasoning clearly so users learn to spot threats themselves."""

ANALYSIS_PROMPT = """Analyze the following message for phishing indicators.

Message:
\"\"\"
{message}
\"\"\"

Respond ONLY in this exact format (keep each section label exactly as shown):

VERDICT: [Phishing / Suspicious / Safe]
CONFIDENCE: [Low / Medium / High]
RISK_SCORE: [integer from 1 to 10]

REASONS:
- [reason 1]
- [reason 2]
- [reason 3]

INDICATORS:
- [specific red flag or positive signal found in the message]
- [another indicator]

ADVICE:
- [concrete action the user should take]
- [another action]

EXPLANATION:
[2–3 sentence plain-English summary of your overall assessment]
"""

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PhishGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #0a0e1a 0%, #0d1526 50%, #0a0e1a 100%);
    }

    h1, h2, h3, .stSubheader {
        font-family: 'Space Mono', monospace !important;
    }

    .hero-title {
        font-family: 'Space Mono', monospace;
        font-size: 2.2rem;
        font-weight: 700;
        color: #e2f0ff;
        letter-spacing: -0.5px;
        margin-bottom: 0.2rem;
    }

    .hero-sub {
        color: #6b8cae;
        font-size: 0.95rem;
        font-weight: 400;
        margin-bottom: 1.5rem;
    }

    /* Verdict cards */
    .verdict-phishing {
        background: linear-gradient(135deg, #2d0b0b, #1a0505);
        border: 1px solid #7f1d1d;
        border-left: 4px solid #ef4444;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin: 0.5rem 0;
    }

    .verdict-suspicious {
        background: linear-gradient(135deg, #2d1f0b, #1a1205);
        border: 1px solid #7f4a1d;
        border-left: 4px solid #f59e0b;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin: 0.5rem 0;
    }

    .verdict-safe {
        background: linear-gradient(135deg, #0b2d1a, #051a0d);
        border: 1px solid #1d7f4a;
        border-left: 4px solid #10b981;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin: 0.5rem 0;
    }

    .verdict-label {
        font-family: 'Space Mono', monospace;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .verdict-label-phishing { color: #ef4444; }
    .verdict-label-suspicious { color: #f59e0b; }
    .verdict-label-safe { color: #10b981; }

    /* History items */
    .history-item {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 8px;
        padding: 0.7rem 1rem;
        margin-bottom: 0.5rem;
        font-size: 0.82rem;
    }

    .badge-phishing {
        background: #7f1d1d;
        color: #fca5a5;
        padding: 2px 8px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
    }

    .badge-suspicious {
        background: #78350f;
        color: #fcd34d;
        padding: 2px 8px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
    }

    .badge-safe {
        background: #064e3b;
        color: #6ee7b7;
        padding: 2px 8px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
    }

    .tip-box {
        background: rgba(59, 130, 246, 0.08);
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-top: 1rem;
        font-size: 0.88rem;
        color: #93c5fd;
    }

    /* Text area */
    .stTextArea textarea {
        background: #0d1526 !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        color: #e2f0ff !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.9rem !important;
        border-radius: 10px !important;
    }

    .stTextArea textarea:focus {
        border-color: rgba(59, 130, 246, 0.5) !important;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1) !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-size: 0.88rem !important;
        transition: all 0.2s ease !important;
    }

    /* Divider */
    hr { border-color: rgba(255,255,255,0.08) !important; }

    /* Spinner */
    .stSpinner > div { border-top-color: #3b82f6 !important; }

    /* Metric */
    [data-testid="metric-container"] {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 10px !important;
        padding: 0.8rem !important;
    }
</style>
""", unsafe_allow_html=True)


# ── Helpers ────────────────────────────────────────────────────────────────────

def fallback_score(message: str) -> int:
    """Weighted keyword scoring for offline fallback."""
    text = message.lower()
    return min(10, sum(score for kw, score in PHISHING_KEYWORDS.items() if kw in text))


def parse_field(result: str, field: str, default: str = "Unknown") -> str:
    """Extract a single-line field value from the structured response."""
    for line in result.splitlines():
        if line.strip().upper().startswith(field.upper() + ":"):
            return line.split(":", 1)[-1].strip()
    return default


def parse_risk_score(result: str) -> int:
    raw = parse_field(result, "RISK_SCORE", "5")
    try:
        return max(1, min(10, int(raw)))
    except ValueError:
        return 5


def analyze_with_ai(message: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=800,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": ANALYSIS_PROMPT.format(message=message)},
        ],
    )
    return response.choices[0].message.content


def analyze_with_fallback(message: str) -> str:
    score = fallback_score(message)
    if score >= 5:
        verdict, confidence = "Phishing", "Medium"
        reasons = (
            "- Contains urgency or pressure language\n"
            "- May request sensitive information\n"
            "- Detected known phishing keywords"
        )
        indicators = "- High-risk keyword pattern detected"
        advice = "- Do not click any links\n- Verify the sender through official channels"
        explanation = (
            "This message contains several patterns commonly associated with phishing attacks. "
            "Treat it with caution and do not interact with any links or attachments."
        )
    elif score >= 2:
        verdict, confidence = "Suspicious", "Low"
        reasons = (
            "- Contains some potentially risky language\n"
            "- Could not confirm sender legitimacy\n"
            "- Automated analysis is unavailable"
        )
        indicators = "- Mild keyword signals detected"
        advice = "- Proceed with caution\n- Verify the sender if unsure"
        explanation = (
            "This message has a few minor signals that warrant caution, "
            "but no strong phishing indicators were found. Stay alert."
        )
    else:
        verdict, confidence = "Safe", "Low"
        reasons = (
            "- No strong phishing indicators detected\n"
            "- Message appears conversational\n"
            "- No suspicious keywords found"
        )
        indicators = "- No high-risk keywords found"
        advice = "- Continue to be cautious with personal information\n- Trust your instincts"
        explanation = (
            "No clear phishing indicators were found in this message. "
            "Always remain cautious when sharing personal information."
        )

    risk_score = score if score > 0 else 1

    return (
        f"VERDICT: {verdict}\n"
        f"CONFIDENCE: {confidence}\n"
        f"RISK_SCORE: {risk_score}\n\n"
        f"REASONS:\n{reasons}\n\n"
        f"INDICATORS:\n{indicators}\n\n"
        f"ADVICE:\n{advice}\n\n"
        f"EXPLANATION:\n{explanation}\n\n"
        f"⚠️ *Note: AI analysis unavailable — this is a basic keyword scan.*"
    )


def analyze_message(message: str) -> str:
    if client and API_KEY:
        try:
            return analyze_with_ai(message)
        except Exception as e:
            st.warning(f"AI service unavailable ({type(e).__name__}). Falling back to keyword analysis.")
    return analyze_with_fallback(message)


def verdict_card(verdict: str, confidence: str, risk_score: int) -> None:
    icons = {"Phishing": "🚨", "Suspicious": "⚠️", "Safe": "✅"}
    css_cls = {"Phishing": "phishing", "Suspicious": "suspicious", "Safe": "safe"}
    icon = icons.get(verdict, "🔍")
    cls = css_cls.get(verdict, "safe")

    st.markdown(f"""
    <div class="verdict-{cls}">
        <div class="verdict-label verdict-label-{cls}">{icon} {verdict}</div>
        <div style="color: #94a3b8; font-size: 0.85rem; margin-top: 4px;">
            Confidence: <strong style="color:#e2f0ff">{confidence}</strong>
            &nbsp;|&nbsp; Risk Score: <strong style="color:#e2f0ff">{risk_score}/10</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)


def history_badge(verdict: str) -> str:
    cls = {"Phishing": "phishing", "Suspicious": "suspicious", "Safe": "safe"}.get(verdict, "safe")
    return f'<span class="badge-{cls}">{verdict}</span>'


def add_to_history(message: str, verdict: str, risk_score: int) -> None:
    if "history" not in st.session_state:
        st.session_state.history = []
    st.session_state.history.insert(0, {
        "preview": message[:60].strip() + ("..." if len(message) > 60 else ""),
        "verdict": verdict,
        "risk_score": risk_score,
        "time": datetime.now().strftime("%H:%M:%S"),
    })
    # Keep last 10 only
    st.session_state.history = st.session_state.history[:10]


# ── Session State Init ─────────────────────────────────────────────────────────
for key, default in [
    ("user_input", ""),
    ("history", []),
    ("last_result", None),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛡️ PhishGuard AI")
    st.caption("Cybersecurity awareness tool")
    st.markdown("---")

    # API status
    if client and API_KEY:
        st.success("🟢 AI Engine: Online", icon=None)
    else:
        st.warning("🟡 AI Engine: Offline (keyword mode)")

    st.markdown("---")

    # Analysis history
    st.markdown("#### 📋 Recent Analyses")
    if st.session_state.history:
        for item in st.session_state.history:
            st.markdown(f"""
            <div class="history-item">
                {history_badge(item['verdict'])} &nbsp;
                <span style="color:#94a3b8; font-size:0.78rem">{item['time']}</span><br>
                <span style="color:#cbd5e1; font-size:0.82rem; margin-top:4px; display:block">
                    {item['preview']}
                </span>
            </div>
            """, unsafe_allow_html=True)

        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.rerun()
    else:
        st.caption("No analyses yet. Paste a message to get started.")

    st.markdown("---")

    # Phishing tips
    st.markdown("#### 💡 Quick Tips")
    tips = [
        "🔗 Hover over links before clicking",
        "📧 Check the sender's real email domain",
        "🚨 Urgency is a common manipulation tactic",
        "🔐 Legit companies never ask for passwords",
        "📎 Be wary of unexpected attachments",
    ]
    for tip in tips:
        st.markdown(f"<div style='font-size:0.83rem; color:#94a3b8; margin-bottom:0.4rem'>{tip}</div>",
                    unsafe_allow_html=True)


# ── Main Content ───────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">🛡️ PhishGuard AI</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">AI-powered phishing detection · Stay safe, stay informed</div>',
            unsafe_allow_html=True)

tab_analyze, tab_learn = st.tabs(["🔍 Analyze Message", "📚 Learn to Spot Phishing"])

# ── Tab 1: Analyze ─────────────────────────────────────────────────────────────
with tab_analyze:
    col_ex1, col_ex2, col_clear = st.columns([1, 1, 1])

    with col_ex1:
        if st.button("🔴 Load Phishing Example", use_container_width=True):
            st.session_state.user_input = EXAMPLE_PHISHING
            st.session_state.last_result = None
            st.rerun()

    with col_ex2:
        if st.button("🟢 Load Safe Example", use_container_width=True):
            st.session_state.user_input = EXAMPLE_SAFE
            st.session_state.last_result = None
            st.rerun()

    with col_clear:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.user_input = ""
            st.session_state.last_result = None
            st.rerun()

    user_input = st.text_area(
        "Paste an email or message below:",
        value=st.session_state.user_input,
        height=180,
        placeholder="e.g. 'Your account has been suspended. Click here to verify...'",
        max_chars=MAX_INPUT_LENGTH,
    )

    char_count = len(user_input)
    st.caption(f"{char_count} / {MAX_INPUT_LENGTH} characters")

    analyze_btn = st.button("🔍 Analyze Message", type="primary", use_container_width=True)

    if analyze_btn:
        if not user_input.strip():
            st.warning("Please paste a message to analyze.")
        else:
            st.session_state.user_input = user_input
            with st.spinner("Scanning for phishing indicators..."):
                result = analyze_message(user_input)
                st.session_state.last_result = result

                verdict = parse_field(result, "VERDICT", "Unknown")
                confidence = parse_field(result, "CONFIDENCE", "Unknown")
                risk_score = parse_risk_score(result)
                add_to_history(user_input, verdict, risk_score)

    # Display result
    if st.session_state.last_result:
        result = st.session_state.last_result
        verdict = parse_field(result, "VERDICT", "Unknown")
        confidence = parse_field(result, "CONFIDENCE", "Unknown")
        risk_score = parse_risk_score(result)

        st.markdown("---")
        st.markdown("#### 🔎 Analysis Result")

        verdict_card(verdict, confidence, risk_score)

        # Risk score bar
        bar_color = {"Phishing": "#ef4444", "Suspicious": "#f59e0b", "Safe": "#10b981"}.get(verdict, "#6b7280")
        st.markdown(f"""
        <div style="margin: 0.8rem 0 0.3rem; font-size:0.82rem; color:#6b8cae">Risk Score</div>
        <div style="background: rgba(255,255,255,0.07); border-radius: 6px; height: 8px; overflow: hidden;">
            <div style="background: {bar_color}; width: {risk_score * 10}%; height: 100%;
                        border-radius: 6px; transition: width 0.5s ease;"></div>
        </div>
        <div style="font-size:0.8rem; color:#94a3b8; margin-top:4px">{risk_score}/10</div>
        """, unsafe_allow_html=True)

        st.markdown("")

        # Detailed breakdown
        with st.expander("📄 Full Analysis Breakdown", expanded=True):
            sections = {
                "🔎 Reasons": "REASONS",
                "🚩 Indicators": "INDICATORS",
                "✅ Advice": "ADVICE",
                "💬 Explanation": "EXPLANATION",
            }

            for label, field in sections.items():
                # Extract section content (between this field and the next)
                lines = result.splitlines()
                capturing = False
                section_lines = []
                for line in lines:
                    if line.strip().upper().startswith(field.upper() + ":"):
                        capturing = True
                        remainder = line.split(":", 1)[-1].strip()
                        if remainder:
                            section_lines.append(remainder)
                        continue
                    if capturing:
                        # Stop at the next all-caps field
                        if line.strip() and line.strip().split(":")[0].upper() == line.strip().split(":")[0] \
                                and ":" in line and not line.startswith("-"):
                            break
                        section_lines.append(line)

                content = "\n".join(section_lines).strip()
                if content:
                    st.markdown(f"**{label}**")
                    st.markdown(content)
                    st.markdown("")

        # Fallback note if present
        if "keyword scan" in result.lower():
            st.markdown("""
            <div class="tip-box">
                ℹ️ This result used <strong>keyword-based analysis</strong> (AI engine offline).
                For more accurate results, configure your OpenAI API key in a <code>.env</code> file.
            </div>
            """, unsafe_allow_html=True)


# ── Tab 2: Learn ───────────────────────────────────────────────────────────────
with tab_learn:
    st.markdown("#### 📚 How to Spot Phishing Attacks")
    st.markdown("")

    indicators = [
        ("🚨", "Urgency & Pressure", "Phrases like 'Act now!', 'Your account will be deleted in 24 hours' — attackers create panic to bypass your critical thinking."),
        ("🔗", "Suspicious Links", "Links that look almost right but aren't, e.g. paypa1.com, apple-support-login.net. Always hover before clicking."),
        ("📧", "Spoofed Senders", "The display name may say 'PayPal' but the actual email is support@paypa1-billing.ru."),
        ("🔐", "Requests for Credentials", "Legitimate services will never ask for your password, PIN, or full card number via email or SMS."),
        ("📎", "Unexpected Attachments", "Malicious files often pose as invoices, delivery notices, or tax documents."),
        ("✍️", "Grammar & Spelling Errors", "Professional organizations rarely send poorly written messages. Errors are often a red flag."),
        ("🎁", "Too-Good-To-Be-True Offers", "Prize winnings, free gifts, or large sums of money from unknown sources are classic bait."),
    ]

    for icon, title, desc in indicators:
        with st.container():
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
                        border-radius: 10px; padding: 1rem 1.2rem; margin-bottom: 0.7rem;">
                <div style="font-size: 1rem; font-weight: 600; color: #e2f0ff; margin-bottom: 0.3rem;">
                    {icon} {title}
                </div>
                <div style="font-size: 0.87rem; color: #94a3b8; line-height: 1.5">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### 🔐 What To Do If You Suspect Phishing")
    steps = [
        "**Do not click** any links or download attachments.",
        "**Do not reply** to the message or call numbers provided in it.",
        "**Report it** to your email provider (use 'Report Phishing' button).",
        "**Verify independently** — go directly to the company's official website.",
        "**Change your passwords** if you accidentally interacted with the message.",
        "**Enable two-factor authentication (2FA)** on all important accounts.",
    ]
    for i, step in enumerate(steps, 1):
        st.markdown(f"**{i}.** {step}")

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#4a6080; font-size:0.8rem'>"
    "🛡️ PhishGuard AI · Built for cybersecurity awareness · "
    "Always verify suspicious messages before taking action."
    "</div>",
    unsafe_allow_html=True,
)
