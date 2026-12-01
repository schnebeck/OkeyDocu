# OkeyDocu - okeydocu/devices/weathermeter/guides.py
# The guided measurement of the surroundings with the WEATHERmeter.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The same measurement as with a climate sensor, with air pressure and wind besides. The
meter has no display to point it out by: it is woken instead, and the program connects to
it, so its light blinks fast. Laid out, it is watched until its readings stand."""

from __future__ import annotations

from ...l10n import N_
from ..climate.guides import PLACED, TAKEN, hints
from ..guide import MEASURE, PLACE, PREPARE, SETTLE, Action, Guide, Station

WOKEN = (
    Action((), N_("Press the centre button of the meter briefly; it wakes even if its light"
                  " shows nothing.")),
    Action((), N_("The program connects as soon as it hears the meter. A phone app in reach"
                  " may take the meter first: close it or switch off Bluetooth on the phone."
                  " Without a connection the meter switches itself off again after a short"
                  " while.")),
)
FLOW = (Station(PLACE), Station(PREPARE, N_("Wake up"), actions=WOKEN),
        Station(PREPARE, N_("Lay out"), actions=PLACED), Station(SETTLE), Station(MEASURE))

GUIDES = {guide.function: guide for guide in (
    Guide("ambient", N_("Ambient conditions"), None, "climate_sensor",
          N_("Air beside the equipment"), (), live=None, steps=(TAKEN,), flow=FLOW),
)}

__all__ = ["GUIDES", "guide_for", "hints"]


def guide_for(function: str) -> Guide | None:
    return GUIDES.get(function)
