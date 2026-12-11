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
    3  done, but files the database names were absent; they are listed"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

from .backup import write_backup
from .paths import data_dir
from .restore import restore_backup

DONE, FAILED, INCOMPLETE = 0, 1, 3
MARKS = 10  # lines of progress at most


def _progress(task: str) -> Callable[[int, int], None]:
    said = -1

    def progress(done: int, total: int) -> None:
        nonlocal said
        mark = done * MARKS // total
        if mark != said:
            said = mark
            print(f"{task}: {done} of {total} steps", file=sys.stderr, flush=True)

    return progress


def run(target: str) -> int:
    try:
        backup = write_backup(data_dir(), Path(target).expanduser(), _progress("backup"))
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
