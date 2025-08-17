import streamlit as st
from pathlib import Path
import sys

st.set_page_config(page_title="HR Voice Screener", layout="centered")
st.title("HR Voice Screener")

mode = st.selectbox(
    "Choose a mode:",
    ["— Select —", "Single Upload (quick demo)", "Guided Interview (mic per question)"]
)

if st.button("Open"):
    if mode == "Single Upload (quick demo)":
        # Switch to ui/dashboard.py
        try:
            st.switch_page("ui/dashboard.py")
        except Exception:
            st.info("Couldn't navigate automatically. Please run:\n\nstreamlit run ui\\dashboard.py")
    elif mode == "Guided Interview (mic per question)":
        try:
            st.switch_page("ui/interview.py")
        except Exception:
            st.info("Couldn't navigate automatically. Please run:\n\nstreamlit run ui\\interview.py")
    else:
        st.warning("Please select a mode.")
