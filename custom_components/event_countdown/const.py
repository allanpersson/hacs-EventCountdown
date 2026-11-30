"""Constants for the Event Countdown integration."""

from __future__ import annotations

DOMAIN = "event_countdown"
NAME = "Event Countdown"
GLOBAL_ENTRY_TITLE = "⚙️ Event Countdown Configuration"
DOCUMENTATION_URL = "https://github.com/allanpersson/hacs-EventCountdown"

ENTRY_TYPE = "entry_type"
ENTRY_TYPE_GLOBAL = "global"
ENTRY_TYPE_EVENT = "event"

CONF_EVENT = "event"
CONF_NAME = "name"
CONF_DAY = "day"
CONF_MONTH = "month"
CONF_YEAR = "year"
CONF_TYPE = "type"
CONF_SOON = "soon"
CONF_PICTURE = "picture"
CONF_RECURRING = "recurring"
CONF_DISABLED = "disabled"
CONF_DELETE_AFTER_OCCURRENCE = "delete_after_occurrence"
CONF_LANGUAGE = "language"

DEFAULT_SOON_DAYS = 30
MIN_SOON_DAYS = 0
MAX_SOON_DAYS = 365
MIN_YEAR = 1900
MAX_YEAR = 2100

DEFAULT_LANGUAGE = "auto"
FALLBACK_LANGUAGE = "en"
LANGUAGE_OPTIONS = ("auto", "en", "da")

EVENT_TYPE_BIRTHDAY = "birthday"
EVENT_TYPE_ANNIVERSARY = "anniversary"
EVENT_TYPE_EVENT = "event"
EVENT_TYPES = (
    EVENT_TYPE_BIRTHDAY,
    EVENT_TYPE_ANNIVERSARY,
    EVENT_TYPE_EVENT,
)
DEFAULT_EVENT_TYPE = EVENT_TYPE_BIRTHDAY

# Maps legacy (Danish) type values to the current English ones.
LEGACY_TYPE_MAP = {
    "fødselsdag": EVENT_TYPE_BIRTHDAY,
    "bryllup": EVENT_TYPE_ANNIVERSARY,
    "begivenhed": EVENT_TYPE_EVENT,
}

LEGACY_GLOBAL_TITLES = {
    "Global Configuration",
    "⚙️ Global Configuration",
    "⚙️ Event Manager Configuration",
}

SIGNAL_EVENTS_CHANGED = f"{DOMAIN}_events_changed"

UPDATE_INTERVAL_HOURS = 1
CONFIG_ENTRY_VERSION = 6
CONFIG_ENTRY_MINOR_VERSION = 1
