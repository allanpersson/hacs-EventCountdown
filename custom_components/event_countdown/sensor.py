"""Sensor platform for Event Countdown."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import (
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.util import dt as dt_util

from .const import (
    CONF_EVENT,
    CONF_LANGUAGE,
    CONF_SOON,
    CONF_TYPE,
    DEFAULT_LANGUAGE,
    DOCUMENTATION_URL,
    DOMAIN,
    ENTRY_TYPE,
    ENTRY_TYPE_EVENT,
    EVENT_TYPE_ANNIVERSARY,
    EVENT_TYPE_BIRTHDAY,
    EVENT_TYPE_EVENT,
    NAME,
    SIGNAL_EVENTS_CHANGED,
    UPDATE_INTERVAL_HOURS,
)
from .lang import get_language
from .logic import (
    EventResult,
    compute_event,
    normalize_event_type,
    normalize_soon_threshold,
    should_delete_after_occurrence,
)

_LOGGER = logging.getLogger(__name__)
_UPDATE_INTERVAL = timedelta(hours=UPDATE_INTERVAL_HOURS)

_TYPE_ICONS = {
    EVENT_TYPE_BIRTHDAY: "mdi:cake-variant",
    EVENT_TYPE_ANNIVERSARY: "mdi:ring",
    EVENT_TYPE_EVENT: "mdi:calendar-star",
}
_DEFAULT_ICON = "mdi:calendar-clock"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up one stable sensor for each configured event entry."""
    language_code = entry.options.get(
        CONF_LANGUAGE, entry.data.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
    )
    if language_code == "auto":
        language_code = hass.config.language
    language = get_language(language_code)
    sensors: dict[str, EventCountdownSensor] = {}

    @callback
    def _sync_entities() -> None:
        current_entries = {
            event_entry.entry_id: event_entry
            for event_entry in hass.config_entries.async_entries(DOMAIN)
            if event_entry.data.get(ENTRY_TYPE) == ENTRY_TYPE_EVENT
        }

        stale_entry_ids = set(sensors) - set(current_entries)
        for entry_id, event_entry in current_entries.items():
            if entry_id in sensors and event_entry.state in (
                ConfigEntryState.NOT_LOADED,
                ConfigEntryState.UNLOAD_IN_PROGRESS,
            ):
                stale_entry_ids.add(entry_id)
        for entry_id in stale_entry_ids:
            sensor = sensors.pop(entry_id)
            hass.async_create_task(
                sensor.async_remove(force_remove=True),
                f"{DOMAIN}_remove_sensor",
            )
            _remove_entity_from_registry(hass, sensor.unique_id)

        _remove_orphaned_entities(hass, entry, set(current_entries))

        new_sensors: list[EventCountdownSensor] = []
        for event_entry in current_entries.values():
            sensor = sensors.get(event_entry.entry_id)
            if sensor is not None:
                sensor.set_event_entry(event_entry)
                sensor.async_schedule_update_ha_state(force_refresh=True)
                continue
            sensor = EventCountdownSensor(entry, event_entry, language)
            sensors[event_entry.entry_id] = sensor
            new_sensors.append(sensor)

        if new_sensors:
            async_add_entities(new_sensors, update_before_add=True)

    async def _async_refresh(now=None) -> None:
        """Remove expired events, then sync the sensors."""
        await _remove_expired_events(hass)
        _sync_entities()

    _remove_legacy_slot_entities(hass, entry)
    await _async_refresh()

    entry.async_on_unload(
        async_dispatcher_connect(hass, SIGNAL_EVENTS_CHANGED, _async_refresh)
    )
    entry.async_on_unload(async_track_time_interval(hass, _async_refresh, _UPDATE_INTERVAL))
    entry.async_on_unload(
        async_track_time_change(hass, _async_refresh, hour=0, minute=0, second=5)
    )


def _event_from_entry(entry: ConfigEntry) -> dict[str, Any]:
    """Return the latest event data for a config entry."""
    event = entry.data.get(CONF_EVENT)
    if not isinstance(event, dict):
        event = {}
    return {**event, **entry.options}


