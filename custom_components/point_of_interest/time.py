"""Time entities of the weekday schedule of Point of Interest."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_ACTIVE, CONF_CLOSE, CONF_OPEN, CONF_SCHEDULE, SCHEDULE_DAYS
from .coordinator import PoiConfigEntry, PoiCoordinator
from .entity import PoiEntity
from .opening_hours import schedule_day_span

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up an opening and a closing time per day."""
    coordinator = entry.runtime_data
    async_add_entities(
        PoiScheduleTime(coordinator, day, kind)
        for day in SCHEDULE_DAYS
        for kind in (CONF_OPEN, CONF_CLOSE)
    )


class PoiScheduleTime(PoiEntity, TimeEntity):
    """Opening or closing time of one day of the weekday schedule.

    A day is open when its times differ. A closing time of 00:00 means
    midnight, a closing time before the opening time a span past midnight.
    """

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: PoiCoordinator, day: str, kind: str) -> None:
        """Initialize."""
        super().__init__(coordinator, f"{day}_{kind}")
        self._day = day
        self._kind = kind
        self._attr_translation_key = f"schedule_{kind}"
        self._attr_translation_placeholders = {"day": day}

    @property
    def native_value(self) -> time | None:
        """Configured time."""
        value = ((self.option(CONF_SCHEDULE) or {}).get(self._day) or {}).get(
            self._kind
        )
        if not value:
            return None
        try:
            return time.fromisoformat(value)
        except ValueError:
            return None

    async def async_set_value(self, value: time) -> None:
        """Store the time."""
        schedule = {
            day: dict(config)
            for day, config in (self.option(CONF_SCHEDULE) or {}).items()
        }
        day = schedule.setdefault(self._day, {})
        day[self._kind] = value.strftime("%H:%M")
        day[CONF_ACTIVE] = schedule_day_span(day) is not None
        self.update_options({CONF_SCHEDULE: schedule})
