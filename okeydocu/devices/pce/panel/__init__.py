# OkeyDocu - okeydocu/devices/pce/panel/__init__.py
# Where the parts of the PCE-428's front are in its drawing.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""`front.svg` is written by `tools/pce428-svg.py` from these numbers, the attachments by
`tools/pce-attachments-svg.py`. The meter is drawn upright with its microphone, 547 by 2140
units, with room above the microphone for what is put on it. A unit is a pixel of the front panel as the
maker's manual shows it (411 by 1049); the panel's own coordinates are shifted by `OFFSET`
into the drawing, which leaves room for the case's sides and the microphone above. The meter
has no dial; it is worked by keys alone."""

from importlib import resources

from ...guide import Attachment, PanelDrawing

FOLDER = resources.files(__name__)
FRONT = FOLDER / "front.svg"

WIDTH, HEIGHT = 547, 2140
OFFSET = (68, 1000)  # panel coordinates to drawing coordinates
LCD = (50, 365, 361, 697)  # left, top, right, bottom in panel coordinates
KEYS = {
    "key-power": (174, 194, 237, 257),
    "key-esc": (62, 770, 125, 833),
    "key-enter": (285, 770, 349, 833),
    "key-up": (174, 787, 237, 849),
    "key-left": (111, 844, 174, 907),
    "key-right": (237, 844, 299, 907),
    "key-down": (174, 903, 237, 961),
    "key-light": (69, 962, 132, 1023),
    "key-menu": (174, 974, 237, 1036),
    "key-start": (278, 962, 341, 1023),
}

# The calibrator seen from the front, 130 by 60 mm at 4 units to the millimetre.
CALIBRATOR = FOLDER / "calibrator.svg"
CALIBRATOR_WIDTH, CALIBRATOR_HEIGHT = 520, 240
OPENING = (128, 132, 26)  # centre and radius of the bore for a 1/2 inch microphone

# Put on the microphone: its tip stands at (273.5, 165); the rod, 1/2 inch thick, gives
# 5.9 units to the millimetre there. The windscreen is a ball of 60 mm; the calibrator sits
# 15 mm deep on the microphone and is seen end on, 60 by 37.5 mm.
WINDSCREEN = Attachment("windscreen", FOLDER / "windscreen.svg", (96.5, 47.0, 354.0, 354.0))
MOUNTED = Attachment("calibrator", FOLDER / "mounted.svg", (96.5, 33.0, 354.0, 221.0))

DRAWING = PanelDrawing(FRONT, display="lcd", upright=True, attachments=(WINDSCREEN, MOUNTED))
CALIBRATOR_DRAWING = PanelDrawing(CALIBRATOR)
