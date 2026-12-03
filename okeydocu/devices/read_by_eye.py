# OkeyDocu - okeydocu/devices/read_by_eye.py
# Instruments the program never connects to: known by what the tester registered of them.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A meter read by eye, or a calibrator, has no interface. It is registered with its serial
number, a name and its calibration dates, offered like any instrument, and stands for itself
wherever the program asks for an instrument. Its maker and model are those of its driver."""

from __future__ import annotations

from datetime import datetime

from ..l10n import tr
from ..model import DeviceIdentity, MeterMeasurement
from .base import Capability, DeviceError, FoundInstrument, MeterDriver
from .driver_info import Registration
from .manual_known import register, registered, unregister


class ReadByEye(MeterDriver):
    """Knows who it is from its registration and never answers anything else."""

    capabilities = Capability.NONE
    model: "RegisteredModel | None" = None

    def __init__(self, port: str = "", **_):
        self.port = port

    def open(self) -> None:
        """Nothing to open: the instrument is read by eye."""

    def close(self) -> None:
        """Nothing to close."""

    def identify(self) -> DeviceIdentity:
        return self.model.identity_of(self.port)

    def read_clock(self) -> datetime:
        return datetime.now()

    def read_measurements(self) -> list[MeterMeasurement]:
        return []


class RegisteredModel:
    """One model of such instruments: its driver key, maker and model name."""

    def __init__(self, key: str, maker: str, model: str):
        self.key, self.maker, self.model = key, maker, model

    def factory(self, port: str = "", **_) -> ReadByEye:
        driver = ReadByEye(port)
        driver.model = self
        return driver

    def label(self, identity: DeviceIdentity) -> str:
        return tr("{model} {name}", model=f"{self.maker} {self.model}",
                  name=identity.name or identity.serial_no).strip()

    def find(self) -> list[FoundInstrument]:
        return [FoundInstrument(self.key, self.label(identity), identity.serial_no)
                for identity in registered(self.key)]

    def identity_of(self, port: str) -> DeviceIdentity:
        found = next((identity for identity in registered(self.key)
                      if identity.serial_no == port), None)
        if found is None:
            raise DeviceError(tr("The meter is not registered."))
        return found

    def save(self, identity: DeviceIdentity) -> FoundInstrument:
        if not identity.serial_no.strip():
            raise DeviceError(tr("The serial number is missing."))
        identity = DeviceIdentity(self.maker, self.model, identity.serial_no.strip(),
                                  identity.firmware, calibrated_on=identity.calibrated_on,
                                  recalibration_due=identity.recalibration_due,
                                  name=identity.name.strip())
        register(self.key, identity)
        return FoundInstrument(self.key, self.label(identity), identity.serial_no)

    def registration(self) -> Registration:
        return Registration(self.save, lambda serial: unregister(self.key, serial),
                            lambda: registered(self.key))
