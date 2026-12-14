# OkeyDocu - okeydocu/backup_command.py
# Backup and restore from the command line, for scripts.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""`okeydocu --backup [TARGET]` writes a backup and ends, without a window, so a script or a
timer can call it while the program runs. `okeydocu --restore FILE` puts a backup in the place
of the data; it is refused while the program runs, and the data that were there are set aside.

One path goes to standard output, alone on its line, for the script to take: the ZIP a backup
wrote, the folder a restore set the present data aside in, or nothing where there were none.
How far the work is and what went wrong go to standard error. The exit status says how it
ended:

    0  done, with every file the database names
    1  nothing was written or changed
    3  done, but files the database names were absent; they are listed

Inside a sandbox the home folder and /tmp are temporary memory of the sandbox: a file written
there is gone when the command ends. A backup into such a folder is refused, and the message
says how the sandbox is given a folder that stays."""

from __future__ import annotations

import os
import sys
from collections.abc import Callable
from pathlib import Path

from .backup import write_backup
from .paths import data_dir
from .restore import restore_backup

DONE, FAILED, INCOMPLETE = 0, 1, 3
MARKS = 10  # lines of progress at most
SANDBOX = Path("/.flatpak-info")  # there inside a Flatpak
MOUNTS = Path("/proc/self/mountinfo")


def _progress(task: str) -> Callable[[int, int], None]:
    said = -1

    def progress(done: int, total: int) -> None:
        nonlocal said
        mark = done * MARKS // total
        if mark != said:
            said = mark
            print(f"{task}: {done} of {total} steps", file=sys.stderr, flush=True)

    return progress


def _stages(task: str) -> Callable[[str, int, int], None]:
    """Says each stage of a backup when it begins and, in megabytes, at most MARKS times in it."""
    said = ("", -1)

    def progress(stage: str, done: int, total: int) -> None:
        nonlocal said
        mark = (stage, done * MARKS // max(total, 1))
        if mark != said:
            said = mark
            print(f"{task}: {stage} {done / 1_000_000:.1f} of {total / 1_000_000:.1f} MB",
                  file=sys.stderr, flush=True)

    return progress


def file_system(folder: Path, mounts: str) -> str:
    """The kind of file system `folder` lies on, by the mount table `mounts`; empty where the
    table does not say."""
    found = ("", "")
    for line in mounts.splitlines():
        head, _, tail = line.partition(" - ")
        fields = head.split()
        if len(fields) < 5 or not tail:
            continue
        point = fields[4].replace("\\040", " ")
        if folder.is_relative_to(point) and len(point) >= len(found[0]):
            found = (point, tail.split()[0])
    return found[1]


def temporary(target: Path) -> bool:
    """Whether a backup written to `target` would end with the sandbox the program runs in."""
    if not SANDBOX.exists():
        return False
    folder = (target if target.is_dir() else target.parent).resolve()
    return file_system(folder, MOUNTS.read_text(encoding="utf-8")) == "tmpfs"


def run(target: str) -> int:
    if temporary(Path(target).expanduser()):
        print("backup failed: inside the sandbox this folder is temporary and ends with it; give"
              " the sandbox a folder that stays, as in\n    flatpak run --filesystem=FOLDER"
              f" {os.environ.get('FLATPAK_ID', 'APP')} --backup FOLDER", file=sys.stderr)
        return FAILED
    try:
        backup = write_backup(data_dir(), Path(target).expanduser(), _stages("backup"))
    except OSError as err:
        print(f"backup failed: {err}", file=sys.stderr)
        return FAILED
    megabytes = backup.size / 1_000_000
    print(f"backup: {backup.files} files, {megabytes:.1f} MB", file=sys.stderr)
    for name in backup.missing:
        print(f"backup: missing {name}", file=sys.stderr)
    print(backup.path)
    return INCOMPLETE if backup.missing else DONE


def run_restore(source: str) -> int:
    try:
        restored = restore_backup(Path(source).expanduser(), data_dir(), _progress("restore"))
    except OSError as err:
        print(f"restore failed: {err}", file=sys.stderr)
        return FAILED
    print(f"restore: {restored.files} files in {restored.root}", file=sys.stderr)
    for name in restored.missing:
        print(f"restore: the backup lacks {name}", file=sys.stderr)
    if restored.aside is not None:
        print(f"restore: the data that were there lie in {restored.aside}", file=sys.stderr)
        print(restored.aside)
    return INCOMPLETE if restored.missing else DONE
