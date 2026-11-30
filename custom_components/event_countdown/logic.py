"""Pure event calculations for Event Countdown.

This module deliberately has no Home Assistant imports, so the date and text
logic can be tested without a running Home Assistant instance.
"""

from __future__ import annotations

from calendar import monthrange
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any

from .const import (
    CONF_DAY,
    CONF_DELETE_AFTER_OCCURRENCE,
    CONF_DISABLED,
    CONF_MONTH,
    CONF_NAME,
    CONF_PICTURE,
    CONF_RECURRING,
    CONF_SOON,
    CONF_TYPE,
    CONF_YEAR,
    DEFAULT_EVENT_TYPE,
    DEFAULT_SOON_DAYS,
    EVENT_TYPE_ANNIVERSARY,
    EVENT_TYPE_BIRTHDAY,
    EVENT_TYPE_EVENT,
    EVENT_TYPES,
    LEGACY_TYPE_MAP,
    MAX_SOON_DAYS,
    MIN_SOON_DAYS,
)


@dataclass(frozen=True, slots=True)
class EventResult:
    """Computed values for one event."""

    name: str
    full_name: str
    type: str
    age: int | None
    days_remaining: int
    soon: bool
    soon_threshold: int
    picture: str | None
    event_date: date
    original_date: date | None

    def as_attributes(self) -> dict[str, Any]:
        """Return the sensor attributes for this result."""
        return {
            "name": self.name,
            "full_name": self.full_name,
            "type": self.type,
            "age": self.age,
            "days_remaining": self.days_remaining,
            "soon": self.soon,
            "soon_threshold": self.soon_threshold,
            "event_date": self.event_date.isoformat(),
            "original_date": (
                self.original_date.isoformat() if self.original_date else None
            ),
        }


def normalize_event_type(value: Any) -> str:
    """Return a supported event type, accepting legacy Danish values."""
    event_type = str(value or DEFAULT_EVENT_TYPE).strip().lower()
    event_type = LEGACY_TYPE_MAP.get(event_type, event_type)
    return event_type if event_type in EVENT_TYPES else DEFAULT_EVENT_TYPE


def normalize_soon_threshold(value: Any) -> int:
    """Return a sane 'soon' threshold in days."""
    try:
        threshold = int(value)
    except (TypeError, ValueError):
        return DEFAULT_SOON_DAYS
    return max(MIN_SOON_DAYS, min(MAX_SOON_DAYS, threshold))


