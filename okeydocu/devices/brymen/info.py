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

from ...l10n import N_
from ..driver_info import DriverInfo
from ..read_by_eye import RegisteredModel
from . import guides
from .panel import DRAWING

KEY = "brymen-bm877"
MAKER, MODEL = "Brymen", "BM877"
METER = RegisteredModel(KEY, MAKER, MODEL)
label, find, identity_of, save = METER.label, METER.find, METER.identity_of, METER.save

DRIVER = DriverInfo(
    key=KEY,
    label=N_("Brymen BM877"),
    factory=METER.factory,
    find=find,
    panel=DRAWING,
    guide=guides.guide_for,
    guided=tuple(guides.GUIDES),
    identity_of=identity_of,
    manual=True,
    registration=METER.registration(),
)
