"""Tests of the opening_hours parser and evaluator."""

from __future__ import annotations

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

import pytest

from custom_components.point_of_interest.opening_hours import (
    OpeningHours,
    OpeningStatus,
    is_valid,
    parse_rules,
    schedule_day_span,
    schedule_to_expression,
)

BERLIN = ZoneInfo("Europe/Berlin")
CHRISTMAS = {date(2026, 12, 25), date(2026, 12, 26)}


def at(text: str) -> datetime:
    """Local time in Berlin."""
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN)


def status(expression: str, now: str, lookahead: int = 14) -> OpeningStatus:
    hours = OpeningHours(expression, lambda day: day in CHRISTMAS)
    return hours.status(at(now), lookahead)


@pytest.mark.parametrize(
    ("expression", "now", "is_open", "change"),
    [
        # Monday 7 December 2026
        ("Mo-Fr 08:00-18:00", "2026-12-07 10:00", True, "2026-12-07 18:00"),
        ("Mo-Fr 08:00-18:00", "2026-12-07 07:00", False, "2026-12-07 08:00"),
        ("Mo-Fr 08:00-18:00", "2026-12-07 18:00", False, "2026-12-08 08:00"),
        ("Mo-Fr 08:00-18:00", "2026-12-05 10:00", False, "2026-12-07 08:00"),
        # Lunch break
        (
            "Mo-Fr 08:00-12:00,14:00-18:00",
            "2026-12-07 12:30",
            False,
            "2026-12-07 14:00",
        ),
        ("Mo-Fr 8:00-12:00, 14:00-18:00", "2026-12-07 11:00", True, "2026-12-07 12:00"),
        # Past midnight
        ("Mo-Su 22:00-02:00", "2026-12-07 01:00", True, "2026-12-07 02:00"),
        ("Mo-Su 22:00-02:00", "2026-12-07 23:00", True, "2026-12-08 02:00"),
        ("Mo-Su 22:00-00:00", "2026-12-07 23:00", True, "2026-12-08 00:00"),
        ("Fr 22:00-02:00", "2026-12-05 01:00", True, "2026-12-05 02:00"),
        ("Mo-Su 08:00-24:00", "2026-12-07 23:00", True, "2026-12-08 00:00"),
        ("Mo-Su 00:00-24:00; We off", "2026-12-07 23:00", True, "2026-12-09 00:00"),
        # Invalid time spans are discarded
        ("Mo-Fr 99:99-18:00", "2026-12-07 10:00", False, None),
        ("Mo-Fr 25:70-18:00", "2026-12-07 10:00", False, None),
        ("Mo-Fr 08:00-08:00", "2026-12-07 10:00", False, None),
        ("Mo-Fr 00:00-00:00", "2026-12-07 10:00", False, None),
        ("Mo 08:00-12:00, 99:99-18:00", "2026-12-07 10:00", True, "2026-12-07 12:00"),
        # Rules in order, later ones replace earlier ones
        (
            "Mo-Sa 08:00-20:00; Sa 08:00-12:00",
            "2026-12-05 13:00",
            False,
            "2026-12-07 08:00",
        ),
        # Additional rule after a comma adds hours
        (
            "Mo-Fr 08:00-12:00, We 14:00-18:00",
            "2026-12-09 15:00",
            True,
            "2026-12-09 18:00",
        ),
        (
            "Mo-Fr 08:00-12:00, We 14:00-18:00",
            "2026-12-07 15:00",
            False,
            "2026-12-08 08:00",
        ),
        # Public holidays: Friday 25 and Saturday 26 December
        ("Mo-Fr 08:00-18:00; PH off", "2026-12-25 10:00", False, "2026-12-28 08:00"),
        (
            "Mo-Sa 08:00-20:00; Su,PH 10:00-12:00",
            "2026-12-06 11:00",
            True,
            "2026-12-06 12:00",
        ),
        (
            "Mo-Sa 08:00-20:00; Su,PH 10:00-12:00",
            "2026-12-25 13:00",
            False,
            "2026-12-26 10:00",
        ),
        ("PH 10:00-12:00", "2026-12-24 13:00", False, "2026-12-25 10:00"),
        # Dates and months
        (
            "Mo-Su 08:00-18:00; Dec 24-26 off",
            "2026-12-24 10:00",
            False,
            "2026-12-27 08:00",
        ),
        (
            "Mo-Su 08:00-18:00; Dec 24,Dec 31 off",
            "2026-12-30 10:00",
            True,
            "2026-12-30 18:00",
        ),
        (
            "Mo-Su 08:00-18:00; Dec 24,Dec 31 off",
            "2026-12-31 10:00",
            False,
            "2027-01-01 08:00",
        ),
        (
            "Mo-Su 08:00-18:00; Dec 24 08:00-12:00",
            "2026-12-24 11:00",
            True,
            "2026-12-24 12:00",
        ),
        (
            "Mo-Su 08:00-18:00; Dec 24-Jan 01 off",
            "2026-12-31 10:00",
            False,
            "2027-01-02 08:00",
        ),
        (
            "Apr-Oct Mo-Su 10:00-18:00; Nov-Mar Mo-Su 12:00-16:00",
            "2026-12-07 11:00",
            False,
            "2026-12-07 12:00",
        ),
        ("Dec Mo-Su 10:00-11:00", "2026-12-07 10:30", True, "2026-12-07 11:00"),
        ("Jan 10:00-11:00", "2026-12-20 10:30", False, "2027-01-01 10:00"),
        # n-th weekday: first Sunday is 6 December, last Saturday 26 December
        ("Su[1] 10:00-16:00", "2026-12-06 11:00", True, "2026-12-06 16:00"),
        ("Su[1] 10:00-16:00", "2026-12-07 11:00", False, None),
        ("Sa[-1] 10:00-16:00", "2026-12-25 11:00", False, "2026-12-26 10:00"),
        ("Sa[-1] 10:00-16:00", "2026-12-12 11:00", False, "2026-12-26 10:00"),
        # Weekday ranges across the week end
        ("Fr-Mo 10:00-16:00", "2026-12-06 11:00", True, "2026-12-06 16:00"),
        ("Fr-Mo 10:00-16:00", "2026-12-08 11:00", False, "2026-12-11 10:00"),
        # Keywords and comments
        ("24/7", "2026-12-07 10:00", True, None),
        ("Mo-Fr open", "2026-12-07 10:00", True, "2026-12-12 00:00"),
        (
            'Mo-Fr 08:00-18:00 "phone first"; Sa closed',
            "2026-12-05 10:00",
            False,
            "2026-12-07 08:00",
        ),
        ("Mo-Fr 08:00-18:00; SH off", "2026-12-07 10:00", True, "2026-12-07 18:00"),
        (
            "Mo-Fr 08:00-18:00; week 01-10 off",
            "2026-12-07 10:00",
            True,
            "2026-12-07 18:00",
        ),
        (
            "Mo-Fr 08:00-18:00; Mo unknown",
            "2026-12-07 10:00",
            False,
            "2026-12-08 08:00",
        ),
        ("10:00-11:00", "2026-12-06 10:30", True, "2026-12-06 11:00"),
        # Examples of the documentation
        (
            "Mo-Fr 07:30-12:30,14:30-18:30; Sa 08:00-12:00; PH off",
            "2026-12-07 13:00",
            False,
            "2026-12-07 14:30",
        ),
        (
            "Mo-Sa 08:00-20:00; Su,PH 10:00-12:00; Dec 24,Dec 31 08:00-14:00; Dec 25-26 off",
            "2026-12-24 15:00",
            False,
            "2026-12-27 10:00",
        ),
        (
            "Mo-Sa 08:00-20:00; Su,PH 10:00-12:00; Dec 24,Dec 31 08:00-14:00; Dec 25-26 off",
            "2026-12-23 19:00",
            True,
            "2026-12-23 20:00",
        ),
        (
            "Apr-Oct Tu-Sa 09:00-17:00; Nov-Mar We,Sa 10:00-14:00; PH off",
            "2026-12-07 10:00",
            False,
            "2026-12-09 10:00",
        ),
        ("Mo-Su 18:00-02:00", "2026-12-07 01:00", True, "2026-12-07 02:00"),
        # Nothing to evaluate
        ("", "2026-12-07 10:00", False, None),
        ("off", "2026-12-07 10:00", False, None),
        ("not a schedule", "2026-12-07 10:00", False, None),
    ],
)
def test_status(expression: str, now: str, is_open: bool, change: str | None) -> None:
    result = status(expression, now)
    assert result.is_open is is_open
    assert result.next_change == (at(change) if change else None)


