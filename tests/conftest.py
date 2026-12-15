"""Fixtures of the Point of Interest tests."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Generator
import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.point_of_interest.const import (
    CONF_CUSTOM_OPENING_HOURS,
    CONF_FIRST_WEEKDAY,
    CONF_OSM_SEARCH_STRING,
    CONF_POI_NAME,
    CONF_PRE_WARNING_TIME,
    CONF_SCHEDULE,
    CONF_SOURCE,
    DOMAIN,
    SOURCE_CONFIG_CUSTOM,
)

# Monday, 7 December 2026, 10:00 in Berlin
NOW = "2026-12-07 09:00:00+00:00"
TIME_ZONE = "Europe/Berlin"
HOURS = "Mo-Fr 08:00-18:00; Sa 09:00-13:00; PH off"
VERSION = json.loads(
    (
        Path(__file__).parents[1] / "custom_components/point_of_interest/manifest.json"
    ).read_text(encoding="utf-8")
)["version"]

type SetupEntry = Callable[..., Awaitable[MockConfigEntry]]


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable custom integrations in all tests."""


@pytest.fixture(autouse=True)
def no_rate_limit() -> Generator[None]:
    """Do not wait between Nominatim requests."""
    with patch(
        "custom_components.point_of_interest.osm.OSM_NOMINATIM_RATE_LIMIT_SECONDS", 0
    ):
        yield


@pytest.fixture
async def berlin(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Home Assistant in Germany on a Monday morning."""
    freezer.move_to(NOW)
    await hass.config.async_set_time_zone(TIME_ZONE)
    hass.config.country = "DE"
    hass.config.language = "en"


def options(**extra: Any) -> dict[str, Any]:
    """Options of an entry with the source "Manual: OSM format"."""
    return {
        CONF_SOURCE: SOURCE_CONFIG_CUSTOM,
        CONF_OSM_SEARCH_STRING: "",
        CONF_CUSTOM_OPENING_HOURS: HOURS,
        CONF_FIRST_WEEKDAY: "monday",
        CONF_PRE_WARNING_TIME: 30,
        CONF_SCHEDULE: {},
        **extra,
    }


@pytest.fixture
def make_entry(hass: HomeAssistant) -> Callable[..., MockConfigEntry]:
    """Create and add an entry named Bakery."""

    def make(name: str = "Bakery", **extra: Any) -> MockConfigEntry:
        entry = MockConfigEntry(
            domain=DOMAIN,
            title=name,
            data={CONF_POI_NAME: name},
            options=options(**extra),
        )
        entry.add_to_hass(hass)
        return entry

    return make


@pytest.fixture
def setup_entry(
    hass: HomeAssistant, berlin: None, make_entry: Callable[..., MockConfigEntry]
) -> SetupEntry:
    """Create, add and set up an entry."""

    async def setup(name: str = "Bakery", **extra: Any) -> MockConfigEntry:
        entry = make_entry(name, **extra)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        return entry

    return setup
