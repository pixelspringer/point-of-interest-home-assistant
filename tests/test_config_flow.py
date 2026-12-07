"""Tests of the config and options flow."""

from __future__ import annotations

from collections.abc import Callable, Generator
from typing import Any
from unittest.mock import patch

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.storage import Store
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.point_of_interest.const import (
    CONF_CUSTOM_OPENING_HOURS,
    CONF_HOLIDAY_SUBDIVISION,
    CONF_ICON,
    CONF_OSM_SEARCH_STRING,
    CONF_OSM_STATUS,
    CONF_POI_NAME,
    CONF_SOURCE,
    DOMAIN,
    OSM_NOMINATIM_URL,
    OSM_STATUS_FOUND,
    OSM_STATUS_NOT_FOUND,
    OSM_STATUS_NOT_QUERIED,
    SOURCE_CONFIG_CUSTOM,
    SOURCE_CONFIG_WEEKDAYS,
    SOURCE_OPENSTREETMAP,
)
from custom_components.point_of_interest.coordinator import (
    OSM_STORE_VERSION,
    osm_store_key,
)

from .conftest import HOURS, SetupEntry


def user_input(**extra: Any) -> dict[str, Any]:
    return {CONF_POI_NAME: "Bakery", CONF_SOURCE: SOURCE_CONFIG_WEEKDAYS, **extra}


@pytest.fixture
def mock_setup() -> Generator[None]:
    """Do not set up the created entries."""
    with patch(
        "custom_components.point_of_interest.async_setup_entry", return_value=True
    ):
        yield


@pytest.mark.usefixtures("mock_setup")
async def test_user_flow_osm(hass: HomeAssistant, berlin: None) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"] == {}
    assert CONF_OSM_SEARCH_STRING not in result["data_schema"].schema
    assert CONF_CUSTOM_OPENING_HOURS not in result["data_schema"].schema

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_POI_NAME: "  Bakery ",
            CONF_ICON: "mdi:food-croissant",
            CONF_SOURCE: SOURCE_OPENSTREETMAP,
        },
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "details"
    assert result["description_placeholders"] == {"country": "DE"}
    schema = result["data_schema"].schema
    assert CONF_OSM_SEARCH_STRING in schema
    assert CONF_CUSTOM_OPENING_HOURS not in schema
    assert CONF_HOLIDAY_SUBDIVISION in schema

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_OSM_SEARCH_STRING: " Bakery   Musterstadt ",
            CONF_HOLIDAY_SUBDIVISION: "NW",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Bakery"
    assert result["data"] == {CONF_POI_NAME: "Bakery"}
    options = result["options"]
    assert options[CONF_SOURCE] == SOURCE_OPENSTREETMAP
    assert options[CONF_OSM_SEARCH_STRING] == "Bakery Musterstadt"
    assert options[CONF_CUSTOM_OPENING_HOURS] == ""
    assert options[CONF_HOLIDAY_SUBDIVISION] == "NW"
    assert options[CONF_ICON] == "mdi:food-croissant"
    assert CONF_OSM_STATUS not in options


@pytest.mark.usefixtures("mock_setup")
async def test_user_flow_weekdays_skips_empty_details(hass: HomeAssistant) -> None:
    """Weekday schedule skips step 2 when the country has no subdivisions."""
    hass.config.country = None
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input()
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"][CONF_SOURCE] == SOURCE_CONFIG_WEEKDAYS
    assert result["options"][CONF_HOLIDAY_SUBDIVISION] is None


@pytest.mark.usefixtures("mock_setup")
async def test_user_flow_weekdays_with_subdivisions(
    hass: HomeAssistant, berlin: None
) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input()
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "details"
    schema = result["data_schema"].schema
    assert CONF_OSM_SEARCH_STRING not in schema
    assert CONF_CUSTOM_OPENING_HOURS not in schema
    assert CONF_HOLIDAY_SUBDIVISION in schema

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOLIDAY_SUBDIVISION: "BY"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"][CONF_HOLIDAY_SUBDIVISION] == "BY"


@pytest.mark.usefixtures("mock_setup")
@pytest.mark.parametrize(
    ("data", "errors"),
    [
        ({CONF_POI_NAME: "  "}, {CONF_POI_NAME: "name_required"}),
        ({CONF_POI_NAME: "pharmacy"}, {CONF_POI_NAME: "name_exists"}),
    ],
)
async def test_user_flow_step1_errors(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    data: dict[str, Any],
    errors: dict[str, str],
) -> None:
    hass.config.country = None
    make_entry("Pharmacy")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input(**data)
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"] == errors

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input()
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


