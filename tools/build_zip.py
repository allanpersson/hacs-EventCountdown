"""Build the Marketplace/HACS release zip for Event Countdown."""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT_DIR = ROOT / "custom_components" / "event_countdown"
SKIP_DIRS = {"__pycache__"}
SKIP_SUFFIXES = {".pyc", ".pyo"}
SKIP_NAMES = {".DS_Store", "Thumbs.db"}


def main() -> int:
    """Create a zip with manifest.json at the archive root."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        default="event_countdown.zip",
        help="Output zip path (default: event_countdown.zip)",
    )
    args = parser.parse_args()
    output = Path(args.output)

    files = [
        path
        for path in sorted(COMPONENT_DIR.rglob("*"))
        if path.is_file()
        and not any(part in SKIP_DIRS for part in path.parts)
        and path.suffix not in SKIP_SUFFIXES
        and path.name not in SKIP_NAMES
    ]

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, path.relative_to(COMPONENT_DIR).as_posix())

    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()

    if "manifest.json" not in names:
        print("ERROR: manifest.json is not at the archive root", file=sys.stderr)
        return 1
    if any(name.startswith("custom_components/") for name in names):
        print("ERROR: archive contains a custom_components/ prefix", file=sys.stderr)
        return 1

    print(f"Built {output} with {len(names)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
