# OkeyDocu - okeydocu/backup_delivery.py
# Where a backup is put together, and how the finished ZIP reaches its target.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A backup is packed and read back in a folder of its own inside the data folder, on the disk
the data lie on. A target behind a network share or the portal of a sandbox then receives one
finished file in one pass, and reading it back costs no transfer. On the same disk the ZIP is
only renamed into place; elsewhere it is copied under another name, which becomes the target
once every byte arrived. It is written in pieces of 1 MB: KIO FUSE sends each write to the
server on its own and waits for it, so over a line with 45 ms of round trip pieces of 64 KB
reached about 210 KB/s, pieces of 1 MB about 730 KB/s, as fast as KIO copies without FUSE.

The folder holds a lock while its backup runs. A folder whose lock is free was left by a
backup that was ended from outside, and the next backup removes it before it begins."""

from __future__ import annotations

import fcntl
import os
import shutil
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from .l10n import tr

PREFIX, SUFFIX = "backup-", ".part"
LOCK = ".lock"
COPY_CHUNK = 1 << 20  # KIO FUSE uploads each write on its own; below 1 MB that costs speed
ROOM = 64 << 20  # kept free on the disk beside the backup


class BackupError(OSError):
    """The backup could not be written."""


class Cancelled(Exception):
    """The backup was called off; nothing of it is left."""


@contextmanager
def staging(root: Path) -> Iterator[Path]:
    """A folder in `root` for one backup, locked while it is used and removed afterwards."""
    _sweep(root)
    folder = Path(tempfile.mkdtemp(prefix=PREFIX, suffix=SUFFIX, dir=root))
    lock = open(folder / LOCK, "w", encoding="utf-8")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield folder
    finally:
        lock.close()
        shutil.rmtree(folder, ignore_errors=True)


def _sweep(root: Path) -> None:
    """Removes the folders of backups that no longer run."""
    for folder in root.glob(f"{PREFIX}*{SUFFIX}"):
        if not folder.is_dir():
            continue
        try:
            with open(folder / LOCK, "a", encoding="utf-8") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                shutil.rmtree(folder, ignore_errors=True)
        except BlockingIOError:
            continue  # a backup is being made there


def ensure_room(folder: Path, needed: int) -> None:
    free = shutil.disk_usage(folder).free
    if free < needed + ROOM:
        raise BackupError(tr("There is not enough room in {folder}.", folder=folder.parent))


def same_disk(path: Path, folder: Path) -> bool:
    return os.stat(path).st_dev == os.stat(folder).st_dev


def deliver(staged: Path, target: Path, progress: Callable[[int, int], None]) -> None:
    """Puts the finished ZIP `staged` at `target`; `progress` hears the bytes copied."""
    if same_disk(staged, target.parent):
        os.replace(staged, target)
        return
    size = staged.stat().st_size
    part = target.with_name(target.name + SUFFIX)
    try:
        with open(staged, "rb") as source, open(part, "wb") as sink:
            done = 0
            while chunk := source.read(COPY_CHUNK):
                sink.write(chunk)
                done += len(chunk)
                progress(done, size)
            sink.flush()
            os.fsync(sink.fileno())
        if part.stat().st_size != size:
            raise BackupError(tr("The copy in {folder} is incomplete.", folder=target.parent))
        os.replace(part, target)
    except BaseException:
        part.unlink(missing_ok=True)
        raise
