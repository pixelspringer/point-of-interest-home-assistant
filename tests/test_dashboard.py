"""Tests of the dashboard badge and card registration."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.point_of_interest.const import DOMAIN

from .conftest import VERSION


async def test_registers_script(hass: HomeAssistant) -> None:
    hass.config.components.add("frontend")
    hass.http = Mock(async_register_static_paths=AsyncMock())
    with patch(
        "custom_components.point_of_interest.dashboard.add_extra_js_url"
    ) as add_extra_js_url:
        assert await async_setup_component(hass, DOMAIN, {})

    [paths] = hass.http.async_register_static_paths.await_args.args
    assert paths[0].url_path == "/point_of_interest_frontend"
    assert (Path(paths[0].path) / "point-of-interest-cards.js").is_file()
    add_extra_js_url.assert_called_once_with(
        hass, f"/point_of_interest_frontend/point-of-interest-cards.js?v={VERSION}"
    )


async def test_without_frontend(hass: HomeAssistant) -> None:
    """Without the frontend, e.g. in a minimal setup, nothing is registered."""
    with patch(
        "custom_components.point_of_interest.dashboard.add_extra_js_url"
    ) as add_extra_js_url:
        assert await async_setup_component(hass, DOMAIN, {})
    add_extra_js_url.assert_not_called()
