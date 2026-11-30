"""Config and options flow for Event Countdown."""

from __future__ import annotations

from datetime import date
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from .const import (
    CONF_DAY,
    CONF_DELETE_AFTER_OCCURRENCE,
    CONF_DISABLED,
    CONF_EVENT,
    CONF_LANGUAGE,
    CONF_MONTH,
    CONF_NAME,
    CONF_PICTURE,
    CONF_RECURRING,
    CONF_SOON,
    CONF_TYPE,
    CONF_YEAR,
    CONFIG_ENTRY_MINOR_VERSION,
    CONFIG_ENTRY_VERSION,
    DEFAULT_LANGUAGE,
    DEFAULT_SOON_DAYS,
    DOMAIN,
    ENTRY_TYPE,
    ENTRY_TYPE_EVENT,
    ENTRY_TYPE_GLOBAL,
    EVENT_TYPE_ANNIVERSARY,
    EVENT_TYPE_BIRTHDAY,
    EVENT_TYPE_EVENT,
    GLOBAL_ENTRY_TITLE,
    LANGUAGE_OPTIONS,
    MAX_SOON_DAYS,
    MAX_YEAR,
    MIN_SOON_DAYS,
    MIN_YEAR,
)
from .logic import as_bool, normalize_event_type, normalize_soon_threshold

_LANGUAGE_SELECTOR = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            {"value": "auto", "label": "Automatic"},
            {"value": "en", "label": "English"},
            {"value": "da", "label": "Dansk"},
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
        translation_key="language",
    )
)

_TYPE_SELECTOR = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            {"value": EVENT_TYPE_BIRTHDAY, "label": "Birthday"},
            {"value": EVENT_TYPE_ANNIVERSARY, "label": "Anniversary"},
            {"value": EVENT_TYPE_EVENT, "label": "Event"},
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
        translation_key="event_type",
    )
)

_MONTH_SELECTOR = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            {"value": str(month), "label": month_name}
            for month, month_name in enumerate(
                (
                    "January",
                    "February",
                    "March",
                    "April",
                    "May",
                    "June",
                    "July",
                    "August",
                    "September",
                    "October",
                    "November",
                    "December",
                ),
                start=1,
            )
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
        translation_key="month",
    )
)

_DAY_SELECTOR = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=1,
        max=31,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
    )
)

_YEAR_SELECTOR = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=MIN_YEAR,
        max=MAX_YEAR,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
    )
)

_SOON_SELECTOR = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=MIN_SOON_DAYS,
        max=MAX_SOON_DAYS,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
    )
)


