# OkeyDocu - okeydocu/devices/weathermeter/protocol.py
# What the WEATHERmeter sends: its characteristics and the packet of its readings.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Read at the meter itself (model TE-WEM-01, hardware r3, firmware 7) and checked against
the maker's app: with the notifications of 961f0005 on, a packet of 16 bytes arrives every
second, its numbers little-endian. Bytes 0-1 wind speed in mm/s, 2-7 three signed numbers
of its position sensor, 8-9 temperature in tenths of a degree, signed, 10-11 relative
humidity in percent, 12-13 air pressure in tenths of a hectopascal, 14-15 unused. Nothing has
to be written to start it; the other characteristics of the service, writable ones among
them, are left alone, as is the firmware update service."""

from __future__ import annotations

import struct

from ..climate.protocols import Reading

SERVICE = "961f0001-d2d6-43e3-a417-3bb8217e0e01"
READINGS = "961f0005-d2d6-43e3-a417-3bb8217e0e01"
BATTERY = "00002a19-0000-1000-8000-00805f9b34fb"
NAMES = ("TE-WEM",)  # how it calls itself, followed by the number on its back
PACKET = 16


def readings(data: bytes) -> Reading | None:
    if len(data) < PACKET:
        return None
    wind, _x, _y, _z, tenths, humidity, pressure = struct.unpack("<HhhhhHH", data[:14])
    return Reading(temperature=tenths / 10, humidity=float(humidity), pressure=pressure / 10,
                   wind=wind / 1000)


def battery(data: bytes) -> Reading | None:
    return Reading(battery_pct=data[0]) if data else None


def is_meter(name: str | None) -> bool:
    return (name or "").upper().startswith(NAMES)
