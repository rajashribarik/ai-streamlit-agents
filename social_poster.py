# social_poster.py
import streamlit as st
import sqlite3
import datetime
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

# ---------------------- Database Setup ----------------------
conn = sqlite3.connect("social_poster.db", check_same_thread=False)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    platforms TEXT,
    caption TEXT,
    filename TEXT,
    scheduled_for TEXT,
    status TEXT
)
""")
conn.commit()

# ---------------------- Streamlit UI ----------------------
st.title("📢 Social Media Auto-Poster (Streamlit)")

# Upload file
uploaded = st.file_uploader("Upload image/video", type=["jpg","png","mp4","mov","gif"])
caption = st.text_area("Caption / Description")
platforms = st.multiselect("Select platforms", ["YouTube", "Facebook", "Instagram", "LinkedIn"])

# Schedule
scheduled = st.checkbox("Schedule for later")
scheduled_time = None
if scheduled:
    scheduled_date = st.date_input("Date")
    scheduled_time_input = st.time_input("Time", datetime.time(hour=12, minute=0))
    scheduled_time = datetime.datetime.combine(scheduled_date, scheduled_time_input)

# Toggle for real API posting
realtime_toggle = st.checkbox("Perform real API posting (Uncheck to simulate)")

# ---------------------- Helper Functions ----------------------
def post_to_youtube(file_path, title, description):
    # TODO: Implement YouTube Data API v3 upload
    pass

def post_to_facebook_instagram(file_path, caption):
    # TODO: Implement Facebook/Instagram Graph API upload
    pass

def post_to_linkedin(file_path, caption):
    # TODO: Implement LinkedIn API upload
    pass

# ---------------------- Posting Logic ----------------------
if st.button("Post Now / Schedule"):
    if not uploaded:
        st.error("Please upload a media file.")
    elif not platforms:
        st.error("Please select at least one platform.")
    else:
        # Save file locally
        os.makedirs("uploads", exist_ok=True)
        timestamp_str = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        file_path = os.path.join("uploads", f"{timestamp_str}_{uploaded.name}")
        with open(file_path, "wb") as f:
            f.write(uploaded.getbuffer())

        # Preview uploaded media
        if uploaded.type.startswith("image"):
            st.image(uploaded, caption="Preview", use_container_width=True)  # updated
        elif uploaded.type.startswith("video"):
            st.video(uploaded)

        status = "scheduled" if scheduled and scheduled_time else "posted (simulated)"

        # Real API posting
        if realtime_toggle and not scheduled:
            for p in platforms:
                try:
                    if p == "YouTube":
                        post_to_youtube(file_path, caption, caption)
                    elif p in ["Facebook", "Instagram"]:
                        post_to_facebook_instagram(file_path, caption)
                    elif p == "LinkedIn":
                        post_to_linkedin(file_path, caption)
                except Exception as e:
                    st.warning(f"Posting to {p} failed: {e}")
                    status = "error"
            if status != "error":
                status = "posted (real attempt)"

        # Save to DB
        c.execute(
            "INSERT INTO posts (timestamp, platforms, caption, filename, scheduled_for, status) VALUES (?, ?, ?, ?, ?, ?)",
            (
                str(datetime.datetime.now()),
                ",".join(platforms),
                caption,
                uploaded.name,
                str(scheduled_time) if scheduled_time else "",
                status
            )
        )
        conn.commit()

        st.success(f"{'Scheduled' if scheduled and scheduled_time else status.capitalize()} to {', '.join(platforms)}.")

# ---------------------- Posting History ----------------------
st.subheader("Posting History")
rows = c.execute(
    "SELECT id, timestamp, platforms, caption, filename, scheduled_for, status FROM posts ORDER BY id DESC LIMIT 50"
).fetchall()

if rows:
    df = pd.DataFrame(rows, columns=["id", "timestamp", "platforms", "caption", "filename", "scheduled_for", "status"])
    st.dataframe(df)
else:
    st.info("No posts yet.")

# ---------------------- Real API Notes ----------------------
st.markdown("""
### Real API Integration Notes
- **YouTube**: Use Google OAuth + YouTube Data API v3 (`google-auth-oauthlib`, `googleapiclient`)  
- **Facebook/Instagram**: Use Meta Graph API with a long-lived Page/IG token  
- **LinkedIn**: Use OAuth2 to obtain access token and POST to `/ugcPosts` or `/shares`  

> This app currently simulates posting. Implement provider functions with proper OAuth token flows for production.
""")
