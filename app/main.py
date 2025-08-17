from pathlib import Path
from faster_whisper import WhisperModel
from postprocess import normalize_text
from analysis import analyze_text
from decision import decide

audio = r"C:\Users\Admin\Desktop\project\data\samples\candidate_intro.wav"
print("Exists:", Path(audio).exists(), "| Path:", Path(audio))

print("[1] Loading model tiny (CPU int8)...")
model = WhisperModel("tiny", device="cpu", compute_type="int8")

print("[2] Transcribing (no VAD, forced English, greedy)...")
segments, info = model.transcribe(
    audio,
    vad_filter=False,
    language="en",
    task="transcribe",
    beam_size=1,
    temperature=0.0,
)

full = " ".join([s.text.strip() for s in segments]).strip()
text = normalize_text(full)

print("\nTranscript (corrected):")
print(text)

print("\n[3] Analysis...")
analysis = analyze_text(text)
print("Sentiment:", analysis["sentiment"])
print("Keywords:", analysis["keywords"])

print("\n[4] Decision...")
decision = decide(text, analysis["sentiment"]["label"], analysis["sentiment"]["score"])
print(decision)
