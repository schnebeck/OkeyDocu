# OkeyDocu - tests/test_data_restore.py
# l10n: de
# The restore from the menu: the program lets go of its data, restores and starts again.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import sqlite3
import sys
from datetime import datetime

import pytest
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from okeydocu import running
from okeydocu.ui import data_backup

from .test_backup import data  # noqa: F401  (the fixture with a campaign and its files)
from .test_restore import backup, tree  # noqa: F401


@pytest.fixture
def dialogs(monkeypatch):
    """What the message boxes said, and a program that is as it was once the test ends."""
    said = {"information": [], "warning": [], "question": []}
    monkeypatch.setattr(QMessageBox, "information",
                        lambda parent, title, text: said["information"].append(text))
    monkeypatch.setattr(QMessageBox, "warning",
                        lambda parent, title, text: said["warning"].append(text))
    application = QApplication.instance()
    yield said
    application.setQuitOnLastWindowClosed(True)
    application.again = False


def choose(monkeypatch, path) -> None:
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *_: (str(path), ""))


def customers(root) -> list[str]:
    database = sqlite3.connect(root / "okeydocu.sqlite")
    try:
        return [row[0] for row in database.execute("SELECT name FROM customers ORDER BY id")]
    finally:
        database.close()


def test_the_menu_restores_and_asks_the_program_to_start_again(
        window, app, data, backup, dialogs, monkeypatch, qtbot):  # noqa: F811
    app.db.add_customer("Later Ltd")
    choose(monkeypatch, backup)
    monkeypatch.setattr(data_backup, "ask_restore", lambda parent, made: True)
    window.restore_action.trigger()
    qtbot.wait(300)
    aside = next(data["root"].glob("before-restore-*"))
    assert customers(data["root"]) == ["Sample Ltd"]
    assert customers(aside) == ["Sample Ltd", "Later Ltd"]
    assert not window.isVisible() and QApplication.instance().again is True
    text = dialogs["information"][0]
    assert "Dateien wiederhergestellt" in text and str(aside) in text and "startet" in text
    assert dialogs["warning"] == []


def test_the_question_names_the_moment_and_cancel_is_what_enter_takes(qtbot, monkeypatch):
    asked = []

    def shown(box):
        asked.append((box.text(), box.informativeText(), box.defaultButton().text()))

    monkeypatch.setattr(QMessageBox, "exec", shown)
    assert data_backup.ask_restore(None, datetime(2026, 5, 4, 9, 30)) is False
    text, more, default = asked[0]
    assert "04.05.2026 09:30" in text and "nicht gelöscht" in more and default == "Abbrechen"


def test_who_says_no_keeps_working(window, app, data, backup, dialogs, monkeypatch):  # noqa: F811
    before = tree(data["root"])
    choose(monkeypatch, backup)
    monkeypatch.setattr(data_backup, "ask_restore", lambda parent, made: False)
    window.restore_action.trigger()
    assert window.isVisible() and not getattr(QApplication.instance(), "again", False)
    assert app.db.one("SELECT count(*) AS n FROM customers")["n"] == 1
    assert {name for name in tree(data["root"]) if "sqlite-" not in name} == {
        name for name in before if "sqlite-" not in name}


def test_a_file_that_is_no_backup_is_named_before_anything_ends(
        window, data, dialogs, monkeypatch, tmp_path):  # noqa: F811
    (tmp_path / "other.zip").write_text("no archive", encoding="utf-8")
    choose(monkeypatch, tmp_path / "other.zip")
    monkeypatch.setattr(data_backup, "ask_restore", lambda *_: pytest.fail("asked"))
    window.restore_action.trigger()
    assert window.isVisible() and "keine Datensicherung" in dialogs["warning"][0]


def test_a_restore_that_fails_says_so_and_starts_again_on_the_data_as_they_were(
        window, app, data, backup, dialogs, monkeypatch, tmp_path):  # noqa: F811
    damaged = tmp_path / "damaged.zip"
    damaged.write_bytes(backup.read_bytes().replace(b"%PDF-1.4 test", b"%PDF-1.4 tesT"))
    choose(monkeypatch, damaged)
    monkeypatch.setattr(data_backup, "ask_restore", lambda parent, made: True)
    window.restore_action.trigger()
    assert "Die Daten sind unverändert." in dialogs["warning"][0]
    assert not list(data["root"].glob("before-restore-*"))
    assert customers(data["root"]) == ["Sample Ltd"]
    assert QApplication.instance().again is True and dialogs["information"] == []


def test_the_program_starts_again_the_way_it_was_started(monkeypatch):
    started = []
    monkeypatch.setattr(sys, "orig_argv", ["python", "-m", "okeydocu", "--testproject", "prime",
                                           "--fresh"])
    monkeypatch.setattr(running.os, "execv", lambda *found: started.append(found))
    running.start_again()
    assert started == [(sys.executable, ["python", "-m", "okeydocu", "--testproject", "prime"])]
