"""Dashboard badge and card of Point of Interest.

The JavaScript in the frontend folder defines a badge and a card. Home
Assistant loads it on every page, so both appear in the dashboard editor
without adding a resource.
"""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url

# Defined in http.server since HA 2026.10, still exported by http
from homeassistant.components.http import (  # type: ignore[attr-defined, unused-ignore]
    StaticPathConfig,
)
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

URL_BASE = f"/{DOMAIN}_frontend"
SCRIPT = "point-of-interest-cards.js"


async def async_register_frontend(hass: HomeAssistant, version: str | None) -> None:
    """Serve the script and load it in the frontend."""
    if hass.http is None or "frontend" not in hass.config.components:
        _LOGGER.debug("Frontend not loaded, the dashboard elements are not available")
        return
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(
                URL_BASE, str(Path(__file__).parent / "frontend"), cache_headers=False
            )
        ]
    )
    # The version in the URL makes browsers load a new release
    add_extra_js_url(hass, f"{URL_BASE}/{SCRIPT}?v={version or 'dev'}")