def _remove_legacy_slot_entities(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove old fixed slot entities created by previous versions."""
    ent_reg = er.async_get(hass)
    legacy_prefix = f"{entry.entry_id}_event"
    for entity_entry in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        unique_id = entity_entry.unique_id or ""
        if not unique_id.startswith(legacy_prefix):
            continue
        suffix = unique_id[len(legacy_prefix) :]
        if suffix.isdigit():
            ent_reg.async_remove(entity_entry.entity_id)


def _remove_orphaned_entities(
    hass: HomeAssistant,
    global_entry: ConfigEntry,
    event_entry_ids: set[str],
) -> None:
    """Remove registry entries whose event config entry no longer exists."""
    ent_reg = er.async_get(hass)
    prefix = f"{global_entry.entry_id}_event_"
    for entity_entry in list(
        er.async_entries_for_config_entry(ent_reg, global_entry.entry_id)
    ):
        unique_id = entity_entry.unique_id or ""
        if not unique_id.startswith(prefix):
            continue
        if unique_id[len(prefix) :] not in event_entry_ids:
            ent_reg.async_remove(entity_entry.entity_id)


def _remove_entity_from_registry(hass: HomeAssistant, unique_id: str | None) -> None:
    """Remove an event entity registry entry after its config entry disappears."""
    if unique_id is None:
        return
    ent_reg = er.async_get(hass)
    entity_id = ent_reg.async_get_entity_id("sensor", DOMAIN, unique_id)
    if entity_id is not None:
        ent_reg.async_remove(entity_id)


async def _remove_expired_events(hass: HomeAssistant) -> None:
    """Remove one-time event entries flagged for deletion after they occur."""
    today = dt_util.now().date()

    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.data.get(ENTRY_TYPE) != ENTRY_TYPE_EVENT:
            continue

        event = _event_from_entry(entry)
        if not should_delete_after_occurrence(event, today):
            continue

        _LOGGER.info(
            "Event Countdown: removing '%s' because it has occurred",
            event.get("name"),
        )
        await hass.config_entries.async_remove(entry.entry_id)


class EventCountdownSensor(SensorEntity):
    """A sensor bound to exactly one event config entry."""

    _attr_icon = _DEFAULT_ICON
    _attr_should_poll = False

    def __init__(
        self,
        global_entry: ConfigEntry,
        event_entry: ConfigEntry,
        language: dict[str, str],
    ) -> None:
        self._event_entry = event_entry
        self._language = language
        self._attr_unique_id = f"{global_entry.entry_id}_event_{event_entry.entry_id}"
        self._attr_name = event_entry.title
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, global_entry.entry_id)},
            name=NAME,
            manufacturer="Allan Persson",
            model=NAME,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=DOCUMENTATION_URL,
        )
        self._result: EventResult | None = None

    @property
    def event_entry_id(self) -> str:
        """Return the config entry id for the event backing this sensor."""
        return self._event_entry.entry_id

    def set_event_entry(self, event_entry: ConfigEntry) -> None:
        """Update the config entry backing this sensor after edits."""
        self._event_entry = event_entry
        self._attr_name = event_entry.title

    @property
    def native_value(self) -> str:
        """Whether this event should be displayed as upcoming ('soon')."""
        return "true" if self._result and self._result.soon else "false"

    @property
    def entity_picture(self) -> str | None:
        """Return the configured event picture, if any."""
        return self._result.picture if self._result else None

    @property
    def icon(self) -> str:
        """Return an icon based on the event type."""
        if self._result is not None:
            return _TYPE_ICONS.get(self._result.type, _DEFAULT_ICON)
        return _DEFAULT_ICON

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the event attributes."""
        if self._result is None:
            event = _event_from_entry(self._event_entry)
            return {
                "name": self._event_entry.title,
                "full_name": self._language["no_event"],
                "type": normalize_event_type(event.get(CONF_TYPE)),
                "age": None,
                "days_remaining": None,
                "soon": False,
                "soon_threshold": normalize_soon_threshold(event.get(CONF_SOON)),
                "event_date": None,
                "original_date": None,
            }
        return self._result.as_attributes()

    async def async_update(self) -> None:
        """Recompute the event for today."""
        self._result = compute_event(
            _event_from_entry(self._event_entry),
            self._language,
            dt_util.now().date(),
        )
