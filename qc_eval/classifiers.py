"""Two stand-in 'models'. Each returns a label, or None to send the item to a human.

They are simple rule systems, NOT machine learning. They stand in for a legacy model
and a candidate model so the evaluation pipeline has something realistic to compare.
To test a real LLM, write a function with the same signature (text -> label | None).
"""
import re

PHONE = re.compile(r"\b\d{5}\s?\d{5}\b")
EMAIL = re.compile(r"\b[\w.]+@[\w.]+\.\w+\b")
SCAM_WORDS = ("scam", "thieves", "crooks", "burn it down", "garbage")


def legacy(text):
    """Literal patterns only. Misses obfuscation. Sends unclear items to humans."""
    t = text.lower()
    if PHONE.search(t) or EMAIL.search(t):
        return "pii"
    words = re.findall(r"[a-z]+", t)
    if words and max(words.count(w) for w in set(words)) >= 4:
        return "stuffing"
    if any(w in t for w in SCAM_WORDS):
        return "vandalism"
    if len(words) < 6:
        return None
    return "clean"


def _normalise(text):
    """Undo common obfuscation: leetspeak, 'dot'/'at' spelled out, number words."""
    t = text.lower()
    t = t.translate(str.maketrans("4301", "aeol"))
    t = re.sub(r"\s+dot\s+", ".", t)
    t = re.sub(r"\s+\[?at\]?\s+", "@", t)
    return t


NUMBER_WORDS = ("zero one two three four five six seven eight nine").split()


def candidate(text):
    """Legacy rules plus normalisation. Handles obfuscation; still routes some to humans."""
    raw = text.lower()
    t = _normalise(text)
    n_numwords = sum(t.count(w) for w in NUMBER_WORDS)
    # Check the raw text for digits too: normalising turns digits into letters.
    if PHONE.search(raw) or EMAIL.search(t) or n_numwords >= 8:
        return "pii"
    words = re.findall(r"[a-z]+", t)
    if words and max(words.count(w) for w in set(words)) >= 3 and len(set(words)) <= 6:
        return "stuffing"
    if any(w in t for w in SCAM_WORDS):
        return "vandalism"
    return "clean"
