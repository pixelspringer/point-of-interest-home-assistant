"""Base entity of Point of Interest."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_ICON, DOMAIN, MANUFACTURER, MODEL, PLACE_ICON_ENTITIES
from .coordinator import PoiCoordinator


class PoiEntity(CoordinatorEntity[PoiCoordinator]):
    """Entity of the device of one point of interest."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PoiCoordinator, key: str) -> None:
        """Initialize."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._shows_place_icon = key in PLACE_ICON_ENTITIES
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=coordinator.poi_name,
            manufacturer=MANUFACTURER,
            model=MODEL,
            sw_version=coordinator.version,
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def icon(self) -> str | None:
        """Symbol chosen for the place, otherwise the one of icons.json."""
        if self._shows_place_icon and (icon := self.option(CONF_ICON)):
            return str(icon)
        return super().icon

    def option(self, key: str, default: Any = None) -> Any:
        """Option of the config entry."""
        return self.coordinator.option(key, default)

    def update_options(self, updates: dict[str, Any]) -> None:
        """Store changed options; the update listener calculates the status again."""
        entry = self.coordinator.config_entry
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, **updates}
        )
