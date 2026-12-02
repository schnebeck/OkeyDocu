# OkeyDocu - tests/test_context_help.py
# Help for the place in the program F1 is pressed at.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from PySide6.QtCore import Qt

from okeydocu.devices.brymen import info as bm877
from okeydocu.devices.guide import READ
from okeydocu.model import DeviceIdentity
from okeydocu.ui.context_help import help_html, key_text, place_of
from okeydocu.ui.measuring_window import MeasuringWindow


def test_the_help_follows_the_place_it_is_asked_at(window, app):
    owner = app.db.add_customer("Example Works")
    machine = app.db.add_asset(owner, "machine", "Press")
    assert place_of(window) == ("home", None)
    meter = bm877.save(DeviceIdentity("", "", "EX-0001", name="Bench"))
    created = app.service.create(machine, "Inspection", "Inspector", driver_key=bm877.KEY,
                                 identity=bm877.identity_of(meter.port))
    window.campaign.show_campaign(created)
    assert place_of(window) == ("campaign", None)
    guide = MeasuringWindow(app, created, bm877.KEY, "riso", machine)
    guide.go_to(READ)
    assert place_of(guide) == ("guide.read", "riso")
    shown = help_html(*place_of(guide))
    assert "Ablesen" in shown and "card:riso" in shown
    assert place_of(window.page_windows[window.master_data]) == ("master_data", None)
    guide.close()


def test_keys_are_named_as_the_keyboard_of_the_language_prints_them(qapp):
    assert key_text("Ctrl+N") == "Strg+N" and key_text("Del") == "Entf"
    assert key_text("F1") == "F1"


def test_f1_opens_and_closes_the_help(window, qtbot):
    window.show()
    window.help_action.trigger()
    assert window.context_help.isVisible()
    assert "Startseite" in window.context_help.text.toPlainText()
    window.help_action.trigger()
    assert not window.context_help.isVisible()


def test_the_help_menu_offers_the_manual_of_the_instrument_measured_with(window, app,
                                                                         tmp_path):
    from okeydocu.devices import instrument_documents as store
    owner = app.db.add_customer("Example Works")
    machine = app.db.add_asset(owner, "machine", "Press")
    meter = bm877.save(DeviceIdentity("", "", "EX-0001", name="Bench"))
    created = app.service.create(machine, "Inspection", "Inspector", driver_key=bm877.KEY,
                                 identity=bm877.identity_of(meter.port))
    window.campaign.show_campaign(created)
    window.manuals._list()
    assert window.manuals.shown == []  # none attached yet
    manual = tmp_path / "meter-manual.pdf"
    manual.write_bytes(b"%PDF-1.4 invented")
    store.attach(bm877.KEY, "EX-0001", store.MANUAL, manual)
    window.manuals._list()
    assert [action.text() for action in window.manuals.shown] == ["Handbuch: meter-manual.pdf"]


def test_f1_in_a_guide_window_shows_its_station(window, app, qtbot, monkeypatch):
    from okeydocu.ui import context_help
    owner = app.db.add_customer("Example Works")
    machine = app.db.add_asset(owner, "machine", "Press")
    meter = bm877.save(DeviceIdentity("", "", "EX-0001", name="Bench"))
    created = app.service.create(machine, "Inspection", "Inspector", driver_key=bm877.KEY,
                                 identity=bm877.identity_of(meter.port))
    # F1 works in every window of the program, a guide's window too.
    assert window.help_action.shortcutContext() == Qt.ShortcutContext.ApplicationShortcut
    guide = MeasuringWindow(app, created, bm877.KEY, "riso", machine)
    qtbot.addWidget(guide)
    guide.go_to(READ)
    monkeypatch.setattr(context_help.QApplication, "activeWindow", staticmethod(lambda: guide))
    window.help_action.trigger()
    assert "Ablesen" in window.context_help.text.toPlainText()
    guide.go_to(guide.flow[0].kind)  # it follows the station
    window.context_help._follow()
    assert "Ablesen" not in window.context_help.text.toPlainText()
    window.context_help.toggle()
