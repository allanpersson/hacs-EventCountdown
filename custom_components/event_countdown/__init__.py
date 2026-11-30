"""Event Countdown integration setup and migration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import (
    CONF_DELETE_AFTER_OCCURRENCE,
    CONF_EVENT,
    CONF_TYPE,
    CONFIG_ENTRY_MINOR_VERSION,
    CONFIG_ENTRY_VERSION,
    DEFAULT_EVENT_TYPE,
    DOMAIN,
    ENTRY_TYPE,
    ENTRY_TYPE_EVENT,
    ENTRY_TYPE_GLOBAL,
    GLOBAL_ENTRY_TITLE,
    LEGACY_GLOBAL_TITLES,
    SIGNAL_EVENTS_CHANGED,
)
from .logic import normalize_event_type

_LOGGER = logging.getLogger(__name__)
PLATFORMS: list[Platform] = [Platform.SENSOR]


def _is_global(entry: ConfigEntry) -> bool:
    """Return whether the entry is the global settings entry."""
    return entry.data.get(ENTRY_TYPE) == ENTRY_TYPE_GLOBAL


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up an Event Countdown config entry."""
    if _is_global(entry):
        # The global entry owns the event sensors.
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    else:
        # Event entries hold data only — notify the sensors to sync/recompute.
        async_dispatcher_send(hass, SIGNAL_EVENTS_CHANGED)

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload an Event Countdown config entry."""
    if _is_global(entry):
        return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    # An event entry was removed or unloaded — sync/recompute the sensors.
    async_dispatcher_send(hass, SIGNAL_EVENTS_CHANGED)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle config entry updates."""
    if _is_global(entry):
        # Global options changed — reload the sensor platform to apply them.
        await hass.config_entries.async_reload(entry.entry_id)
    else:
        # Event edited — just recompute.
        async_dispatcher_send(hass, SIGNAL_EVENTS_CHANGED)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate old config entries to the current version."""
    if entry.version > CONFIG_ENTRY_VERSION:
        _LOGGER.error(
            "Event Countdown: cannot migrate entry %s from version %s to %s",
            entry.entry_id,
            entry.version,
            CONFIG_ENTRY_VERSION,
        )
        return False

    data = dict(entry.data)
    options = dict(entry.options)

    if data.get(ENTRY_TYPE) == ENTRY_TYPE_EVENT or CONF_EVENT in data:
        data[ENTRY_TYPE] = ENTRY_TYPE_EVENT
        event_data = data.get(CONF_EVENT)
        event = dict(event_data) if isinstance(event_data, dict) else {}
        if CONF_TYPE in event:
            event[CONF_TYPE] = normalize_event_type(event[CONF_TYPE])
        else:
            event[CONF_TYPE] = DEFAULT_EVENT_TYPE
        event.setdefault(CONF_DELETE_AFTER_OCCURRENCE, False)
        data[CONF_EVENT] = event
        if options:
            if CONF_TYPE in options:
                options[CONF_TYPE] = normalize_event_type(options[CONF_TYPE])
            options.setdefault(CONF_DELETE_AFTER_OCCURRENCE, False)
        hass.config_entries.async_update_entry(
            entry,
            data=data,
            options=options,
            version=CONFIG_ENTRY_VERSION,
            minor_version=CONFIG_ENTRY_MINOR_VERSION,
        )
        return True

    title = entry.title
    if title in LEGACY_GLOBAL_TITLES:
        title = GLOBAL_ENTRY_TITLE
    data.setdefault(ENTRY_TYPE, ENTRY_TYPE_GLOBAL)
    update: dict[str, object] = {
        "data": data,
        "title": title,
        "version": CONFIG_ENTRY_VERSION,
        "minor_version": CONFIG_ENTRY_MINOR_VERSION,
    }
    if entry.unique_id is None and not any(
        other.entry_id != entry.entry_id and other.unique_id == DOMAIN
        for other in hass.config_entries.async_entries(DOMAIN)
    ):
        update["unique_id"] = DOMAIN
    hass.config_entries.async_update_entry(entry, **update)
    return True
