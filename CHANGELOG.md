# Changelog

All notable changes to this project are documented here.

## 1.1.0 — 2026-11-30 (build 24)

### Added

- Brand icon (`brand/icon.png` and `brand/icon@2x.png`) for Marketplace and HACS.
- Marketplace integration categories (`helpers`, `productivity_information.calendars_todos`).
- English and Danish translations for the config flow, options flow, and selector labels.
- Type-based icons: `mdi:cake-variant`, `mdi:ring`, and `mdi:calendar-star`.
- `original_date` sensor attribute for the configured birth, wedding, or event date.
- Automated tests for the date and text logic.
- GitHub Actions validation (HACS Action, hassfest, Ruff, pytest, metadata checks).
- Release workflow that builds `event_countdown.zip` with `manifest.json` at the archive root.
- Release archive validation with `tools/check_zip.py`.
- Marketplace default-catalog submission guide in `docs/marketplace.md`, a ready-to-paste PR in `docs/hacs-default-pr.md`, and a release checklist in `docs/release-checklist.md`.
- Privacy, security, and contribution documentation.

### Changed

- Renamed the user-facing integration name from **Event Manager** to **Event Countdown** to match the domain, repository, and actual behaviour.
- Modernized the options flow to use the `OptionsFlow.config_entry` property.
- The global config entry now has a stable unique ID and a clearer title.
- `event_date` now contains the next occurrence; `original_date` contains the configured date.
- The integration recomputes at midnight in addition to the hourly refresh.
- Corrected the manifest documentation and issue-tracker URLs.
- Removed the unsupported `homeassistant` key from `manifest.json`; the minimum version now lives in `hacs.json`.
- Updated the event and global text throughout the UI and documentation.

### Fixed

- Birthday text no longer produces duplicated possessives such as `Mom's's birthday`.
- One-time events now honour the configured year instead of always using the current year.
- One-time events with a past date are now inactive immediately.
- Leap-day events (29 February) now work in non-leap years by using 28 February.
- `delete_after_occurrence` now respects the configured year and is ignored for recurring events, so birthdays are not deleted after their first occurrence.
- Disabled and expired events now expose a consistent set of sensor attributes.
- Orphaned sensor registry entries are cleaned up when event entries disappear.
- The event type is normalized consistently (including legacy Danish type values).

## 1.0.1+build.22

- Previous fork state. The integration created one sensor per event and used the display name **Event Manager**.
