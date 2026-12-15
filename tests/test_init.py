"""Tests of the setup, the coordinator and the entities."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import (
    ATTR_ENTITY_ID,
    STATE_OFF,
    STATE_ON,
    STATE_UNKNOWN,
    EntityCategory,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.point_of_interest.const import (
    CONF_CUSTOM_OPENING_HOURS,
    CONF_HOLIDAY_SUBDIVISION,
    CONF_OSM_OPENING_HOURS,
    CONF_OSM_PLACE,
    CONF_OSM_QUERIED_AT,
    CONF_OSM_SEARCH_STRING,
    CONF_OSM_STATUS,
    CONF_SCHEDULE,
    CONF_SOURCE,
    DOMAIN,
    OSM_NOMINATIM_URL,
    OSM_STATUS_ERROR,
    OSM_STATUS_FOUND,
    OSM_STATUS_NOT_CONFIGURED,
    OSM_STATUS_NOT_FOUND,
    OSM_STATUS_NOT_QUERIED,
    SOURCE_CONFIG_WEEKDAYS,
    SOURCE_OPENSTREETMAP,
)
from custom_components.point_of_interest.coordinator import (
    OSM_STORE_VERSION,
    osm_store_key,
)
from custom_components.point_of_interest.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import HOURS, VERSION, SetupEntry

OSM_PLACE = {
    "display_name": "Bakery, Main Street, Musterstadt",
    "extratags": {"opening_hours": "Mo-Su 06:00-12:00"},
}
OSM = {
    CONF_SOURCE: SOURCE_OPENSTREETMAP,
    CONF_OSM_SEARCH_STRING: "Bakery Musterstadt",
}


def state(hass: HomeAssistant, entity_id: str) -> Any:
    current = hass.states.get(entity_id)
    assert current is not None, entity_id
    return current


async def call(
    hass: HomeAssistant, domain: str, service: str, entity_id: str, **data: Any
) -> None:
    await hass.services.async_call(
        domain, service, {ATTR_ENTITY_ID: entity_id, **data}, blocking=True
    )
    await hass.async_block_till_done()


async def move(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    local: str,
    *,
    refresh: bool = True,
) -> None:
    """Move to a local time and let the scheduled update run.

    After jumps of days the timer of the coordinator does not fire in every
    Home Assistant release, so the entries are refreshed as well.
    """
    moment = dt_util.parse_datetime(local)
    assert moment is not None
    freezer.move_to(
        dt_util.as_utc(moment.replace(tzinfo=dt_util.get_default_time_zone()))
    )
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    if refresh:
        for entry in hass.config_entries.async_entries(DOMAIN):
            await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()


async def test_setup_and_states(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    entry = await setup_entry()
    assert entry.state is ConfigEntryState.LOADED

    [device] = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    assert device is not None
    assert device.name == "Bakery"
    assert device.sw_version == VERSION
    assert device.entry_type is dr.DeviceEntryType.SERVICE
    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    assert len(entities) == 3 + 1 + 1 + 2 + 8 + 2 + 14

    status = state(hass, "binary_sensor.bakery_operating_status")
    assert status.state == STATE_ON
    assert status.attributes["opening_hours"] == HOURS
    assert status.attributes["source"] == "config_custom"
    assert status.attributes["text_short_with_time"] == "Closes today at 18:00"
    assert status.attributes["text_long_with_duration"] == "Open. Closes in 8 hours."
    assert state(hass, "binary_sensor.bakery_closing_soon").state == STATE_OFF
    assert state(hass, "binary_sensor.bakery_opening_soon").state == STATE_OFF
    assert state(hass, "sensor.bakery_next_change").state == "2026-12-07T17:00:00+00:00"
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Open. Closes today at 18:00."
    )
    assert (
        state(hass, "sensor.bakery_text_long_with_duration").state
        == "Open. Closes in 8 hours."
    )
    assert (
        state(hass, "sensor.bakery_text_short_with_duration").state
        == "Closes in 8 hours"
    )
    assert (
        state(hass, "sensor.bakery_text_short_with_time").state
        == "Closes today at 18:00"
    )
    assert (
        state(hass, "sensor.bakery_weekday_schedule_as_osm_format").state
        == STATE_UNKNOWN
    )
    assert (
        state(hass, "sensor.bakery_osm_search_result").state == OSM_STATUS_NOT_QUERIED
    )
    registry = er.async_get(hass)
    found_hours_entry = registry.async_get(
        "sensor.bakery_osm_search_found_opening_hours"
    )
    assert found_hours_entry is not None
    assert found_hours_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get("sensor.bakery_osm_search_found_opening_hours") is None
    button_entry = registry.async_get("button.bakery_osm_search_search_now")
    assert button_entry is not None
    assert button_entry.entity_category is EntityCategory.CONFIG
    assert state(hass, "number.bakery_advance_notice_for_soon").state == "30.0"
    assert state(hass, "select.bakery_opening_hours_source").state == "config_custom"
    assert state(hass, "select.bakery_weekday_schedule_first_day").state == "monday"
    assert state(hass, "text.bakery_osm_format_opening_hours").state == HOURS
    assert state(hass, "text.bakery_osm_search_search_text").state == ""
    assert state(hass, "time.bakery_weekday_schedule_day_1_from").state == STATE_UNKNOWN

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_status_follows_time(
    hass: HomeAssistant, setup_entry: SetupEntry, freezer: FrozenDateTimeFactory
) -> None:
    await setup_entry()
    await move(hass, freezer, "2026-12-07 17:40:00", refresh=False)
    assert state(hass, "binary_sensor.bakery_closing_soon").state == STATE_ON
    assert (
        state(hass, "sensor.bakery_text_short_with_duration").state
        == "Closes soon, in 20 minutes"
    )

    await move(hass, freezer, "2026-12-07 18:00:00", refresh=False)
    assert state(hass, "binary_sensor.bakery_operating_status").state == STATE_OFF
    assert state(hass, "binary_sensor.bakery_closing_soon").state == STATE_OFF
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Closed. Opens tomorrow at 08:00."
    )

    await move(hass, freezer, "2026-12-08 07:45:00")
    assert state(hass, "binary_sensor.bakery_opening_soon").state == STATE_ON


async def test_public_holidays(
    hass: HomeAssistant, setup_entry: SetupEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Christmas Day (Friday) is a public holiday in Germany."""
    await setup_entry()
    await move(hass, freezer, "2026-12-25 10:00:00")
    assert state(hass, "binary_sensor.bakery_operating_status").state == STATE_OFF
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Closed. Opens on Monday at 08:00."
    )
    # Next year's holidays are loaded once they are needed
    await move(hass, freezer, "2027-01-01 10:00:00")
    assert state(hass, "binary_sensor.bakery_operating_status").state == STATE_OFF


