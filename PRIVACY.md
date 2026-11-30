# Privacy

Event Countdown is designed to work entirely inside your Home Assistant
installation.

## What is stored

For each event, Home Assistant stores the values you enter:

- event name,
- day and month,
- optional year,
- event type,
- "soon" threshold,
- optional local picture path,
- recurring, disabled, and delete-after-occurrence flags.

The selected language is stored in the global settings entry.

## Where it is stored

The data lives in Home Assistant's own configuration storage and is included in
Home Assistant backups, just like other integrations' config entries. It is not
sent anywhere else.

## Network access

Event Countdown makes no network requests. It has no account, no cloud service,
no analytics, and no telemetry.

Pictures are only displayed if you place them in Home Assistant's local `www`
folder and configure a `/local/...` path. Home Assistant serves those files
locally.

## Removing data

Deleting an event removes that event's config entry. Removing the integration
removes the global entry. Normal Home Assistant backup retention rules apply.

## Logs

The integration logs event names when it removes an expired event. It does not
log birth dates, pictures, or computed ages. When sharing logs, review them for
personal information first.
