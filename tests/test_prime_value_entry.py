# OkeyDocu - tests/test_prime_value_entry.py
# A value typed into the entry field open on the PROFITEST PRIME, and nothing else.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest

from okeydocu.devices import Capability, DeviceError
from okeydocu.devices.profitest_prime import driver as prime_driver
from okeydocu.devices.profitest_prime.driver import ProfitestPrimeDriver
from okeydocu.devices.profitest_prime.simulated import SimulatedPrime
from okeydocu.devices.profitest_prime.transport import ForbiddenCommand, PrimeTransport
from okeydocu.devices.profitest_prime.value_entry import allowed, entry_lines, keyboard_text
from okeydocu.devices.screen import Setting
from okeydocu.ui import typed_value

from .prime_helpers import FakeInstrument


def test_the_value_is_written_as_the_keyboard_of_the_instrument_writes_it():
    assert keyboard_text("0,30") == "0.30"
    assert keyboard_text(" 1.5 ") == "1.5"
    assert keyboard_text("230/400") == "230/400"
    for wrong in ("", "0,3a", "*OK*", "-1", "0.3\n*EDIT*OBJ*"):
        with pytest.raises(DeviceError):
            keyboard_text(wrong)


def test_an_entry_empties_the_field_types_and_confirms():
    assert entry_lines("0,25") == ("USERINPUT *DEL*ALL*", "USERINPUT 0.25", "USERINPUT *OK*")


def test_only_the_lines_of_an_entry_are_allowed():
    for line in entry_lines("9,99"):
        assert allowed(line)
    for line in ("USERINPUT *EDIT*OBJ*", "USERINPUT *SEARCH*ALL*", "USERINPUT *NAVI*UP*",
                 "USERINPUT 0,3", "USERINPUT *OK* 1", "USERINPUT", "SYS:RESET 0.3",
                 "USERINPUT *SERVICEMODE*ENTER*"):
        assert not allowed(line), line


def test_the_transport_refuses_any_other_line():
    instrument = FakeInstrument()
    transport = PrimeTransport(instrument)
    with pytest.raises(ForbiddenCommand):
        transport.type_line("USERINPUT *EDIT*OBJ*")
    transport.type_line("USERINPUT *OK*")
    transport.close()
    assert instrument.sent == ["USERINPUT *OK*"]


def test_the_driver_sends_the_three_lines_in_order(monkeypatch):
    monkeypatch.setattr(prime_driver, "GAP_S", 0)
    instrument = FakeInstrument()
    meter = ProfitestPrimeDriver(channel_factory=lambda: instrument, reconnect_delay_s=0.01)
    assert Capability.TYPE_VALUE in meter.capabilities
    meter.open()
    try:
        meter.enter_value("0,4")
    finally:
        meter.close()
    typed = [line for line in instrument.sent if line.startswith("USERINPUT")]
    assert typed == ["USERINPUT *DEL*ALL*", "USERINPUT 0.4", "USERINPUT *OK*"]


def test_a_closed_connection_sends_nothing():
    with pytest.raises(DeviceError):
        ProfitestPrimeDriver(channel_factory=FakeInstrument).enter_value("0.4")


def test_the_simulated_instrument_keeps_the_value():
    meter = SimulatedPrime()
    assert Capability.TYPE_VALUE in meter.capabilities
    meter.enter_value("0,25")
    assert meter.entered == "0,25"
    with pytest.raises(DeviceError):
        meter.enter_value("abc")


def test_the_value_entered_by_hand_reads_as_the_list_words_it():
    limit = Setting("RLO <1,00Ω", (("<0,10", "<1,00"),), typed="<9,99Ω")
    assert typed_value.parts(limit.typed) == ("<", "9,99", "Ω")
    assert typed_value.name_of(limit) == "RLO"
    assert typed_value.worded(limit, "0.25") == "RLO <0,25Ω"
    assert typed_value.name_of(Setting("U: >250V", typed=">250V")) == "U"
