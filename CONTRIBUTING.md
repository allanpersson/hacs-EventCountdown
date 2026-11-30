# Contributing

Thanks for helping improve Event Countdown.

## Development setup

1. Clone the repository.
2. Copy or link `custom_components/event_countdown` into your Home Assistant
   `config/custom_components/` folder.
3. Restart Home Assistant and add the integration.
4. Enable debug logging while developing:

   ```yaml
   logger:
     logs:
       custom_components.event_countdown: debug
   ```

## Checks

Run the same checks as CI:

```bash
python -m pip install ruff pytest
ruff check .
python -m pytest
python tools/check_versions.py
python -m compileall -q custom_components tools tests
```

Build the release archive locally:

```bash
python tools/build_zip.py event_countdown.zip
```

The zip must contain `manifest.json` at its root and no `custom_components/`
prefix.

## Versioning

The public version is semantic versioning (`MAJOR.MINOR.PATCH`). `build.json`
also tracks a monotonically increasing build number and `full_version`
(`MAJOR.MINOR.PATCH+build.N`).

- Every change increments the build number:
  `python tools/bump_version.py`
- A release with new behaviour bumps the public version:
  `python tools/bump_version.py minor` (or `major` / `patch`).
- `build.json`, `manifest.json`, and `hacs.json` must stay consistent.
- Do not reuse or decrement build numbers.

## Releases

1. Update `CHANGELOG.md` with a section for the release, for example:

   ```markdown
   ## 1.1.0 — 2026-11-30 (build 24)
   ```

   The release workflow extracts this section for the GitHub release notes.
2. Bump the version and commit.
3. Push a tag matching the manifest version, for example:

   ```bash
   git tag v1.1.0
   git push origin v1.1.0
   ```

4. The release workflow runs the checks, builds `event_countdown.zip`, and
   creates a full GitHub release with the zip attached.

After the release, run through [docs/release-checklist.md](docs/release-checklist.md).

## Compatibility

The config-entry domain is `event_countdown` and must not be renamed. Changing
it would break existing installations, entity IDs, and stored config entries.

## Pull requests

- Keep the change focused.
- Add or update tests for logic changes.
- Update the English and Danish text together.
- Do not commit personal event data, pictures, tokens, or logs containing
  personal information.
