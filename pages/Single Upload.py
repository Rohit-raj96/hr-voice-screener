import io
import time
from pathlib import Path

import streamlit as st
from faster_whisper import WhisperModel

from app.postprocess import normalize_text
from app.analysis import analyze_text
from app.decision import decide

st.set_page_config(page_title="HR Voice Screener - Single Upload", layout="centered")
st.title("HR Voice Screener — Single Upload (audio only)")

@st.cache_resource
def get_asr_model(model_size: str):
    return WhisperModel(model_size, device="cpu", compute_type="int8")
def transcribe_clip(audio_bytes: bytes, model):
# Always write bytes to WAV temp so backends are consistent
 tmp = Path("data") / f"single_{int(time.time()*1000)}.wav"
 tmp.parent.mkdir(parents=True, exist_ok=True)
 tmp.write_bytes(audio_bytes)
 audio_path = str(tmp)

model_size = st.selectbox(
"Whisper model",
["tiny", "base"],
index=0,
help="tiny = faster; base = more accurate (slower on CPU)"
)
model = get_asr_model(model_size)

up_file = st.file_uploader("Audio file", type=["wav", "mp3", "m4a", "webm"])

if st.button("Process"):
    st.write("Processing started…")

