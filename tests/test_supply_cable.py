# OkeyDocu - tests/test_supply_cable.py
# l10n: de
# The supply cable an element above states, reckoned with at the elements below it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from types import SimpleNamespace

import pytest

from okeydocu.campaign.conductor_limit import conductor_limit
from okeydocu.campaign.measuring_place import measuring_place
from okeydocu.campaign.supply_cable import cable_above
from okeydocu.devices.guide import CONFIGURE
from okeydocu.devices.profitest_prime.guides_resistance import PROTECTIVE_CONDUCTOR
from okeydocu.l10n import speaking
from okeydocu.ui.limit_text import limit_text
from okeydocu.ui.measuring_window import MeasuringWindow

CABLE = {"cable_length": "5", "cross_section": "2.5", "supply_connection": "Schuko plug"}


@pytest.fixture
def plant(db):
    customer = db.add_customer("Muster AG")
    machine = db.add_asset(customer, "machine", "Presse", identifier="M1")
    db.set_asset_features(machine, CABLE)
    board = db.add_asset(customer, "distribution_board", "Schrank", machine)
    field = db.add_asset(customer, "field", "Feld", board)
    return {"machine": machine, "board": board, "field": field}


def place_at(db, plant, name):
    return measuring_place(SimpleNamespace(db=db), PROTECTIVE_CONDUCTOR, plant[name],
                           plant["machine"])


@pytest.mark.parametrize("name", ["board", "field"])
def test_an_element_below_is_reckoned_with_the_cable_of_the_machine(db, plant, name):
    place = place_at(db, plant, name)
    found = conductor_limit(place.stated)
    assert found.value == pytest.approx(0.1378) and found.binding
    assert place.cable_of == "M1 Presse"


def test_the_machine_is_reckoned_with_its_own_cable_and_names_no_other(db, plant):
    place = place_at(db, plant, "machine")
    assert conductor_limit(place.stated).value == pytest.approx(0.1378)
    assert place.cable_of == ""


def test_the_nearest_cable_above_counts_as_a_whole(db, plant):
    db.set_asset_features(plant["board"], {"cable_length": "20"})
    place = place_at(db, plant, "field")
    assert place.cable_of == "Schrank"
    assert place.stated("cable_length").startswith("20")
    assert place.stated("cross_section") == ""
    assert conductor_limit(place.stated) is None


def test_an_element_with_a_cable_of_its_own_takes_none_from_above(db, plant):
    db.set_asset_features(plant["field"], {"cross_section": "1.5"})
    place = place_at(db, plant, "field")
    assert place.cable_of == ""
    assert place.stated("cable_length") == ""


def test_without_a_cable_above_there_is_none(db, plant):
    db.set_asset_features(plant["machine"], {"supply_connection": "Schuko plug"})
    assert cable_above(db, plant["board"]) is None
    assert place_at(db, plant, "board").cable_of == ""


def test_the_reckoning_says_whose_cable_it_is():
    with speaking("de"):
        text = limit_text("rlo", lambda key: CABLE.get(key, ""), "Schrank",
                          cable_of="M1 Presse")
    assert "Vorgeschlagener Grenzwert für Schrank: <b>0,14 Ω</b>" in text
    assert "Gemessen vom Schutzkontakt des Steckers aus. Anschlussleitung von M1 Presse, 5 m" in text
    assert "5 m Kupfer mit 2,5 mm²: 0,04 Ω" in text


def test_mode_and_limits_propose_the_limit_at_an_element_below_the_machine(qtbot, app):
    customer = app.db.add_customer("Muster AG")
    machine = app.db.add_asset(customer, "machine", "Presse")
    app.db.set_asset_features(machine, CABLE)
    board = app.db.add_asset(customer, "distribution_board", "Schrank", machine)
    campaign = app.service.create(machine, "Prüfung", "Prüfer")
    with speaking("de"):
        window = MeasuringWindow(app, campaign, "profitest-prime", "rlo", board)
        qtbot.addWidget(window)
        window.go(next(i for i, s in enumerate(window.guide.flow) if s.kind == CONFIGURE))
        text = window.step_text.text()
    assert "Vorgeschlagener Grenzwert für Schrank: <b>0,14 Ω</b>" in text
    assert "Anschlussleitung von Presse, 5 m Kupfer mit 2,5 mm²" in text