async def test_holidays_of_a_region(
    hass: HomeAssistant, setup_entry: SetupEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Epiphany (6 January) is a holiday in Bavaria only."""
    entry = await setup_entry(
        **{CONF_CUSTOM_OPENING_HOURS: "Mo-Su 08:00-18:00; PH off"}
    )
    await move(hass, freezer, "2027-01-06 10:00:00")
    assert state(hass, "binary_sensor.bakery_operating_status").state == STATE_ON

    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_HOLIDAY_SUBDIVISION: "BY"}
    )
    await hass.async_block_till_done()
    assert entry.runtime_data.holiday_region == ("DE", "BY")
    assert state(hass, "binary_sensor.bakery_operating_status").state == STATE_OFF


async def test_unsupported_holidays(
    hass: HomeAssistant, setup_entry: SetupEntry, caplog: pytest.LogCaptureFixture
) -> None:
    hass.config.country = "XX"
    await setup_entry()
    assert "Public holidays of XX" in caplog.text
    assert state(hass, "binary_sensor.bakery_operating_status").state == STATE_ON


async def test_without_country(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    hass.config.country = None
    entry = await setup_entry()
    assert not entry.runtime_data.is_holiday(dt_util.now().date())


async def test_config_entities(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    entry = await setup_entry()

    await call(
        hass, "number", "set_value", "number.bakery_advance_notice_for_soon", value=600
    )
    assert entry.options["pre_warning_time"] == 600
    assert state(hass, "binary_sensor.bakery_closing_soon").state == STATE_ON

    with pytest.raises(ServiceValidationError):
        await call(
            hass,
            "text",
            "set_value",
            "text.bakery_osm_format_opening_hours",
            value="every day",
        )
    await call(
        hass,
        "text",
        "set_value",
        "text.bakery_osm_format_opening_hours",
        value=" 24/7 ",
    )
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Open. Around the clock."
    )

    await call(
        hass,
        "select",
        "select_option",
        "select.bakery_opening_hours_source",
        option=SOURCE_CONFIG_WEEKDAYS,
    )
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Closed. No opening hours."
    )

    # Day 1 is Sunday, so day 2 is today (Monday)
    await call(
        hass,
        "select",
        "select_option",
        "select.bakery_weekday_schedule_first_day",
        option="sunday",
    )
    await call(
        hass,
        "time",
        "set_value",
        "time.bakery_weekday_schedule_day_2_from",
        time="09:00:00",
    )
    assert entry.options[CONF_SCHEDULE] == {"2": {"open": "09:00", "active": False}}
    await call(
        hass,
        "time",
        "set_value",
        "time.bakery_weekday_schedule_day_2_until",
        time="12:30:00",
    )
    assert entry.options[CONF_SCHEDULE]["2"]["active"] is True
    assert state(hass, "time.bakery_weekday_schedule_day_2_from").state == "09:00:00"
    assert (
        state(hass, "sensor.bakery_weekday_schedule_as_osm_format").state
        == "Mo 09:00-12:30"
    )
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Open. Closes soon at 12:30."
    )


async def test_invalid_stored_values(
    hass: HomeAssistant, setup_entry: SetupEntry
) -> None:
    await setup_entry(
        **{
            CONF_SOURCE: "removed",
            "first_weekday": "someday",
            CONF_SCHEDULE: {"1": {"open": "9 am", "close": "18:00"}},
        }
    )
    assert (
        state(hass, "select.bakery_opening_hours_source").state
        == SOURCE_CONFIG_WEEKDAYS
    )
    assert state(hass, "select.bakery_weekday_schedule_first_day").state == "monday"
    assert state(hass, "time.bakery_weekday_schedule_day_1_from").state == STATE_UNKNOWN
    assert (
        state(hass, "sensor.bakery_weekday_schedule_as_osm_format").state
        == STATE_UNKNOWN
    )


async def test_lookup_on_setup(
    hass: HomeAssistant, setup_entry: SetupEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, json=[OSM_PLACE])
    entry = await setup_entry(**OSM)
    await hass.async_block_till_done()

    assert aioclient_mock.call_count == 1
    assert entry.runtime_data.osm_status == OSM_STATUS_FOUND
    assert CONF_OSM_STATUS not in entry.options
    assert CONF_OSM_OPENING_HOURS not in entry.options
    assert CONF_OSM_PLACE not in entry.options
    assert CONF_OSM_QUERIED_AT not in entry.options
    search = state(hass, "sensor.bakery_osm_search_result")
    assert search.state == OSM_STATUS_FOUND
    assert search.attributes["place"] == OSM_PLACE["display_name"]
    assert search.attributes["error"] is None
    assert search.attributes["attribution"] == "Data © OpenStreetMap contributors, ODbL"
    assert entry.runtime_data.osm_opening_hours == "Mo-Su 06:00-12:00"
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Open. Closes today at 12:00."
    )

    # A new search text is looked up again
    aioclient_mock.clear_requests()
    aioclient_mock.get(OSM_NOMINATIM_URL, json=[])
    await call(
        hass,
        "text",
        "set_value",
        "text.bakery_osm_search_search_text",
        value="Bakery  Musterstadt",
    )
    assert aioclient_mock.call_count == 0
    await call(
        hass,
        "text",
        "set_value",
        "text.bakery_osm_search_search_text",
        value="Other bakery",
    )
    await hass.async_block_till_done()
    assert aioclient_mock.call_count == 1
    assert entry.runtime_data.osm_status == OSM_STATUS_NOT_FOUND
    assert (
        state(hass, "sensor.bakery_text_long_with_time").state
        == "Closed. No opening hours."
    )


@pytest.mark.parametrize(
    ("status", "age", "searched"),
    [
        (OSM_STATUS_FOUND, timedelta(days=8), True),
        (OSM_STATUS_FOUND, timedelta(days=6), False),
        (OSM_STATUS_NOT_FOUND, timedelta(days=8), True),
        (OSM_STATUS_ERROR, timedelta(hours=2), True),
        (OSM_STATUS_ERROR, timedelta(minutes=10), False),
        (OSM_STATUS_FOUND, None, True),
    ],
)
async def test_lookup_again(
    hass: HomeAssistant,
    setup_entry: SetupEntry,
    aioclient_mock: AiohttpClientMocker,
    status: str,
    age: timedelta | None,
    searched: bool,
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, json=[OSM_PLACE])
    queried_at = (dt_util.utcnow() - age).isoformat() if age else None
    await setup_entry(
        **OSM, **{CONF_OSM_STATUS: status, CONF_OSM_QUERIED_AT: queried_at}
    )
    await hass.async_block_till_done()
    assert aioclient_mock.call_count == (1 if searched else 0)


async def test_no_lookup_without_search_text(
    hass: HomeAssistant, setup_entry: SetupEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    entry = await setup_entry(**{**OSM, CONF_OSM_SEARCH_STRING: " "})
    await hass.async_block_till_done()
    assert aioclient_mock.call_count == 0

    await call(hass, "button", "press", "button.bakery_osm_search_search_now")
    assert entry.runtime_data.osm_status == OSM_STATUS_NOT_CONFIGURED
    assert aioclient_mock.call_count == 0


async def test_button_errors(
    hass: HomeAssistant, setup_entry: SetupEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, json=[OSM_PLACE])
    entry = await setup_entry(**{CONF_OSM_SEARCH_STRING: "Bakery"})
    await call(hass, "button", "press", "button.bakery_osm_search_search_now")
    assert entry.runtime_data.osm_opening_hours == "Mo-Su 06:00-12:00"

    aioclient_mock.clear_requests()
    aioclient_mock.get(OSM_NOMINATIM_URL, status=503)
    with pytest.raises(HomeAssistantError, match="HTTP 503"):
        await call(hass, "button", "press", "button.bakery_osm_search_search_now")
    await hass.async_block_till_done()
    # The last result is kept
    assert entry.runtime_data.osm_status == OSM_STATUS_ERROR
    assert entry.runtime_data.osm_opening_hours == "Mo-Su 06:00-12:00"
    search = state(hass, "sensor.bakery_osm_search_result")
    assert search.state == OSM_STATUS_ERROR
    assert "HTTP 503" in search.attributes["error"]


async def test_background_lookup_error(
    hass: HomeAssistant, setup_entry: SetupEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, status=500)
    entry = await setup_entry(**OSM)
    await hass.async_block_till_done()
    assert entry.runtime_data.osm_status == OSM_STATUS_ERROR
    assert CONF_OSM_STATUS not in entry.options
    assert entry.state is ConfigEntryState.LOADED


async def test_long_opening_hours(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    hours = "; ".join(f"Dec {day:02d} 08:00-18:00" for day in range(1, 31))
    entry = await setup_entry(
        **{CONF_OSM_OPENING_HOURS: hours, CONF_OSM_STATUS: OSM_STATUS_FOUND}
    )
    registry = er.async_get(hass)
    registry.async_update_entity(
        "sensor.bakery_osm_search_found_opening_hours", disabled_by=None
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    sensor = state(hass, "sensor.bakery_osm_search_found_opening_hours")
    assert len(sensor.state) == 255
    assert sensor.state.endswith("…")
    assert sensor.attributes["full_text"] == hours


async def test_osm_store_migration_and_cleanup(
    hass: HomeAssistant, setup_entry: SetupEntry
) -> None:
    """Legacy OSM cache keys migrate from options to Store and are cleaned up on removal."""
    entry = await setup_entry(
        **{
            CONF_OSM_STATUS: OSM_STATUS_FOUND,
            CONF_OSM_OPENING_HOURS: "Mo-Fr 08:00-18:00",
            CONF_OSM_PLACE: "Bakery, Main Street",
        }
    )
    assert CONF_OSM_STATUS not in entry.options
    assert CONF_OSM_OPENING_HOURS not in entry.options
    assert CONF_OSM_PLACE not in entry.options
    assert entry.runtime_data.osm_status == OSM_STATUS_FOUND
    assert entry.runtime_data.osm_opening_hours == "Mo-Fr 08:00-18:00"
    assert entry.runtime_data.osm_place == "Bakery, Main Street"

    store: Store[dict[str, Any]] = Store(
        hass, OSM_STORE_VERSION, osm_store_key(entry.entry_id)
    )
    stored = await store.async_load()
    assert stored is not None
    assert stored[CONF_OSM_OPENING_HOURS] == "Mo-Fr 08:00-18:00"

    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    fresh_store: Store[dict[str, Any]] = Store(
        hass, OSM_STORE_VERSION, osm_store_key(entry.entry_id)
    )
    assert await fresh_store.async_load() is None


async def test_rename_reloads(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    entry = await setup_entry()
    coordinator = entry.runtime_data
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "poi_name": "Café"}
    )
    await hass.async_block_till_done()
    assert entry.runtime_data is not coordinator
    assert entry.title == "Café"
    [device] = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    assert device is not None
    assert device.name == "Café"


async def test_language(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    """Names, entity IDs and texts follow the language of Home Assistant."""
    hass.config.language = "de"
    await setup_entry()
    assert (
        state(hass, "sensor.bakery_text_lang_mit_uhrzeit").state
        == "Geöffnet. Schließt heute um 18:00."
    )
    assert hass.states.get("time.bakery_wochenplan_tag_1_ab") is not None


async def test_diagnostics(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    entry = await setup_entry(
        **{
            CONF_OSM_SEARCH_STRING: "Dr. Example, Main Street 1",
            CONF_OSM_STATUS: OSM_STATUS_FOUND,
            CONF_OSM_PLACE: "Dr. Example, Main Street 1, Musterstadt",
            CONF_OSM_OPENING_HOURS: "Mo-Fr 08:00-12:00",
        }
    )
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["entry"]["title"] == "**REDACTED**"
    assert diagnostics["entry"]["data"]["poi_name"] == "**REDACTED**"
    assert diagnostics["entry"]["options"][CONF_OSM_SEARCH_STRING] == "**REDACTED**"
    assert diagnostics["entry"]["options"]["custom_opening_hours"] == HOURS
    assert diagnostics["osm_cache"][CONF_OSM_PLACE] == "**REDACTED**"
    assert diagnostics["osm_cache"][CONF_OSM_STATUS] == OSM_STATUS_FOUND
    assert diagnostics["osm_cache"][CONF_OSM_OPENING_HOURS] == "Mo-Fr 08:00-12:00"
    assert diagnostics["holidays"] == {"country": "DE", "subdivision": None}
    assert diagnostics["data"]["is_open"] is True
    assert diagnostics["data"]["next_change"] == "2026-12-07T18:00:00+01:00"
    assert diagnostics["version"] == VERSION
