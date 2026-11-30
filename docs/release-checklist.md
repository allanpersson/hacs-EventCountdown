# Release verification checklist

Use this checklist after pushing the release tag and after the Marketplace/HACS catalog is updated.

## 1. GitHub Actions

- [ ] **Validate** is green on `main`:
  - HACS Action
  - hassfest
  - Ruff
  - pytest
  - metadata check
  - JSON/YAML validation
  - release zip build and check
- [ ] **Release** is green for the tag.
- [ ] The HACS Action and hassfest jobs have no `ignore` entries or disabled checks.

## 2. GitHub release

- [ ] The release tag is `v1.1.0` (or the current `v<manifest version>`).
- [ ] The release is a normal release, not a draft or prerelease.
- [ ] The asset `event_countdown.zip` is attached.
- [ ] The release notes contain the section from `CHANGELOG.md` and the install hint.
- [ ] The release URL is copied for the `hacs/default` PR.

## 3. Release archive

Download the asset and run:

```bash
python tools/check_versions.py
python tools/check_zip.py event_countdown.zip
```

Expected:

- `manifest.json` is at the archive root.
- No `custom_components/` prefix.
- No `__pycache__`, `.pyc`, `.DS_Store`, or `Thumbs.db`.
- `brand/icon.png`, `brand/icon@2x.png`, `strings.json`, and both translations are present.
- The manifest version matches `build.json`.

## 4. Install or update through Marketplace/HACS

- [ ] Add the repository as a custom repository, or update the existing installation.
- [ ] HACS/Marketplace shows version `1.1.0`.
- [ ] Restart Home Assistant if prompted.
- [ ] The integration starts without errors.

## 5. Smoke test in Home Assistant

### First setup and a birthday

- [ ] Add the integration. The global settings entry is created.
- [ ] Add an event:
  - name: `Mom's birthday`
  - day/month: a date about two weeks ahead
  - year: a birth year (for example 1980)
  - type: `birthday`
  - soon: 30
- [ ] The sensor exists and its state is `true` (inside the 30-day window).
- [ ] `full_name` reads like `Mom's birthday (46 years) in 14 days`.
- [ ] `days_remaining` is correct.
- [ ] `event_date` is the next occurrence.
- [ ] `original_date` is the birth date.
- [ ] `age` is correct.
- [ ] The icon is `mdi:cake-variant`.

### Plain name

- [ ] Add a birthday named `Mom` with the same date and year.
- [ ] `full_name` reads like `Mom turns 46 in 14 days`.

### Danish text

- [ ] Set the global language to **Dansk** (or use Automatic with a Danish HA language).
- [ ] A named birthday reads like `Mors fødselsdag (46 år) om 14 dage`.
- [ ] A plain name reads like `Mors fødselsdag om 14 dage`.
- [ ] A name ending in `s` reads like `Hans' fødselsdag om 14 dage`.

### Anniversary and event

- [ ] Add an anniversary with a wedding year; the text shows the number of years in parentheses.
- [ ] Add a one-time event with a future year; it counts down to that exact date.
- [ ] Add a one-time event with a past year; the sensor is `false` and `full_name` is `No event`.
- [ ] A 29 February birthday shows 28 February in a non-leap year.

### Picture and dashboard

- [ ] Put a picture in `config/www/` and set `/local/...` as the picture path.
- [ ] `entity_picture` points to the picture.
- [ ] A Tile card with `state_content: [full_name]` shows the text.
- [ ] The visibility condition `state: "true"` hides the card outside the `soon` window.
- [ ] An Entities card with `type: attribute` and `attribute: full_name` works.

### Editing and deletion

- [ ] Edit the event name; the entity ID stays the same and the friendly name updates.
- [ ] Disable the event; the sensor turns `false` with `full_name: No event`.
- [ ] Re-enable it; the sensor recovers.
- [ ] Delete the event; the sensor disappears.
- [ ] A one-time event with **Delete after it has passed** is removed after the date.

### Logs

- [ ] There are no `event_countdown` errors or tracebacks in the Home Assistant log.
- [ ] Optional: enable debug logging for `custom_components.event_countdown` during the test.

## 6. Upgrade test from 1.0.x

- [ ] Install the previous version and create a few events.
- [ ] Update to 1.1.0.
- [ ] The config entries migrate to version 6.
- [ ] Existing event sensors keep their entity IDs and state.
- [ ] Old fixed-slot entities are removed.
- [ ] The global entry is renamed to **⚙️ Event Countdown Configuration**.
- [ ] No duplicate or orphaned sensors remain.

## 7. Marketplace default catalog

- [ ] The `hacs/default` PR is merged.
- [ ] The Marketplace catalog lists the repository after the next scan.
- [ ] A fresh install from the catalog works without adding a custom repository.

## 8. If something fails

- Fix the issue and bump the build or patch version with `python tools/bump_version.py` (or `patch`).
- Add a changelog section for the new version.
- Push a new tag and let the Release workflow replace the release.
- If Marketplace already lists the repository, a new release is picked up by the normal update flow.
