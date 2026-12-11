# OkeyDocu - okeydocu/running.py
# Who works on a data folder: the program, or a restore that needs it alone.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A lock on one file in the data folder says who is at work there. Every window of the
program shares it; a restore asks for it alone and is refused while any window holds it, and a
window is refused while a restore holds it. The system drops the lock when its holder ends,
however it ends, so nothing is left to clear away."""

from __future__ import annotations

import fcntl
import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import IO

from .l10n import tr

LOCK = "okeydocu.lock"


class DataInUse(OSError):
    """Someone else is at work in the data folder."""


def _held(root: Path, how: int) -> IO[str]:
    root.mkdir(parents=True, exist_ok=True)
    handle = open(root / LOCK, "a", encoding="utf-8")
    try:
        fcntl.flock(handle, how | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        raise
    return handle


def working(root: Path) -> IO[str] | None:
    """The mark of a running program, to be kept as long as it runs. A file system that knows
    no locks gives none; the program runs there unmarked."""
    try:
        return _held(root, fcntl.LOCK_SH)
    except BlockingIOError:
        raise DataInUse(tr("The data are being restored right now.")) from None
    except OSError:
        return None


@contextmanager
def alone(root: Path) -> Iterator[None]:
    """Holds the data folder for one task that no running program may share."""
    try:
        handle = _held(root, fcntl.LOCK_EX)
    except BlockingIOError:
        raise DataInUse(tr("The program is running on these data and has to be ended"
                           " first.")) from None
    try:
        yield
    finally:
        handle.close()


def start_again() -> None:
    """Puts the program in its own place, started the way it was. A test project that was
    begun anew stays as it is now."""
    sys.stdout.flush()
    sys.stderr.flush()
    os.execv(sys.executable, [word for word in sys.orig_argv if word != "--fresh"])
