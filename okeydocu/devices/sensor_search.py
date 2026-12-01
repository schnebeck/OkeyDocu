# OkeyDocu - okeydocu/devices/sensor_search.py
# One search over the radio for the sensors of several models at once.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""BlueZ does not serve two searches of one program side by side: the second one is not
started. So there is one search, and every model tells of each advertisement heard whether it
is one of its own (`Enrolment.recognise`)."""

from __future__ import annotations

from .base import FoundInstrument
from .climate.bluez import Bluez


def search(recognisers: list, seconds: float, heard=lambda found: None,
           stopped=lambda: False) -> list[FoundInstrument]:
    """Every sensor any of `recognisers` knows, heard within `seconds`, each told to `heard`
    the moment it is; `stopped` ends the search early."""
    found: dict[str, FoundInstrument] = {}
    bus = Bluez()
    try:
        for advert in bus.listen(seconds, stopped):
            if advert.address in found:
                continue
            for recognise in recognisers:
                sensor = recognise(advert)
                if sensor is not None:
                    found[advert.address] = sensor
                    heard(sensor)
                    break
    finally:
        bus.close()
    return list(found.values())
