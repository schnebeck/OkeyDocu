# OkeyDocu - okeydocu/devices/pce/guides.py
# The guided calibration check of the sound level meter PCE-428 with the calibrator PCE-SC 43.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""After the meter's manual of 11 March 2021, 7.2, and the noise standards, which ask for a
check with the calibrator on every microphone before and after each series (EN ISO 11202,
4.2). Before the series the meter is adjusted to the calibrator's level where it reads
otherwise; after it, it is only read, never adjusted, so the drift between the two shows. The
windscreen comes off for the check and goes back on for every measurement."""

from __future__ import annotations

from ...l10n import N_
from ..guide import MEASURE, PLACE, PREPARE, READ, Action, Guide, Readout, Station

WINDSCREEN_OFF = Action(("windscreen",), N_(
    "Take the windscreen off the microphone."))
MOUNT = Action(("calibrator",), N_(
    "Push the calibrator slowly and straight onto the microphone, turning it slightly, as far"
    " as it goes; it must sit firmly. Hold the meter upright, the calibrator on top."))
SWITCH_ON = Action((), N_(
    "Switch the calibrator on and choose 94 dB with its level key: the light beside 94 is"
    " lit."))
SETTLE = Action(("lcd",), N_(
    "Wait 10 to 20 seconds until the level on the display stands still."))
ADJUST = Action(("key-menu", "key-enter", "key-start"), N_(
    "Before the series only: if the level is not that of the calibrator, adjust under MENU,"
    " Calibration, By measurement, with the calibrator's level, STOP/START and ENTER, then read"
    " again. After the series never adjust: only read."))
TAKE_OFF = Action(("windscreen",), N_(
    "Then pull the calibrator off slowly, switch it off and put the windscreen back on: it"
    " stays on for every measurement."))

CHECK = Guide(
    "spl_check", N_("Calibration check"), None, "sound_calibrator",
    N_("Sound calibrator, 94 dB at 1 kHz"), (), live=None,
    preparation=((N_("A quiet place"), N_("Check where it is quiet: a noise near the"
                                          " calibrator falsifies the reading.")),
                 (N_("Settled to the place"), N_("Leave the meter at least 5 minutes where it"
                                                 " measures, so it takes on its temperature."))),
    selector_note=N_("Before and after each series: the two readings may differ by 0.5 dB at"
                     " most (EN ISO 11202, 4.2)."),
    steps=(SETTLE, ADJUST, TAKE_OFF),
    flow=(Station(PLACE),
          Station(PREPARE, N_("Windscreen off"), (WINDSCREEN_OFF,), attached=("windscreen",)),
          Station(PREPARE, N_("Calibrator on"), (MOUNT, SWITCH_ON), attached=("calibrator",)),
          Station(MEASURE, attached=("calibrator",)),
          Station(READ, attached=("calibrator",))),
    readout=(Readout("l_cal", "L", ("dB",), 0, 199.9),))

GUIDES = {CHECK.function: CHECK}


def guide_for(function: str) -> Guide | None:
    return GUIDES.get(function)
