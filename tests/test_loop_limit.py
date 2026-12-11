# OkeyDocu - tests/test_loop_limit.py
# l10n: de
# What a fault loop has to carry for the protective device in front of it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from types import SimpleNamespace

import pytest

from okeydocu.campaign.loop_limit import loop_limit, voltage_to_earth
from okeydocu.campaign.measuring_place import measuring_place
from okeydocu.campaign.protection import Protection, protection_at
from okeydocu.devices.guide import CONFIGURE
from okeydocu.devices.profitest_prime.guides_loop import LOOP, LOOP_DC
from okeydocu.l10n import speaking
from okeydocu.ui.limit_text import loop_text
from okeydocu.ui.measuring_window import MeasuringWindow

CURVES = {"B": "breaker 3 5", "C": "breaker 5 10", "gG": ""}
MACHINE = {"characteristic": "C", "rated_current": "4", "nominal_voltage": "230V",
           "earthing_system_type": "TN-C-S"}


def curve_of(characteristic):
    return CURVES.get(characteristic, "")


@pytest.mark.parametrize("device, voltage, current, short_circuit, impedance", [
    (("C", "4"), "230V", 40, 60, 2 / 3 * 230 / 40),
    (("B", "16 A"), "400", 80, 120, 1.9167),
    (("B", "13"), "400/230 V", 65, 97.5, 2 / 3 * 230 / 65)])
def test_the_loop_carries_one_and_a_half_times_the_tripping_current(
        device, voltage, current, short_circuit, impedance):
    found = loop_limit(Protection(*device, voltage=voltage), curve_of)
    assert found.current == pytest.approx(current)
    assert found.short_circuit == pytest.approx(short_circuit)
    assert found.impedance == pytest.approx(impedance, abs=1e-4)


@pytest.mark.parametrize("nominal, to_earth", [
    ("230V", 230), ("400", 230), ("400/230 V", 230), ("3x400 V", 230), ("690", 400),
    ("24", None), ("110", None), ("", None)])
def test_the_voltage_to_earth_follows_from_a_usual_nominal_voltage(nominal, to_earth):
    assert voltage_to_earth(nominal) == to_earth


def test_without_a_voltage_only_the_current_is_told():
    found = loop_limit(Protection("C", "4"), curve_of)
    assert found.short_circuit == pytest.approx(60) and found.impedance is None


@pytest.mark.parametrize("protection", [
    None, Protection("gG", "16"), Protection("C", ""), Protection("C", "4", earthing="TT"),
    Protection("C", "4", earthing="IT")])
def test_nothing_is_told_without_a_breaker_or_outside_a_tn_system(protection):
    assert loop_limit(protection, curve_of) is None


@pytest.fixture
def plant(db):
    customer = db.add_customer("Muster AG")
    machine = db.add_asset(customer, "machine", "Presse")
    db.set_asset_features(machine, MACHINE)
    board = db.add_asset(customer, "distribution_board", "Schrank", machine)
    switch = db.add_asset(customer, "rcd", "FI", board)
    db.set_asset_features(switch, {"rcd_type": "A", "characteristic": "S",
                                   "rated_current": "25"})
    circuit = db.add_asset(customer, "circuit", "Steckdosen", switch)
    return {"machine": machine, "board": board, "switch": switch, "circuit": circuit}


def test_the_device_in_front_is_the_nearest_one_stated_above(db, plant):
    assert protection_at(db, plant["board"]) == Protection("C", "4", "Presse", "230V",
                                                            "TN-C-S")
    assert protection_at(db, plant["machine"]).owner == ""


def test_what_an_rcd_states_as_its_characteristic_is_no_overcurrent_device(db, plant):
    found = protection_at(db, plant["circuit"])
    assert (found.characteristic, found.rated, found.owner) == ("C", "4", "Presse")


def test_the_breaker_part_of_an_rcbo_is_the_device(db, plant):
    db.set_asset_features(plant["switch"], {"rcd_type": "A", "rated_current": "16",
                                            "circuit_breaker_characteristic": "B"})
    found = protection_at(db, plant["circuit"])
    assert (found.characteristic, found.rated, found.owner) == ("B", "16", "FI")
    assert found.voltage == "230V"


def test_without_a_device_above_there_is_none(db, plant):
    db.set_asset_features(plant["machine"], {"nominal_voltage": "230"})
    assert protection_at(db, plant["board"]) is None


def test_the_place_of_a_guide_knows_the_device_in_front_of_the_readings(db, plant):
    service = SimpleNamespace(db=db)
    db.set_asset_features(plant["circuit"], {"characteristic": "B", "rated_current": "16"})
    behind = measuring_place(service, LOOP_DC, plant["circuit"], plant["machine"])
    assert behind.asset_id == plant["switch"]
    assert (behind.protection.characteristic, behind.protection.owner) == ("B", "")
    at_board = measuring_place(service, LOOP, plant["board"], plant["machine"])
    assert at_board.protection.owner == "Presse"


def test_the_proposal_shows_its_reckoning():
    protection = Protection("C", "4", "Presse", "230V", "TN-C-S")
    with speaking("de"):
        text = loop_text("zloop", protection, "Schrank", curve_of)
        own = loop_text("zloop_dc", Protection("B", "16"), "Schrank", curve_of)
    assert "Kurzschlussstrom für Schrank: mindestens <b>60 A</b>" in text
    assert "Schutzeinrichtung von Presse, C 4 A löst spätestens bei 40 A aus." in text
    assert "höchstens 3,83 Ω haben: 2/3 × 230 V / 40 A." in text
    assert "hier C 4 A" in text
    assert "mindestens <b>120 A</b>" in own and "B 16 A löst spätestens bei 80 A aus." in own
    assert "höchstens" not in own


def test_only_the_loop_impedance_gets_this_proposal():
    protection = Protection("C", "4", voltage="230")
    assert loop_text("rlo", protection, "Schrank", curve_of) == ""
    assert loop_text("zloop", None, "Schrank", curve_of) == ""


def test_mode_and_limits_tell_the_short_circuit_current_below_the_machine(qtbot, app):
    customer = app.db.add_customer("Muster AG")
    machine = app.db.add_asset(customer, "machine", "Presse")
    app.db.set_asset_features(machine, MACHINE)
    board = app.db.add_asset(customer, "distribution_board", "Schrank", machine)
    campaign = app.service.create(machine, "Prüfung", "Prüfer")
    with speaking("de"):
        window = MeasuringWindow(app, campaign, "profitest-prime", "zloop", board)
        qtbot.addWidget(window)
        window.go(next(i for i, s in enumerate(window.guide.flow) if s.kind == CONFIGURE))
        text = window.step_text.text()
    assert "Kurzschlussstrom für Schrank: mindestens <b>60 A</b>" in text
    assert "Schutzeinrichtung von Presse, C 4 A" in text
    assert "höchstens 3,83 Ω" in text
