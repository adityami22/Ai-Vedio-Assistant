"""Streamlit UI for the AI Video Assistant. Run: streamlit run app.py"""
import html
import os
import tempfile

import streamlit as st

from main import run_pipeline          # your existing pipeline, unchanged
from core.rag_engine import ask_question

st.set_page_config(page_title="AI Video Assistant", page_icon="🎙️", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;600&display=swap');
.stApp {background: radial-gradient(900px 500px at 85% -10%, #3b2a6e 0%, transparent 70%), #16122b;}
.stApp, .stApp p, .stApp li, .stApp label, .stApp button {font-family:'Figtree',sans-serif;}
h1,h2,h3 {font-family:'Bricolage Grotesque',sans-serif !important;}
.hero {padding:1rem 0 1.5rem;}
.hero h1 {font-size:clamp(2.2rem,5vw,3.8rem); line-height:1.05; margin:0; color:#fff;}
.hero p {color:#bdb6dd; font-size:1.1rem; max-width:60ch;}
.wave {display:flex; align-items:center; gap:4px; height:46px; margin-bottom:.8rem;}
.wave i {width:5px; border-radius:5px; background:linear-gradient(#ffc857,#ff6b8b);
         animation:pulse 1.4s ease-in-out infinite alternate;}
@keyframes pulse {from {transform:scaleY(.35)} to {transform:scaleY(1)}}
@media (prefers-reduced-motion:reduce) {.wave i {animation:none}}
.stButton button {border-radius:999px; font-weight:600; padding:.55rem 1.4rem;}
.stButton button[kind="primary"] {background:linear-gradient(90deg,#ffc857,#ff6b8b); color:#16122b; border:0;}
.stTabs [data-baseweb="tab"] {font-size:1.02rem; padding:.6rem 1rem;}
section[data-testid="stSidebar"] {background:#1d1838; border-right:1px solid #342c5c;}
.title-card {border-left:6px solid #ffc857; background:#221c42; border-radius:0 18px 18px 0;
             padding:1.1rem 1.4rem; margin:.5rem 0 1rem;}
.title-card h2 {margin:0; padding:0; color:#fff;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

st.session_state.setdefault("result", None)
st.session_state.setdefault("chat", [])


def show(value):
    """Render a pipeline output, whether it is text or a list."""
    if isinstance(value, (list, tuple)):
        value = "\n".join(f"- {item}" for item in value)
    st.markdown(str(value) if value else "Nothing found in this recording.")


# ---------- Sidebar: inputs ----------
with st.sidebar:
    st.header("Add your video")
    mode = st.radio("Source", ["YouTube URL", "Upload file", "Local file path"])
    url_or_path, upload = "", None
    if mode == "Upload file":
        upload = st.file_uploader("Audio or video file",
                                  type=["mp3", "wav", "m4a", "mp4", "mkv", "mov", "webm"])
    elif mode == "YouTube URL":
        url_or_path = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...")
    else:
        url_or_path = st.text_input("File path", placeholder="C:/videos/meeting.mp4")
    language = st.selectbox("Language", ["english", "hinglish"])
    start = st.button("Analyze video", type="primary", use_container_width=True)

# ---------- Header ----------
bars = "".join(
    f'<i style="height:{14 + (n * 17) % 32}px;animation-delay:{(n % 7) * .17}s"></i>'
    for n in range(36)
)
st.markdown(
    f'<div class="hero"><div class="wave">{bars}</div><h1>AI Video Assistant</h1>'
    '<p>Turn a video or meeting into a summary, action items and decisions, '
    'then ask it anything.</p></div>',
    unsafe_allow_html=True,
)

# ---------- Run pipeline ----------
if start:
    source, temp_path = url_or_path.strip(), None
    if upload is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(upload.name)[1]) as f:
            f.write(upload.getbuffer())
            source = temp_path = f.name

    if not source:
        st.warning("Add a YouTube URL, file or path in the sidebar first.")
    else:
        st.session_state.result, st.session_state.chat = None, []
        try:
            with st.spinner("Transcribing and analyzing. Long videos can take several minutes."):
                st.session_state.result = run_pipeline(source, language)
        except Exception as error:
            st.error("The video could not be processed. Check the source and your API keys.")
            st.exception(error)
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

# ---------- Results ----------
result = st.session_state.result
if result is None:
    st.info("Add a video in the sidebar and select **Analyze video** to begin.")
    st.stop()

st.markdown(f'<div class="title-card"><h2>{html.escape(str(result["title"]))}</h2></div>',
            unsafe_allow_html=True)

tabs = st.tabs(["📋 Summary", "✅ Action items", "🔑 Key decisions",
                "❓ Open questions", "📝 Transcript", "💬 Chat"])

for tab, key in zip(tabs[:4], ["summary", "action_items", "key_decisions", "open_questions"]):
    with tab, st.container(border=True):
        show(result[key])

with tabs[4]:
    st.text_area("Full transcript", result["transcript"], height=420)

with tabs[5]:
    box = st.container(height=420, border=True)
    question = st.chat_input("Ask about your meeting")
    with box:
        if not st.session_state.chat and not question:
            st.caption("Try: What was agreed, and who is doing what?")
        for role, text in st.session_state.chat:
            st.chat_message(role).markdown(text)
        if question and question.strip():
            question = question.strip()
            st.chat_message("user").markdown(question)
            with st.chat_message("assistant"):
                try:
                    with st.spinner("Thinking..."):
                        answer = ask_question(result["rag_chain"], question)
                    st.markdown(str(answer))
                    st.session_state.chat += [("user", question), ("assistant", str(answer))]
                except Exception as error:
                    st.error(f"Could not answer: {error}")