import re
import spacy

nlp = spacy.load("en_core_web_sm")

EMAIL_PATTERN = re.compile(r'\b[\w.+-]+@[\w-]+\.[\w.-]+\b')
PHONE_PATTERN = re.compile(r'(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}')
URL_PATTERN = re.compile(r'\b(?:https?://)?(?:www\.)?(linkedin\.com|github\.com)/\S+', re.IGNORECASE)

EDU_KEYWORDS = ("university", "college", "institute", "school")


def redact_structured(text: str) -> str:
    """Strip email, phone, and LinkedIn/GitHub URLs via regex."""
    text = EMAIL_PATTERN.sub("[EMAIL]", text)
    text = PHONE_PATTERN.sub("[PHONE]", text)
    text = URL_PATTERN.sub("[LINK]", text)
    return text


def redact_names(text: str) -> str:
    """Strip person names, cities/countries via NER."""
    doc = nlp(text)
    redacted = text
    for ent in sorted(doc.ents, key=lambda e: e.start_char, reverse=True):
        if ent.label_ in ("PERSON", "GPE"):
            redacted = redacted[:ent.start_char] + "[REDACTED]" + redacted[ent.end_char:]
    return redacted


def redact_institutions(text: str) -> str:
    """Strip education institution names specifically (not companies)."""
    doc = nlp(text)
    redacted = text
    for ent in sorted(doc.ents, key=lambda e: e.start_char, reverse=True):
        if ent.label_ == "ORG" and any(kw in ent.text.lower() for kw in EDU_KEYWORDS):
            redacted = redacted[:ent.start_char] + "[INSTITUTION]" + redacted[ent.end_char:]
    return redacted


def redact_pii(text: str) -> str:
    """Full redaction pipeline — run this from the worker."""
    text = redact_structured(text)
    text = redact_names(text)
    text = redact_institutions(text)
    return text
