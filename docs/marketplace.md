# Marketplace and HACS

Home Assistant 2026.11 replaced the standalone HACS integration with the built-in **Marketplace**. Both use the same catalog: the [`hacs/default`](https://github.com/hacs/default) repository and the same `hacs.json` file. This repository can always be added as a **custom repository**. Being in the default catalog only makes it searchable for everyone.

## Current status

As of **2026-11-30**, `allanpersson/hacs-EventCountdown` is **not** in the default catalog. The same is true for `allanpersson/hyggespil` (Hygge Games): it is installed as a custom repository, not as a default catalog entry.

Until the repository is listed, use:

1. **Settings → Marketplace → Add from link** (Home Assistant 2026.11+), or
2. **HACS → Integrations → Custom repositories** (Home Assistant 2026.10 and older).

Enter `https://github.com/allanpersson/hacs-EventCountdown` and choose **Integration**.

## Default-catalog requirements

The catalog checks the repository, not only the code. Before submitting:

### Repository settings

- [ ] The repository is public.
- [ ] It has a description, for example:
      `A Home Assistant integration that creates sensors for upcoming birthdays, anniversaries, and one-time events.`
- [ ] It has topics, for example:
      `home-assistant`, `home-assistant-integration`, `hacs`, `hacs-integration`, `marketplace`, `birthday`, `anniversary`, `countdown`, `event-countdown`, `danish`.
- [ ] **Issues are enabled.** (This repository is a fork and had issues disabled; enable them under **Settings → General → Features → Issues**.)
- [ ] **GitHub Actions are enabled.** Forks can have workflows disabled; enable them on the **Actions** tab.
- [ ] The license is detected by GitHub as MIT.
- [ ] The repository is not archived.

### Integration layout and metadata

- [x] One integration in `custom_components/event_countdown/`.
- [x] `manifest.json` with `domain`, `name`, `codeowners`, `config_flow`, `documentation`, `issue_tracker`, `iot_class`, and `version`.
- [x] `hacs.json` with `name`, `homeassistant`, `zip_release`, and `filename`.
- [x] Brand assets in `custom_components/event_countdown/brand/` (`icon.png` and `icon@2x.png`).
- [x] The domain does not conflict with a Home Assistant core integration.
- [x] MIT license.

### CI and release

- [x] The **HACS Action** passes without errors or ignores.
- [x] **hassfest** passes.
- [ ] A **full GitHub release** exists (not only a tag) with `event_countdown.zip` attached.
- [ ] `event_countdown.zip` has `manifest.json` at its root and no `custom_components/` prefix.

The workflows in `.github/workflows/` run these checks. The release workflow creates the zip and the full release.

## Create the release

1. Make sure `build.json`, `manifest.json`, and `hacs.json` are consistent:

   ```bash
   python tools/check_versions.py
   ```

2. Update `CHANGELOG.md`.
3. Commit the change.
4. Push a tag that matches the manifest version:

   ```bash
   git tag v1.1.0
   git push origin v1.1.0
   ```

5. Wait for the **Release** workflow. It runs Ruff, pytest, the metadata check, builds `event_countdown.zip`, and creates the GitHub release.
6. Verify the release has the zip asset and that the zip contains `manifest.json` at its root.
7. Run through [release-checklist.md](release-checklist.md) before submitting the catalog PR.

## Submit the pull request to `hacs/default`

Only the repository owner or a major contributor can submit the PR, and it must come from a personal account. The PR must be editable. This repository is owned by `@allanpersson`, so submit it yourself.

The complete, copy-paste-ready guide is in [hacs-default-pr.md](hacs-default-pr.md). Short version:

1. Finish the repository settings (description, topics, Issues, Actions) and push the code.
2. Wait for the **Validate** workflow to pass (HACS Action + hassfest).
3. Create the release `v1.1.0` and copy the release URL.
4. Fork [`hacs/default`](https://github.com/hacs/default), create a branch from `master`, and add this line after `"aljopro/ha-hp-printers",`:

   ```json
   "allanpersson/hacs-EventCountdown",
   ```

5. Open the pull request against `master` with the title `Add allanpersson/hacs-EventCountdown`.
6. Use the official `hacs/default` PR template. It requires direct links to:
   - the current release,
   - the successful HACS Action job (without an `ignore` key),
   - the successful hassfest job.

Do **not** request reviews. The HACS maintainers explicitly ask you not to, and a review request can get the PR closed.

7. Keep the PR editable. If a reviewer marks it as a draft for a minor issue, fix it and mark it ready for review again.

The review backlog can take months. That is normal. Until the PR is merged, the custom-repository installation keeps working.

## After the PR is merged

The Marketplace picks the repository up in a later scheduled scan. No code change is needed. The repository then appears as a regular catalog entry, and existing custom-repository installations are treated as catalog installations automatically.

## Hygge Games

`allanpersson/hyggespil` is not in the default catalog either, as of 2026-11-30. If you want both integrations listed, submit a separate PR for Hygge Games using the same checklist. The catalog entry would be:

```json
"allanpersson/hyggespil",
```

Each repository gets its own PR and its own review.
