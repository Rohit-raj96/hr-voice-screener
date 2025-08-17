import json
import time
from pathlib import Path
import sys

import streamlit as st
from faster_whisper import WhisperModel

# Ensure package imports work
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.postprocess import normalize_text
from app.analysis import analyze_text
from app.decision import decide

# Configurable questions
QUESTIONS = [
    "Please introduce yourself.",
    "What are your top 3 skills?",
    "How many years of total experience do you have?",
    "Where are you currently located? Are you open to relocate?",
    "What is your notice period or earliest joining date?"
]

@st.cache_resource
def get_asr_model(model_size: str):
    # model_size: "tiny" (fast) or "base" (more accurate, slower on CPU)
    return WhisperModel(model_size, device="cpu", compute_type="int8")

def transcribe_clip(path_or_bytes, model):
    # faster-whisper can take a file path; for bytes we write a temp file
    if isinstance(path_or_bytes, (bytes, bytearray)):
        tmp = Path("data") / f"qtemp_{int(time.time()*1000)}.wav"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(path_or_bytes)
        audio_path = str(tmp)
    else:
        audio_path = str(path_or_bytes)
    segments, info = model.transcribe(
        audio_path,
        vad_filter=False,
        language="en",
        task="transcribe",
        beam_size=1,
        temperature=0.0,
        no_speech_threshold=0.1,
        log_prob_threshold=-2.0
    )
    text = " ".join([s.text.strip() for s in segments]).strip()
    return text

def init_state(force_reset=False):
    if force_reset:
        for k in ["q_index", "answers", "finalized"]:
            if k in st.session_state:
                del st.session_state[k]
    if "q_index" not in st.session_state:
        st.session_state.q_index = 0
    if "answers" not in st.session_state:
        st.session_state.answers = []  # list of dict: {q, text, analysis}
    if "finalized" not in st.session_state:
        st.session_state.finalized = False