def as_bool(value: Any, default: bool = False) -> bool:
    """Return a boolean, accepting legacy string values such as 'false'."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on", "ja"}
    return bool(value)


def is_recurring(event: Mapping[str, Any], event_type: str | None = None) -> bool:
    """Return whether the event repeats every year."""
    value = event.get(CONF_RECURRING)
    if value is not None:
        return as_bool(value)
    if event_type is None:
        event_type = normalize_event_type(event.get(CONF_TYPE))
    return event_type != EVENT_TYPE_EVENT


def _safe_date(year: int, month: int, day: int, *, clamp: bool) -> date | None:
    """Build a date, optionally clamping Feb 29 and similar to month end."""
    if not 1 <= month <= 12:
        return None
    try:
        return date(year, month, day)
    except ValueError:
        if not clamp or not 1 <= day <= 31:
            return None
        return date(year, month, min(day, monthrange(year, month)[1]))


def _resolve_target(
    event: Mapping[str, Any],
    today: date,
    recurring: bool,
) -> tuple[date | None, date | None]:
    """Return (next occurrence, original configured date) or (None, original)."""
    try:
        month = int(event[CONF_MONTH])
        day = int(event[CONF_DAY])
    except (KeyError, TypeError, ValueError):
        return None, None

    year_value = event.get(CONF_YEAR)
    try:
        year = int(year_value) if year_value is not None else None
    except (TypeError, ValueError):
        year = None

    original = _safe_date(year, month, day, clamp=False) if year else None

    if year is not None and not recurring:
        # A one-time event is tied to the exact date the user configured.
        if original is None or original < today:
            return None, original
        return original, original

    # Recurring events (and one-time events without a year) use the next
    # occurrence. Clamping makes 29 February work in non-leap years.
    target = _safe_date(today.year, month, day, clamp=True)
    if target is None:
        return None, original
    if target < today:
        target = _safe_date(today.year + 1, month, day, clamp=True)
    return target, original


def _day_text(days_remaining: int, language: Mapping[str, str]) -> str:
    """Return the localized 'today', 'tomorrow' or 'in N days' text."""
    if days_remaining == 0:
        return language["today"]
    if days_remaining == 1:
        return language["tomorrow"]
    return language["in_days"].format(days=days_remaining)


def _possessive(name: str, language_code: str) -> str:
    """Return a name with a possessive suffix for the language."""
    name = name.rstrip()
    lower_name = name.lower()
    if language_code == "da":
        if lower_name.endswith(("s", "x", "z")):
            return f"{name}'"
        return f"{name}s"
    if lower_name.endswith("s"):
        return f"{name}'"
    return f"{name}'s"


def build_full_name(
    event_type: str,
    name: str,
    age: int | None,
    day_text: str,
    language: Mapping[str, str],
) -> str:
    """Build the human-readable text shown in the full_name attribute."""
    if event_type == EVENT_TYPE_BIRTHDAY:
        has_birthday_word = language["birthday_word"].casefold() in name.casefold()
        if age is not None:
            key = (
                "birthday_with_age_named"
                if has_birthday_word
                else "birthday_with_age_plain"
            )
            return language[key].format(name=name, age=age, day_text=day_text)
        key = "birthday_no_age_named" if has_birthday_word else "birthday_no_age_plain"
        return language[key].format(
            name=name,
            possessive=_possessive(name, language["code"]),
            day_text=day_text,
        )

    if event_type == EVENT_TYPE_ANNIVERSARY:
        key = "anniversary_with_age" if age is not None else "anniversary_no_age"
        return language[key].format(name=name, age=age, day_text=day_text)

    return language["event"].format(name=name, day_text=day_text)


def compute_event(
    event: Mapping[str, Any],
    language: Mapping[str, str],
    today: date,
) -> EventResult | None:
    """Compute the display data for one event, or None if it is inactive."""
    if as_bool(event.get(CONF_DISABLED)):
        return None

    name = str(event.get(CONF_NAME) or "").strip()
    if not name or event.get(CONF_DAY) is None or event.get(CONF_MONTH) is None:
        return None

    event_type = normalize_event_type(event.get(CONF_TYPE))
    recurring = is_recurring(event, event_type)
    target, original = _resolve_target(event, today, recurring)
    if target is None:
        return None

    days_remaining = (target - today).days
    soon_threshold = normalize_soon_threshold(event.get(CONF_SOON))

    age: int | None = None
    if original is not None and event_type in (
        EVENT_TYPE_BIRTHDAY,
        EVENT_TYPE_ANNIVERSARY,
    ):
        candidate_age = target.year - original.year
        if candidate_age >= 0:
            age = candidate_age

    full_name = build_full_name(
        event_type,
        name,
        age,
        _day_text(days_remaining, language),
        language,
    )
    picture_value = event.get(CONF_PICTURE)
    picture = str(picture_value).strip() if picture_value else None

    return EventResult(
        name=name,
        full_name=full_name,
        type=event_type,
        age=age,
        days_remaining=days_remaining,
        soon=days_remaining <= soon_threshold,
        soon_threshold=soon_threshold,
        picture=picture or None,
        event_date=target,
        original_date=original,
    )


def should_delete_after_occurrence(
    event: Mapping[str, Any],
    today: date,
) -> bool:
    """Return whether a one-time event should be removed after its date."""
    if not as_bool(event.get(CONF_DELETE_AFTER_OCCURRENCE)):
        return False
    if is_recurring(event):
        return False

    try:
        month = int(event[CONF_MONTH])
        day = int(event[CONF_DAY])
    except (KeyError, TypeError, ValueError):
        return False

    year_value = event.get(CONF_YEAR)
    try:
        year = int(year_value) if year_value is not None else today.year
    except (TypeError, ValueError):
        year = today.year

    target = _safe_date(year, month, day, clamp=False)
    return target is not None and target < today
