import streamlit as st
import sqlite3
from gtts import gTTS
import tempfile
import datetime
import random
import os

# --- DB setup ---
conn = sqlite3.connect("voice_agent.db", check_same_thread=False)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    user_text TEXT,
    ai_text TEXT,
    rating INTEGER,
    feedback TEXT
)
""")
conn.commit()

st.title("🎙️ Voice Conversational Agent (Simulated)")

# Simple FAQ dict
faq = {
    "timings": "Our support is available 9 AM – 6 PM, Monday to Friday.",
    "return policy": "You can return products within 30 days of purchase.",
    "contact": "You can contact us at support@example.com."
}

mode = st.radio("Mode", ["Text chat", "Upload audio (simulated)"])

def get_simulated_reply(user_text):
    text = user_text.lower()
    for k, v in faq.items():
        if k in text:
            return v
    # fallback random response
    return random.choice(list(faq.values()))

# ---------------------- Text Chat ----------------------
if mode == "Text chat":
    with st.form("chat_form"):
        user_input = st.text_area("Type your message")
        rating = st.slider("Rate this response (1-5)", 1, 5, 4)
        feedback = st.text_area("Optional feedback")
        submitted = st.form_submit_button("Send & Save Feedback")

    if submitted and user_input.strip():
        reply = get_simulated_reply(user_input)
        st.markdown("**AI:**")
        st.write(reply)

        # TTS
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tts = gTTS(reply)
            tts.save(tmp.name)
            st.audio(tmp.name)

        # Save to DB
        c.execute(
            "INSERT INTO conversations (timestamp, user_text, ai_text, rating, feedback) VALUES (?, ?, ?, ?, ?)",
            (str(datetime.datetime.now()), user_input, reply, rating, feedback)
        )
        conn.commit()
        st.success("Response and feedback saved!")

# ---------------------- Audio Upload ----------------------
elif mode == "Upload audio (simulated)":
    st.info("Audio transcription is simulated here.")
    uploaded = st.file_uploader("Upload audio file", type=["mp3", "wav"])
    if uploaded is not None:
        user_input = "(Simulated transcription)"
        st.write(f"**Transcribed text:** {user_input}")
        reply = get_simulated_reply(user_input)
        st.markdown("**AI reply:**")
        st.write(reply)

        # TTS
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tts = gTTS(reply)
            tts.save(tmp.name)
            st.audio(tmp.name)

        # Save to DB with no rating/feedback
        c.execute(
            "INSERT INTO conversations (timestamp, user_text, ai_text) VALUES (?, ?, ?)",
            (str(datetime.datetime.now()), user_input, reply)
        )
        conn.commit()
        st.success("Simulated audio conversation saved!")

# ---------------------- Conversation History ----------------------
st.subheader("Conversation History (Last 20)")
rows = c.execute("SELECT timestamp, user_text, ai_text, rating, feedback FROM conversations ORDER BY id DESC LIMIT 20").fetchall()
if rows:
    for ts, user, ai, rate, fb in reversed(rows):
        st.markdown(f"**{ts}**")
        st.markdown(f"**User:** {user}")
        st.markdown(f"**AI:** {ai}")
        if rate:
            st.markdown(f"**Rating:** {rate}, **Feedback:** {fb}")
        st.markdown("---")
else:
    st.write("No conversations yet.")
