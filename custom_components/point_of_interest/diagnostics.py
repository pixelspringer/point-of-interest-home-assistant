"""Diagnostics of Point of Interest.

The name and the search text can contain the name or address of a doctor or
another personal place, so they are redacted. The opening hours stay
visible, they are needed to understand a wrong status.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .const import CONF_OSM_PLACE, CONF_OSM_SEARCH_STRING, CONF_POI_NAME
from .coordinator import PoiConfigEntry

TO_REDACT = frozenset({CONF_POI_NAME, CONF_OSM_SEARCH_STRING, CONF_OSM_PLACE, "title"})


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: PoiConfigEntry
) -> dict[str, Any]:
    """Configuration and calculated status of an entry."""
    coordinator = entry.runtime_data
    data = asdict(coordinator.data)
    if data["next_change"] is not None:
        data["next_change"] = data["next_change"].isoformat()
    country, subdivision = coordinator.holiday_region
    return {
        "entry": async_redact_data(
            {
                "title": entry.title,
                "data": dict(entry.data),
                "options": dict(entry.options),
            },
            TO_REDACT,
        ),
        "version": coordinator.version,
        "language": hass.config.language,
        "time_zone": hass.config.time_zone,
        "holidays": {"country": country, "subdivision": subdivision},
        "osm_cache": async_redact_data(coordinator.osm_cache, TO_REDACT),
        "osm_error": coordinator.osm_error,
        "data": data,
    }
