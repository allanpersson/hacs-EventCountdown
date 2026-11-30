"""Tests for the pure Event Countdown date and text logic."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest


def make_event(**overrides: Any) -> dict[str, Any]:
    """Return a birthday event with sensible defaults."""
    event = {
        "name": "Mom's birthday",
        "day": 1,
        "month": 5,
        "type": "birthday",
        "recurring": True,
        "soon": 30,
    }
    event.update(overrides)
    return event


@pytest.fixture
def en(language):
    return language.get_language("en")


@pytest.fixture
def da(language):
    return language.get_language("da")


def test_birthday_named_without_age(logic, en):
    result = logic.compute_event(make_event(), en, date(2026, 4, 17))

    assert result is not None
    assert result.full_name == "Mom's birthday in 14 days"
    assert result.days_remaining == 14
    assert result.event_date == date(2026, 5, 1)
    assert result.original_date is None
    assert result.age is None


def test_birthday_plain_name_gets_possessive(logic, en):
    result = logic.compute_event(make_event(name="Mom"), en, date(2026, 4, 17))

    assert result is not None
    assert result.full_name == "Mom's birthday in 14 days"


def test_birthday_named_with_age(logic, en):
    result = logic.compute_event(make_event(year=1980), en, date(2026, 4, 17))

    assert result is not None
    assert result.full_name == "Mom's birthday (46 years) in 14 days"
    assert result.age == 46
    assert result.original_date == date(1980, 5, 1)


def test_birthday_plain_name_with_age(logic, en):
    result = logic.compute_event(
        make_event(name="Mom", year=1980), en, date(2026, 4, 17)
    )

    assert result is not None
    assert result.full_name == "Mom turns 46 in 14 days"


def test_danish_birthday_with_age(logic, da):
    result = logic.compute_event(
        make_event(name="Mors fødselsdag", year=1980), da, date(2026, 4, 17)
    )

    assert result is not None
    assert result.full_name == "Mors fødselsdag (46 år) om 14 dage"


def test_danish_plain_name_gets_possessive(logic, da):
    result = logic.compute_event(make_event(name="Mor"), da, date(2026, 4, 17))

    assert result is not None
    assert result.full_name == "Mors fødselsdag om 14 dage"


def test_danish_name_ending_in_s(logic, da):
    result = logic.compute_event(make_event(name="Hans"), da, date(2026, 4, 17))

    assert result is not None
    assert result.full_name == "Hans' fødselsdag om 14 dage"


def test_anniversary_with_age(logic, en):
    result = logic.compute_event(
        make_event(name="Wedding anniversary", type="anniversary", year=2016),
        en,
        date(2026, 4, 26),
    )

    assert result is not None
    assert result.full_name == "Wedding anniversary (10 years) in 5 days"
    assert result.age == 10


def test_anniversary_without_age(logic, en):
    result = logic.compute_event(
        make_event(name="Wedding anniversary", type="anniversary", year=None),
        en,
        date(2026, 4, 26),
    )

    assert result is not None
    assert result.full_name == "Wedding anniversary in 5 days"
    assert result.age is None


def test_one_time_event_in_the_past_is_inactive(logic, en):
    result = logic.compute_event(
        make_event(type="event", recurring=False, year=2020),
        en,
        date(2026, 4, 17),
    )

    assert result is None


def test_one_time_event_with_future_year(logic, en):
    result = logic.compute_event(
        make_event(type="event", recurring=False, year=2027),
        en,
        date(2026, 4, 17),
    )

    assert result is not None
    assert result.event_date == date(2027, 5, 1)
    assert result.days_remaining == 379


def test_recurring_event_rolls_to_next_year(logic, en):
    result = logic.compute_event(
        make_event(day=1, month=1),
        en,
        date(2026, 12, 31),
    )

    assert result is not None
    assert result.event_date == date(2027, 1, 1)
    assert result.days_remaining == 1
    assert result.full_name == "Mom's birthday tomorrow"


def test_leap_day_clamps_to_february_28(logic, en):
    result = logic.compute_event(
        make_event(day=29, month=2),
        en,
        date(2026, 1, 1),
    )

    assert result is not None
    assert result.event_date == date(2026, 2, 28)
    assert result.days_remaining == 58


def test_today_and_tomorrow_text(logic, en):
    today_result = logic.compute_event(
        make_event(day=17, month=4), en, date(2026, 4, 17)
    )
    tomorrow_result = logic.compute_event(
        make_event(day=18, month=4), en, date(2026, 4, 17)
    )

    assert today_result is not None
    assert tomorrow_result is not None
    assert today_result.full_name == "Mom's birthday today"
    assert tomorrow_result.full_name == "Mom's birthday tomorrow"


def test_soon_threshold(logic, en):
    just_soon = logic.compute_event(
        make_event(soon=14), en, date(2026, 4, 17)
    )
    not_soon = logic.compute_event(
        make_event(soon=13), en, date(2026, 4, 17)
    )

    assert just_soon is not None
    assert not_soon is not None
    assert just_soon.soon is True
    assert not_soon.soon is False


def test_disabled_event_is_inactive(logic, en):
    result = logic.compute_event(
        make_event(disabled=True), en, date(2026, 4, 17)
    )

    assert result is None


def test_legacy_string_false_is_not_truthy(logic, en):
    result = logic.compute_event(
        make_event(disabled="false", recurring="false"), en, date(2026, 4, 17)
    )

    assert result is not None
    assert result.type == "birthday"


def test_legacy_type_is_normalized(logic, en):
    result = logic.compute_event(
        make_event(type="fødselsdag"), en, date(2026, 4, 17)
    )

    assert result is not None
    assert result.type == "birthday"


def test_picture_is_stripped(logic, en):
    result = logic.compute_event(
        make_event(picture="  /local/mom.jpg  "), en, date(2026, 4, 17)
    )

    assert result is not None
    assert result.picture == "/local/mom.jpg"


def test_blank_picture_becomes_none(logic, en):
    result = logic.compute_event(
        make_event(picture="   "), en, date(2026, 4, 17)
    )

    assert result is not None
    assert result.picture is None


def test_attributes_use_iso_dates(logic, en):
    result = logic.compute_event(make_event(year=1980), en, date(2026, 4, 17))

    assert result is not None
    attributes = result.as_attributes()
    assert attributes["event_date"] == "2026-05-01"
    assert attributes["original_date"] == "1980-05-01"


def test_delete_after_occurrence_for_past_one_time_event(logic):
    event = make_event(
        type="event",
        recurring=False,
        year=2020,
        delete_after_occurrence=True,
    )

    assert logic.should_delete_after_occurrence(event, date(2026, 4, 17)) is True


def test_delete_after_occurrence_ignores_recurring_events(logic):
    event = make_event(delete_after_occurrence=True)

    assert logic.should_delete_after_occurrence(event, date(2026, 4, 17)) is False


def test_delete_after_occurrence_keeps_future_event(logic):
    event = make_event(
        type="event",
        recurring=False,
        year=2027,
        delete_after_occurrence=True,
    )

    assert logic.should_delete_after_occurrence(event, date(2026, 4, 17)) is False


def test_delete_after_occurrence_without_year(logic):
    passed = make_event(
        type="event",
        recurring=False,
        day=1,
        month=4,
        delete_after_occurrence=True,
    )
    future = make_event(
        type="event",
        recurring=False,
        day=1,
        month=5,
        delete_after_occurrence=True,
    )

    assert logic.should_delete_after_occurrence(passed, date(2026, 4, 17)) is True
    assert logic.should_delete_after_occurrence(future, date(2026, 4, 17)) is False
