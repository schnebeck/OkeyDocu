# OkeyDocu - okeydocu/devices/pce/info.py
# The sound level meter PCE-428 and the sound calibrator PCE-SC 43, both registered once.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The PCE-428 is a sound level meter of class 2 to IEC 61672-1 (manual of 11 March 2021,
3.1). It has a serial interface and a USB modem mode, whose commands the manual does not list,
so it is read by eye for now. The PCE-SC 43 is a sound calibrator of class 2, 94, 104 and
114 dB at 1 kHz, 0.4 dB accuracy (maker's data sheet). It measures nothing: it is booked beside
the meter it checks, never as a campaign's own instrument. The class of each goes into the
report, as the standards of noise measurement ask for it."""

from __future__ import annotations

from ...l10n import N_
from ..driver_info import DriverInfo
from ..read_by_eye import RegisteredModel
from . import guides
from .panel import CALIBRATOR_DRAWING, DRAWING

METER_KEY, CALIBRATOR_KEY = "pce-428", "pce-sc43"
MAKER = "PCE Instruments"
METER = RegisteredModel(METER_KEY, MAKER, "PCE-428")
CALIBRATOR = RegisteredModel(CALIBRATOR_KEY, MAKER, "PCE-SC 43")
LEVELS_DB = (94.0, 104.0, 114.0)  # what the calibrator gives at 1 kHz
FREQUENCY_HZ = 1000.0

METER_DRIVER = DriverInfo(
    key=METER_KEY,
    label=N_("PCE-428 sound level meter"),
    factory=METER.factory,
    find=METER.find,
    panel=DRAWING,
    guide=guides.guide_for,
    guided=tuple(guides.GUIDES),
    identity_of=METER.identity_of,
    manual=True,
    registration=METER.registration(),
    accuracy=N_("Class 2 to IEC 61672-1"),
    accuracy_class=2,
)

CALIBRATOR_DRIVER = DriverInfo(
    key=CALIBRATOR_KEY,
    label=N_("PCE-SC 43 sound calibrator"),
    factory=CALIBRATOR.factory,
    find=CALIBRATOR.find,
    panel=CALIBRATOR_DRAWING,
    identity_of=CALIBRATOR.identity_of,
    manual=True,
    companion=True,
    registration=CALIBRATOR.registration(),
    accuracy=N_("Class 2 to IEC 60942"),
    accuracy_class=2,
    calibrator=True,
)
