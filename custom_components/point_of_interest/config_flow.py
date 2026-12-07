"""Config flow of Point of Interest."""

# HA 2026.10+ types flows with probatio but still accepts voluptuous schemas;
# the ignores keep mypy working with the minimum and the latest release.

from __future__ import annotations

from typing import Any

import holidays
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    IconSelector,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)
import voluptuous as vol

from .const import (
    CONF_CUSTOM_OPENING_HOURS,
    CONF_FIRST_WEEKDAY,
    CONF_HOLIDAY_SUBDIVISION,
    CONF_ICON,
    CONF_OSM_SEARCH_STRING,
    CONF_POI_NAME,
    CONF_PRE_WARNING_TIME,
    CONF_SCHEDULE,
    CONF_SOURCE,
    DEFAULT_FIRST_WEEKDAY,
    DEFAULT_PRE_WARNING_TIME,
    DEFAULT_SOURCE,
    DOMAIN,
    SOURCE_CONFIG_CUSTOM,
    SOURCE_CONFIG_WEEKDAYS,
    SOURCE_OPENSTREETMAP,
    SOURCES,
)
from .coordinator import async_reset_osm_store, get_option
from .opening_hours import is_valid

SOURCE_SELECTOR = SelectSelector(
    SelectSelectorConfig(
        options=list(SOURCES),
        translation_key=CONF_SOURCE,
        mode=SelectSelectorMode.DROPDOWN,
    )
)


def _subdivision_selector(subdivisions: list[str]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=subdivisions,
            mode=SelectSelectorMode.DROPDOWN,
            sort=True,
        )
    )


def _clean_user(user_input: dict[str, Any]) -> dict[str, Any]:
    return {
        CONF_POI_NAME: str(user_input[CONF_POI_NAME]).strip(),
        CONF_ICON: str(user_input.get(CONF_ICON) or "").strip() or None,
        CONF_SOURCE: user_input[CONF_SOURCE],
    }


def _clean_details(user_input: dict[str, Any]) -> dict[str, Any]:
    return {
        CONF_OSM_SEARCH_STRING: " ".join(
            str(user_input.get(CONF_OSM_SEARCH_STRING) or "").split()
        ),
        CONF_CUSTOM_OPENING_HOURS: str(
            user_input.get(CONF_CUSTOM_OPENING_HOURS) or ""
        ).strip(),
        CONF_HOLIDAY_SUBDIVISION: user_input.get(CONF_HOLIDAY_SUBDIVISION) or None,
    }


def _validate_user(
    hass: HomeAssistant, user_input: dict[str, Any], entry_id: str | None
) -> dict[str, str]:
    """Errors of the first step, empty if valid."""
    errors: dict[str, str] = {}
    name = user_input[CONF_POI_NAME]
    if not name:
        errors[CONF_POI_NAME] = "name_required"
    elif any(
        (get_option(entry, CONF_POI_NAME) or entry.title).casefold() == name.casefold()
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.entry_id != entry_id
    ):
        errors[CONF_POI_NAME] = "name_exists"
    return errors


def _validate_details(source: str, user_input: dict[str, Any]) -> dict[str, str]:
    """Errors of the source-specific details, empty if valid."""
    errors: dict[str, str] = {}
    custom = user_input[CONF_CUSTOM_OPENING_HOURS]
    if source == SOURCE_OPENSTREETMAP and not user_input[CONF_OSM_SEARCH_STRING]:
        errors[CONF_OSM_SEARCH_STRING] = "search_required"
    if source == SOURCE_CONFIG_CUSTOM and not custom:
        errors[CONF_CUSTOM_OPENING_HOURS] = "opening_hours_required"
    elif custom and not is_valid(custom):
        errors[CONF_CUSTOM_OPENING_HOURS] = "invalid_opening_hours"
    return errors


def _user_schema(defaults: dict[str, Any]) -> dict[vol.Marker, Any]:
    return {
        vol.Required(
            CONF_POI_NAME, default=defaults.get(CONF_POI_NAME, vol.UNDEFINED)
        ): TextSelector(),
        vol.Optional(
            CONF_ICON, description={"suggested_value": defaults.get(CONF_ICON)}
        ): IconSelector(),
        vol.Required(
            CONF_SOURCE, default=defaults.get(CONF_SOURCE, DEFAULT_SOURCE)
        ): SOURCE_SELECTOR,
    }


def _details_schema(
    source: str, defaults: dict[str, Any], subdivisions: list[str]
) -> dict[vol.Marker, Any]:
    schema: dict[vol.Marker, Any] = {}
    if source == SOURCE_OPENSTREETMAP:
        schema[
            vol.Required(
                CONF_OSM_SEARCH_STRING,
                default=defaults.get(CONF_OSM_SEARCH_STRING, ""),
            )
        ] = TextSelector()
    elif source == SOURCE_CONFIG_CUSTOM:
        schema[
            vol.Required(
                CONF_CUSTOM_OPENING_HOURS,
                default=defaults.get(CONF_CUSTOM_OPENING_HOURS, ""),
            )
        ] = TextSelector()
    if subdivisions:
        schema[
            vol.Optional(
                CONF_HOLIDAY_SUBDIVISION,
                description={"suggested_value": defaults.get(CONF_HOLIDAY_SUBDIVISION)},
            )
        ] = _subdivision_selector(subdivisions)
    return schema


