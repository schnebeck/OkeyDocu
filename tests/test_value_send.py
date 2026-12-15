# OkeyDocu - tests/test_value_send.py
# l10n: de
# The measuring window sends a value entered by hand to the field open on the instrument.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest

from okeydocu.devices.guide import CONFIGURE
from okeydocu.devices.profitest_prime.info import DRIVER_KEY
from okeydocu.l10n import speaking
from okeydocu.ui import typed_value
from okeydocu.ui.list_station import SEND
from okeydocu.ui.measuring_window import MeasuringWindow


@pytest.fixture
def window(qtbot, app):
    customer = app.db.add_customer("Muster AG")
    machine = app.db.add_asset(customer, "machine", "Presse")
    campaign = app.service.create(machine, "Prüfung", "Tester")
    with speaking("de"):
        shown = MeasuringWindow(app, campaign, DRIVER_KEY, "rlo", machine)
        qtbot.addWidget(shown)
        shown.show()
        shown.go_to(CONFIGURE)
        yield shown


def _open_limits(window) -> int:
    """Opens the list whose first setting takes a value entered by hand; its softkey."""
    for index in range(5):
        listing = window._listing(index)
        if listing is not None and listing.settings[0].typed:
            window.step_text.linkActivated.emit(f"list:{index}")
            return index
    raise AssertionError("no list with a value entered by hand")


def test_the_link_to_send_shows_only_where_the_instrument_takes_values(window):
    _open_limits(window)
    assert "Wert senden" not in window.step_text.text()
    window.types_values = True
    window._show_configure()
    assert f'href="{SEND}"' in window.step_text.text()


def test_a_value_sent_and_taken_reads_in_the_list(window, monkeypatch):
    window.types_values = True
    index = _open_limits(window)
    sent = []
    window.value_typed.connect(sent.append)
    monkeypatch.setattr(typed_value, "ask", lambda parent, setting, suggested: "0,25")
    window.step_text.linkActivated.emit(SEND)
    assert sent == ["0,25"]
    window.value_entered("")
    assert window.listed is None
    taken = dict(window.taken[(window.guide.function, index)])
    assert taken[0].endswith("<0,25Ω")


def test_a_value_not_taken_leaves_the_list_as_it_was(window, monkeypatch):
    window.types_values = True
    index = _open_limits(window)
    warned = []
    monkeypatch.setattr(typed_value, "ask", lambda parent, setting, suggested: "0,25")
    monkeypatch.setattr("okeydocu.ui.list_station.QMessageBox.warning",
                        lambda *args: warned.append(args[2]))
    window.step_text.linkActivated.emit(SEND)
    window.value_entered("Keine Antwort")
    assert warned == ["Keine Antwort"]
    assert window.listed is not None and (window.guide.function, index) not in window.taken


def test_a_cancelled_question_sends_nothing(window, monkeypatch):
    window.types_values = True
    _open_limits(window)
    sent = []
    window.value_typed.connect(sent.append)
    monkeypatch.setattr(typed_value, "ask", lambda parent, setting, suggested: None)
    window.step_text.linkActivated.emit(SEND)
    assert sent == [] and window.sending is None


def test_a_protective_conductor_limit_is_proposed_from_the_supply_cable(window):
    index = _open_limits(window)
    setting = window._listing(index).settings[0]
    stated = {"cable_length": "10", "cross_section": "1,5"}.get
    with speaking("de"):
        assert typed_value.proposed("rlo", setting, lambda key: stated(key) or "") == "0,23"
        assert typed_value.proposed("rlo", setting, lambda key: "") == ""
        assert typed_value.proposed("riso", setting, lambda key: stated(key) or "") == ""


def test_the_question_offers_what_the_element_proposes(window, monkeypatch):
    asked = []
    monkeypatch.setattr(typed_value, "ask",
                        lambda parent, setting, suggested: asked.append(suggested))
    window.types_values = True
    window.place = window.place.entered({"cable_length": "10", "cross_section": "1,5"})
    _open_limits(window)
    window.step_text.linkActivated.emit(SEND)
    assert asked == ["0,23"]
