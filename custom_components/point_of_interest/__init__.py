"""The Point of Interest integration: opening hours of places in Home Assistant."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import CONF_POI_NAME, DOMAIN
from .coordinator import (
    PoiConfigEntry,
    PoiCoordinator,
    async_remove_osm_store,
    get_option,
)
from .dashboard import async_register_frontend

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.TEXT,
    Platform.TIME,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Load the dashboard badge and card."""
    integration = await async_get_integration(hass, DOMAIN)
    await async_register_frontend(hass, str(integration.version))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PoiConfigEntry) -> bool:
    """Set up a point of interest."""
    poi_name = get_option(entry, CONF_POI_NAME) or entry.title
    if entry.title != poi_name:
        hass.config_entries.async_update_entry(entry, title=poi_name)
    integration = await async_get_integration(hass, DOMAIN)
    version = str(integration.version) if integration.version else None
    coordinator = PoiCoordinator(hass, entry, version)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: PoiConfigEntry) -> None:
    """Reload after renaming, otherwise only calculate the status again."""
    coordinator = entry.runtime_data
    if (get_option(entry, CONF_POI_NAME) or entry.title) != coordinator.poi_name:
        await hass.config_entries.async_reload(entry.entry_id)
    else:
        await coordinator.async_refresh()


async def async_unload_entry(hass: HomeAssistant, entry: PoiConfigEntry) -> bool:
    """Unload a point of interest."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: PoiConfigEntry) -> None:
    """Remove stored OpenStreetMap cache for a deleted point of interest."""
    await async_remove_osm_store(hass, entry.entry_id)
