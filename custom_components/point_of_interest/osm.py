"""Look up opening hours on OpenStreetMap with the Nominatim search API.

The public Nominatim service allows at most one request per second and
requires an identifying user agent, see
https://operations.osmfoundation.org/policies/nominatim/. All Point of
Interest entries share one rate limiter, so this holds for any number of
entries.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from http import HTTPStatus
import logging
import time
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util.hass_dict import HassKey

from .const import (
    DOMAIN,
    OSM_NOMINATIM_RATE_LIMIT_SECONDS,
    OSM_NOMINATIM_URL,
    OSM_REQUEST_TIMEOUT_SECONDS,
    REPOSITORY_URL,
)

_LOGGER = logging.getLogger(__name__)


class OsmLookupError(Exception):
    """The lookup failed, e.g. because Nominatim is not reachable."""


@dataclass(frozen=True, slots=True)
class OsmResult:
    """Result of a lookup."""

    opening_hours: str | None
    matched_query: str | None = None
    place: str | None = None


@dataclass
class _RateLimiter:
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    last_request: float = 0.0


_RATE_LIMITER: HassKey[_RateLimiter] = HassKey(f"{DOMAIN}_nominatim")


def candidate_queries(search: str) -> list[str]:
    """Search texts tried one after the other.

    Besides the text itself, shorter variants find places whose name in
    OpenStreetMap lacks some of the words: first and last word (often brand
    and town), the text without one of the middle words, and the first two
    words with the last one.
    """
    words = search.split()
    if not words:
        return []
    queries = [" ".join(words)]
    if len(words) >= 3:
        queries.append(f"{words[0]} {words[-1]}")
        queries.extend(
            " ".join(words[:index] + words[index + 1 :])
            for index in range(1, len(words) - 1)
        )
        if len(words) > 3:
            queries.append(f"{words[0]} {words[1]} {words[-1]}")
    return list(dict.fromkeys(queries))


def _opening_hours(results: Any) -> tuple[str, str | None] | None:
    if not isinstance(results, list):
        return None
    for item in results:
        if not isinstance(item, dict):
            continue
        hours = (item.get("extratags") or {}).get("opening_hours")
        if isinstance(hours, str) and hours.strip():
            place = item.get("display_name")
            return hours.strip(), place if isinstance(place, str) else None
    return None


async def async_lookup(
    hass: HomeAssistant, search: str, version: str | None
) -> OsmResult:
    """Find the opening hours of the first place matching the search text."""
    limiter = hass.data.setdefault(_RATE_LIMITER, _RateLimiter())
    session = async_get_clientsession(hass)
    headers = {
        "User-Agent": f"PointOfInterestHomeAssistant/{version or 'dev'} (+{REPOSITORY_URL})",
        "Accept-Language": hass.config.language or "en",
    }
    timeout = aiohttp.ClientTimeout(total=OSM_REQUEST_TIMEOUT_SECONDS)
    for query in candidate_queries(search):
        params = {"q": query, "format": "jsonv2", "extratags": "1", "limit": "5"}
        async with limiter.lock:
            wait = (
                limiter.last_request
                + OSM_NOMINATIM_RATE_LIMIT_SECONDS
                - time.monotonic()
            )
            if wait > 0:
                await asyncio.sleep(wait)
            _LOGGER.debug("Searching OpenStreetMap for %r", query)
            try:
                async with session.get(
                    OSM_NOMINATIM_URL, params=params, headers=headers, timeout=timeout
                ) as response:
                    if response.status != HTTPStatus.OK:
                        raise OsmLookupError(
                            f"Nominatim answered with HTTP {response.status}"
                        )
                    results = await response.json(content_type=None)
            except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                raise OsmLookupError(str(err) or type(err).__name__) from err
            finally:
                limiter.last_request = time.monotonic()
        found = _opening_hours(results)
        if found is not None:
            hours, place = found
            _LOGGER.debug("Found opening hours %r for %r", hours, query)
            return OsmResult(hours, query, place)
    return OsmResult(None)
