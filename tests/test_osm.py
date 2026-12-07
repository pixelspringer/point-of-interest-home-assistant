"""Tests of the Nominatim client."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import aiohttp
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.point_of_interest.const import OSM_NOMINATIM_URL
from custom_components.point_of_interest.osm import (
    OsmLookupError,
    OsmResult,
    async_lookup,
    candidate_queries,
)

PLACE = {
    "display_name": "EDEKA, Grimmstraße, Greven",
    "extratags": {"opening_hours": "Mo-Sa 07:00-21:00"},
}


@pytest.mark.parametrize(
    ("search", "queries"),
    [
        ("", []),
        ("  EDEKA   Greven ", ["EDEKA Greven"]),
        (
            "EDEKA Schneider Greven",
            ["EDEKA Schneider Greven", "EDEKA Greven"],
        ),
        (
            "EDEKA Schneider Grimmstraße Greven",
            [
                "EDEKA Schneider Grimmstraße Greven",
                "EDEKA Greven",
                "EDEKA Grimmstraße Greven",
                "EDEKA Schneider Greven",
            ],
        ),
    ],
)
def test_candidate_queries(search: str, queries: list[str]) -> None:
    assert candidate_queries(search) == queries


def _params(query: str) -> dict[str, str]:
    return {"q": query, "format": "jsonv2", "extratags": "1", "limit": "5"}


async def test_found_with_shorter_query(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(
        OSM_NOMINATIM_URL, params=_params("EDEKA Schneider Greven"), json=[]
    )
    aioclient_mock.get(
        OSM_NOMINATIM_URL,
        params=_params("EDEKA Greven"),
        json=[{"display_name": "No hours", "extratags": None}, "junk", PLACE],
    )
    result = await async_lookup(hass, "EDEKA Schneider Greven", "1.0.0")
    assert result == OsmResult(
        "Mo-Sa 07:00-21:00", "EDEKA Greven", PLACE["display_name"]
    )
    assert aioclient_mock.call_count == 2
    headers = aioclient_mock.mock_calls[0][3]
    assert headers["User-Agent"].startswith(
        "PointOfInterestHomeAssistant/1.0.0 (+https://"
    )


async def test_not_found(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, json={"error": "unexpected"})
    assert await async_lookup(hass, "Nowhere", None) == OsmResult(None)


@pytest.mark.parametrize(
    "mock",
    [
        {"status": 429},
        {"exc": aiohttp.ClientError("connection refused")},
        {"exc": TimeoutError()},
        {"text": "<html>not json"},
    ],
)
async def test_errors(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, mock: dict
) -> None:
    aioclient_mock.get(OSM_NOMINATIM_URL, **mock)
    with pytest.raises(OsmLookupError):
        await async_lookup(hass, "EDEKA Greven", None)


async def test_rate_limit(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """Requests are at least one second apart, also across entries."""
    aioclient_mock.get(OSM_NOMINATIM_URL, json=[])
    with (
        patch(
            "custom_components.point_of_interest.osm.OSM_NOMINATIM_RATE_LIMIT_SECONDS",
            1.0,
        ),
        patch(
            "custom_components.point_of_interest.osm.asyncio.sleep", AsyncMock()
        ) as sleep,
    ):
        await async_lookup(hass, "EDEKA Schneider Greven", None)
        await async_lookup(hass, "EDEKA Greven", None)
    assert aioclient_mock.call_count == 3
    assert sleep.await_count == 2
    assert all(0 < call.args[0] <= 1 for call in sleep.await_args_list)
