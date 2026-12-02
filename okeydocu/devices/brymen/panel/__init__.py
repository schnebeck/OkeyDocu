# OkeyDocu - okeydocu/devices/brymen/panel/__init__.py
# Where the parts of the Brymen BM877's front panel are in its drawing.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""`front.svg` and `knob.svg` are written by `tools/bm877-svg.py` from these numbers. The
meter is drawn upright, its holster included, 562 by 1133 units, measured off a photo. The
dial has ten detents, 18 degrees apart, from OFF at the lower left round to 1 kV at the upper
right; the meter reports none of them, so each is known by a number of the program's own."""

from importlib import resources

from ...guide import PanelDrawing

FOLDER = resources.files(__name__)
FRONT = FOLDER / "front.svg"
KNOB = FOLDER / "knob.svg"

WIDTH, HEIGHT = 562, 1133
DIAL = (283.0, 687.0)  # centre of the dial in the drawing
KNOB_RADIUS = 104.0
DIAL_REACH = 175.0  # a click this far from the centre still turns the dial
STEP_DEGREES, OFF_DEGREES = 18.0, -117.0
# The detents from OFF on, clockwise, by the number the program knows them by.
OFF, V_AC, V_DC, OHMS, EARTH, INS_50, INS_100, INS_250, INS_500, INS_1000 = range(10)
VALUES = list(range(10))
INSULATION = {INS_50: 50, INS_100: 100, INS_250: 250, INS_500: 500, INS_1000: 1000}
JACKS = ("jack-earth", "jack-ins", "jack-com", "jack-v")  # left to right


def angle_of(value: int) -> float | None:
    """Degrees clockwise from the top for a detent, None for an unknown one."""
    return OFF_DEGREES + value * STEP_DEGREES if value in VALUES else None


def value_at(degrees: float) -> int:
    """The detent nearest to an angle, clockwise from the top; beyond the ends the nearer
    end."""
    turned = (degrees - OFF_DEGREES) % 360
    if turned > (VALUES[-1] * STEP_DEGREES + 360) / 2:
        return VALUES[0]
    return min(VALUES, key=lambda value: abs(value * STEP_DEGREES - turned))


DRAWING = PanelDrawing(FRONT, KNOB, DIAL, KNOB_RADIUS, DIAL_REACH, angle_of, value_at,
                       display="lcd", upright=True, jacks=JACKS)
