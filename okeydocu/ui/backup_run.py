# OkeyDocu - okeydocu/ui/backup_run.py
# The backup in a thread of its own, behind a dialog that can cancel it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A backup to a network share can take hours, so it runs in a thread and the window stays
alive. The dialog names the target, the stage, the megabytes done and, once the stage has run
a few seconds, the time left at the rate so far. Cancel, Escape and the close button of the
window call the backup off; it stops after the piece at hand, at most 1 MB on its way to the
target, and leaves nothing behind."""

from __future__ import annotations

import threading
import time
from pathlib import Path

from PySide6.QtCore import QEventLoop, QObject, Qt, Signal
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QProgressBar, QPushButton,
                               QVBoxLayout)

from ..backup import CHECK, COPY, PACK, Backup, Cancelled, write_backup
from ..l10n import N_, decimal, tr

SCALE = 1000  # steps of the bar; byte counts beyond the range of a Qt int stay out of it
SETTLE_S = 3.0  # a stage runs this long before its rate is trusted
JOIN_S = 10.0  # the thread has signalled its end and only has to return
STAGES = {PACK: N_("Packing \u2026"), CHECK: N_("Checking \u2026"),
          COPY: N_("Copying to the target \u2026")}


class _Relay(QObject):
    """Carries what the thread reports into the thread of the window."""

    moved = Signal(str, object, object)
    ended = Signal()


def left(seconds: float) -> str:
    """The time still to go, as round as is useful."""
    if seconds < 60:
        return tr("about {seconds} s left", seconds=max(1, round(seconds)))
    minutes = round(seconds / 60)
    if minutes < 90:
        return tr("about {minutes} min left", minutes=minutes)
    return tr("about {hours} h {minutes} min left", hours=minutes // 60, minutes=minutes % 60)


def words(name: str, stage: str, done: int, total: int, elapsed: float) -> str:
    amount = tr("{done} of {total} MB", done=decimal(done / 1_000_000, 1),
                total=decimal(total / 1_000_000, 1))
    if elapsed >= SETTLE_S and 0 < done < total:
        amount += " \u00b7 " + left((total - done) * elapsed / done)
    return "\n".join((tr(STAGES[stage]), tr("Target: {name}", name=name), amount))


class BackupDialog(QDialog):
    def __init__(self, parent, title: str, name: str):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setMinimumWidth(self.fontMetrics().averageCharWidth() * 60)
        self.text = QLabel(words(name, PACK, 0, 0, 0.0))
        self.text.setWordWrap(True)
        self.bar = QProgressBar()
        self.bar.setRange(0, SCALE)
        self.cancel_button = QPushButton(tr("Cancel"))
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.cancel_button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.text)
        layout.addWidget(self.bar)
        layout.addLayout(row)

    def reject(self) -> None:
        """Escape and the close button of the window cancel; the dialog closes once the backup
        has stopped."""
        self.cancel_button.click()


def run_backup(parent, title: str, root: Path, target: Path) -> Backup:
    """Writes the backup behind the dialog. Raises `Cancelled` where it was called off, and
    what the backup raised where it failed."""
    relay, stop, outcome = _Relay(), threading.Event(), {}
    dialog = BackupDialog(parent, title, target.name)
    began = {"stage": "", "at": 0.0}

    def report(stage: str, done: int, total: int) -> None:
        if stop.is_set():
            raise Cancelled
        relay.moved.emit(stage, done, total)

    def work() -> None:
        try:
            outcome["backup"] = write_backup(root, target, report)
        except BaseException as err:  # handed to the window's thread and raised there
            outcome["error"] = err
        finally:
            relay.ended.emit()

    def shown(stage: str, done: int, total: int) -> None:
        if stop.is_set():
            return
        if stage != began["stage"]:
            began.update(stage=stage, at=time.monotonic())
        dialog.bar.setValue(done * SCALE // max(total, 1))
        dialog.text.setText(words(target.name, stage, done, total,
                                  time.monotonic() - began["at"]))

    def cancel() -> None:
        stop.set()
        dialog.cancel_button.setEnabled(False)
        dialog.text.setText(tr("Cancelling \u2026"))

    loop = QEventLoop()
    relay.moved.connect(shown)
    relay.ended.connect(loop.quit)
    dialog.cancel_button.clicked.connect(cancel)
    thread = threading.Thread(target=work, name="backup", daemon=True)
    dialog.show()
    thread.start()
    loop.exec()
    thread.join(JOIN_S)
    dialog.hide()
    dialog.deleteLater()
    if "error" in outcome:
        raise outcome["error"]
    return outcome["backup"]
