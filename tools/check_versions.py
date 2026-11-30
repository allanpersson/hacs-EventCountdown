"""Check that build.json, manifest.json and hacs.json agree."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_FILE = ROOT / "build.json"
MANIFEST_FILE = ROOT / "custom_components" / "event_countdown" / "manifest.json"
HACS_FILE = ROOT / "hacs.json"
STRINGS_FILE = ROOT / "custom_components" / "event_countdown" / "strings.json"
EN_FILE = ROOT / "custom_components" / "event_countdown" / "translations" / "en.json"
DA_FILE = ROOT / "custom_components" / "event_countdown" / "translations" / "da.json"
ICON_FILE = ROOT / "custom_components" / "event_countdown" / "brand" / "icon.png"
REPOSITORY_URL = "https://github.com/allanpersson/hacs-EventCountdown"


def _read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def _key_paths(value: object, prefix: str = "") -> set[str]:
    """Return every nested key path in a translation document."""
    paths: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            paths.add(path)
            paths.update(_key_paths(child, path))
    return paths


def main() -> int:
    """Validate version metadata."""
    build = _read_json(BUILD_FILE)
    manifest = _read_json(MANIFEST_FILE)
    hacs = _read_json(HACS_FILE)
    errors: list[str] = []

    version = build.get("version")
    number = build.get("build")
    full_version = build.get("full_version")

    if not isinstance(version, str) or not version:
        errors.append("build.json: 'version' must be a non-empty string")
    if not isinstance(number, int) or number < 1:
        errors.append("build.json: 'build' must be a positive integer")
    if (
        isinstance(version, str)
        and isinstance(number, int)
        and full_version != f"{version}+build.{number}"
    ):
        errors.append(
            "build.json: 'full_version' must be "
            f"'{version}+build.{number}', got '{full_version}'"
        )

    if manifest.get("version") != version:
        errors.append(
            "manifest.json: 'version' must match build.json "
            f"('{version}'), got '{manifest.get('version')}'"
        )
    if manifest.get("domain") != "event_countdown":
        errors.append("manifest.json: 'domain' must be 'event_countdown'")
    if manifest.get("documentation") != REPOSITORY_URL:
        errors.append(f"manifest.json: 'documentation' must be {REPOSITORY_URL}")
    if manifest.get("issue_tracker") != f"{REPOSITORY_URL}/issues":
        errors.append(
            f"manifest.json: 'issue_tracker' must be {REPOSITORY_URL}/issues"
        )
    if manifest.get("config_flow") is not True:
        errors.append("manifest.json: 'config_flow' must be true")
    categories = manifest.get("categories")
    if not isinstance(categories, list) or not 1 <= len(categories) <= 3:
        errors.append(
            "manifest.json: 'categories' must contain 1 to 3 integration categories"
        )
    if not ICON_FILE.is_file():
        errors.append("brand/icon.png is missing")
    if hacs.get("name") != manifest.get("name"):
        errors.append("hacs.json: 'name' must match manifest.json 'name'")
    if hacs.get("zip_release") is not True:
        errors.append("hacs.json: 'zip_release' must be true")
    if hacs.get("filename") != "event_countdown.zip":
        errors.append("hacs.json: 'filename' must be 'event_countdown.zip'")
    if not hacs.get("homeassistant"):
        errors.append("hacs.json: 'homeassistant' must set the minimum HA version")

    strings = _read_json(STRINGS_FILE)
    english = _read_json(EN_FILE)
    danish = _read_json(DA_FILE)
    if strings != english:
        errors.append("translations/en.json must match strings.json")
    if _key_paths(strings) != _key_paths(danish):
        errors.append("translations/da.json must have the same keys as strings.json")

    updated = build.get("updated")
    if updated:
        try:
            date.fromisoformat(str(updated))
        except ValueError:
            errors.append("build.json: 'updated' must be an ISO date (YYYY-MM-DD)")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"Versions OK: {version} (build {number})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
