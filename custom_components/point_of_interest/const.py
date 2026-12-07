"""Constants of the Point of Interest integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "point_of_interest"

CONF_POI_NAME: Final = "poi_name"
CONF_ICON: Final = "icon"
CONF_SOURCE: Final = "source"
CONF_OSM_SEARCH_STRING: Final = "osm_search_string"
CONF_CUSTOM_OPENING_HOURS: Final = "custom_opening_hours"
CONF_SCHEDULE: Final = "schedule"
CONF_FIRST_WEEKDAY: Final = "first_weekday"
CONF_PRE_WARNING_TIME: Final = "pre_warning_time"
CONF_HOLIDAY_SUBDIVISION: Final = "holiday_subdivision"
CONF_OSM_STATUS: Final = "osm_status"
CONF_OSM_OPENING_HOURS: Final = "osm_opening_hours"
CONF_OSM_QUERIED_AT: Final = "osm_queried_at"
CONF_OSM_PLACE: Final = "osm_place"

# Keys of one day in CONF_SCHEDULE
CONF_ACTIVE: Final = "active"
CONF_OPEN: Final = "open"
CONF_CLOSE: Final = "close"

SOURCE_OPENSTREETMAP: Final = "openstreetmap"
SOURCE_CONFIG_WEEKDAYS: Final = "config_weekdays"
SOURCE_CONFIG_CUSTOM: Final = "config_custom"
SOURCES: Final = (SOURCE_OPENSTREETMAP, SOURCE_CONFIG_WEEKDAYS, SOURCE_CONFIG_CUSTOM)

WEEKDAYS: Final = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)
# Relative days of the weekday schedule, day "1" is the first weekday
SCHEDULE_DAYS: Final = ("1", "2", "3", "4", "5", "6", "7")

DEFAULT_SOURCE: Final = SOURCE_CONFIG_WEEKDAYS
DEFAULT_FIRST_WEEKDAY: Final = "monday"
DEFAULT_PRE_WARNING_TIME: Final = 30
MAX_PRE_WARNING_TIME: Final = 1440

# Status of the OpenStreetMap lookup
OSM_STATUS_NOT_QUERIED: Final = "not_queried"
OSM_STATUS_NOT_CONFIGURED: Final = "not_configured"
OSM_STATUS_FOUND: Final = "found"
OSM_STATUS_NOT_FOUND: Final = "not_found"
OSM_STATUS_ERROR: Final = "error"
OSM_STATUSES: Final = (
    OSM_STATUS_NOT_QUERIED,
    OSM_STATUS_NOT_CONFIGURED,
    OSM_STATUS_FOUND,
    OSM_STATUS_NOT_FOUND,
    OSM_STATUS_ERROR,
)

# Opening hours found on OpenStreetMap are looked up again after this time
OSM_REFRESH_INTERVAL: Final = timedelta(days=7)
# A failed lookup is retried after this time
OSM_RETRY_INTERVAL: Final = timedelta(hours=1)
# Nominatim usage policy: at most one request per second
OSM_NOMINATIM_RATE_LIMIT_SECONDS: Final = 1.0
OSM_NOMINATIM_URL: Final = "https://nominatim.openstreetmap.org/search"
OSM_REQUEST_TIMEOUT_SECONDS: Final = 10
OSM_ATTRIBUTION: Final = "Data © OpenStreetMap contributors, ODbL"

UPDATE_INTERVAL: Final = timedelta(seconds=30)
# Days searched for the next opening or closing
LOOKAHEAD_DAYS: Final = 14
# Maximum length of a state in Home Assistant
MAX_STATE_LENGTH: Final = 255

# Keys of the four text sensors, also attributes of the operating status
TEXT_ATTRIBUTES: Final = (
    "text_short_with_time",
    "text_short_with_duration",
    "text_long_with_time",
    "text_long_with_duration",
)
# Entities that show the symbol chosen for the place
PLACE_ICON_ENTITIES: Final = frozenset({"operating_status", *TEXT_ATTRIBUTES})

MANUFACTURER: Final = "Pixelspringer"
MODEL: Final = "Point of Interest"
REPOSITORY_URL: Final = (
    "https://github.com/pixelspringer/point-of-interest-home-assistant"
)
