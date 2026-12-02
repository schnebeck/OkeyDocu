# OkeyDocu - okeydocu/devices/manual_known.py
# The meters read by eye that are registered with this program, in the local data folder.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Such a meter tells nothing of itself, so what the tester typed in when registering it is
kept: driver, maker, model, serial number, a name and the calibration dates. The list lives in
the user's data folder, never with the program, as it describes one person's equipment."""

from __future__ import annotations

import json
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path

from ..model import DeviceIdentity
from ..paths import data_dir

FILE = "manual-instruments.json"


def _path(folder: Path | None) -> Path:
    return (folder or data_dir()) / FILE


def _load(folder: Path | None) -> list[dict]:
    path = _path(folder)
    if not path.exists():
        return []
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return []
    return [entry for entry in entries if isinstance(entry, dict)]


def _identity(entry: dict) -> DeviceIdentity:
    data = {key: value for key, value in entry.items() if key != "driver"}
    for key in ("calibrated_on", "recalibration_due"):
        data[key] = date.fromisoformat(data[key]) if data.get(key) else None
    return DeviceIdentity(**data)


def registered(driver: str, folder: Path | None = None) -> list[DeviceIdentity]:
    return [_identity(entry) for entry in _load(folder) if entry.get("driver") == driver]


def register(driver: str, identity: DeviceIdentity, folder: Path | None = None) -> None:
    """Adds a meter, or replaces the entry with its driver and serial number."""
    entries = [entry for entry in _load(folder)
               if (entry.get("driver"), entry.get("serial_no")) != (driver, identity.serial_no)]
    entry = asdict(replace(identity))
    for key in ("calibrated_on", "recalibration_due"):
        entry[key] = entry[key].isoformat() if entry[key] else None
    entries.append({"driver": driver, **entry})
    _path(folder).write_text(json.dumps(entries, indent=1, ensure_ascii=False),
                             encoding="utf-8")


def unregister(driver: str, serial_no: str, folder: Path | None = None) -> None:
    entries = [entry for entry in _load(folder)
               if (entry.get("driver"), entry.get("serial_no")) != (driver, serial_no)]
    _path(folder).write_text(json.dumps(entries, indent=1, ensure_ascii=False),
                             encoding="utf-8")
