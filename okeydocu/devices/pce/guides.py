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
windscreen comes off for the check and goes back on for every measurement.

At the workplace the background noise is taken with the machine off, then the level with it
running, each in an operating state typed in with the figures (EN ISO 11202, 6.4, 10, 11).
The meter is set up once with three profiles, so one run gives L_Aeq, L_Cpeak and L_AFmax."""

from __future__ import annotations

from ...l10n import N_
from ..guide import CONFIGURE, MEASURE, PLACE, PREPARE, READ, Action, Guide, Readout, \
    Station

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

QUIET = (N_("A quiet place"), N_("Check where it is quiet: a noise near the"
                                    " calibrator falsifies the reading."))
SETTLED = (N_("Settled to the place"), N_("Leave the meter at least 5 minutes where it"
                                          " measures, so it takes on its temperature."))
CHECKED = (N_("Checked with the calibrator"), N_("The calibration check before the series is"
                                                 " taken; the one after it follows the last"
                                                 " reading."))
CHECK = Guide(
    "spl_check", N_("Calibration check"), None, "sound_calibrator",
    N_("Sound calibrator, 94 dB at 1 kHz"), (), live=None,
    preparation=(QUIET, SETTLED),
    selector_note=N_("Before and after each series: the two readings may differ by 0.5 dB at"
                     " most (EN ISO 11202, 4.2)."),
    steps=(SETTLE, ADJUST, TAKE_OFF),
    flow=(Station(PLACE),
          Station(PREPARE, N_("Windscreen off"), (WINDSCREEN_OFF,), attached=("windscreen",)),
          Station(PREPARE, N_("Calibrator on"), (MOUNT, SWITCH_ON), attached=("calibrator",)),
          Station(MEASURE, attached=("calibrator",)),
          Station(READ, attached=("calibrator",))),
    readout=(Readout("l_cal", "L", ("dB",), 0, 199.9),))

# Set up once per campaign, with the measurement stopped (meter manual 7.3).
PROFILES = Action(("key-menu", "key-enter"), N_(
    "Once per campaign: MENU, Measurement, Profile 1 A, Fast, LEQ; Profile 2 C, Fast, PEAK;"
    " Profile 3 A, Fast, MAX. Integration time 30 s, or whole working cycles."))
MICROPHONE = Action(("microphone",), N_(
    "Set the microphone on its tripod at the workplace, the operator away: standing 1.55 m"
    " above the floor, seated 0.80 m above the middle of the seat, pointing at the main"
    " source (EN ISO 11202, 10). With the operator there: 0.20 m beside the middle of the"
    " head, on the louder side."))
STEP_ASIDE = Action((), N_(
    "Stand at least 0.5 m aside and behind the tripod, never between machine and"
    " microphone."))
RUN = Action(("key-start",), N_(
    "Press STOP/START once: the levels start from zero and the measurement stops by itself"
    " after the integration time. Note anything that disturbs it, such as a forklift or a"
    " door."))
THREE = Action(("key-up", "key-down", "lcd"), N_(
    "Switch to the screen of the three profiles with the arrow keys and read L_Aeq, L_Cpeak"
    " and L_AFmax."))
MACHINE_OFF = Action((), N_(
    "Switch the machine off; everything else around runs as it does while measuring."))
MACHINE_ON = Action((), N_(
    "Run the machine in the operating state to be declared, warmed up and steady; do not"
    " measure its start."))

BACKGROUND = Guide(
    "spl_background", N_("Background noise"), None, "workplace", N_("Workplace at the machine"),
    (), live=None, drawing_features=("posture",),
    selector_note=N_("At least 6 dB below the level with the machine running for class 2, 3 dB"
                     " for class 3 (EN ISO 11202, 6.4)."),
    preparation=(SETTLED, CHECKED),
    steps=(RUN, THREE),
    flow=(Station(PLACE, attached=("windscreen",)),
          Station(CONFIGURE, N_("Profiles"), (PROFILES,), attached=("windscreen",)),
          Station(PREPARE, N_("Machine off"), (MACHINE_OFF, MICROPHONE, STEP_ASIDE),
                  attached=("windscreen",)),
          Station(MEASURE, attached=("windscreen",)),
          Station(READ, attached=("windscreen",))),
    readout=(Readout("l_aeq", "L_Aeq", ("dB",), 0, 199.9),
             Readout("l_cpeak", "L_Cpeak", ("dB",), 0, 199.9, optional=True),
             Readout("t_meas", "T", ("s",), 1, 86400)))
WORKPLACE = Guide(
    "spl_workplace", N_("Sound pressure level at the workplace"), None, "workplace",
    N_("Workplace at the machine"), (), live=None, drawing_features=("posture",),
    selector_note=N_("Each repetition: machine off and on again, microphone set anew, the same"
                     " time (EN ISO 11202, 11.2.2)."),
    preparation=(SETTLED, CHECKED),
    steps=(RUN, THREE),
    flow=(Station(PLACE, attached=("windscreen",)),
          Station(CONFIGURE, N_("Profiles"), (PROFILES,), attached=("windscreen",)),
          Station(PREPARE, N_("Machine on"), (MACHINE_ON, MICROPHONE, STEP_ASIDE),
                  attached=("windscreen",)),
          Station(MEASURE, attached=("windscreen",)),
          Station(READ, attached=("windscreen",))),
    readout=(Readout("l_aeq", "L_Aeq", ("dB",), 0, 199.9),
             Readout("l_cpeak", "L_Cpeak", ("dB",), 0, 199.9),
             Readout("l_afmax", "L_AFmax", ("dB",), 0, 199.9, optional=True),
             Readout("t_meas", "T", ("s",), 1, 86400)),
    asks_state=True)

# Sound power on the measurement surface round the machine (EN ISO 3746): the same readings,
# position by position, the microphone on its tripod at each numbered position.
SURFACE_FEATURES = ("box_l1", "box_l2", "box_l3", "noise_distance", "placement")
AT_POSITION = Action(("microphone",), N_(
    "Set the microphone at the position the read form offers, as the drawing numbers them:"
    " on the side faces at the height of the mark, on the top above the machine, pointing at"
    " the machine. Stand aside of it."))
POWER_BACKGROUND = Guide(
    "spl_power_background", N_("Background noise on the measurement surface"), None,
    "power_surface", N_("Measurement surface round the machine"), (), live=None,
    drawing_features=SURFACE_FEATURES, positions=True,
    selector_note=N_("At least 3 dB below the level with the machine running, better 10 dB"
                     " (EN ISO 3746, 4.2)."),
    preparation=(SETTLED, CHECKED),
    steps=(RUN, THREE),
    flow=(Station(PLACE, attached=("windscreen",)),
          Station(PREPARE, N_("Machine off"), (MACHINE_OFF, AT_POSITION, STEP_ASIDE),
                  attached=("windscreen",)),
          Station(MEASURE, attached=("windscreen",)),
          Station(READ, attached=("windscreen",))),
    readout=(Readout("l_aeq", "L_Aeq", ("dB",), 0, 199.9),
             Readout("t_meas", "T", ("s",), 1, 86400)))
POWER = Guide(
    "spl_power", N_("Sound pressure level on the measurement surface"), None, "power_surface",
    N_("Measurement surface round the machine"), (), live=None,
    drawing_features=SURFACE_FEATURES, positions=True, asks_state=True,
    selector_note=N_("Sound power LWA from the level on the surface, EN ISO 3746: needed in the"
                     " declaration where LpA at a workplace exceeds 80 dB(A)."),
    preparation=(SETTLED, CHECKED),
    steps=(RUN, THREE),
    flow=(Station(PLACE, attached=("windscreen",)),
          Station(PREPARE, N_("Machine on"), (MACHINE_ON, AT_POSITION, STEP_ASIDE),
                  attached=("windscreen",)),
          Station(MEASURE, attached=("windscreen",)),
          Station(READ, attached=("windscreen",))),
    readout=(Readout("l_aeq", "L_Aeq", ("dB",), 0, 199.9),
             Readout("t_meas", "T", ("s",), 1, 86400)))

GUIDES = {guide.function: guide for guide in (CHECK, BACKGROUND, WORKPLACE, POWER_BACKGROUND,
                                              POWER)}


def guide_for(function: str) -> Guide | None:
    return GUIDES.get(function)
