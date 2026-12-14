# OkeyDocu - okeydocu/ui/data_backup.py
# Backup and restore from the menu: which file, how far it is, what was done.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A restore needs the data folder alone, so the program lets go of it first: the window
closes, which ends the work with the instruments, the database is closed and the mark of the
running program is given back. Whether the restore succeeds or not, the program then starts
again, on the data restored or on the data as they were."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMessageBox, QProgressDialog

from ..backup import Backup, Cancelled, backup_name
from ..l10n import decimal, moment, plural, tr
from ..restore import Restored, examine, restore_backup
from .backup_run import run_backup
from .common import AppContext, show_error
from .file_dialogs import open_file, save_file

SHOWN_MISSING = 8  # names listed; the rest is counted


def _listed(heading: str, names: tuple[str, ...]) -> str:
    if not names:
        return ""
    rest = len(names) - SHOWN_MISSING
    more = [tr("and {count} more", count=rest)] if rest > 0 else []
    return "\n\n" + "\n".join([heading, *names[:SHOWN_MISSING], *more])


def summary(backup: Backup) -> str:
    """What the backup holds, and which files the database names were absent."""
    size = decimal(backup.size / 1_000_000, 1)
    text = plural(backup.files, "{count} file saved, {size} MB.",
                  "{count} files saved, {size} MB.", size=size)
    return text + _listed(tr("The database names files that are absent:"), backup.missing)


def restored_text(restored: Restored) -> str:
    text = plural(restored.files, "{count} file restored.", "{count} files restored.")
    if restored.aside is not None:
        text += "\n\n" + tr("The data that were there lie in {folder}.", folder=restored.aside)
    return text + _listed(tr("The backup was made without these files:"), restored.missing)


def _bar(parent, text: str) -> tuple[QProgressDialog, Callable[[int, int], None]]:
    bar = QProgressDialog(text, "", 0, 0, parent)
    bar.setCancelButton(None)
    bar.setWindowModality(Qt.WindowModality.WindowModal)
    bar.setMinimumDuration(0)

    def shown(done: int, total: int) -> None:
        bar.setMaximum(total)
        bar.setValue(done)

    return bar, shown


def back_up(parent, app: AppContext) -> Backup | None:
    """Asks where the backup goes and writes it behind a dialog that shows how far it is and
    can cancel it."""
    written: list[Backup] = []
    title = tr("Back up data")

    def write(target: Path) -> None:
        written.append(run_backup(parent, title, app.service.archive_root, target))

    try:
        if not save_file(parent, title, backup_name(), "ZIP (*.zip)", write):
            return None
    except Cancelled:
        QMessageBox.information(parent, title, tr("The backup was cancelled and left nothing"
                                                  " behind."))
        return None
    QMessageBox.information(parent, tr("Back up data"), summary(written[0]))
    return written[0]


def ask_restore(parent, made: datetime) -> bool:
    """Cancel is the default: Enter alone must not put other data in place."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setWindowTitle(tr("Restore data"))
    box.setText(tr("Restore the backup of {moment}?", moment=moment(made)))
    box.setInformativeText(tr("The present data are not deleted but set aside in the data"
                              " folder. The program then starts again."))
    restore_button = box.addButton(tr("Restore"), QMessageBox.ButtonRole.AcceptRole)
    cancel = box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(cancel)
    box.exec()
    return box.clickedButton() is restore_button


def restore(window, app: AppContext) -> bool:
    """Asks for a backup and puts it in the place of the data. True means the program has let
    go of its data and is about to start again."""
    source = open_file(window, tr("Restore data"), "", "ZIP (*.zip)")
    if not source:
        return False
    try:
        made = datetime.fromisoformat(examine(Path(source))["made"])
    except OSError as err:
        show_error(window, str(err))
        return False
    if not ask_restore(window, made):
        return False
    application = QApplication.instance()
    application.setQuitOnLastWindowClosed(False)  # the messages below still need the loop
    window.close()
    app.db.close()
    mark = getattr(application, "working", None)
    if mark is not None:
        mark.close()
    bar, shown = _bar(None, tr("Restoring \u2026"))
    try:
        done = restore_backup(Path(source), app.service.archive_root, shown)
    except OSError as err:
        bar.close()
        show_error(None, f"{err}\n\n" + tr("The data are as they were."))
    else:
        bar.close()
        QMessageBox.information(None, tr("Restore data"), restored_text(done) + "\n\n"
                                + tr("The program starts again now."))
    application.again = True
    application.quit()
    return True