def handling_score(answers):
    # Simple heuristic: base 2 + skills presence + location mention + tone + length
    txt = " ".join(a["text"] for a in answers if a.get("text"))
    length_bonus = min(5, len(txt) // 250)  # +1 per ~250 chars up to +5
    positive_bonus = 2 if any(a.get("analysis", {}).get("sentiment", {}).get("label") == "POSITIVE" for a in answers) else 0
    # Skills/location hints (lightweight)
    skills_hit = any(
        any(k.get("term", "").lower() in ("python", "sql", "excel", "power bi") for k in a.get("analysis", {}).get("keywords", []))
        for a in answers
    )
    skills_bonus = 2 if skills_hit else 0
    loc_hit = any(
        any(tok in a.get("text", "").lower() for tok in ("gurgaon", "gurugram", "bangalore", "bengaluru", "delhi", "pune", "remote", "rohtak", "mumbai", "noida"))
        for a in answers
    )
    loc_bonus = 1 if loc_hit else 0
    score = 2 + length_bonus + positive_bonus + skills_bonus + loc_bonus
    return max(0, min(10, score))

def missing_info(answers):
    # Light heuristic: detect if years or notice mentioned
    txt = " ".join(a["text"] for a in answers if a.get("text")).lower()
    missing = []
    if not any(tok in txt for tok in ("year", "years", "yr", "yrs")):
        missing.append("total experience (years)")
    if not any(tok in txt for tok in ("notice", "join", "joining", "days", "immediate", "immediately")):
        missing.append("notice period (days)")
    return missing

def save_session_payload(transcript, per_answers, analysis_agg, decision):
    payload = {
        "transcript": transcript,
        "per_answers": per_answers,
        "aggregate": analysis_agg,
        "decision": decision
    }
    outdir = Path("data/outputs")
    outdir.mkdir(parents=True, exist_ok=True)
    fp = outdir / f"session_{int(time.time())}.json"
    data = json.dumps(payload, indent=2, ensure_ascii=False)
    fp.write_bytes(data.encode("utf-8"))  # Force UTF-8 write to avoid Windows cp1252 errors
    return fp

def main():
    st.set_page_config(page_title="HR Voice Screener - Guided Interview", layout="centered")
    st.title("HR Voice Screener — Guided Interview")

    # Choose model size first and load cached model
    model_size = st.selectbox(
        "Choose Whisper model for transcription:",
        ["tiny", "base"],
        index=0,
        help="tiny = faster (demo); base = more accurate (slower on CPU)."
    )
    model = get_asr_model(model_size)

    init_state()

    # Controls header: Reset + helper text
    colA, colB = st.columns(2)
    with colA:
        if st.button("Reset Interview"):
            init_state(force_reset=True)
            st.rerun()
    with colB:
        st.caption("Answer each question using Mic or Upload, then click Submit Answer.")

    # Progress display
    st.progress((st.session_state.q_index) / len(QUESTIONS))
    st.write(f"Question {st.session_state.q_index + 1} of {len(QUESTIONS)}")
    st.subheader(QUESTIONS[st.session_state.q_index])

    # Input options: Mic record or file upload
    mic_audio = st.audio_input("Record your answer (mic)")
    up_file = st.file_uploader("...or upload an audio file", type=["wav", "mp3", "m4a", "webm"])

    if st.button("Submit Answer"):
        if not mic_audio and not up_file:
            st.warning("Please record or upload an audio response.")
            st.stop()

        # Prefer mic if provided
        audio_bytes = None
        if mic_audio:
            audio_bytes = mic_audio.getvalue()
        elif up_file:
            audio_bytes = up_file.read()

        with st.spinner("Transcribing..."):
            raw_text = transcribe_clip(audio_bytes, model)
            text = normalize_text(raw_text)
            a = analyze_text(text)

        st.success("Captured.")
        st.write("Answer (corrected):")
        st.write(text)

        # Store the answer for the current question
        st.session_state.answers.append({
            "q": QUESTIONS[st.session_state.q_index],
            "text": text,
            "analysis": a
        })

        # Next question or finalize
        if st.session_state.q_index < len(QUESTIONS) - 1:
            st.session_state.q_index += 1
            st.rerun()
        else:
            # Finalize only if all answers present
            if len(st.session_state.answers) == len(QUESTIONS):
                st.session_state.finalized = True
                st.rerun()
            else:
                st.warning("Answer remaining questions to finalize the summary.")

    # Show summary only when finalized and all answers exist
    if st.session_state.finalized and len(st.session_state.answers) == len(QUESTIONS):
        st.markdown("---")
        st.subheader("Interview Summary")

        # Build full transcript
        transcript = "\n\n".join([f"Q: {a['q']}\nA: {a['text']}" for a in st.session_state.answers])

        # Aggregate sentiment (simple heuristic)
        sentiments = [a["analysis"]["sentiment"]["label"] for a in st.session_state.answers if a.get("analysis")]
        pos_count = sum(1 for s in sentiments if s == "POSITIVE")
        overall_sentiment = "POSITIVE" if pos_count >= max(1, len(sentiments) // 2) else (sentiments[0] if sentiments else "NEUTRAL")

        # Compute handling score & missing info
        score = handling_score(st.session_state.answers)
        miss = missing_info(st.session_state.answers)

        # Decide using concatenated text; use last answer’s sentiment as representative
        concat_text = " ".join(a["text"] for a in st.session_state.answers)
        last_sent = st.session_state.answers[-1]["analysis"]["sentiment"]
        decision = decide(concat_text, last_sent["label"], last_sent["score"])

        # Enrich decision payload with guided-interview extras
        decision["handling_score"] = score
        decision["missing_info"] = miss

        # Show results
        with st.expander("Full Transcript"):
            st.write(transcript)

        st.write(f"Overall sentiment (heuristic): {overall_sentiment}")
        st.metric("Handling Score", score)

        if miss:
            st.warning("Missing info: " + ", ".join(miss))

        st.subheader("Final Recommendation")
        st.json(decision)
        st.success(decision["recommendation"])
        st.info(decision["closing"])

        # Save & download (file-based)
        payload_file = save_session_payload(
            transcript=transcript,
            per_answers=st.session_state.answers,
            analysis_agg={
                "overall_sentiment": overall_sentiment,
                "handling_score": score,
                "missing_info": miss
            },
            decision=decision
        )
        with open(payload_file, "rb") as f:
            st.download_button(
                "Download results JSON",
                data=f,
                file_name=payload_file.name,
                mime="application/json"
            )

        # Bonus: Inline download (in-memory) as a fallback
        json_str = json.dumps(
            {
                "transcript": transcript,
                "per_answers": st.session_state.answers,
                "aggregate": {
                    "overall_sentiment": overall_sentiment,
                    "handling_score": score,
                    "missing_info": miss
                },
                "decision": decision
            },
            indent=2,
            ensure_ascii=False
        )
        st.download_button(
            "Download results JSON (inline)",
            data=json_str.encode("utf-8"),
            file_name=f"session_{int(time.time())}.json",
            mime="application/json"
        )

    st.markdown("---")
    st.caption("Tip: If transcription is slow, keep the model as 'tiny'. For better accuracy, switch to 'base' (slower on CPU).")

if __name__ == "__main__":
    main()
