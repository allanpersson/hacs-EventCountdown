"""Validate the packaged Event Countdown release archive."""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = {
    "__init__.py",
    "brand/icon.png",
    "brand/icon@2x.png",
    "config_flow.py",
    "const.py",
    "lang.py",
    "logic.py",
    "manifest.json",
    "sensor.py",
    "strings.json",
    "translations/da.json",
    "translations/en.json",
}
FORBIDDEN_PREFIXES = ("custom_components/", ".git/")
FORBIDDEN_PARTS = {"__pycache__", ".DS_Store", "Thumbs.db"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo"}


def main() -> int:
    """Check the archive that Marketplace/HACS will install."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "archive",
        nargs="?",
        default="event_countdown.zip",
        help="Release zip to check (default: event_countdown.zip)",
    )
    args = parser.parse_args()
    archive_path = Path(args.archive)
    errors: list[str] = []

    if not archive_path.is_file():
        print(f"ERROR: archive not found: {archive_path}", file=sys.stderr)
        return 1

    with zipfile.ZipFile(archive_path) as archive:
        names = set(archive.namelist())
        if "manifest.json" not in names:
            errors.append("manifest.json is not at the archive root")
            manifest: dict = {}
        else:
            manifest = json.loads(archive.read("manifest.json"))

    for required in sorted(REQUIRED_FILES):
        if required not in names:
            errors.append(f"missing required file: {required}")

    for name in sorted(names):
        if name.startswith(FORBIDDEN_PREFIXES):
            errors.append(f"forbidden path in archive: {name}")
        if any(part in FORBIDDEN_PARTS for part in Path(name).parts):
            errors.append(f"forbidden file in archive: {name}")
        if Path(name).suffix in FORBIDDEN_SUFFIXES:
            errors.append(f"compiled file in archive: {name}")

    build = json.loads((ROOT / "build.json").read_text(encoding="utf-8"))
    if manifest.get("domain") != "event_countdown":
        errors.append("manifest.json: domain must be event_countdown")
    if manifest.get("version") != build.get("version"):
        errors.append(
            "manifest.json: version must match build.json "
            f"({build.get('version')})"
        )

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"Release zip OK: {len(names)} files, version {manifest.get('version')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
