"""Number of Point of Interest."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_PRE_WARNING_TIME, DEFAULT_PRE_WARNING_TIME, MAX_PRE_WARNING_TIME
from .coordinator import PoiConfigEntry
from .entity import PoiEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoiConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the number."""
    async_add_entities([PoiPreWarningNumber(entry.runtime_data, CONF_PRE_WARNING_TIME)])


class PoiPreWarningNumber(PoiEntity, NumberEntity):
    """Minutes before opening or closing in which "soon" applies."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_device_class = NumberDeviceClass.DURATION
    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 0
    _attr_native_max_value = MAX_PRE_WARNING_TIME
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES

    @property
    def native_value(self) -> float:
        """Configured minutes."""
        return float(self.option(CONF_PRE_WARNING_TIME, DEFAULT_PRE_WARNING_TIME))

    async def async_set_native_value(self, value: float) -> None:
        """Store the minutes."""
        self.update_options({CONF_PRE_WARNING_TIME: int(value)})
