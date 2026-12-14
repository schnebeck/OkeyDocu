# OkeyDocu - tests/conftest.py
# Shared fixtures. All instrument data here is synthetic.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import os
from pathlib import Path

import pytest

# The default offscreen screen measures 800 x 800, smaller than any real one.
SCREEN = Path(__file__).with_name("offscreen_screen.json")
os.environ.setdefault("QT_QPA_PLATFORM", f"offscreen:configfile={SCREEN}")

from PySide6.QtWidgets import QMessageBox

from okeydocu.__main__ import build_context
from okeydocu.campaign.plan import load_plans
from okeydocu.campaign.secret_key import SecretKeyStore
from okeydocu.campaign.service import CampaignService
from okeydocu.l10n import set_language
from okeydocu.store import Database
from okeydocu.ui.main_window import MainWindow

set_language("de")  # the German texts are what the tests read


@pytest.fixture(autouse=True)
def isolated_data(tmp_path, monkeypatch):
    monkeypatch.setenv("OKEYDOCU_DATA", str(tmp_path / "data"))


def pytest_runtest_logfinish(nodeid, location):
    """What a test leaves behind is deleted when it is over. A window without a parent, such as
    the window of a page, outlives the main window it belongs to; kept until the run ends, the
    windows of all tests together make that end take minutes."""
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication

    if QCoreApplication.instance() is None:
        return
    for widget in QApplication.topLevelWidgets():
        if widget.parent() is None:
            widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


@pytest.fixture(autouse=True)
def pointer_parked():
    """The pointer rests outside every window when a test begins. Where a test before left it,
    the row or button under it would be painted as hovered, and a test that looks at pixels
    would see that."""
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QCursor, QGuiApplication

    if QGuiApplication.instance() is not None:
        QCursor.setPos(QPoint(-50, -50))


@pytest.fixture(autouse=True)
def no_real_instruments(monkeypatch):
    """Tests must not depend on what happens to be paired with this computer."""
    monkeypatch.setattr("okeydocu.ui.campaign_dialog.find_instruments", lambda: [])
    monkeypatch.setattr("okeydocu.ui.settings_dialog.find_instruments", lambda **_: [])


@pytest.fixture(autouse=True)
def own_thumbnails(monkeypatch):
    """The thumbnail cache lives as long as the process; each test sees its own photos."""
    from okeydocu.ui import photo_shared
    monkeypatch.setattr(photo_shared, "_shared", None)


@pytest.fixture(autouse=True)
def no_remote_places(monkeypatch):
    """A file dialog asks for local files, whatever tools the desktop of this computer has."""
    from okeydocu.ui import file_dialogs

    monkeypatch.setattr(file_dialogs, "remote_tool", lambda: None)
    monkeypatch.setattr(file_dialogs, "fuse_offered", lambda: False)


@pytest.fixture(autouse=True)
def no_real_pinentry(monkeypatch):
    """No test may open the desktop's password dialog; passwords are typed into the form."""
    from okeydocu.ui import pinentry

    monkeypatch.setattr(pinentry, "program", lambda: None)


@pytest.fixture(autouse=True)
def no_real_password_store(monkeypatch):
    """Tests must never touch the password store of the person running them."""
    monkeypatch.setattr(SecretKeyStore, "key", lambda self: b"test" * 8)


@pytest.fixture(autouse=True)
def no_open_questions(monkeypatch):
    """A modal question would hang a test. Whoever expects one answers it himself."""
    monkeypatch.setattr(QMessageBox, "question", lambda *_: QMessageBox.StandardButton.No)
    monkeypatch.setattr("okeydocu.ui.instrument_control.ask_clock_sync",
                        lambda *_: False)  # set by hand, unless a test says otherwise


@pytest.fixture
def db(tmp_path):
    database = Database(tmp_path / "test.sqlite")
    yield database
    database.close()


@pytest.fixture
def service(db, tmp_path):
    return CampaignService(db, tmp_path / "archive")


@pytest.fixture
def plan():
    return load_plans()[0]


@pytest.fixture
def asset_id(db):
    customer = db.add_customer("Musterbau GmbH", city="Musterstadt")
    return db.add_asset(customer, "machine", "Presse 7", identifier="M-007")


@pytest.fixture
def app():
    context = build_context()
    yield context
    context.db.close()


@pytest.fixture
def window(qtbot, app):
    main = MainWindow(app)
    qtbot.addWidget(main)
    main.show()
    yield main
    main.campaign.shut_down()


@pytest.fixture
def asset(app):
    return app.db.add_asset(app.db.add_customer("Muster AG"), "installation", "Halle")


@pytest.fixture
def template_page(qtbot):
    from .template_page import open_template_page
    yield from open_template_page(qtbot)
