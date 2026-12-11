# OkeyDocu - okeydocu/campaign/loop_limit.py
# What a fault loop has to carry so that the protective device in front disconnects.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""In a TN system a fault has to draw the current that trips the protective device: the loop
impedance times that current may not exceed the voltage to earth. A fault warms the conductors,
so a loop measured cold may have two thirds of that impedance at most, and the short-circuit
current an instrument reckons from it has to reach one and a half times the tripping current
(EN 60204-1, A.1.2). A circuit-breaker trips at the upper end of its instantaneous range at
the latest; a fuse has no such range and gives no value here. The voltage to earth follows
from a usual nominal voltage; without one only the current is told. TT and IT systems are
protected otherwise and get no value."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .bonding_limit import tripping_multiple
from .protection import Protection

LOOP = ("zloop", "zloop_dc", "zloop_rlo", "zloop_half")
SHARE = 2 / 3  # of the impedance that would just trip the device
TO_EARTH = {230: 230, 240: 240, 400: 230, 415: 240, 480: 277, 690: 400}  # volts, by nominal
LOWEST = 50  # volts: smaller numbers in a voltage are not one, such as the 3 of "3x400"
OTHER_SYSTEMS = ("TT", "IT")


@dataclass(frozen=True)
class LoopLimit:
    characteristic: str
    rated: float  # amperes
    multiple: float  # of the rated current, at which the device trips at the latest
    to_earth: float | None  # volts, where the nominal voltage tells

    @property
    def current(self) -> float:
        """The current that trips the device."""
        return self.rated * self.multiple

    @property
    def short_circuit(self) -> float:
        """Amperes the short-circuit current of the loop measured cold has to reach."""
        return self.current / SHARE

    @property
    def impedance(self) -> float | None:
        """Ohms the loop measured cold may have."""
        return SHARE * self.to_earth / self.current if self.to_earth else None


def _numbers(text: str) -> list[float]:
    return [float(found.replace(",", ".")) for found in re.findall(r"\d+(?:[.,]\d+)?", text)]


def voltage_to_earth(nominal: str) -> float | None:
    """The voltage of a line conductor to earth in a supply of this nominal voltage: the
    smaller one where two are named, as in 400/230 V."""
    volts = [value for value in _numbers(nominal) if value >= LOWEST]
    return TO_EARTH.get(round(min(volts))) if volts else None


def loop_limit(protection: Protection | None,
               curve_of: Callable[[str], str]) -> LoopLimit | None:
    """`curve_of` gives the curve of a characteristic. None without a device, for a device
    without an instantaneous range and in a TT or IT system."""
    if protection is None or protection.earthing.strip().upper().startswith(OTHER_SYSTEMS):
        return None
    rated = next(iter(_numbers(protection.rated)), None)
    multiple = tripping_multiple(curve_of(protection.characteristic))
    if not rated or not multiple:
        return None
    return LoopLimit(protection.characteristic, rated, multiple,
                     voltage_to_earth(protection.voltage))
