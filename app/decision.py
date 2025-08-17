import os
import re

REQUIRED_SKILLS = [s.strip().lower() for s in os.getenv("REQUIRED_SKILLS", "python,sql,excel").split(",")]
MIN_EXP = float(os.getenv("MIN_EXPERIENCE_YEARS", "1"))
ALLOWED_LOC = [s.strip().lower() for s in os.getenv("LOCATION_ALLOWED", "gurgaon,rohtak,remote").split(",")]
MAX_NOTICE = int(os.getenv("MAX_NOTICE_DAYS", "45"))

def extract_experience_years(text: str):
    m = re.search(r"(\d+(?:.\d+)?)\s*(?:year|years|yr|yrs)", (text or "").lower())
    return float(m.group(1)) if m else None

def extract_notice_days(text: str):
# Accept “notice 30 days” or “join within 15 days”
    m = re.search(r"(?:notice|join|available).?(\d{1,3})\s(?:day|days)", (text or "").lower())  
    return int(m.group(1)) if m else None

def extract_location(text: str):
    tl = (text or "").lower()
    for loc in ALLOWED_LOC:
        if loc and loc in tl:
            return loc
    return None

def skill_hits(text: str):
    tl = (text or "").lower()
    return [sk for sk in REQUIRED_SKILLS if sk and sk in tl]

def decide(transcript: str, sentiment_label: str, sentiment_score: float):
    transcript = transcript or ""
    sentiment_label = (sentiment_label or "").upper()
    try:
        sentiment_score = float(sentiment_score or 0.0)
    except Exception:
        sentiment_score = 0.0
