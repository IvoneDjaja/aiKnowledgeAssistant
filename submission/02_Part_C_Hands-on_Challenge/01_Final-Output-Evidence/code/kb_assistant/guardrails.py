import re

from .config import HIGH_RISK_TERMS

_PATTERNS = {
    "NRIC": re.compile(r"\b[STFGM]\d{7}[A-Z]\b", re.I),
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "PHONE": re.compile(r"(?<!\d)(?:\+?65[\s-]?)?[689]\d{3}[\s-]?\d{4}(?!\d)"),
    "POLICY_NO": re.compile(r"\b(?:policy|pol)\s*(?:no\.?|number|#)?\s*:?\s*\d{6,}\b", re.I),
}


def redact(text: str) -> tuple[str, list[str]]:
    """Replace personal identifiers with tags. Returns (clean_text, kinds_found)."""
    found = []
    for kind, pattern in _PATTERNS.items():
        text, n = pattern.subn(f"[{kind}]", text)
        if n:
            found.append(kind)
    return text, found


def is_high_risk(question: str) -> bool:
    q = question.lower()
    return any(term in q for term in HIGH_RISK_TERMS)
