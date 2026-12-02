# OkeyDocu - okeydocu/devices/lcd.py
# What the segment display of a hand-held meter shows: two readings and its symbols.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A meter such as the BM877 has a large primary reading, a small secondary one above it, units
beside each and fixed symbols around them that are on or off. A view names what is lit; the
program draws every segment and symbol, the unlit ones faintly, as a real display shows them.
Where a result stands, `reading` and `secondary_reading` name the result keys whose figures
take the place of the digits."""

from __future__ import annotations

from dataclasses import dataclass, replace

# The symbols of the display, as the program knows them; a view lights some of them.
AUTO, HOLD, REC, COMPARE, PI, DAR, BEEP, TEST, HIGH_VOLTAGE, LOCK, BATTERY = (
    "AUTO", "H", "R", "C", "PI", "DAR", "beep", "TEST", "high_voltage", "LOCK", "battery")
AC, DC, VFD, SMOOTH, PASS, FAIL, ZERO, MAX, MIN = (
    "ac", "dc", "VFD", "smooth", "PASS", "FAIL", "zero", "MAX", "MIN")


@dataclass(frozen=True)
class Lcd:
    primary: str = ""  # digits, a point and a sign, as the display shows them
    primary_unit: str = ""  # such as "MOhm" or "V", written with the sign of ohm
    secondary: str = ""
    secondary_unit: str = ""
    marks: tuple[str, ...] = ()  # the symbols lit
    bar: float | None = None  # how far the bar graph reaches, 0 to 1; None: dark
    reading: str = ""  # result key whose figure takes the place of the primary digits
    secondary_reading: str = ""
    keys: tuple = ()  # a segment display has no softkeys beside it
    testing: tuple[str, ...] = ()  # the symbols lit while the measurement runs

    def lit(self, *marks: str) -> Lcd:
        return replace(self, marks=self.marks + marks)

    def judged(self, passed: bool | None) -> Lcd:
        """With COMPARE on, PASS or FAIL lights beside a reading that was judged."""
        if COMPARE not in self.marks or passed is None:
            return self
        return self.lit(PASS if passed else FAIL)

    def softkey(self, key) -> None:
        """No softkey shows a setting on a segment display."""
        return None
