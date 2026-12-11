# OkeyDocu - okeydocu/ui/file_dialogs.py
# Dialogs for a file to read or to write, reaching what the desktop reaches.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The program reads and writes local files. A dialog that asks for a local file hides every
place the desktop reaches by a protocol of its own, such as a network share or a paired
phone. On a KDE desktop the dialogs offer those places as well, by two ways:

    KIO FUSE   mounts the place behind an address and names the local path of the file, which
               is then read or written where it lies; this is the way KDE gives programs that
               do not speak its protocols
    kioclient  copies one file: a file to read is fetched into a folder of its own first, a
               file to save is written locally and handed over

The mount is tried first, the copy where the mount is not offered, fails or refuses the file.
With neither at hand only local files are offered.

A path the program keeps and reads again later, such as that of a certificate, is asked for
with the plain dialog of Qt: neither a mount nor a fetched copy would stay."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtDBus import QDBus, QDBusConnection, QDBusMessage
from PySide6.QtWidgets import QApplication, QFileDialog

from ..l10n import tr
from .common import show_error

TOOLS = ("kioclient", "kioclient5")
FUSE = ("org.kde.KIOFuse", "/org/kde/KIOFuse", "org.kde.KIOFuse.VFS", "mountUrl")
MOUNT_TIMEOUT_S = 60  # the desktop may ask for a password on the way
TRANSFER_TIMEOUT_S = 120  # one file, and a second more for each megabyte it is known to have
_fetched: list[tempfile.TemporaryDirectory] = []  # the folder of fetched files, kept while running


class TransferError(Exception):
    """A file did not get from or to its place."""


def remote_tool() -> str | None:
    """The command that copies between a local file and any place of the desktop."""
    return next((found for found in map(shutil.which, TOOLS) if found), None)


def fuse_offered() -> bool:
    """Whether KIO FUSE answers on the session bus, running or started when called."""
    bus = QDBusConnection.sessionBus()
    if not bus.isConnected():
        return False
    names = bus.interface()
    return FUSE[0] in (*names.registeredServiceNames().value(),
                       *names.activatableServiceNames().value())


def reaches_remote() -> bool:
    return fuse_offered() or remote_tool() is not None


def _mounted(url: QUrl) -> str:
    """The local path KIO FUSE names for `url`; empty where it does not mount the place."""
    if not fuse_offered():
        return ""
    call = QDBusMessage.createMethodCall(*FUSE)
    call.setArguments([url.toString()])
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        reply = QDBusConnection.sessionBus().call(call, QDBus.CallMode.Block,
                                                  MOUNT_TIMEOUT_S * 1000)
    finally:
        QApplication.restoreOverrideCursor()
    done = reply.type() == QDBusMessage.MessageType.ReplyMessage and reply.arguments()
    return reply.arguments()[0] if done else ""


def _transfer(source: str, target: str, seconds: int = TRANSFER_TIMEOUT_S) -> None:
    tool = remote_tool()
    if tool is None:
        raise TransferError(tr("This place cannot be reached from here."))
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        done = subprocess.run([tool, "--noninteractive", "--overwrite", "copy", source, target],
                              capture_output=True, text=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        raise TransferError(tr("The transfer took longer than {seconds} s and was stopped.",
                               seconds=seconds)) from None
    finally:
        QApplication.restoreOverrideCursor()
    if done.returncode:
        raise TransferError(done.stderr.strip() or tr("The file could not be transferred."))


def _readable(url: QUrl) -> str:
    """The local file behind `url`: itself, its place in the mount, or a fetched copy."""
    if url.isLocalFile():
        return url.toLocalFile()
    mounted = _mounted(url)
    if mounted and os.path.isfile(mounted) and os.access(mounted, os.R_OK):
        return mounted
    if not _fetched:
        _fetched.append(tempfile.TemporaryDirectory(prefix="okeydocu-fetched-"))
    target = Path(tempfile.mkdtemp(dir=_fetched[0].name)) / (url.fileName() or "file")
    _transfer(url.toString(), QUrl.fromLocalFile(str(target)).toString())
    return str(target)


def _write(url: QUrl, write: Callable[[Path], None]) -> None:
    """Lets `write` produce the file behind `url`: where it goes, in the mount, or locally to
    be handed over."""
    if url.isLocalFile():
        write(Path(url.toLocalFile()))
        return
    mounted = _mounted(url)
    if mounted and os.path.isdir(os.path.dirname(mounted)):
        try:
            write(Path(mounted))
            return
        except OSError:
            if remote_tool() is None:
                raise
    with tempfile.TemporaryDirectory(prefix="okeydocu-save-") as folder:
        local = Path(folder) / (url.fileName() or "file")
        write(local)
        megabytes = local.stat().st_size // 1_000_000  # a large file is given a second each
        _transfer(QUrl.fromLocalFile(str(local)).toString(), url.toString(),
                  TRANSFER_TIMEOUT_S + megabytes)


def _all_readable(parent, urls: list[QUrl]) -> list[str]:
    names = []
    for url in urls:
        try:
            names.append(_readable(url))
        except TransferError as err:
            show_error(parent, f"{url.fileName()}: {err}")
    return names


def open_files(parent, title: str, folder: str = "", kinds: str = "") -> list[str]:
    """The files the user chose, as local paths; none where the dialog was left."""
    if not reaches_remote():
        return QFileDialog.getOpenFileNames(parent, title, folder, kinds)[0]
    start = QUrl.fromLocalFile(folder) if folder else QUrl()
    return _all_readable(parent, QFileDialog.getOpenFileUrls(parent, title, start, kinds)[0])


def open_file(parent, title: str, folder: str = "", kinds: str = "") -> str:
    """The one file the user chose, as a local path; empty where the dialog was left."""
    if not reaches_remote():
        return QFileDialog.getOpenFileName(parent, title, folder, kinds)[0]
    start = QUrl.fromLocalFile(folder) if folder else QUrl()
    url = QFileDialog.getOpenFileUrl(parent, title, start, kinds)[0]
    found = _all_readable(parent, [] if url.isEmpty() else [url])
    return found[0] if found else ""


def save_file(parent, title: str, proposal: str, kinds: str,
              write: Callable[[Path], None]) -> bool:
    """Asks where to save and lets `write` produce the file there. What goes wrong while
    writing or handing over is said to the user; the answer is whether the file is there."""
    try:
        if not reaches_remote():
            name = QFileDialog.getSaveFileName(parent, title, proposal, kinds)[0]
            url = QUrl.fromLocalFile(name) if name else QUrl()
        else:
            start = QUrl.fromLocalFile(str(Path(proposal).absolute()))
            url = QFileDialog.getSaveFileUrl(parent, title, start, kinds)[0]
        if url.isEmpty():
            return False
        _write(url, write)
        return True
    except (OSError, TransferError) as err:
        show_error(parent, str(err))
        return False