@pytest.mark.usefixtures("mock_setup")
@pytest.mark.parametrize(
    ("source", "bad_details", "errors", "good_details"),
    [
        (
            SOURCE_OPENSTREETMAP,
            {CONF_OSM_SEARCH_STRING: "  "},
            {CONF_OSM_SEARCH_STRING: "search_required"},
            {CONF_OSM_SEARCH_STRING: "Bakery Musterstadt"},
        ),
        (
            SOURCE_CONFIG_CUSTOM,
            {CONF_CUSTOM_OPENING_HOURS: ""},
            {CONF_CUSTOM_OPENING_HOURS: "opening_hours_required"},
            {CONF_CUSTOM_OPENING_HOURS: HOURS},
        ),
        (
            SOURCE_CONFIG_CUSTOM,
            {CONF_CUSTOM_OPENING_HOURS: "Mo-Fr"},
            {CONF_CUSTOM_OPENING_HOURS: "invalid_opening_hours"},
            {CONF_CUSTOM_OPENING_HOURS: HOURS},
        ),
    ],
)
async def test_user_flow_step2_errors(
    hass: HomeAssistant,
    source: str,
    bad_details: dict[str, Any],
    errors: dict[str, str],
    good_details: dict[str, Any],
) -> None:
    hass.config.country = None
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input(**{CONF_SOURCE: source})
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "details"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], bad_details
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "details"
    assert result["errors"] == errors

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], good_details
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_options_flow(
    hass: HomeAssistant, setup_entry: SetupEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, json=[])
    entry = await setup_entry(**{CONF_OSM_STATUS: OSM_STATUS_FOUND})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    schema = result["data_schema"].schema
    assert CONF_HOLIDAY_SUBDIVISION in schema
    subdivisions = schema[CONF_HOLIDAY_SUBDIVISION].config["options"]
    assert "NW" in subdivisions
    assert result["description_placeholders"] == {"country": "DE"}

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_POI_NAME: "Bakery",
            CONF_SOURCE: SOURCE_OPENSTREETMAP,
            CONF_OSM_SEARCH_STRING: "Bakery Musterstadt",
            CONF_CUSTOM_OPENING_HOURS: HOURS,
            CONF_HOLIDAY_SUBDIVISION: "NW",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options[CONF_SOURCE] == SOURCE_OPENSTREETMAP
    assert entry.options[CONF_HOLIDAY_SUBDIVISION] == "NW"
    assert CONF_OSM_STATUS not in entry.options
    # A new search text is looked up again
    assert aioclient_mock.call_count == 1
    assert entry.runtime_data.osm_status == OSM_STATUS_NOT_FOUND


async def test_options_flow_rename(
    hass: HomeAssistant, setup_entry: SetupEntry
) -> None:
    entry = await setup_entry(**{CONF_OSM_STATUS: OSM_STATUS_FOUND})
    await setup_entry("Pharmacy")
    result = await hass.config_entries.options.async_init(entry.entry_id)
    base = {CONF_SOURCE: SOURCE_CONFIG_CUSTOM, CONF_CUSTOM_OPENING_HOURS: HOURS}

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_POI_NAME: "Pharmacy", **base}
    )
    assert result["errors"] == {CONF_POI_NAME: "name_exists"}

    old_coordinator = entry.runtime_data
    with patch.object(
        old_coordinator, "async_refresh", wraps=old_coordinator.async_refresh
    ) as refresh_spy:
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {CONF_POI_NAME: "Village bakery", **base}
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
    refresh_spy.assert_not_awaited()
    assert entry.title == "Village bakery"
    assert entry.options[CONF_HOLIDAY_SUBDIVISION] is None
    # Unchanged search text keeps the cached result
    assert entry.runtime_data.osm_status == OSM_STATUS_FOUND
    assert entry.runtime_data is not old_coordinator
    assert entry.runtime_data.poi_name == "Village bakery"


async def test_options_flow_rename_unloaded(
    hass: HomeAssistant, make_entry: Callable[..., MockConfigEntry]
) -> None:
    """Renaming and changing the search text of an unloaded entry updates title and store."""
    entry = make_entry()
    store: Store[dict[str, Any]] = Store(
        hass, OSM_STORE_VERSION, osm_store_key(entry.entry_id)
    )
    await store.async_save({CONF_OSM_STATUS: OSM_STATUS_FOUND})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_POI_NAME: "Village bakery",
            CONF_SOURCE: SOURCE_CONFIG_CUSTOM,
            CONF_OSM_SEARCH_STRING: "Village Bakery",
            CONF_CUSTOM_OPENING_HOURS: HOURS,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.title == "Village bakery"
    stored = await store.async_load()
    assert stored is not None
    assert stored[CONF_OSM_STATUS] == OSM_STATUS_NOT_QUERIED


async def test_options_flow_without_country(
    hass: HomeAssistant, setup_entry: SetupEntry
) -> None:
    entry = await setup_entry()
    hass.config.country = None
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert CONF_HOLIDAY_SUBDIVISION not in result["data_schema"].schema
    assert result["description_placeholders"] == {"country": "-"}


async def test_options_flow_icon(hass: HomeAssistant, setup_entry: SetupEntry) -> None:
    """The symbol of the place changes without reload and can be removed."""
    entry = await setup_entry()
    base = {
        CONF_POI_NAME: "Bakery",
        CONF_SOURCE: SOURCE_CONFIG_CUSTOM,
        CONF_CUSTOM_OPENING_HOURS: HOURS,
    }
    with_icon = (
        "binary_sensor.bakery_operating_status",
        "sensor.bakery_text_short_with_time",
    )
    without_icon = ("binary_sensor.bakery_closing_soon", "sensor.bakery_next_change")

    def icons(entity_ids: tuple[str, ...]) -> list[str | None]:
        return [hass.states.get(e).attributes.get("icon") for e in entity_ids]

    assert icons(with_icon) == [None, None]
    for icon, expected in (("mdi:food-croissant", "mdi:food-croissant"), (None, None)):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        data = {**base, CONF_ICON: icon} if icon else base
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], data
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
        assert entry.options[CONF_ICON] == expected
        assert icons(with_icon) == [expected, expected]
        assert icons(without_icon) == [None, None]
