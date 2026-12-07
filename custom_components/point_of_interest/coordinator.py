"""Coordinator that calculates the status of one point of interest."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
import logging
from typing import Any

import holidays
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CUSTOM_OPENING_HOURS,
    CONF_FIRST_WEEKDAY,
    CONF_HOLIDAY_SUBDIVISION,
    CONF_OSM_OPENING_HOURS,
    CONF_OSM_PLACE,
    CONF_OSM_QUERIED_AT,
    CONF_OSM_SEARCH_STRING,
    CONF_OSM_STATUS,
    CONF_POI_NAME,
    CONF_PRE_WARNING_TIME,
    CONF_SCHEDULE,
    CONF_SOURCE,
    DEFAULT_FIRST_WEEKDAY,
    DEFAULT_PRE_WARNING_TIME,
    DEFAULT_SOURCE,
    DOMAIN,
    LOOKAHEAD_DAYS,
    OSM_REFRESH_INTERVAL,
    OSM_RETRY_INTERVAL,
    OSM_STATUS_ERROR,
    OSM_STATUS_FOUND,
    OSM_STATUS_NOT_CONFIGURED,
    OSM_STATUS_NOT_FOUND,
    OSM_STATUS_NOT_QUERIED,
    SOURCE_CONFIG_CUSTOM,
    SOURCE_OPENSTREETMAP,
    UPDATE_INTERVAL,
    WEEKDAYS,
)
from .localization import StatusTexts, status_texts
from .opening_hours import OpeningHours, schedule_to_expression
from .osm import OsmLookupError, async_lookup

_LOGGER = logging.getLogger(__name__)

OSM_STORE_VERSION = 1
OSM_CACHE_KEYS = (
    CONF_OSM_STATUS,
    CONF_OSM_QUERIED_AT,
    CONF_OSM_PLACE,
    CONF_OSM_OPENING_HOURS,
)

type PoiConfigEntry = ConfigEntry[PoiCoordinator]


def osm_store_key(entry_id: str) -> str:
    """Storage key for the OpenStreetMap cache of one config entry."""
    return f"{DOMAIN}.{entry_id}"


def _default_osm_cache() -> dict[str, Any]:
    return {
        CONF_OSM_STATUS: OSM_STATUS_NOT_QUERIED,
        CONF_OSM_QUERIED_AT: None,
        CONF_OSM_PLACE: None,
        CONF_OSM_OPENING_HOURS: None,
    }


async def async_remove_osm_store(hass: HomeAssistant, entry_id: str) -> None:
    """Delete the OpenStreetMap cache store of a removed config entry."""
    store: Store[dict[str, Any]] = Store(
        hass, OSM_STORE_VERSION, osm_store_key(entry_id)
    )
    await store.async_remove()


async def async_reset_osm_store(hass: HomeAssistant, entry_id: str) -> None:
    """Mark the stored OpenStreetMap cache of an entry as not queried."""
    store: Store[dict[str, Any]] = Store(
        hass, OSM_STORE_VERSION, osm_store_key(entry_id)
    )
    stored = await store.async_load()
    cache = {**_default_osm_cache(), **(stored or {})}
    cache[CONF_OSM_STATUS] = OSM_STATUS_NOT_QUERIED
    await store.async_save(cache)


def get_option(entry: ConfigEntry, key: str, default: Any = None) -> Any:
    """Option of an entry, falling back to its data."""
    return entry.options.get(key, entry.data.get(key, default))


@dataclass(frozen=True, slots=True)
class PoiData:
    """Calculated status of a point of interest."""

    source: str
    opening_hours: str
    is_open: bool
    next_change: datetime | None
    texts: StatusTexts
    closing_soon: bool
    opening_soon: bool


def evaluate(
    expression: str,
    now: datetime,
    advance_notice_minutes: float,
    language: str,
    *,
    source: str = "",
    is_holiday: Callable[[date], bool] | None = None,
) -> PoiData:
    """Status of opening hours at a time."""
    hours = OpeningHours(expression, is_holiday)
    status = hours.status(now, LOOKAHEAD_DAYS)
    soon = status.next_change is not None and status.next_change.astimezone(
        UTC
    ) - now.astimezone(UTC) <= timedelta(minutes=advance_notice_minutes)
    return PoiData(
        source=source,
        opening_hours=hours.expression,
        is_open=status.is_open,
        next_change=status.next_change,
        texts=status_texts(
            language,
            status,
            now,
            soon=soon,
            has_opening_hours=not hours.is_empty,
            lookahead_days=LOOKAHEAD_DAYS,
        ),
        closing_soon=soon and status.is_open,
        opening_soon=soon and not status.is_open,
    )


class PoiCoordinator(DataUpdateCoordinator[PoiData]):
    """Calculates the status locally and looks up OpenStreetMap when needed."""

    config_entry: PoiConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: PoiConfigEntry, version: str | None
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {entry.title}",
            update_interval=UPDATE_INTERVAL,
        )
        self.version = version
        self.poi_name: str = get_option(entry, CONF_POI_NAME) or entry.title
        self.osm_error: str | None = None
        self._store: Store[dict[str, Any]] = Store(
            hass, OSM_STORE_VERSION, osm_store_key(entry.entry_id)
        )
        self._osm_cache: dict[str, Any] = _default_osm_cache()
        self._osm_cache_loaded = False
        self._lookup_lock = asyncio.Lock()
        self._lookup_running = False
        self._holiday_region: tuple[str | None, str | None] | None = None
        self._holidays: dict[int, frozenset[int]] = {}

    def option(self, key: str, default: Any = None) -> Any:
        """Option of the config entry."""
        return get_option(self.config_entry, key, default)

    @property
    def osm_status(self) -> str:
        """Status of the last OpenStreetMap lookup."""
        return str(self._osm_cache.get(CONF_OSM_STATUS) or OSM_STATUS_NOT_QUERIED)

    @property
    def osm_queried_at(self) -> str | None:
        """ISO timestamp of the last OpenStreetMap lookup."""
        value = self._osm_cache.get(CONF_OSM_QUERIED_AT)
        return str(value) if value is not None else None

    @property
    def osm_place(self) -> str | None:
        """Display name of the last found OpenStreetMap place."""
        value = self._osm_cache.get(CONF_OSM_PLACE)
        return str(value) if value is not None else None

    @property
    def osm_opening_hours(self) -> str | None:
        """Opening hours found on OpenStreetMap."""
        value = self._osm_cache.get(CONF_OSM_OPENING_HOURS)
        return str(value) if value is not None else None

    @property
    def osm_cache(self) -> dict[str, Any]:
        """Copy of the cached OpenStreetMap lookup data."""
        return dict(self._osm_cache)

    @property
    def holiday_region(self) -> tuple[str | None, str | None]:
        """Country of Home Assistant and the configured subdivision."""
        return self.hass.config.country, self.option(CONF_HOLIDAY_SUBDIVISION) or None

    def is_holiday(self, day: date) -> bool:
        """Whether a day is a public holiday."""
        return day.toordinal() in self._holidays.get(day.year, frozenset())

    async def _async_load_osm_cache(self) -> None:
        """Load the OpenStreetMap cache from storage, migrating legacy options."""
        if self._osm_cache_loaded:
            return
        stored = await self._store.async_load()
        legacy = {
            key: self.config_entry.options[key]
            for key in OSM_CACHE_KEYS
            if key in self.config_entry.options
        }
        if stored is not None:
            self._osm_cache = {**_default_osm_cache(), **stored}
        elif legacy:
            self._osm_cache = {**_default_osm_cache(), **legacy}
            await self._store.async_save(self._osm_cache)
        if legacy:
            cleaned = {
                key: value
                for key, value in self.config_entry.options.items()
                if key not in OSM_CACHE_KEYS
            }
            self.hass.config_entries.async_update_entry(
                self.config_entry, options=cleaned
            )
        self._osm_cache_loaded = True

    async def async_reset_osm_status(self) -> None:
        """Mark the OpenStreetMap cache as not queried so the next update searches."""
        await self._async_load_osm_cache()
        self._osm_cache[CONF_OSM_STATUS] = OSM_STATUS_NOT_QUERIED
        await self._store.async_save(self._osm_cache)

    async def _async_update_data(self) -> PoiData:
        """Calculate the status."""
        await self._async_load_osm_cache()
        await self._async_load_holidays()
        if self._lookup_due():
            self._lookup_running = True
            self.config_entry.async_create_background_task(
                self.hass,
                self._async_background_lookup(),
                f"{DOMAIN} OpenStreetMap lookup {self.poi_name}",
            )
        return self.calculate()

    async def _async_load_holidays(self) -> None:
        """Load the public holidays of this and the next year in the executor.

        The holidays library imports country modules on first use, which
        must not happen in the event loop.
        """
        region = self.holiday_region
        if region != self._holiday_region:
            self._holiday_region = region
            self._holidays = {}
        country, subdivision = region
        today = dt_util.now().date()
        years = {today.year, (today + timedelta(days=LOOKAHEAD_DAYS)).year}
        missing = sorted(years - self._holidays.keys())
        if not missing:
            return
        if not country:
            self._holidays.update(dict.fromkeys(missing, frozenset()))
            return

        def load() -> dict[int, frozenset[int]]:
            try:
                days = holidays.country_holidays(
                    country, subdiv=subdivision, years=missing
                )
            except NotImplementedError:
                _LOGGER.warning(
                    "Public holidays of %s %s are not supported, PH never matches",
                    country,
                    subdivision or "",
                )
                return dict.fromkeys(missing, frozenset())
            return {
                year: frozenset(day.toordinal() for day in days if day.year == year)
                for year in missing
            }

        self._holidays.update(await self.hass.async_add_executor_job(load))

    def calculate(self) -> PoiData:
        """Status at the current time."""
        now = dt_util.now()
        source = self.option(CONF_SOURCE, DEFAULT_SOURCE)
        if source == SOURCE_OPENSTREETMAP:
            expression = self.osm_opening_hours or ""
        elif source == SOURCE_CONFIG_CUSTOM:
            expression = self.option(CONF_CUSTOM_OPENING_HOURS) or ""
        else:
            first_weekday = self.option(CONF_FIRST_WEEKDAY, DEFAULT_FIRST_WEEKDAY)
            expression = schedule_to_expression(
                self.option(CONF_SCHEDULE) or {},
                WEEKDAYS.index(first_weekday) if first_weekday in WEEKDAYS else 0,
            )
        return evaluate(
            expression,
            now,
            self.option(CONF_PRE_WARNING_TIME, DEFAULT_PRE_WARNING_TIME),
            self.hass.config.language,
            source=source,
            is_holiday=self.is_holiday,
        )

    def _lookup_due(self) -> bool:
        """Whether OpenStreetMap has to be searched in the background."""
        if self._lookup_running or self.option(CONF_SOURCE) != SOURCE_OPENSTREETMAP:
            return False
        if not (self.option(CONF_OSM_SEARCH_STRING) or "").strip():
            return False
        status = self.osm_status
        if status in (OSM_STATUS_NOT_QUERIED, OSM_STATUS_NOT_CONFIGURED):
            return True
        queried_at = dt_util.parse_datetime(self.osm_queried_at or "")
        if queried_at is None:
            return True
        age = dt_util.utcnow() - queried_at
        if status == OSM_STATUS_ERROR:
            return age >= OSM_RETRY_INTERVAL
        return age >= OSM_REFRESH_INTERVAL

    async def _async_background_lookup(self) -> None:
        try:
            await self.async_lookup_opening_hours()
        except HomeAssistantError:
            pass
        finally:
            self._lookup_running = False

    async def async_lookup_opening_hours(self) -> None:
        """Search OpenStreetMap and store the result in the cache store.

        Raises HomeAssistantError if the search fails.
        """
        async with self._lookup_lock:
            await self._async_load_osm_cache()
            search = " ".join((self.option(CONF_OSM_SEARCH_STRING) or "").split())
            updates: dict[str, Any] = {
                CONF_OSM_QUERIED_AT: dt_util.utcnow().isoformat(),
                CONF_OSM_OPENING_HOURS: self.osm_opening_hours,
                CONF_OSM_PLACE: self.osm_place,
            }
            error: OsmLookupError | None = None
            if not search:
                updates[CONF_OSM_STATUS] = OSM_STATUS_NOT_CONFIGURED
            else:
                try:
                    result = await async_lookup(self.hass, search, self.version)
                except OsmLookupError as err:
                    _LOGGER.warning(
                        "Looking up the opening hours of %s failed: %s",
                        self.poi_name,
                        err,
                    )
                    error = err
                    updates[CONF_OSM_STATUS] = OSM_STATUS_ERROR
                else:
                    found = result.opening_hours is not None
                    updates[CONF_OSM_STATUS] = (
                        OSM_STATUS_FOUND if found else OSM_STATUS_NOT_FOUND
                    )
                    updates[CONF_OSM_OPENING_HOURS] = result.opening_hours
                    updates[CONF_OSM_PLACE] = result.place
            self.osm_error = str(error) if error else None
            self._osm_cache = {**self._osm_cache, **updates}
            await self._store.async_save(self._osm_cache)
            self.async_set_updated_data(self.calculate())
        if error is not None:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="lookup_failed",
                translation_placeholders={"error": str(error)},
            ) from error
