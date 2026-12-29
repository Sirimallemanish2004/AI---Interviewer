import os
from html import escape

import streamlit as st


def render_avatar_status(interview_session_id: str):
    enabled = os.getenv("BEYOND_PRESENCE_ENABLED", "false").lower() == "true"
    api_key = os.getenv("BEYOND_PRESENCE_API_KEY", "")
    avatar_id = os.getenv("BEYOND_PRESENCE_AVATAR_ID", "")
    embed_url = os.getenv("BEYOND_PRESENCE_EMBED_URL", "").strip()
    if not enabled or not api_key:
        st.warning("Beyond Presence is unavailable. Text mode remains fully usable.")
        return

    if embed_url:
        st.success("Beyond Presence video session is ready.")
        safe_embed_url = escape(embed_url, quote=True)
        st.markdown(
            f'<a href="{safe_embed_url}" target="_blank" rel="noopener noreferrer" '
            'style="display:block;text-align:center;padding:0.75rem 1rem;'
            'border-radius:0.5rem;background:#5b5bd6;color:white;font-weight:700;'
            'text-decoration:none;">Open Beyond Presence video interview</a>',
            unsafe_allow_html=True,
        )
        st.caption(
            "The video opens in a separate tab. The app does not automatically receive "
            "the video agent's transcript; enter your answer in the interview page."
        )
        st.caption(f"Interview session: {interview_session_id} · Avatar: {avatar_id or 'not configured'}")
        return

    st.error(
        "The Beyond Presence SDK embed is not configured yet. "
        "Create a Managed Agent in Beyond Presence Studio, copy its embed URL, "
        "and set BEYOND_PRESENCE_EMBED_URL in .env."
    )
    st.info("You can continue this interview in Text mode by selecting Text interview.")
