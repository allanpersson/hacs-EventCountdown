"""Load the integration's pure modules without importing Home Assistant."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "custom_components" / "event_countdown"


def _install_package(name: str, path: Path) -> None:
    module = types.ModuleType(name)
    module.__path__ = [str(path)]
    sys.modules[name] = module


def _load_module(name: str, path: Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_install_package("custom_components", ROOT / "custom_components")
_install_package("custom_components.event_countdown", PACKAGE)
_load_module("custom_components.event_countdown.const", PACKAGE / "const.py")
_load_module("custom_components.event_countdown.lang", PACKAGE / "lang.py")
_load_module("custom_components.event_countdown.logic", PACKAGE / "logic.py")


@pytest.fixture(scope="session")
def logic() -> types.ModuleType:
    """Return the loaded logic module."""
    return sys.modules["custom_components.event_countdown.logic"]


@pytest.fixture(scope="session")
def language() -> types.ModuleType:
    """Return the loaded language module."""
    return sys.modules["custom_components.event_countdown.lang"]
