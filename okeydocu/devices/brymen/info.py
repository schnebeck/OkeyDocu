# OkeyDocu - okeydocu/devices/brymen/info.py
# What the program knows of the Brymen BM877: a meter read by eye, registered once.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The meter has no interface: the program never connects to it. It is registered with its
serial number and calibration dates, offered like any instrument, can carry a campaign of its
own or stand beside another, and every reading of it is typed in at the end of a guide. Its
words for the report are its maker's model and the dates the tester typed in."""

from __future__ import annotations

from datetime import datetime

from ...l10n import N_, tr
from ...model import DeviceIdentity, MeterMeasurement
from ..base import Capability, DeviceError, FoundInstrument, MeterDriver
from ..driver_info import DriverInfo, Registration
from ..manual_known import register, registered, unregister
from . import guides
from .panel import DRAWING

KEY = "brymen-bm877"
MAKER, MODEL = "Brymen", "BM877"


class ReadByEye(MeterDriver):
    """Stands for the meter where the program asks for an instrument: it knows who it is from
    its registration and never answers anything else."""

    capabilities = Capability.NONE

    def __init__(self, port: str = "", **_):
        self.port = port

    def open(self) -> None:
        """Nothing to open: the meter is read by eye."""

    def close(self) -> None:
        """Nothing to close."""

    def identify(self) -> DeviceIdentity:
        return identity_of(self.port)

    def read_clock(self) -> datetime:
        return datetime.now()

    def read_measurements(self) -> list[MeterMeasurement]:
        return []


def label(identity: DeviceIdentity) -> str:
    return tr("{model} {name}", model=f"{MAKER} {MODEL}", name=identity.name
              or identity.serial_no).strip()


def find() -> list[FoundInstrument]:
    return [FoundInstrument(KEY, label(identity), identity.serial_no)
            for identity in registered(KEY)]


def identity_of(port: str) -> DeviceIdentity:
    found = next((identity for identity in registered(KEY) if identity.serial_no == port), None)
    if found is None:
        raise DeviceError(tr("The meter is not registered."))
    return found


def save(identity: DeviceIdentity) -> FoundInstrument:
    if not identity.serial_no.strip():
        raise DeviceError(tr("The serial number is missing."))
    identity = DeviceIdentity(MAKER, MODEL, identity.serial_no.strip(), identity.firmware,
                              calibrated_on=identity.calibrated_on,
                              recalibration_due=identity.recalibration_due,
                              name=identity.name.strip())
    register(KEY, identity)
    return FoundInstrument(KEY, label(identity), identity.serial_no)


DRIVER = DriverInfo(
    key=KEY,
    label=N_("Brymen BM877"),
    factory=ReadByEye,
    find=find,
    panel=DRAWING,
    guide=guides.guide_for,
    guided=tuple(guides.GUIDES),
    identity_of=identity_of,
    manual=True,
    registration=Registration(save, lambda serial: unregister(KEY, serial),
                              lambda: registered(KEY)),
)
