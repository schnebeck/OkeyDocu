# OkeyDocu - tests/test_backup_dialog.py
# The backup behind its dialog: the window stays alive, the dialog says how far, and cancels.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import threading
import time

import pytest
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from okeydocu.backup import COPY, PACK, Backup, Cancelled
from okeydocu.ui import backup_run
from okeydocu.ui.backup_run import BackupDialog, left, run_backup, words

MB = 1_000_000


def test_the_time_left_is_as_round_as_is_useful():
    assert left(0.2) == "noch etwa 1 s" and left(42) == "noch etwa 42 s"
    assert left(600) == "noch etwa 10 min" and left(3 * 3600 + 20 * 60) == "noch etwa 3 h 20 min"


def test_the_words_name_stage_target_amount_and_once_settled_the_time_left():
    early = words("backup.zip", COPY, 2 * MB, 8 * MB, 1.0)
    assert early.splitlines() == ["Kopiere ins Ziel \u2026", "Ziel: backup.zip", "2,0 von 8,0 MB"]
    settled = words("backup.zip", COPY, 2 * MB, 8 * MB, 60.0)
    assert settled.splitlines()[-1] == "2,0 von 8,0 MB \u00b7 noch etwa 3 min"


def slow_backup(seen: list, ended: threading.Event):
    """Reports a copy that would take long, piece by piece, until it is called off."""

    def write(root, target, progress):
        try:
            for piece in range(1, 10_000):
                progress(COPY, piece * 65_536, 10_000 * 65_536)
                seen.append(threading.current_thread().name)
                time.sleep(0.005)
        finally:
            ended.set()
        return Backup(target, 1, 1, ())

    return write


def test_the_window_stays_alive_and_cancel_stops_the_backup(qtbot, tmp_path, monkeypatch):
    seen, ended = [], threading.Event()
    monkeypatch.setattr(backup_run, "write_backup", slow_backup(seen, ended))
    shown = []

    def press_cancel():
        dialog = next(w for w in QApplication.topLevelWidgets() if isinstance(w, BackupDialog))
        shown.append((dialog.isVisible(), dialog.bar.value(), dialog.text.text()))
        dialog.cancel_button.click()

    QTimer.singleShot(300, press_cancel)
    with pytest.raises(Cancelled):
        run_backup(None, "Daten sichern", tmp_path, tmp_path / "backup.zip")
    assert ended.is_set() and seen and set(seen) == {"backup"}
    visible, value, text = shown[0]
    assert visible and value > 0 and "Ziel: backup.zip" in text


def test_escape_cancels_as_the_button_does(qtbot, tmp_path, monkeypatch):
    seen, ended = [], threading.Event()
    monkeypatch.setattr(backup_run, "write_backup", slow_backup(seen, ended))

    def escape():
        dialog = next(w for w in QApplication.topLevelWidgets() if isinstance(w, BackupDialog))
        dialog.reject()
        assert not dialog.cancel_button.isEnabled()

    QTimer.singleShot(200, escape)
    with pytest.raises(Cancelled):
        run_backup(None, "Daten sichern", tmp_path, tmp_path / "backup.zip")
    assert ended.is_set()


def test_a_failure_in_the_thread_is_raised_in_the_window(qtbot, tmp_path, monkeypatch):
    def failing(root, target, progress):
        progress(PACK, 1, 2)
        raise OSError("disk gone")

    monkeypatch.setattr(backup_run, "write_backup", failing)
    with pytest.raises(OSError, match="disk gone"):
        run_backup(None, "Daten sichern", tmp_path, tmp_path / "backup.zip")


def test_the_menu_says_a_cancelled_backup_left_nothing(window, tmp_path, monkeypatch):
    def cancelled(*_):
        raise Cancelled

    said = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        lambda *_: (str(tmp_path / "backup.zip"), ""))
    monkeypatch.setattr("okeydocu.ui.data_backup.run_backup", cancelled)
    monkeypatch.setattr(QMessageBox, "information",
                        lambda parent, title, text: said.append(text))
    window.backup_action.trigger()
    assert said == ["Die Sicherung wurde abgebrochen und hat nichts hinterlassen."]
