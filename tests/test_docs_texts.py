"""The table of all texts in the documentation matches the behavior.

docs/<language>/entities.md has a table between the markers
"<!-- text-examples-start -->" and "<!-- text-examples-end -->". Every row
gives opening hours, advance notice and a time, and the four texts expected
at that time. This test calculates them and compares, so the documentation
cannot drift from the code.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import pytest

from custom_components.point_of_interest.coordinator import evaluate

DOCS = Path(__file__).parents[1] / "docs"
ZONE = ZoneInfo("Europe/Berlin")
# Monday of the week the rows without a date refer to
MONDAY = date(2026, 12, 7)
WEEKDAYS = {
    "en": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
    "de": ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"),
}
ANY_TIME = {"en": "any", "de": "beliebig"}
EMPTY = {"en": "*(empty)*", "de": "*(leer)*"}


def _rows(language: str) -> list[list[str]]:
    text = (DOCS / language / "entities.md").read_text(encoding="utf-8")
    table = text.split("<!-- text-examples-start -->")[1]
    table = table.split("<!-- text-examples-end -->")[0]
    lines = [line for line in table.strip().splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines[2:]]


def _moment(language: str, cell: str) -> datetime:
    if cell == ANY_TIME[language]:
        return datetime.combine(MONDAY, time(10), tzinfo=ZONE)
    weekday, *day, clock = cell.split()
    hour, minute = map(int, clock.split(":"))
    if day:
        if language == "de":
            day_number, month = map(int, day[0].rstrip(".").split("."))
        else:
            month, day_number = map(int, day[0].split("/"))
        moment = date(2026 if month == 12 else 2027, month, day_number)
        assert moment.weekday() == WEEKDAYS[language].index(weekday), cell
    else:
        moment = MONDAY + timedelta(days=WEEKDAYS[language].index(weekday))
    return datetime.combine(moment, time(hour, minute), tzinfo=ZONE)


CASES = [
    pytest.param(language, row, id=f"{language}-{index}")
    for language in WEEKDAYS
    for index, row in enumerate(_rows(language), start=1)
]


def test_tables_have_all_rows() -> None:
    assert len(_rows("en")) == len(_rows("de")) >= 12


@pytest.mark.parametrize(("language", "row"), CASES)
def test_documented_texts(language: str, row: list[str]) -> None:
    hours, notice, moment, *expected = row
    expression = "" if hours == EMPTY[language] else hours.strip("`")
    minutes = int(re.match(r"\d+", notice)[0])  # type: ignore[index]
    texts = evaluate(expression, _moment(language, moment), minutes, language).texts
    assert [
        texts.short_time,
        texts.short_duration,
        texts.long_time,
        texts.long_duration,
    ] == expected