def test_lookahead_limits_search() -> None:
    assert (
        status("Jan 10:00-11:00", "2026-12-07 10:30", lookahead=7).next_change is None
    )
    # Open beyond the lookahead counts as permanently open
    assert status(
        "Mo-Su 00:00-24:00", "2026-12-07 10:00", lookahead=3
    ) == OpeningStatus(True, None)


def test_daylight_saving_time_spring_forward() -> None:
    """On 29 March 2026 the clocks go forward at 02:00 CET -> 03:00 CEST."""
    result = status("Mo-Su 01:00-04:00", "2026-03-29 01:30")
    assert result.is_open is True
    assert result.next_change == at("2026-03-29 04:00")
    assert result.next_change is not None
    duration = result.next_change.astimezone(UTC) - at("2026-03-29 01:30").astimezone(
        UTC
    )
    assert duration.total_seconds() == 3600 * 1.5

    # Regular hours on the spring-forward day: 01:00 CET to 08:00 CEST is 6 real hours
    regular_before = status("Mo-Su 08:00-18:00", "2026-03-29 01:00")
    assert regular_before.is_open is False
    assert regular_before.next_change == at("2026-03-29 08:00")
    assert regular_before.next_change is not None
    assert (
        regular_before.next_change.astimezone(UTC)
        - at("2026-03-29 01:00").astimezone(UTC)
    ).total_seconds() == 3600 * 6
    regular_open = status("Mo-Su 08:00-18:00", "2026-03-29 10:00")
    assert regular_open == OpeningStatus(True, at("2026-03-29 18:00"))

    # Overnight hours 22:00-02:00 across spring-forward night
    overnight = status("Mo-Su 22:00-02:00", "2026-03-28 23:00")
    assert overnight.is_open is True
    assert overnight.next_change is not None
    # 02:00 CET == 03:00 CEST (3 real hours after 23:00 CET)
    assert (
        overnight.next_change.astimezone(UTC) - at("2026-03-28 23:00").astimezone(UTC)
    ).total_seconds() == 3600 * 3

    # Overnight hours 22:00-04:00 across spring-forward night: 5 real hours total
    overnight_late = status("Mo-Su 22:00-04:00", "2026-03-28 22:00")
    assert overnight_late.is_open is True
    assert overnight_late.next_change == at("2026-03-29 04:00")
    assert overnight_late.next_change is not None
    assert (
        overnight_late.next_change.astimezone(UTC)
        - at("2026-03-28 22:00").astimezone(UTC)
    ).total_seconds() == 3600 * 5