def _to_int(value: Any, default: int) -> int:
    """Return an int, or the default when the value cannot be converted."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _event_schema(event: dict[str, Any] | None = None) -> vol.Schema:
    """Build the event form schema."""
    ev = event or {}
    event_type = normalize_event_type(ev.get(CONF_TYPE))
    recurring = ev.get(CONF_RECURRING)
    if recurring is None:
        recurring = event_type != EVENT_TYPE_EVENT
    day = min(31, max(1, _to_int(ev.get(CONF_DAY), 1)))
    month = min(12, max(1, _to_int(ev.get(CONF_MONTH), 1)))
    soon = min(
        MAX_SOON_DAYS,
        max(MIN_SOON_DAYS, _to_int(ev.get(CONF_SOON), DEFAULT_SOON_DAYS)),
    )

    fields: dict[Any, Any] = {
        vol.Required(CONF_NAME, default=str(ev.get(CONF_NAME) or "")): (
            selector.TextSelector()
        ),
        vol.Required(CONF_DAY, default=day): _DAY_SELECTOR,
        vol.Required(CONF_MONTH, default=str(month)): _MONTH_SELECTOR,
    }

    year_value = ev.get(CONF_YEAR)
    if year_value not in (None, ""):
        fields[
            vol.Optional(CONF_YEAR, description={"suggested_value": year_value})
        ] = _YEAR_SELECTOR
    else:
        fields[vol.Optional(CONF_YEAR)] = _YEAR_SELECTOR

    fields.update(
        {
            vol.Required(CONF_TYPE, default=event_type): _TYPE_SELECTOR,
            vol.Required(CONF_SOON, default=soon): _SOON_SELECTOR,
        }
    )

    picture_value = ev.get(CONF_PICTURE)
    if picture_value:
        fields[
            vol.Optional(CONF_PICTURE, description={"suggested_value": picture_value})
        ] = selector.TextSelector()
    else:
        fields[vol.Optional(CONF_PICTURE)] = selector.TextSelector()

    fields.update(
        {
            vol.Required(CONF_RECURRING, default=as_bool(recurring)): (
                selector.BooleanSelector()
            ),
            vol.Required(CONF_DISABLED, default=as_bool(ev.get(CONF_DISABLED))): (
                selector.BooleanSelector()
            ),
            vol.Required(
                CONF_DELETE_AFTER_OCCURRENCE,
                default=as_bool(ev.get(CONF_DELETE_AFTER_OCCURRENCE)),
            ): selector.BooleanSelector(),
        }
    )

    return vol.Schema(fields)


def _form_to_event(user_input: dict[str, Any]) -> dict[str, Any]:
    """Convert submitted form values into stored event data."""
    year_value = user_input.get(CONF_YEAR)
    picture_value = user_input.get(CONF_PICTURE)
    picture = str(picture_value).strip() if picture_value else None
    return {
        CONF_NAME: str(user_input[CONF_NAME]).strip(),
        CONF_DAY: int(user_input[CONF_DAY]),
        CONF_MONTH: int(user_input[CONF_MONTH]),
        CONF_YEAR: (
            int(year_value) if year_value not in (None, "") else None
        ),
        CONF_TYPE: normalize_event_type(user_input.get(CONF_TYPE)),
        CONF_SOON: normalize_soon_threshold(user_input.get(CONF_SOON)),
        CONF_PICTURE: picture or None,
        CONF_RECURRING: as_bool(user_input.get(CONF_RECURRING)),
        CONF_DISABLED: as_bool(user_input.get(CONF_DISABLED)),
        CONF_DELETE_AFTER_OCCURRENCE: as_bool(
            user_input.get(CONF_DELETE_AFTER_OCCURRENCE)
        ),
    }


def _validate_event(event: dict[str, Any], today: date) -> dict[str, str]:
    """Validate the event and return form errors."""
    if not event[CONF_NAME]:
        return {"base": "name_required"}

    day = event[CONF_DAY]
    month = event[CONF_MONTH]
    if not 1 <= month <= 12 or not 1 <= day <= 31:
        return {"base": "invalid_date"}

    try:
        # 2000 is a leap year, so 29 February is accepted as a birthday.
        date(2000, month, day)
    except ValueError:
        return {"base": "invalid_date"}

    year = event[CONF_YEAR]
    if year is not None:
        if not MIN_YEAR <= year <= MAX_YEAR:
            return {"base": "invalid_year"}
        try:
            date(year, month, day)
        except ValueError:
            return {"base": "invalid_date"}
        if event[CONF_TYPE] in (
            EVENT_TYPE_BIRTHDAY,
            EVENT_TYPE_ANNIVERSARY,
        ) and year > today.year:
            return {"base": "year_in_future"}

    if not MIN_SOON_DAYS <= event[CONF_SOON] <= MAX_SOON_DAYS:
        return {"base": "invalid_soon"}

    return {}


class EventCountdownConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the Event Countdown config flow."""

    VERSION = CONFIG_ENTRY_VERSION
    MINOR_VERSION = CONFIG_ENTRY_MINOR_VERSION

    def _has_global_entry(self) -> bool:
        return any(
            entry.data.get(ENTRY_TYPE) == ENTRY_TYPE_GLOBAL
            for entry in self.hass.config_entries.async_entries(DOMAIN)
        )

    async def async_step_user(self, user_input=None):
        """Create the global settings entry or start adding an event."""
        if self._has_global_entry():
            return await self.async_step_event(user_input)

        if user_input is not None:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=GLOBAL_ENTRY_TITLE,
                data={ENTRY_TYPE: ENTRY_TYPE_GLOBAL},
            )

        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    async def async_step_event(self, user_input=None):
        """Add one event."""
        errors: dict[str, str] = {}
        if user_input is not None:
            event = _form_to_event(user_input)
            errors = _validate_event(event, dt_util.now().date())
            if not errors:
                return self.async_create_entry(
                    title=event[CONF_NAME],
                    data={ENTRY_TYPE: ENTRY_TYPE_EVENT, CONF_EVENT: event},
                )

        return self.async_show_form(
            step_id="event",
            data_schema=_event_schema(user_input),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the correct options flow for the entry type."""
        if config_entry.data.get(ENTRY_TYPE) == ENTRY_TYPE_GLOBAL:
            return GlobalOptionsFlow()
        return EventOptionsFlow()


class GlobalOptionsFlow(config_entries.OptionsFlow):
    """Options for the global settings entry."""

    async def async_step_init(self, user_input=None):
        """Start the global options flow."""
        return await self.async_step_global(user_input)

    async def async_step_global(self, user_input=None):
        """Configure the integration-wide language."""
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={CONF_LANGUAGE: user_input[CONF_LANGUAGE]},
            )

        current_language = self.config_entry.options.get(
            CONF_LANGUAGE,
            self.config_entry.data.get(CONF_LANGUAGE, DEFAULT_LANGUAGE),
        )
        if current_language not in LANGUAGE_OPTIONS:
            current_language = DEFAULT_LANGUAGE
        return self.async_show_form(
            step_id="global",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_LANGUAGE, default=current_language
                    ): _LANGUAGE_SELECTOR,
                }
            ),
        )


class EventOptionsFlow(config_entries.OptionsFlow):
    """Options for one event entry."""

    async def async_step_init(self, user_input=None):
        """Start the event options flow."""
        return await self.async_step_event(user_input)

    async def async_step_event(self, user_input=None):
        """Edit the event."""
        errors: dict[str, str] = {}
        if user_input is not None:
            event = _form_to_event(user_input)
            errors = _validate_event(event, dt_util.now().date())
            if not errors:
                self.hass.config_entries.async_update_entry(
                    self.config_entry, title=event[CONF_NAME]
                )
                return self.async_create_entry(title="", data=event)

        current_event = self.config_entry.data.get(CONF_EVENT)
        if not isinstance(current_event, dict):
            current_event = {}
        current = {
            **current_event,
            **self.config_entry.options,
        }
        if user_input is not None:
            current.update(user_input)

        return self.async_show_form(
            step_id="event",
            data_schema=_event_schema(current),
            errors=errors,
        )
