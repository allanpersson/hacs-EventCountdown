# Submit Event Countdown to the Marketplace default catalog

The Marketplace (and HACS) uses the [`hacs/default`](https://github.com/hacs/default) catalog. To make Event Countdown searchable for everyone, submit a pull request that adds this repository to the `integration` list.

The PR must come from the repository owner or a major contributor, from a personal GitHub account, and it must be editable. You are the owner, so submit it yourself.

## 1. Finish the repository settings first

The catalog checks the repository itself, not only the code.

- Set a repository description, for example:
  `A Home Assistant integration that creates sensors for upcoming birthdays, anniversaries, and one-time events.`
- Add topics, for example:
  `home-assistant`, `home-assistant-integration`, `hacs`, `hacs-integration`, `marketplace`, `birthday`, `anniversary`, `countdown`, `event-countdown`, `danish`.
- Enable **Issues** under **Settings → General → Features**.
- Enable **Actions** on the **Actions** tab if this fork has them disabled.
- Make sure GitHub detects the license as **MIT**.
- Keep the repository public and not archived.

See [marketplace.md](marketplace.md) for the full checklist.

## 2. Push the code and wait for validation

```bash
git add .
git commit -m "Modernize Event Countdown for Marketplace (1.1.0+build.23)"
git push
```

Wait for the **Validate** workflow to pass. It runs:

- **HACS Action**
- **hassfest**
- Ruff, pytest, metadata, JSON/YAML, and the release zip build

Open the successful run and copy these two links:

- the **HACS Action** job URL
- the **hassfest** job URL

Do not create the release before these jobs have passed.

## 3. Create the release

```bash
git tag v1.1.0
git push origin v1.1.0
```

The **Release** workflow runs the checks again, builds `event_countdown.zip` with `manifest.json` at the archive root, and creates a full GitHub release. Copy the release URL, for example:

`https://github.com/allanpersson/hacs-EventCountdown/releases/tag/v1.1.0`

Then run through [release-checklist.md](release-checklist.md) before submitting the catalog PR.

## 4. Add the repository to `hacs/default`

The easiest route is the GitHub web editor:

1. Open <https://github.com/hacs/default/edit/master/integration>.
2. GitHub offers to fork the repository. Accept it and create a new branch, for example `add-event-countdown`.
3. Add this line **after** `"aljopro/ha-hp-printers",` and **before** `"AllonGit/energy_hub_poland",`:

   ```json
   "allanpersson/hacs-EventCountdown",
   ```

   The surrounding lines should look like this:

   ```json
   "aljopro/ha-hp-printers",
   "allanpersson/hacs-EventCountdown",
   "AllonGit/energy_hub_poland",
   ```

4. Commit the change to the new branch.
5. Open the pull request against `master`.

### CLI route

```bash
# Fork hacs/default on GitHub first, then:
git clone https://github.com/allanpersson/default.git hacs-default
cd hacs-default
git remote add upstream https://github.com/hacs/default.git
git fetch upstream
git checkout -b add-event-countdown upstream/master
# Add the line after "aljopro/ha-hp-printers",
git add integration
git commit -m "Add allanpersson/hacs-EventCountdown"
git push origin add-event-countdown
```

Then open the PR from your fork to `hacs/default:master`.

## 5. PR title and body

Use this title:

```text
Add allanpersson/hacs-EventCountdown
```

Use this body, replacing the three links with the real URLs:

```markdown
## Checklist

- [x] I've read the [publishing documentation](https://hacs.xyz/docs/publish/start).
- [x] I've added the [HACS action](https://hacs.xyz/docs/publish/action) to my repository.
- [x] (For integrations only) I've added the [hassfest action](https://developers.home-assistant.io/blog/2020/04/16/hassfest/) to my repository.
- [x] The actions are passing without any disabled checks in my repository.
- [x] I've added a link to the action run on my repository below in the links section.
- [x] I've created a new release of the repository after the validation actions were run successfully.

## Links

Link to current release: https://github.com/allanpersson/hacs-EventCountdown/releases/tag/v1.1.0
Link to successful HACS action (without the `ignore` key): <HACS_ACTION_JOB_URL>
Link to successful hassfest action (if integration): <HASSFEST_JOB_URL>
```

Do **not** request reviews. The HACS maintainers explicitly ask you not to, and a review request can get the PR closed.

## 6. After the PR is merged

The Marketplace picks the repository up in a later scheduled scan. No code change is needed. Existing custom-repository installations are then treated as catalog installations automatically.

The review backlog can take months. That is normal. Until then, the custom-repository installation keeps working.

## 7. Hygge Games

`allanpersson/hyggespil` is not in the `hacs/default` integration list either, as of 2026-11-30. If you want Hygge Games listed too, submit a separate PR with the same checklist and add:

```json
"allanpersson/hyggespil",
```

The two repositories get separate PRs and separate reviews.
