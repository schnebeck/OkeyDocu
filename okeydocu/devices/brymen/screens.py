# OkeyDocu - okeydocu/devices/brymen/screens.py
# What the BM877's display shows at each of its guides, before and after a reading.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""After the manual: an insulation test shows "-.---" until TEST is pressed, the test voltage
selected for a second in the small digits and then the voltage actually applied; the earth
continuity test shows its measuring current there, 200 mA. Once the tester has typed in what
they read, the display shows those figures, so the drawing and the record agree."""

from __future__ import annotations

from ..lcd import AC, AUTO, COMPARE, DAR, DC, HIGH_VOLTAGE, LOCK, PI, TEST, Lcd
from .panel import INSULATION

VOLTS_AC = Lcd("0.000", "V", "00.00", "Hz", (AUTO, AC), 0.0, reading="u",
               secondary_reading="f")
VOLTS_DC = Lcd("0.000", "V", "", "", (AUTO, DC), 0.0, reading="u_dc")
OHMS = Lcd("OL", "M\u03a9", "", "", (AUTO,), None, reading="r")
EARTH = Lcd("-.---", "\u03a9", "200", "mA", (AUTO,), None, reading="rlo", testing=(TEST,))


def insulation(volts: int) -> Lcd:
    """Before the test: the dashes, and the voltage selected in the small digits."""
    return Lcd("-.---", "M\u03a9", f"{volts:04d}", "V", (COMPARE,), None, reading="riso",
               secondary_reading="u_iso", testing=(TEST, HIGH_VOLTAGE))


INSULATION_VIEWS = {detent: insulation(volts) for detent, volts in INSULATION.items()}
POLARIZATION = Lcd("-.---", "M\u03a9", "1000", "", (PI, LOCK), None, reading="pi",
                   testing=(TEST, HIGH_VOLTAGE))
ABSORPTION = Lcd("-.---", "M\u03a9", "0100", "", (DAR, LOCK), None, reading="dar",
                 testing=(TEST, HIGH_VOLTAGE))
