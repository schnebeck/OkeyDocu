# OkeyDocu - okeydocu/devices/climate/notify.py
# A stream of the notifications a connected device sends on some of its characteristics.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""For a device that sends its readings only over a connection, as long as its notifications
are on. The stream ends when the device drops the link, so the caller can connect anew."""

from __future__ import annotations

import time
from collections.abc import Iterator

from jeepney import MatchRule

from ..base import DeviceError
from .bluez import CHARACTERISTIC, PROPERTIES, Bluez, _value

MAX_S = 3600.0  # one stream at most; the caller connects anew for the next


def notifications(bus: Bluez, address: str, paths: list[str], stopped,
                  seconds: float = MAX_S) -> Iterator[tuple]:
    """Path and value of every notification of `paths`, as they arrive, until `stopped`
    is true, the device drops the link or `seconds` have passed; each is looked at every
    half second."""
    device = bus.device(address)
    end = time.monotonic() + seconds
    for path in paths:
        bus._watch(interface=PROPERTIES, member="PropertiesChanged", path=path)
    bus._watch(interface=PROPERTIES, member="PropertiesChanged", path=device)
    local = MatchRule(type="signal", interface=PROPERTIES, member="PropertiesChanged")
    with bus._bus.filter(local) as queue:
        for path in paths:
            bus._call(path, CHARACTERISTIC, "StartNotify")
        try:
            while not stopped() and time.monotonic() < end:
                try:
                    message = bus._bus.recv_until_filtered(queue, timeout=0.5)
                except TimeoutError:
                    continue
                where = message.header.fields.get(1, "")
                changed = message.body[1] if len(message.body) > 1 else {}
                if where == device and _value(changed.get("Connected"), True) is False:
                    return
                if where in paths and "Value" in changed:
                    yield where, bytes(changed["Value"][1])
        finally:
            for path in paths:
                try:
                    bus._call(path, CHARACTERISTIC, "StopNotify")
                except DeviceError:
                    pass
