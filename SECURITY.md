# Security policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 1.1.x   | Yes       |
| < 1.1   | No        |

## Reporting a vulnerability

Please do not open a public issue for a security problem. Use GitHub's private
vulnerability reporting:

<https://github.com/allanpersson/hacs-EventCountdown/security/advisories/new>

Include:

- the affected version,
- a description of the issue,
- steps to reproduce,
- any relevant log lines with personal event data removed.

## Scope

Event Countdown runs entirely inside Home Assistant. It has no cloud service,
no external API, and no telemetry. The integration stores event names, dates,
an optional picture path, and settings in Home Assistant's config entries.

Do not paste personal event names, birth dates, or pictures into a public issue
unless you are comfortable making them public.
