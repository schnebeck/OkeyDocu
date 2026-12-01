# OkeyDocu - okeydocu/devices/weathermeter/info.py
# What the program knows of the WEATHERmeter: how it is found, enrolled and guided.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""It sends no readings openly, so a search knows it by the name it calls itself, TE-WEM-01
followed by the number on its back. It keeps that name; the name chosen in the program is the
one it is offered under. Its list of enrolled meters is a file of its own."""

from __future__ import annotations

from ...l10n import N_, tr
from ...model import DeviceIdentity
from ..base import DeviceError, FoundInstrument
from ..climate.known import KnownSensor, forget, known_sensors, remember
from ..driver_info import DriverInfo, Enrolment
from . import guides, protocol
from .driver import WeatherMeter

KEY, FILE = "weathermeter", "weathermeters.json"
INSTRUCTIONS = N_("<p>The Tempest (WeatherFlow) WEATHERmeter is found once it is woken: press"
                  " its centre button briefly, even if its light shows nothing, then search. A"
                  " phone app in reach may take it first: close the app or switch off Bluetooth"
                  " on the phone. It sends no readings openly and is listed by its name, with"
                  " the number on its back. Identifying it connects for some seconds.</p>")


def find() -> list[FoundInstrument]:
    return [FoundInstrument(KEY, tr("WEATHERmeter {name}", name=meter.name), meter.address)
            for meter in known_sensors(file=FILE)]


def recognise(advert) -> FoundInstrument | None:
    if not protocol.is_meter(advert.name):
        return None
    return FoundInstrument(KEY, advert.name, advert.address, advert.name)


def point_out(port: str) -> str:
    return WeatherMeter(port).point_out()


def enrol(port: str, name: str, given_up=lambda: False) -> FoundInstrument | None:
    """Nothing is kept once the tester has given up, however far it got."""
    identity = WeatherMeter(port).identify()
    if given_up():
        return None
    name = name or identity.name or identity.model
    remember(KnownSensor(port, name, "weathermeter", identity.manufacturer, identity.model,
                         identity.firmware), file=FILE)
    return FoundInstrument(KEY, tr("WEATHERmeter {name}", name=name), port)


def enrolled(port: str) -> bool:
    return any(meter.address == port for meter in known_sensors(file=FILE))


def identity_of(port: str) -> DeviceIdentity:
    meter = next((meter for meter in known_sensors(file=FILE) if meter.address == port), None)
    if meter is None:
        raise DeviceError(tr("The sensor is not enrolled."))
    return DeviceIdentity(meter.manufacturer, meter.model, port, meter.firmware, name=meter.name)


DRIVER = DriverInfo(
    key=KEY,
    label=N_("WEATHERmeter"),
    factory=WeatherMeter,
    find=find,
    guide=guides.guide_for,
    guided=tuple(guides.GUIDES),
    enrolment=Enrolment(INSTRUCTIONS, recognise, point_out, enrol,
                        lambda port: forget(port, file=FILE), enrolled),
    companion=True,
    calibrated=False,
    identity_of=identity_of,
    advice=guides.hints,
)
