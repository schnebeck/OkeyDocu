# OkeyDocu - okeydocu/ui/file_dialogs.py
# Dialogs for a file to read or to write, reaching what the desktop reaches.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The program reads and writes local files. A dialog that asks for a local file hides every
place the desktop reaches by a protocol of its own, such as a network share or a paired
phone. With KDE's `kioclient` at hand the dialog offers those places as well: a file chosen
there is fetched into a folder of its own before it is read, and a file to save is written
locally and handed over. Without the tool only local files are offered.

A path the program keeps and reads again later, such as that of a certificate, is asked for
with the plain dialog of Qt: a fetched copy would not stay."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtWidgets import QApplication, QFileDialog

from ..l10n import tr
from .common import show_error

TOOLS = ("kioclient", "kioclient5")
TRANSFER_TIMEOUT_S = 120  # one file; a transfer that takes longer is stopped
_fetched: list[tempfile.TemporaryDirectory] = []  # the folder of fetched files, kept while running


class TransferError(Exception):
    """A file did not get from or to its place."""


def remote_tool() -> str | None:
    """The command that copies between a local file and any place of the desktop."""
    return next((found for found in map(shutil.which, TOOLS) if found), None)


def _transfer(tool: str, source: str, target: str) -> None:
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        done = subprocess.run([tool, "--noninteractive", "--overwrite", "copy", source, target],
                              capture_output=True, text=True, timeout=TRANSFER_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise TransferError(tr("The transfer took longer than {seconds} s and was stopped.",
                               seconds=TRANSFER_TIMEOUT_S)) from None
    finally:
        QApplication.restoreOverrideCursor()
    if done.returncode:
        raise TransferError(done.stderr.strip() or tr("The file could not be transferred."))


def _fetch(tool: str, url: QUrl) -> str:
    """The local file behind `url`: itself, or a copy in a folder of its own."""
    if url.isLocalFile():
        return url.toLocalFile()
    if not _fetched:
        _fetched.append(tempfile.TemporaryDirectory(prefix="okeydocu-fetched-"))
    folder = Path(tempfile.mkdtemp(dir=_fetched[0].name))
    target = folder / (url.fileName() or "file")
    _transfer(tool, url.toString(), QUrl.fromLocalFile(str(target)).toString())
    return str(target)


def open_files(parent, title: str, folder: str = "", kinds: str = "") -> list[str]:
    """The files the user chose, as local paths; none where the dialog was left."""
    tool = remote_tool()
    if tool is None:
        return QFileDialog.getOpenFileNames(parent, title, folder, kinds)[0]
    start = QUrl.fromLocalFile(folder) if folder else QUrl()
    return _fetch_all(parent, tool, QFileDialog.getOpenFileUrls(parent, title, start, kinds)[0])


def open_file(parent, title: str, folder: str = "", kinds: str = "") -> str:
    """The one file the user chose, as a local path; empty where the dialog was left."""
    tool = remote_tool()
    if tool is None:
        return QFileDialog.getOpenFileName(parent, title, folder, kinds)[0]
    start = QUrl.fromLocalFile(folder) if folder else QUrl()
    url = QFileDialog.getOpenFileUrl(parent, title, start, kinds)[0]
    found = _fetch_all(parent, tool, [] if url.isEmpty() else [url])
    return found[0] if found else ""


def _fetch_all(parent, tool: str, urls: list[QUrl]) -> list[str]:
    names = []
    for url in urls:
        try:
            names.append(_fetch(tool, url))
        except TransferError as err:
            show_error(parent, f"{url.fileName()}: {err}")
    return names


def save_file(parent, title: str, proposal: str, kinds: str,
              write: Callable[[Path], None]) -> bool:
    """Asks where to save and lets `write` produce the file there. What goes wrong while
    writing or handing over is said to the user; the answer is whether the file is there."""
    tool = remote_tool()
    try:
        if tool is None:
            name = QFileDialog.getSaveFileName(parent, title, proposal, kinds)[0]
            if name:
                write(Path(name))
            return bool(name)
        start = QUrl.fromLocalFile(str(Path(proposal).absolute()))
        url = QFileDialog.getSaveFileUrl(parent, title, start, kinds)[0]
        if url.isEmpty():
            return False
        if url.isLocalFile():
            write(Path(url.toLocalFile()))
            return True
        with tempfile.TemporaryDirectory(prefix="okeydocu-save-") as folder:
            local = Path(folder) / (url.fileName() or "file")
            write(local)
            _transfer(tool, QUrl.fromLocalFile(str(local)).toString(), url.toString())
        return True
    except (OSError, TransferError) as err:
        show_error(parent, str(err))
        return False
