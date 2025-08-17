import re

GLOSSARY = {
"jepagwongar": "JaiBhagwan",
"jigana": "Julana",
"guragaw": "Gurgaon",
"gurugram": "Gurgaon",
"rothuk": "Rohtak",
"mdu": "MDU",
"xlvba": "Excel VBA",
"skywil": "SQL",
"skywill": "SQL",
"skwil": "SQL",
}

def normalize_text(text: str) -> str:
    if not text:
        return text
    def repl(match):
        w = match.group(0)
        lw = w.lower()
        if lw in GLOSSARY:
            corrected = GLOSSARY[lw]
            return corrected[0].upper() + corrected[1:] if w.isupper() else corrected
        return w
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, GLOSSARY.keys())) + r")\b", flags=re.IGNORECASE)
    return pattern.sub(repl, text)