def _options_schema(
    defaults: dict[str, Any], subdivisions: list[str]
) -> dict[vol.Marker, Any]:
    schema: dict[vol.Marker, Any] = {
        **_user_schema(defaults),
        vol.Optional(
            CONF_OSM_SEARCH_STRING,
            description={"suggested_value": defaults.get(CONF_OSM_SEARCH_STRING)},
        ): TextSelector(),
        vol.Optional(
            CONF_CUSTOM_OPENING_HOURS,
            description={"suggested_value": defaults.get(CONF_CUSTOM_OPENING_HOURS)},
        ): TextSelector(),
    }
    if subdivisions:
        schema[
            vol.Optional(
                CONF_HOLIDAY_SUBDIVISION,
                description={"suggested_value": defaults.get(CONF_HOLIDAY_SUBDIVISION)},
            )
        ] = _subdivision_selector(subdivisions)
    return schema


class PointOfInterestConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a point of interest."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize."""
        self._user_data: dict[str, Any] = {}
        self._subdivisions: list[str] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the name, symbol and source of the opening hours."""
        errors: dict[str, str] = {}
        if user_input is not None:
            cleaned = _clean_user(user_input)
            errors = _validate_user(self.hass, cleaned, None)
            if not errors:
                self._user_data = cleaned
                self._subdivisions = await self.hass.async_add_executor_job(
                    _subdivisions, self.hass.config.country
                )
                if (
                    cleaned[CONF_SOURCE] == SOURCE_CONFIG_WEEKDAYS
                    and not self._subdivisions
                ):
                    return self._create_entry(_clean_details({}))
                return await self.async_step_details()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(_user_schema(user_input or {})),  # type: ignore[arg-type, unused-ignore]
            errors=errors,
        )

    async def async_step_details(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for source-specific details and optionally the holiday region."""
        source = self._user_data[CONF_SOURCE]
        errors: dict[str, str] = {}
        if user_input is not None:
            cleaned = _clean_details(user_input)
            errors = _validate_details(source, cleaned)
            if not errors:
                return self._create_entry(cleaned)
        return self.async_show_form(
            step_id="details",
            data_schema=vol.Schema(  # type: ignore[arg-type, unused-ignore]
                _details_schema(source, user_input or {}, self._subdivisions)
            ),
            errors=errors,
            description_placeholders={"country": self.hass.config.country or "-"},
        )

    def _create_entry(self, details: dict[str, Any]) -> ConfigFlowResult:
        name = self._user_data[CONF_POI_NAME]
        return self.async_create_entry(
            title=name,
            data={CONF_POI_NAME: name},
            options={
                CONF_ICON: self._user_data[CONF_ICON],
                CONF_SOURCE: self._user_data[CONF_SOURCE],
                CONF_OSM_SEARCH_STRING: details[CONF_OSM_SEARCH_STRING],
                CONF_CUSTOM_OPENING_HOURS: details[CONF_CUSTOM_OPENING_HOURS],
                CONF_HOLIDAY_SUBDIVISION: details[CONF_HOLIDAY_SUBDIVISION],
                CONF_FIRST_WEEKDAY: DEFAULT_FIRST_WEEKDAY,
                CONF_PRE_WARNING_TIME: DEFAULT_PRE_WARNING_TIME,
                CONF_SCHEDULE: {},
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> PointOfInterestOptionsFlow:
        """Options of an entry."""
        return PointOfInterestOptionsFlow()


def _subdivisions(country: str | None) -> list[str]:
    """Subdivisions with own public holidays, e.g. the states of Germany."""
    if not country:
        return []
    return list(holidays.list_supported_countries().get(country, []))


class PointOfInterestOptionsFlow(OptionsFlow):
    """Change a point of interest."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Edit the name, the source of the opening hours and the holidays."""
        entry = self.config_entry
        errors: dict[str, str] = {}
        if user_input is not None:
            cleaned = {**_clean_user(user_input), **_clean_details(user_input)}
            errors = {
                **_validate_user(self.hass, cleaned, entry.entry_id),
                **_validate_details(cleaned[CONF_SOURCE], cleaned),
            }
            if not errors:
                options = {**entry.options, **cleaned}
                if cleaned[CONF_OSM_SEARCH_STRING] != get_option(
                    entry, CONF_OSM_SEARCH_STRING, ""
                ):
                    if entry.state is ConfigEntryState.LOADED:
                        await entry.runtime_data.async_reset_osm_status()
                    else:
                        await async_reset_osm_store(self.hass, entry.entry_id)
                # Sync the entry title during reload for loaded entries so we do
                # not trigger an extra update listener call before async_reload.
                if (
                    entry.state is not ConfigEntryState.LOADED
                    and entry.title != cleaned[CONF_POI_NAME]
                ):
                    self.hass.config_entries.async_update_entry(
                        entry, title=cleaned[CONF_POI_NAME]
                    )
                return self.async_create_entry(data=options)

        defaults = user_input or {
            key: get_option(entry, key)
            for key in (
                CONF_POI_NAME,
                CONF_ICON,
                CONF_SOURCE,
                CONF_OSM_SEARCH_STRING,
                CONF_CUSTOM_OPENING_HOURS,
                CONF_HOLIDAY_SUBDIVISION,
            )
        }
        defaults[CONF_POI_NAME] = defaults.get(CONF_POI_NAME) or entry.title
        subdivisions = await self.hass.async_add_executor_job(
            _subdivisions, self.hass.config.country
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(_options_schema(defaults, subdivisions)),  # type: ignore[arg-type, unused-ignore]
            errors=errors,
            description_placeholders={"country": self.hass.config.country or "-"},
        )
