"""Binary sensors of Point of Interest."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

# Exported from the const module only since HA 2026.10
from homeassistant.components.binary_sensor import (  # type: ignore[attr-defined, unused-ignore]
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import TEXT_ATTRIBUTES
from .coordinator import PoiConfigEntry, PoiCoordinator, PoiData
from .entity import PoiEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class PoiBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Description of a Point of Interest binary sensor."""

    is_on_fn: Callable[[PoiData], bool]
    attributes_fn: Callable[[PoiData], dict[str, Any]] | None = None


BINARY_SENSORS: tuple[PoiBinarySensorEntityDescription, ...] = (
    PoiBinarySensorEntityDescription(
        key="operating_status",
        device_class=BinarySensorDeviceClass.OPENING,
        is_on_fn=lambda data: data.is_open,
        attributes_fn=lambda data: {
            "source": data.source,
            "opening_hours": data.opening_hours or None,
            "next_change": data.next_change.isoformat() if data.next_change else None,
            "text_short_with_time": data.texts.short_time,
            "text_short_with_duration": data.texts.short_duration,
            "text_long_with_time": data.texts.long_time,
            "text_long_with_duration": data.texts.long_duration,
        },
    ),
    PoiBinarySensorEntityDescription(
        key="closing_soon",
        is_on_fn=lambda data: data.closing_soon,
    ),
    PoiBinarySensorEntityDescription(
        key="opening_soon",
        is_on_fn=lambda data: data.opening_soon,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    async_add_entities(
        PoiBinarySensor(entry.runtime_data, description)
        for description in BINARY_SENSORS
    )


class PoiBinarySensor(PoiEntity, BinarySensorEntity):
    """Binary sensor of a point of interest."""

    entity_description: PoiBinarySensorEntityDescription
    # The texts change every minute and are already recorded by the text sensors
    _unrecorded_attributes = frozenset(TEXT_ATTRIBUTES)

    def __init__(
        self,
        coordinator: PoiCoordinator,
        description: PoiBinarySensorEntityDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        """Whether the condition applies."""
        return self.entity_description.is_on_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Additional details."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)
