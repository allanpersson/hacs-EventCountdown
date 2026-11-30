"""Human-readable sensor text for the languages supported by Event Countdown."""

from __future__ import annotations

from .const import FALLBACK_LANGUAGE

LANGUAGES: dict[str, dict[str, str]] = {
    "en": {
        "code": "en",
        "today": "today",
        "tomorrow": "tomorrow",
        "in_days": "in {days} days",
        "no_event": "No event",
        "birthday_word": "birthday",
        "birthday_with_age_named": "{name} ({age} years) {day_text}",
        "birthday_with_age_plain": "{name} turns {age} {day_text}",
        "birthday_no_age_named": "{name} {day_text}",
        "birthday_no_age_plain": "{possessive} birthday {day_text}",
        "anniversary_with_age": "{name} ({age} years) {day_text}",
        "anniversary_no_age": "{name} {day_text}",
        "event": "{name} {day_text}",
    },
    "da": {
        "code": "da",
        "today": "i dag",
        "tomorrow": "i morgen",
        "in_days": "om {days} dage",
        "no_event": "Ingen begivenhed",
        "birthday_word": "fødselsdag",
        "birthday_with_age_named": "{name} ({age} år) {day_text}",
        "birthday_with_age_plain": "{name} fylder {age} år {day_text}",
        "birthday_no_age_named": "{name} {day_text}",
        "birthday_no_age_plain": "{possessive} fødselsdag {day_text}",
        "anniversary_with_age": "{name} ({age} år) {day_text}",
        "anniversary_no_age": "{name} {day_text}",
        "event": "{name} {day_text}",
    },
}


def get_language(language_code: str | None) -> dict[str, str]:
    """Return the translation table for a language, falling back to English."""
    if not language_code or language_code == "auto":
        code = FALLBACK_LANGUAGE
    else:
        code = language_code.replace("-", "_").split("_", 1)[0].lower()
    return LANGUAGES.get(code, LANGUAGES[FALLBACK_LANGUAGE])
