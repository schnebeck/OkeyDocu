# OkeyDocu - okeydocu/devices/weathermeter/driver.py
# The WEATHERmeter as an instrument: connected while open, measuring when asked.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""While open, a thread waits for the meter to be heard, connects, switches its notifications
on and keeps the latest reading and how steady it is. The meter switches itself off soon after
it is woken unless a program connects; while the link stands it stays on, and when it drops
the thread waits for the meter to be woken again. Who it is is read on connecting. Pointed
out, it is connected for some seconds: its light blinks fast while a program is connected."""

from __future__ import annotations

import threading
import time
from datetime import datetime

from ...l10n import tr
from ...model import DeviceIdentity, MeterMeasurement
from ..base import Capability, DeviceError, LiveReading, MeterDriver
from ..climate import commands
from ..climate.bluez import Bluez
from ..climate.driver import STALE_S, measurement
from ..climate.notify import notifications
from ..climate.protocols import Reading, merged
from ..climate.settling import Settling
from . import protocol

FIND_S, HOLD_S, SESSIONS = 10.0, 6.0, 10000  # a search, pointing out, sessions at most
STEP_K = 0.15  # tenths of a degree flicker by one while the air stands


class WeatherMeter(MeterDriver):
    capabilities = Capability.TAKE

    def __init__(self, port: str = "", **_):
        if not port:
            raise DeviceError(tr("No sensor is chosen."))
        self.address = port
        self.reading = Reading()
        self.heard_at = 0.0
        self.settling = Settling(step_k=STEP_K)
        self.identity: DeviceIdentity | None = None
        self.linked = False  # whether the thread holds a connection now
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._on_reading = None

    def open(self) -> None:
        if self._thread is None:
            self._stop.clear()
            self._thread = threading.Thread(target=self._keep, daemon=True, name="weathermeter")
            self._thread.start()

    def close(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=FIND_S + 15)
            self._thread = None
        self._on_reading = None

    def _keep(self) -> None:
        for _ in range(SESSIONS):
            if self._stop.is_set():
                return
            try:
                self._session()
            except DeviceError:
                self._stop.wait(1.0)
            finally:
                self.linked = False

    def _session(self) -> None:
        bus = Bluez()
        try:
            if bus.find(FIND_S, lambda advert: advert.address == self.address) is None:
                return
            bus.connect(self.address)
            try:
                self.identity = self._read_identity(bus)
                paths = [bus.characteristic(self.address, protocol.READINGS),
                         bus.characteristic(self.address, protocol.BATTERY)]
                self.linked = True
                for path, data in notifications(bus, self.address, paths, self._stop.is_set):
                    decode = protocol.readings if path == paths[0] else protocol.battery
                    self._heard(decode(data))
            finally:
                bus.disconnect(self.address)
        finally:
            bus.close()

    def _heard(self, reading: Reading | None) -> None:
        if reading is None:
            return
        self.reading = merged(self.reading, reading)
        if reading.temperature is not None:
            self.heard_at = time.monotonic()
            self.settling.add(self.heard_at, reading.temperature)

    def latest(self) -> tuple[Reading, float, float]:
        """The latest reading, its age and the seconds of steady readings still missing."""
        now = time.monotonic()
        age = now - self.heard_at if self.heard_at else float("inf")
        return self.reading, age, self.settling.left_s(now)

    def _read_identity(self, bus: Bluez) -> DeviceIdentity:
        found = {}
        for key, uuid_ in (("model", commands.MODEL), ("firmware", commands.FIRMWARE),
                           ("manufacturer", commands.MAKER)):
            try:
                found[key] = commands.text(bus.read(bus.characteristic(self.address, uuid_)))
            except DeviceError:
                found[key] = ""
        return DeviceIdentity(serial_no=self.address, name=bus.name(self.address), **found)

    def _briefly(self, work):
        """Runs `work(bus)` on a connection of its own, for a meter not held open."""
        bus = Bluez()
        try:
            if bus.find(FIND_S * 3, lambda advert: advert.address == self.address) is None:
                raise DeviceError(tr("The sensor is not in reach. Wake it up and try again."))
            bus.connect(self.address)
            try:
                return work(bus)
            finally:
                bus.disconnect(self.address)
        finally:
            bus.close()

    def identify(self) -> DeviceIdentity:
        if self.identity is not None:
            return self.identity
        self.identity = self._briefly(self._read_identity)
        return self.identity

    def point_out(self) -> str:
        """Connected, the meter blinks fast; held open it is connected already."""
        if not self.linked:
            self._briefly(lambda bus: self._stop.wait(HOLD_S))
        return tr("The meter chosen blinks fast while the program is connected to it.")

    def rename(self, name: str) -> None:
        """The meter keeps the name it was given by its maker; the program calls it as chosen."""

    def read_clock(self) -> datetime:
        return datetime.now()

    def read_measurements(self) -> list[MeterMeasurement]:
        return []

    def subscribe_live(self, on_reading, on_state=None) -> None:
        self._on_reading = on_reading
        self.open()

    def unsubscribe_live(self) -> None:
        self._on_reading = None

    def take(self) -> MeterMeasurement:
        reading, age, _ = self.latest()
        if not reading.complete or age > STALE_S:
            raise DeviceError(tr("The sensor has not sent a reading yet."))
        taken = measurement(reading, datetime.now())
        if self._on_reading is not None:
            self._on_reading(LiveReading(taken, datetime.now()))
        return taken
