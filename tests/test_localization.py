"""Tests of the status texts."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from custom_components.point_of_interest.localization import (
    TRANSLATIONS,
    format_relative_time,
    get_translation,
    normalize_language,
    status_texts,
)
from custom_components.point_of_interest.opening_hours import OpeningStatus

BERLIN = ZoneInfo("Europe/Berlin")
NOW = datetime(2026, 12, 7, 10, 0, tzinfo=BERLIN)


def at(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN)


def test_all_languages_have_all_keys() -> None:
    for language, texts in TRANSLATIONS.items():
        assert texts.keys() == TRANSLATIONS["en"].keys(), language


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("de", "de"),
        ("de-CH", "de"),
        ("pt_BR", "en"),
        ("xx", "en"),
        (None, "en"),
        ("", "en"),
    ],
)
def test_normalize_language(language: str | None, expected: str) -> None:
    assert normalize_language(language) == expected


def test_get_translation_falls_back_to_english() -> None:
    assert get_translation("xx", "open") == "Open"
    assert get_translation("de", "opens_in", time="2 Stunden") == "Öffnet in 2 Stunden"


@pytest.mark.parametrize(
    ("seconds", "text"),
    [
        (30, "a few seconds"),
        (61, "1 minute"),
        (25 * 60, "25 minutes"),
        (59 * 60 + 50, "1 hour"),
        (90 * 60, "2 hours"),
        (23 * 3600, "23 hours"),
        (24 * 3600, "1 day"),
        (60 * 3600, "2 days"),
        (5 * 86400, "5 days"),
    ],
)
def test_format_relative_time(seconds: float, text: str) -> None:
    assert format_relative_time("en", seconds) == text


@pytest.mark.parametrize(
    ("status", "language", "action", "relative"),
    [
        (
            OpeningStatus(True, at("2026-12-07 18:00")),
            "en",
            "Closes today at 18:00",
            "Closes in 8 hours",
        ),
        (
            OpeningStatus(True, at("2026-12-08 00:00")),
            "en",
            "Closes today at 24:00",
            "Closes in 14 hours",
        ),
        (
            OpeningStatus(True, at("2026-12-08 02:00")),
            "de",
            "Schließt morgen um 02:00",
            "Schließt in 16 Stunden",
        ),
        (
            OpeningStatus(False, at("2026-12-07 10:20")),
            "de",
            "Öffnet heute um 10:20",
            "Öffnet in 20 Minuten",
        ),
        (
            OpeningStatus(False, at("2026-12-08 08:00")),
            "fr",
            "Ouvre demain à 08:00",
            "Ouvre dans 22 heures",
        ),
        (
            OpeningStatus(False, at("2026-12-10 08:00")),
            "en",
            "Opens on Thursday at 08:00",
            "Opens in 3 days",
        ),
        (
            OpeningStatus(False, at("2026-12-10 08:00")),
            "de",
            "Öffnet am Donnerstag um 08:00",
            "Öffnet in 3 Tagen",
        ),
        (
            OpeningStatus(False, at("2026-12-14 08:00")),
            "en",
            "Opens on 12/14 at 08:00",
            "Opens in 7 days",
        ),
        (
            OpeningStatus(True, at("2026-12-20 08:00")),
            "de",
            "Schließt am 20.12. um 08:00",
            "Schließt in 13 Tagen",
        ),
    ],
)
def test_texts_with_change(
    status: OpeningStatus, language: str, action: str, relative: str
) -> None:
    texts = status_texts(
        language, status, NOW, soon=False, has_opening_hours=True, lookahead_days=14
    )
    state = "Open" if status.is_open else "Closed"
    if language == "de":
        state = "Geöffnet" if status.is_open else "Geschlossen"
    elif language == "fr":
        state = "Ouvert" if status.is_open else "Fermé"
    assert texts.short_time == action
    assert texts.short_duration == relative
    assert texts.long_time == f"{state}. {action}."
    assert texts.long_duration == f"{state}. {relative}."


@pytest.mark.parametrize(
    ("language", "short_time", "short_duration"),
    [
        ("en", "Closes soon at 24:00", "Closes soon, in 14 hours"),
        ("de", "Schließt bald um 24:00", "Schließt bald, in 14 Stunden"),
        ("nl", "Sluit binnenkort om 24:00", "Sluit binnenkort, over 14 uur"),
    ],
)
def test_texts_soon(language: str, short_time: str, short_duration: str) -> None:
    """Soon replaces the day, also for changes on another day."""
    status = OpeningStatus(True, at("2026-12-08 00:00"))
    texts = status_texts(
        language, status, NOW, soon=True, has_opening_hours=True, lookahead_days=14
    )
    assert texts.short_time == short_time
    assert texts.short_duration == short_duration


@pytest.mark.parametrize(
    ("status", "has_hours", "short", "long"),
    [
        (OpeningStatus(True, None), True, "Open 24/7", "Open. Around the clock."),
        (
            OpeningStatus(False, None),
            True,
            "No opening in the next 14 days",
            "Closed. No opening in the next 14 days.",
        ),
        (
            OpeningStatus(False, None),
            False,
            "No opening hours",
            "Closed. No opening hours.",
        ),
    ],
)
def test_texts_without_change(
    status: OpeningStatus, has_hours: bool, short: str, long: str
) -> None:
    texts = status_texts(
        "en", status, NOW, soon=False, has_opening_hours=has_hours, lookahead_days=14
    )
    assert texts.short_time == texts.short_duration == short
    assert texts.long_time == texts.long_duration == long
