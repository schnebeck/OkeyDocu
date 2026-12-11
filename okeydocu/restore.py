# OkeyDocu - okeydocu/restore.py
# A backup put in the place of the data, the data that were there set aside.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Restoring changes nothing until the backup has proven whole. The ZIP is unpacked into a
folder of its own inside the data folder; reading an entry checks its checksum, and the
database is checked by itself. Only then the two change places: what the data folder holds of
the kind a backup holds moves into `before-restore-<moment>`, and the unpacked files move in.
Nothing is deleted, and a move that fails is taken back. A journal that a crash left beside
the database moves aside with it, so it can never be applied to the database restored.

A restore needs the data folder alone and is refused while the program runs. A backup made for
another layout of the database is refused as well: the program would not open it."""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import time
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePosixPath

from .backup import BESIDE, DATABASE, FORMAT, MANIFEST
from .devices import instrument_documents
from .l10n import tr
from .running import alone
from .store.database import SCHEMA_VERSION

FOLDERS = ("campaigns", instrument_documents.FOLDER)


class RestoreError(OSError):
    """The backup was not restored; the data folder is as it was."""


@dataclass(frozen=True)
class Restored:
    root: Path
    files: int
    aside: Path | None  # where the data went that were there
    missing: tuple[str, ...]  # absent already when the backup was made


def _owned(name: str) -> bool:
    """Whether an entry of the data folder is of the kind a backup holds."""
    journal = name.startswith(DATABASE + "-")
    return name in (DATABASE, *FOLDERS, *BESIDE) or journal or name.endswith(".json")


def _manifest(archive: zipfile.ZipFile) -> dict:
    try:
        manifest = json.loads(archive.read(MANIFEST))
        known = manifest["format"] == FORMAT and DATABASE in archive.namelist()
        schema = manifest["schema"]
        datetime.fromisoformat(manifest["made"])
    except (KeyError, TypeError, ValueError):
        known = False
    if not known:
        raise RestoreError(tr("This file is not a backup of the program."))
    if schema != SCHEMA_VERSION:
        raise RestoreError(tr("The backup holds version {found} of the database, this program"
                              " needs version {needed}.", found=schema, needed=SCHEMA_VERSION))
    return manifest


def examine(source: Path) -> dict:
    """What a backup says about itself: `made`, `files`, `missing`. Refused like a restore
    where the file is no backup or holds another version of the database."""
    try:
        with zipfile.ZipFile(source) as archive:
            return _manifest(archive)
    except zipfile.BadZipFile as err:
        raise RestoreError(tr("This file is not a backup of the program.")) from err


def _entries(archive: zipfile.ZipFile, root: Path) -> list[zipfile.ZipInfo]:
    """The files to unpack, each with a name that stays inside the data folder."""
    entries = [info for info in archive.infolist()
               if not info.is_dir() and info.filename != MANIFEST]
    for info in entries:
        place = PurePosixPath(info.filename)
        inside = not place.is_absolute() and ".." not in place.parts and "\\" not in info.filename
        expected = len(place.parts) > 1 and place.parts[0] in FOLDERS
        if not inside or not (expected or (len(place.parts) == 1 and _owned(place.name))):
            raise RestoreError(tr("This file is not a backup of the program."))
    if sum(info.file_size for info in entries) > shutil.disk_usage(root).free:
        raise RestoreError(tr("There is not enough room in {folder}.", folder=root))
    return entries


def _unpack(archive: zipfile.ZipFile, info: zipfile.ZipInfo, staging: Path) -> None:
    path = Path(archive.extract(info, staging))
    made = time.mktime((*info.date_time, 0, 0, -1))
    os.utime(path, (made, made))


def _check(database: Path) -> None:
    connection = sqlite3.connect(database)
    try:
        state = connection.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        connection.close()
    if state != "ok":
        raise RestoreError(tr("The database fails its own check: {state}", state=state))


def _swap(root: Path, staging: Path, aside: Path) -> Path | None:
    """Moves what is there aside and the unpacked files in, or takes every move back."""
    present = sorted(path for path in root.iterdir() if _owned(path.name))
    moved: list[tuple[Path, Path]] = []
    try:
        if present:
            aside.mkdir()
        for origin, target in ([(path, aside / path.name) for path in present]
                               + [(path, root / path.name) for path in sorted(staging.iterdir())]):
            os.replace(origin, target)
            moved.append((origin, target))
    except OSError:
        for origin, target in reversed(moved):
            os.replace(target, origin)
        if present:
            aside.rmdir()
        raise
    return aside if present else None


def restore_backup(source: Path, root: Path,
                   progress: Callable[[int, int], None] | None = None) -> Restored:
    """Puts the backup `source` in the place of the data in `root`. `progress` hears how many
    of how many files are unpacked."""
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
    staging = root / f"restore-{stamp}.part"
    try:
        with alone(root), zipfile.ZipFile(source) as archive:
            manifest = _manifest(archive)
            entries = _entries(archive, root)
            for count, info in enumerate(entries, 1):
                _unpack(archive, info, staging)
                if progress is not None:
                    progress(count, len(entries))
            _check(staging / DATABASE)
            aside = _swap(root, staging, root / f"before-restore-{stamp}")
    except (sqlite3.Error, zipfile.BadZipFile) as err:
        raise RestoreError(str(err)) from err
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return Restored(root, len(entries), aside, tuple(manifest.get("missing", ())))
