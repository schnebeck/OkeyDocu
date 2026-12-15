# OkeyDocu - okeydocu/testprojects/__init__.py
# Test projects: the program on invented data of its own, to try it with.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A test project is the program on data of its own, made up and ready to play with: started
with `--testproject <name>`, the program works in a folder of that name below its data and
never touches the real records. The project is laid out on the first start and kept from then
on; `--fresh` begins it anew, and so does a project whose data have the layout of another
program version, since they are made up and can be laid out again.

    prime   a machine and its parts, two campaigns under way, and a PROFITEST PRIME without
            hardware: panel, dial, guides and setting lists, with random readings
    pce     the press given a reference box and a workplace, a measuring site, and a campaign
            of noise emission under way with the sound level meter PCE-428 and its
            calibrator, both read by eye"""

from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

from ..paths import data_dir

PROJECTS = ("prime", "pce")
DATABASE = "okeydocu.sqlite"


def folder(name: str) -> Path:
    """Where the data of the test project live, below the program's own."""
    return data_dir() / "testprojects" / name


def enter(name: str, fresh: bool = False) -> Path:
    """Points the program at the test project's data. To be called before anything opens the
    database; `fresh` throws the project away first, as does an outdated layout."""
    if name not in PROJECTS:
        raise ValueError(name)
    target = folder(name)
    if target.exists() and (fresh or _outdated(target / DATABASE)):
        shutil.rmtree(target)
    os.environ["OKEYDOCU_DATA"] = str(target)
    return target


def _outdated(path: Path) -> bool:
    """Whether the database at `path` has the layout of another program version."""
    from ..store.database import SCHEMA_VERSION

    if not path.exists():
        return False
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        version = connection.execute("PRAGMA user_version").fetchone()[0]
    finally:
        connection.close()
    return version not in (0, SCHEMA_VERSION)


def prepare(context, name: str) -> None:
    """Brings what the project needs beside its data, and lays the data out where there are
    none yet."""
    from . import pce, prime

    {"prime": prime.prepare, "pce": pce.prepare}[name](context)