def test_daylight_saving_time_fall_back() -> None:
    """On 25 October 2026 the clocks go back at 03:00 CEST -> 02:00 CET."""
    # Regular hours on the fall-back day: 01:00 CEST to 08:00 CET is 8 real hours
    regular_before = status("Mo-Su 08:00-18:00", "2026-10-25 01:00")
    assert regular_before.is_open is False
    assert regular_before.next_change == at("2026-10-25 08:00")
    assert regular_before.next_change is not None
    assert (
        regular_before.next_change.astimezone(UTC)
        - at("2026-10-25 01:00").astimezone(UTC)
    ).total_seconds() == 3600 * 8
    regular_open = status("Mo-Su 08:00-18:00", "2026-10-25 10:00")
    assert regular_open == OpeningStatus(True, at("2026-10-25 18:00"))

    # Overnight hours 22:00-02:00 across fall-back night
    overnight = status("Mo-Su 22:00-02:00", "2026-10-24 23:00")
    assert overnight.is_open is True
    assert overnight.next_change == datetime(2026, 10, 25, 2, 0, tzinfo=BERLIN, fold=0)
    assert overnight.next_change is not None
    assert (
        overnight.next_change.astimezone(UTC) - at("2026-10-24 23:00").astimezone(UTC)
    ).total_seconds() == 3600 * 3

    # Overnight hours 22:00-04:00 across fall-back night: 7 real hours total
    overnight_late = status("Mo-Su 22:00-04:00", "2026-10-24 22:00")
    assert overnight_late.is_open is True
    assert overnight_late.next_change == at("2026-10-25 04:00")
    assert overnight_late.next_change is not None
    assert (
        overnight_late.next_change.astimezone(UTC)
        - at("2026-10-24 22:00").astimezone(UTC)
    ).total_seconds() == 3600 * 7

    # During the repeated hour (02:30 CET, fold=1) it is still open until 04:00 CET
    repeated_hour = datetime(2026, 10, 25, 2, 30, tzinfo=BERLIN, fold=1)
    hours = OpeningHours("Mo-Su 22:00-04:00")
    during_fold = hours.status(repeated_hour, 14)
    assert during_fold == OpeningStatus(True, at("2026-10-25 04:00"))


