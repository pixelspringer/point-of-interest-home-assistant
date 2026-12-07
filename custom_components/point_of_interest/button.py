"""Button of Point of Interest."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PoiConfigEntry
from .entity import PoiEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the button."""
    async_add_entities([PoiLookupButton(entry.runtime_data, "query_opening_hours")])


class PoiLookupButton(PoiEntity, ButtonEntity):
    """Searches the opening hours on OpenStreetMap."""

    _attr_entity_category = EntityCategory.CONFIG

    async def async_press(self) -> None:
        """Search now."""
        await self.coordinator.async_lookup_opening_hours()
