"""Text entities of Point of Interest."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_CUSTOM_OPENING_HOURS,
    CONF_OSM_SEARCH_STRING,
    DOMAIN,
    MAX_STATE_LENGTH,
)
from .coordinator import PoiConfigEntry
from .entity import PoiEntity
from .opening_hours import is_valid

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the text entities."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            PoiSearchText(coordinator, "search_string"),
            PoiOpeningHoursText(coordinator, CONF_CUSTOM_OPENING_HOURS),
        ]
    )


class PoiSearchText(PoiEntity, TextEntity):
    """Search text for OpenStreetMap."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_max = MAX_STATE_LENGTH

    @property
    def native_value(self) -> str:
        """Search text."""
        return str(self.option(CONF_OSM_SEARCH_STRING) or "")

    async def async_set_value(self, value: str) -> None:
        """Store the search text, the next update searches again."""
        value = " ".join(value.split())
        if value == self.native_value:
            return
        await self.coordinator.async_reset_osm_status()
        self.update_options({CONF_OSM_SEARCH_STRING: value})


class PoiOpeningHoursText(PoiEntity, TextEntity):
    """Opening hours of the source "Manual: OSM format"."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_max = MAX_STATE_LENGTH

    @property
    def native_value(self) -> str:
        """Opening hours."""
        return str(self.option(CONF_CUSTOM_OPENING_HOURS) or "")

    async def async_set_value(self, value: str) -> None:
        """Store the opening hours if they can be read."""
        value = value.strip()
        if value and not is_valid(value):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_opening_hours",
                translation_placeholders={"value": value},
            )
        self.update_options({CONF_CUSTOM_OPENING_HOURS: value})