def test_parse_rules_cache() -> None:
    """Repeated parsing of the same expression reuses the cached rules."""
    parse_rules.cache_clear()
    first = parse_rules("Mo-Fr 08:00-18:00")
    second = parse_rules("Mo-Fr 08:00-18:00")
    assert first is second
    assert parse_rules.cache_info().hits == 1


def test_without_holidays() -> None:
    hours = OpeningHours("Mo-Fr 08:00-18:00; PH off")
    assert hours.status(at("2026-12-25 10:00"), 14).is_open
    assert not hours.is_empty
    assert OpeningHours(None).is_empty
    assert OpeningHours("Mo-Fr").is_empty


@pytest.mark.parametrize(
    ("expression", "valid"),
    [
        ("Mo-Fr 08:00-18:00", True),
        ("Mo-Su 00:00-24:00", True),
        ("Mo-Su 08:00-24:00", True),
        ("Mo-Su 22:00-02:00", True),
        ("24/7", True),
        ("off", True),
        ("Mo-Fr 08:00-18:00; PH off", True),
        ("", False),
        ("Mo-Fr", False),
        ("Monday to Friday 8 to 6", False),
        ("99:99-18:00", False),
        ("25:70-18:00", False),
        ("08:60-18:00", False),
        ("08:00-24:01", False),
        ("24:00-02:00", False),
        ("08:00-08:00", False),
        ("00:00-00:00", False),
    ],
)
def test_is_valid(expression: str, valid: bool) -> None:
    assert is_valid(expression) is valid


@pytest.mark.parametrize(
    ("day", "span"),
    [
        ({"open": "08:00", "close": "18:00"}, (480, 1080)),
        ({"open": "08:00:00", "close": "18:30:00"}, (480, 1110)),
        ({"open": "18:00", "close": "00:00"}, (1080, 1440)),
        ({"open": "22:00", "close": "02:00"}, (1320, 120)),
        ({"open": "00:00", "close": "00:00"}, None),
        ({"open": "25:00", "close": "18:00"}, None),
        ({"open": "08:60", "close": "18:00"}, None),
        ({"open": "08:00:60", "close": "18:00"}, None),
        ({"open": "08:00"}, None),
        ({"open": "8 am", "close": "18:00"}, None),
        ({"open": None, "close": 18}, None),
        ({}, None),
    ],
)
def test_schedule_day_span(
    day: dict[str, object], span: tuple[int, int] | None
) -> None:
    assert schedule_day_span(day) == span


def test_schedule_to_expression() -> None:
    schedule = {str(day): {"open": "08:00", "close": "18:00"} for day in range(1, 6)}
    schedule["6"] = {"open": "09:00", "close": "13:00"}
    schedule["7"] = {"open": "00:00", "close": "00:00"}
    assert schedule_to_expression(schedule, 0) == "Mo-Fr 08:00-18:00; Sa 09:00-13:00"
    # Day 1 is Sunday
    assert schedule_to_expression(schedule, 6) == "Mo-Th,Su 08:00-18:00; Fr 09:00-13:00"


def test_schedule_to_expression_special_times() -> None:
    schedule = {
        "1": {"open": "18:00", "close": "00:00"},
        "2": {"open": "22:00", "close": "02:00"},
        "3": {"open": "18:00", "close": "00:00"},
        "5": {"open": "18:00", "close": "00:00"},
        "6": {"open": "18:00", "close": "00:00"},
    }
    expression = schedule_to_expression(schedule, 0)
    assert expression == "Mo,We,Fr,Sa 18:00-24:00; Tu 22:00-02:00"
    assert is_valid(expression)
    assert schedule_to_expression({}, 0) == ""
