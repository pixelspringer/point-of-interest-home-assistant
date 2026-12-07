"""Sensors of Point of Interest."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_FIRST_WEEKDAY,
    CONF_SCHEDULE,
    DEFAULT_FIRST_WEEKDAY,
    MAX_STATE_LENGTH,
    OSM_ATTRIBUTION,
    OSM_STATUSES,
    WEEKDAYS,
)
from .coordinator import PoiConfigEntry, PoiCoordinator
from .entity import PoiEntity
from .opening_hours import schedule_to_expression

PARALLEL_UPDATES = 0


def _weekday_schedule(coordinator: PoiCoordinator) -> str | None:
    first_weekday = coordinator.option(CONF_FIRST_WEEKDAY, DEFAULT_FIRST_WEEKDAY)
    expression = schedule_to_expression(
        coordinator.option(CONF_SCHEDULE) or {},
        WEEKDAYS.index(first_weekday) if first_weekday in WEEKDAYS else 0,
    )
    return expression or None


def _osm_details(coordinator: PoiCoordinator) -> dict[str, Any]:
    return {
        "place": coordinator.osm_place,
        "queried_at": coordinator.osm_queried_at,
        "error": coordinator.osm_error,
    }


def _full_text(value: str | None) -> dict[str, Any]:
    """The complete text if the state had to be shortened."""
    if value is not None and len(value) > MAX_STATE_LENGTH:
        return {"full_text": value}
    return {}


@dataclass(frozen=True, kw_only=True)
class PoiSensorEntityDescription(SensorEntityDescription):
    """Description of a Point of Interest sensor."""

    value_fn: Callable[[PoiCoordinator], str | datetime | None]
    attributes_fn: Callable[[PoiCoordinator], dict[str, Any]] | None = None


SENSORS: tuple[PoiSensorEntityDescription, ...] = (
    PoiSensorEntityDescription(
        key="next_change",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda c: c.data.next_change,
    ),
    PoiSensorEntityDescription(
        key="text_short_with_time",
        value_fn=lambda c: c.data.texts.short_time,
    ),
    PoiSensorEntityDescription(
        key="text_short_with_duration",
        value_fn=lambda c: c.data.texts.short_duration,
    ),
    PoiSensorEntityDescription(
        key="text_long_with_time",
        value_fn=lambda c: c.data.texts.long_time,
    ),
    PoiSensorEntityDescription(
        key="text_long_with_duration",
        value_fn=lambda c: c.data.texts.long_duration,
    ),
    PoiSensorEntityDescription(
        key="weekday_schedule",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_weekday_schedule,
    ),
    PoiSensorEntityDescription(
        key="osm_status",
        device_class=SensorDeviceClass.ENUM,
        options=list(OSM_STATUSES),
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda c: c.osm_status,
        attributes_fn=_osm_details,
    ),
    PoiSensorEntityDescription(
        key="osm_opening_hours",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda c: c.osm_opening_hours,
        attributes_fn=lambda c: _full_text(c.osm_opening_hours),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    async_add_entities(
        PoiSensor(entry.runtime_data, description) for description in SENSORS
    )


class PoiSensor(PoiEntity, SensorEntity):
    """Sensor of a point of interest."""

    entity_description: PoiSensorEntityDescription

    def __init__(
        self, coordinator: PoiCoordinator, description: PoiSensorEntityDescription
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, description.key)
        self.entity_description = description
        if description.key.startswith("osm_"):
            self._attr_attribution = OSM_ATTRIBUTION

    @property
    def native_value(self) -> str | datetime | None:
        """State, shortened to the maximum length of a state."""
        value = self.entity_description.value_fn(self.coordinator)
        if isinstance(value, str) and len(value) > MAX_STATE_LENGTH:
            return value[: MAX_STATE_LENGTH - 1] + "…"
        return value

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Additional details."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator)
