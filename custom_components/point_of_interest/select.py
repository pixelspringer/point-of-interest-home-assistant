"""Selects of Point of Interest."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_FIRST_WEEKDAY,
    CONF_SOURCE,
    DEFAULT_FIRST_WEEKDAY,
    DEFAULT_SOURCE,
    SOURCES,
    WEEKDAYS,
)
from .coordinator import PoiConfigEntry, PoiCoordinator
from .entity import PoiEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the selects."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            PoiOptionSelect(coordinator, CONF_SOURCE, SOURCES, DEFAULT_SOURCE),
            PoiOptionSelect(
                coordinator, CONF_FIRST_WEEKDAY, WEEKDAYS, DEFAULT_FIRST_WEEKDAY
            ),
        ]
    )


class PoiOptionSelect(PoiEntity, SelectEntity):
    """Select that edits one option of the entry."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        coordinator: PoiCoordinator,
        key: str,
        options: tuple[str, ...],
        default: str,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, key)
        self._key = key
        self._default = default
        self._attr_options = list(options)

    @property
    def current_option(self) -> str:
        """Selected option."""
        value = self.option(self._key, self._default)
        return value if value in self.options else self._default

    async def async_select_option(self, option: str) -> None:
        """Store the option."""
        self.update_options({self._key: option})
