HR Voice Screener (Fresher-Friendly)
Author: Rohit Garg

A simple Streamlit app to speed up HR screening. It asks 5 common questions, transcribes answers, analyzes sentiment/keywords, and gives a final recommendation. Results can be downloaded as JSON.

1) What’s included
Guided Interview

5 questions → record/upload → transcribe → analyze → decision.

Download results as JSON.

Single Upload (audio only)

Upload one audio file → transcribe → analyze → decision.

Tip: Use tiny model and WAV for fastest results.

2) Quick start
Create and activate a virtual environment

Windows

python -m venv venv

venv\Scripts\activate

Mac/Linux

python3 -m venv venv

source venv/bin/activate

Install dependencies

pip install -r requirements.txt

Run the app

streamlit run app.py

First run tip: Model download/load can take 1–2 minutes on CPU. Select “tiny” model for quick demos.

3) How to use
Guided Interview (recommended)

Open from sidebar → click Reset Interview.

Answer all 5 questions (short answers OK).

See Interview Summary and Final Recommendation.

Click “Download results JSON (inline)” to save results.

Single Upload (optional)

Choose model (tiny/base).

Upload WAV/MP3/M4A/WEBM.

Click Process to see transcript, analysis, decision.

4) Output (sample provided)
Sample JSON: data/outputs/sample_session.json

JSON contains:

transcript: full interview text.

per_answers: each answer with sentiment and keywords.

aggregate: overall_sentiment, handling_score, missing_info.

decision: recommendation, closing, meets flags (skills/experience/notice/location), extracted details.

5) Project structure
app.py

app/

analysis.py (sentiment + keywords via transformers + KeyBERT)

decision.py (simple, configurable rules)

postprocess.py (normalize common mis-hearings)

pages/

Guided Interview.py (main flow + JSON download)

Single Upload.py (audio-only demo)

data/outputs/

sample_session.json (example run)

.env.example (optional config)

requirements.txt

README.md

6) Configuration (optional)
Environment variables (can be set via .env):

REQUIRED_SKILLS=python,sql,excel

MIN_EXPERIENCE_YEARS=1

LOCATION_ALLOWED=gurgaon,rohtak,remote

MAX_NOTICE_DAYS=45

7) How the decision works (simple rules)
Extracts from transcript:

skills mentioned (hits)

experience years (e.g., “2 years”)

notice period days (e.g., “15 days”)

allowed location (e.g., “Gurgaon/Remote”)

Checks:

skills match (allow 1 skill miss), experience ≥ min, notice ≤ max, location allowed

sentiment not strongly negative

Outputs:

recommendation: “Advance” or “Escalate to HR”

closing message + meets flags

8) Troubleshooting
“Process” feels stuck (Single Upload)

First run may take 1–2 minutes while the model loads.

Prefer small WAV files and the “tiny” model.

No download button in Guided Interview

Make sure all 5 questions are answered; summary appears at the end with two download buttons.

Package install is slow

requirements.txt may include the full environment; it’s OK for submission.

9) For reviewers
Main flow: Guided Interview → Summary → Download JSON.

Sample artifact: data/outputs/sample_session.json.

Runs entirely on CPU; tiny model recommended for speed.

10) Repository
Push this project to GitHub and share the link.

Suggested extras (optional):

docs/screenshots/summary.png and download.png

LICENSE (MIT)

.gitignore excluding venv, pycache, etc.