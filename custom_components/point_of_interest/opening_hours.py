"""Parser and evaluator for the OpenStreetMap opening_hours format.

Supports the parts of the format used for shops and public facilities:
rules separated by ";" (a later matching rule replaces an earlier one) and
additional rules separated by "," after a time span (they add hours), the
selectors months and dates ("Dec 24", "Dec 24-26", "Nov-Mar",
"Dec 24-Jan 02"), weekdays including ranges and the n-th weekday of a month
("Mo-Fr", "Su[1]", "Sa[-1]"), public holidays ("PH"), time spans including
spans past midnight ("22:00-02:00", "18:00-24:00"), "24/7", "off" and
"closed". School holidays, week numbers, years and sun times are not
supported, rules using them never match.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache
import re
from typing import Any

MINUTES_PER_DAY = 24 * 60

MONTHS = (
    "jan",
    "feb",
    "mar",
    "apr",
    "may",
    "jun",
    "jul",
    "aug",
    "sep",
    "oct",
    "nov",
    "dec",
)
OSM_WEEKDAYS = ("mo", "tu", "we", "th", "fr", "sa", "su")
OSM_WEEKDAY_NAMES = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")

_MONTH = "(" + "|".join(MONTHS) + ")"
_WEEKDAY = "(" + "|".join(OSM_WEEKDAYS) + ")"
_DAY = r"(\d{1,2})(?![\d:])"

_COMMENT_RE = re.compile(r'"[^"]*"')
_DATE_RE = re.compile(
    rf"\b{_MONTH}(?![a-z])(?:\s*{_DAY})?(?:\s*-\s*(?:{_MONTH}(?![a-z])(?:\s*{_DAY})?|{_DAY}))?"
)
_WEEKDAY_RE = re.compile(
    rf"\b{_WEEKDAY}(?![a-z])(?:\[(-?[1-5])\])?(?:\s*-\s*{_WEEKDAY}(?![a-z]))?"
)
_TIME_RE = re.compile(r"\b(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\+?")
_HOLIDAY_RE = re.compile(r"\bph\b")
_UNSUPPORTED_RE = re.compile(r"\b(sh|week|easter|sunrise|sunset|dawn|dusk)\b|\b\d{4}\b")
_CLOSED_RE = re.compile(r"\b(off|closed|unknown)\b")
_OPEN_RE = re.compile(r"\bopen\b")
_ALWAYS_RE = re.compile(r"(?<![\d:])24/7(?!\d)")
# A comma after a time span followed by a selector starts an additional rule
_ADDITIONAL_RULE_RE = re.compile(r"(?<=\d:\d\d)\s*,\s*(?=[a-z\"])")


@dataclass(frozen=True, slots=True)
class _WeekdaySelector:
    start: int
    end: int
    nth: int | None

    def matches(self, day: date) -> bool:
        weekday = day.weekday()
        if self.start <= self.end:
            in_range = self.start <= weekday <= self.end
        else:
            in_range = weekday >= self.start or weekday <= self.end
        if not in_range:
            return False
        if self.nth is None:
            return True
        if self.nth > 0:
            return (day.day - 1) // 7 + 1 == self.nth
        return (day + timedelta(days=7 * -self.nth)).month != day.month and (
            day + timedelta(days=7 * (-self.nth - 1))
        ).month == day.month


@dataclass(frozen=True, slots=True)
class _DateSelector:
    start: tuple[int, int]
    end: tuple[int, int]

    def matches(self, day: date) -> bool:
        current = (day.month, day.day)
        if self.start <= self.end:
            return self.start <= current <= self.end
        return current >= self.start or current <= self.end


@dataclass(frozen=True, slots=True)
class _Rule:
    dates: tuple[_DateSelector, ...]
    weekdays: tuple[_WeekdaySelector, ...]
    holiday: bool
    unsupported: bool
    # None: the rule only selects days and keeps their hours
    intervals: tuple[tuple[int, int], ...] | None
    additional: bool

    def matches(self, day: date, is_holiday: bool) -> bool:
        if self.unsupported:
            return False
        if self.dates and not any(sel.matches(day) for sel in self.dates):
            return False
        if self.weekdays or self.holiday:
            return any(sel.matches(day) for sel in self.weekdays) or (
                self.holiday and is_holiday
            )
        return True


def _parse_dates(text: str) -> tuple[_DateSelector, ...]:
    selectors = []
    for match in _DATE_RE.finditer(text):
        month1, day1, month2, day2, day_end = match.groups()
        start_month = MONTHS.index(month1) + 1
        start = (start_month, int(day1) if day1 else 1)
        if month2:
            end = (MONTHS.index(month2) + 1, int(day2) if day2 else 31)
        elif day_end:
            end = (start_month, int(day_end))
        elif day1:
            end = start
        else:
            end = (start_month, 31)
        selectors.append(_DateSelector(start, end))
    return tuple(selectors)


def _parse_weekdays(text: str) -> tuple[_WeekdaySelector, ...]:
    selectors = []
    for match in _WEEKDAY_RE.finditer(text):
        first, nth, last = match.groups()
        start = OSM_WEEKDAYS.index(first)
        end = OSM_WEEKDAYS.index(last) if last else start
        selectors.append(_WeekdaySelector(start, end, int(nth) if nth else None))
    return tuple(selectors)


def _valid_clock(hour: int, minute: int, *, allow_24: bool) -> bool:
    if not 0 <= minute <= 59:
        return False
    return 0 <= hour <= 23 or (allow_24 and hour == 24 and minute == 0)


def _parse_intervals(text: str) -> tuple[tuple[int, int], ...] | None:
    if _CLOSED_RE.search(text):
        return ()
    if _ALWAYS_RE.search(text):
        return ((0, MINUTES_PER_DAY),)
    intervals = []
    for start_h_str, start_m_str, end_h_str, end_m_str in _TIME_RE.findall(text):
        start_h, start_m = int(start_h_str), int(start_m_str)
        end_h, end_m = int(end_h_str), int(end_m_str)
        if not _valid_clock(start_h, start_m, allow_24=False) or not _valid_clock(
            end_h, end_m, allow_24=True
        ):
            continue
        start = start_h * 60 + start_m
        end = end_h * 60 + end_m
        if start == end:
            continue
        if end < start:
            end += MINUTES_PER_DAY
        intervals.append((start, end))
    if intervals:
        return tuple(intervals)
    if _OPEN_RE.search(text):
        return ((0, MINUTES_PER_DAY),)
    return None


def _parse_rule(text: str, *, additional: bool) -> _Rule:
    times_removed = _TIME_RE.sub(" ", text)
    return _Rule(
        dates=_parse_dates(times_removed),
        weekdays=_parse_weekdays(times_removed),
        holiday=bool(_HOLIDAY_RE.search(times_removed)),
        unsupported=bool(_UNSUPPORTED_RE.search(_ALWAYS_RE.sub(" ", times_removed))),
        intervals=_parse_intervals(text),
        additional=additional,
    )


@lru_cache(maxsize=256)
def parse_rules(expression: str) -> tuple[_Rule, ...]:
    """Rules of an expression, empty if it contains none."""
    text = _COMMENT_RE.sub(" ", expression.lower())
    rules = []
    for part in re.split(r";|\|\|", text):
        for index, rule_text in enumerate(_ADDITIONAL_RULE_RE.split(part)):
            if rule_text.strip():
                rules.append(_parse_rule(rule_text.strip(), additional=index > 0))
    return tuple(rules)


def is_valid(expression: str) -> bool:
    """Whether an expression has at least one rule that sets opening hours."""
    return any(rule.intervals is not None for rule in parse_rules(expression))


@dataclass(frozen=True, slots=True)
class OpeningStatus:
    """Result of an evaluation."""

    is_open: bool
    # Next opening or closing, None if there is none within the lookahead
    next_change: datetime | None


class OpeningHours:
    """Opening hours of one expression."""

    def __init__(
        self,
        expression: str | None,
        is_holiday: Callable[[date], bool] | None = None,
    ) -> None:
        """Parse the expression."""
        self.expression = (expression or "").strip()
        self._rules = parse_rules(self.expression)
        self._is_holiday = is_holiday or (lambda _day: False)

    @property
    def is_empty(self) -> bool:
        """Whether the expression sets no opening hours at all."""
        return all(rule.intervals is None for rule in self._rules)

    def intervals_for_date(self, day: date) -> list[tuple[int, int]]:
        """Open intervals of a day in minutes after midnight.

        The end of an interval past midnight is greater than 1440.
        """
        is_holiday = self._is_holiday(day)
        intervals: list[tuple[int, int]] = []
        for rule in self._rules:
            if rule.intervals is None or not rule.matches(day, is_holiday):
                continue
            if rule.additional:
                intervals = [*intervals, *rule.intervals]
            else:
                intervals = list(rule.intervals)
        return sorted(intervals)

    def status(self, now: datetime, lookahead_days: int) -> OpeningStatus:
        """Whether it is open at a time and when this changes next."""
        zone = now.tzinfo
        today = now.date()
        spans: list[tuple[datetime, datetime]] = []
        for offset in range(-1, lookahead_days + 1):
            day = today + timedelta(days=offset)
            midnight = datetime.combine(day, time(), tzinfo=zone)
            spans.extend(
                (
                    (midnight + timedelta(minutes=start)).astimezone(UTC),
                    (midnight + timedelta(minutes=end)).astimezone(UTC),
                )
                for start, end in self.intervals_for_date(day)
            )
        spans.sort()
        merged: list[list[datetime]] = []
        for start, end in spans:
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])

        horizon = datetime.combine(
            today + timedelta(days=lookahead_days + 1), time(), tzinfo=zone
        ).astimezone(UTC)
        now_utc = now.astimezone(UTC)
        for start, end in merged:
            if start <= now_utc < end:
                change = None if end >= horizon else end.astimezone(zone)
                return OpeningStatus(True, change)
            if start > now_utc:
                return OpeningStatus(False, start.astimezone(zone))
        return OpeningStatus(False, None)


def _format_minutes(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _parse_time(value: Any) -> int | None:
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", value.strip())
    if match is None:
        return None
    hour, minute = int(match[1]), int(match[2])
    second = int(match[3]) if match[3] is not None else 0
    if not _valid_clock(hour, minute, allow_24=True) or not 0 <= second <= 59:
        return None
    return hour * 60 + minute


def schedule_day_span(day: Mapping[str, Any]) -> tuple[int, int] | None:
    """Opening span of one day of the weekday schedule, None if closed.

    A closing time of 00:00 means midnight, a closing time before the opening
    time a span past midnight. Equal times mean closed.
    """
    start = _parse_time(day.get("open"))
    end = _parse_time(day.get("close"))
    if start is None or end is None or start == end:
        return None
    if end == 0:
        end = MINUTES_PER_DAY
    return start, end


def schedule_to_expression(schedule: Mapping[str, Any], first_weekday: int) -> str:
    """Opening_hours expression of the weekday schedule.

    The schedule has the relative days "1" to "7", day "1" is the weekday with
    the index first_weekday (0 is Monday).
    """
    spans: dict[str, list[int]] = {}
    for day in range(7):
        span = schedule_day_span(schedule.get(str(day + 1)) or {})
        if span is None:
            continue
        start, end = span
        end_text = (
            "24:00"
            if end == MINUTES_PER_DAY
            else _format_minutes(end % MINUTES_PER_DAY)
        )
        text = f"{_format_minutes(start)}-{end_text}"
        spans.setdefault(text, []).append((day + first_weekday) % 7)

    parts = []
    for text, days in sorted(spans.items(), key=lambda item: min(item[1])):
        parts.append(f"{_format_days(sorted(days))} {text}")
    return "; ".join(parts)


def _format_days(days: list[int]) -> str:
    runs: list[list[int]] = []
    for day in days:
        if runs and day == runs[-1][-1] + 1:
            runs[-1].append(day)
        else:
            runs.append([day])
    texts = []
    for run in runs:
        if len(run) >= 3:
            texts.append(f"{OSM_WEEKDAY_NAMES[run[0]]}-{OSM_WEEKDAY_NAMES[run[-1]]}")
        else:
            texts.extend(OSM_WEEKDAY_NAMES[day] for day in run)
    return ",".join(texts)
