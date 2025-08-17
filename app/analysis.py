from transformers import pipeline
from keybert import KeyBERT

# Load once
_sentiment = pipeline("sentiment-analysis")
_kw = KeyBERT()

def analyze_text(text: str) -> dict:
    t = (text or "").strip()
    if not t:
        return {"sentiment": {"label": "NEUTRAL", "score": 0.0}, "keywords": []}
    # Keep it snappy on CPU: limit to 512 chars for sentiment
    sent = _sentiment(t[:512])
    kws = _kw.extract_keywords(
        t,
        keyphrase_ngram_range=(1, 2),
        stop_words="english",
        top_n=8
    )
    return {
"sentiment": sent,
"keywords": [{"term": k, "score": float(s)} for k, s in kws]
}

