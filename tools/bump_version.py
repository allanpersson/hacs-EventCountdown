"""Increment the build number or a semantic version part."""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_FILE = ROOT / "build.json"
MANIFEST_FILE = ROOT / "custom_components" / "event_countdown" / "manifest.json"


def _read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def _write_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _next_version(version: str, part: str) -> str:
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    if match is None:
        raise SystemExit(f"Unsupported version format: {version}")
    major, minor, patch = (int(value) for value in match.groups())
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    return version


def main() -> int:
    """Bump build metadata and write both version files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "part",
        nargs="?",
        default="build",
        choices=("build", "patch", "minor", "major"),
        help="Version part to bump (default: build)",
    )
    args = parser.parse_args()

    build = _read_json(BUILD_FILE)
    old_version = str(build["version"])
    old_build = int(build["build"])
    new_version = _next_version(old_version, args.part)
    new_build = old_build + 1

    build.update(
        {
            "version": new_version,
            "build": new_build,
            "full_version": f"{new_version}+build.{new_build}",
            "updated": date.today().isoformat(),
        }
    )
    _write_json(BUILD_FILE, build)

    manifest = _read_json(MANIFEST_FILE)
    manifest["version"] = new_version
    _write_json(MANIFEST_FILE, manifest)

    print(
        f"Bumped {old_version}+build.{old_build} -> "
        f"{new_version}+build.{new_build}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
