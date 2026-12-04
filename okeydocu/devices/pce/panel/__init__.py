# OkeyDocu - okeydocu/devices/pce/panel/__init__.py
# Where the parts of the PCE-428's front are in its drawing.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""`front.svg` is written by `tools/pce428-svg.py` from these numbers, the attachments by
`tools/pce-attachments-svg.py`. The meter is drawn upright with its microphone, 600 by 2300
units, with room above the microphone for what is put on it. Case and microphone follow photos
of the meter beside a folding rule: the case 2.59 times as long as it is wide over its grips,
the microphone with its nut 0.26 of the case's length, its rod 12 mm thick. A unit is a pixel of the front panel as the
maker's manual shows it (411 by 1049); the panel's own coordinates are shifted by `OFFSET`
into the drawing, which leaves room for the case's sides and the microphone above. The meter
has no dial; it is worked by keys alone."""

from importlib import resources

from ...guide import Attachment, PanelDrawing

FOLDER = resources.files(__name__)
FRONT = FOLDER / "front.svg"

WIDTH, HEIGHT = 600, 2300
OFFSET = (94, 1160)  # panel coordinates to drawing coordinates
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
OPENING = (124, 120, 24)  # centre and radius of the bore for a 1/2 inch microphone

# Put on the microphone: its tip stands at (299.5, 573); the rod, 12 mm thick, gives 6.3 units
# to the millimetre there. The windscreen is a foam ball a little wider than the case, the tip
# just inside it; the calibrator sits 15 mm deep on the microphone and is seen end on, 60 by
# 37.5 mm.
WINDSCREEN = Attachment("windscreen", FOLDER / "windscreen.svg", (9.0, 22.0, 581.0, 581.0))
MOUNTED = Attachment("calibrator", FOLDER / "mounted.svg", (110.5, 432.0, 378.0, 236.0))

DRAWING = PanelDrawing(FRONT, display="lcd", upright=True, attachments=(WINDSCREEN, MOUNTED))
CALIBRATOR_DRAWING = PanelDrawing(CALIBRATOR)
