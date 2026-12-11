# OkeyDocu - okeydocu/backup.py
# One ZIP file with the database and every file it names.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A backup is one ZIP file that holds what the program keeps, laid out as its data folder:

    okeydocu.sqlite          the database, as a snapshot taken while the program may run
    campaigns/<uuid>/...     every photo, attachment and report the database names
    *.json, settings.ini     the lists and settings beside the database
    instrument-documents/    the documents attached to instruments
    manifest.json            when and by which version it was made, and what was missing

Previews, the reduced copies of photos and the example projects are left out: they are made
again. A file the database names but the folder lacks is listed, in the manifest and to the
caller, and the backup is written without it. The ZIP is written beside its target under
another name, read back entry by entry, and only then given its name: a backup that is there
is whole. Unpacked into an empty data folder it is the data of the program again; `restore.py`
does that with the checks a restore needs."""

from __future__ import annotations

import json
import os
import sqlite3
import tempfile
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import __version__
from .devices import instrument_documents
from .l10n import tr

DATABASE, MANIFEST = "okeydocu.sqlite", "manifest.json"
FORMAT = 1
REFERENCES = ("photos", "attachments", "reports")  # table and folder of a campaign alike
BESIDE = ("settings.ini",)  # beside the database, with every JSON list there
PACKED = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".pdf", ".zip"}  # compressed as they are
CHUNK = 1 << 20


class BackupError(OSError):
    """The backup could not be written."""


@dataclass(frozen=True)
class Backup:
    path: Path
    files: int
    size: int  # of the ZIP, in bytes
    missing: tuple[str, ...]  # named by the database, absent in the folder


def backup_name(moment: datetime | None = None) -> str:
    return f"okeydocu-backup-{moment or datetime.now():%Y%m%d-%H%M%S}.zip"


def _snapshot(source: Path, target: Path) -> int:
    """Copies the database as it stands in one transaction and returns its schema version."""
    if not source.is_file():
        raise BackupError(tr("There is no database in {folder}.", folder=source.parent))
    origin = sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True, timeout=30)
    copy = sqlite3.connect(target)
    try:
        origin.backup(copy)
        state = copy.execute("PRAGMA integrity_check").fetchone()[0]
        version = copy.execute("PRAGMA user_version").fetchone()[0]
    finally:
        copy.close()
        origin.close()
    if state != "ok":
        raise BackupError(tr("The database fails its own check: {state}", state=state))
    return version


def _referenced(snapshot: Path, root: Path) -> list[tuple[str, Path]]:
    """The files of the campaigns, by what the database says, as name in the ZIP and source."""
    database = sqlite3.connect(snapshot)
    try:
        found = []
        for table in REFERENCES:
            rows = database.execute(
                f"SELECT DISTINCT c.uuid, t.file_name FROM {table} t"
                " JOIN campaigns c ON c.id = t.campaign_id WHERE t.file_name <> ''"
                " ORDER BY c.id, t.file_name")
            found += [(f"campaigns/{uuid}/{table}/{name}",
                       root / "campaigns" / uuid / table / name) for uuid, name in rows]
        return found
    finally:
        database.close()


def _beside(root: Path) -> list[tuple[str, Path]]:
    files = sorted(root.glob("*.json")) + [root / name for name in BESIDE]
    documents = root / instrument_documents.FOLDER
    files += sorted(path for path in documents.rglob("*") if path.is_file())
    return [(path.relative_to(root).as_posix(), path) for path in files if path.is_file()]


def _read_back(part: Path, step: Callable[[], None]) -> None:
    """Reads every entry to its end; the ZIP reader refuses one whose checksum differs."""
    with zipfile.ZipFile(part) as archive:
        for info in archive.infolist():
            with archive.open(info) as entry:
                while entry.read(CHUNK):
                    pass
            step()


def write_backup(root: Path, target: Path,
                 progress: Callable[[int, int], None] | None = None) -> Backup:
    """Writes the backup of the data folder `root` to `target`, a file or a folder to put it
    in under a name with the moment. `progress` hears how many of how many steps are done."""
    target = target / backup_name() if target.is_dir() else target
    part = target.with_name(target.name + ".part")
    try:
        with tempfile.TemporaryDirectory(prefix="okeydocu-backup-") as folder:
            snapshot = Path(folder) / DATABASE
            schema = _snapshot(root / DATABASE, snapshot)
            wanted = [(DATABASE, snapshot), *_beside(root), *_referenced(snapshot, root)]
            held = [(name, path) for name, path in wanted if path.is_file()]
            missing = tuple(name for name, path in wanted if not path.is_file())
            total, done = 2 * len(held) + 1, 0  # packed, read back, and the manifest

            def step() -> None:
                nonlocal done
                done += 1
                if progress is not None:
                    progress(done, total)

            manifest = {"format": FORMAT, "program": __version__, "schema": schema,
                        "made": datetime.now().isoformat(timespec="seconds"),
                        "files": len(held), "missing": list(missing)}
            with zipfile.ZipFile(part, "w", allowZip64=True) as archive:
                for name, path in held:
                    packed = path.suffix.lower() in PACKED
                    archive.write(path, name, zipfile.ZIP_STORED if packed
                                  else zipfile.ZIP_DEFLATED)
                    step()
                archive.writestr(MANIFEST, json.dumps(manifest, indent=1, ensure_ascii=False),
                                 zipfile.ZIP_DEFLATED)
            _read_back(part, step)
            os.replace(part, target)
    except (sqlite3.Error, zipfile.BadZipFile) as err:
        raise BackupError(str(err)) from err
    finally:
        part.unlink(missing_ok=True)
    return Backup(target, len(held), target.stat().st_size, missing)
