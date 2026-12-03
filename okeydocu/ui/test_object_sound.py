# OkeyDocu - okeydocu/ui/test_object_sound.py
# The reference of a calibration check: the sound calibrator, as it stands in front of the tester.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A calibration check has no test point: what the meter measures is the calibrator. It is
shown from the front, its opening and its lights, with 94 dB lit, beside the meter it goes
onto. No probe goes anywhere, so it names no terminal."""

from __future__ import annotations

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter
from PySide6.QtSvg import QSvgRenderer

from ..devices.pce.panel import CALIBRATOR, CALIBRATOR_HEIGHT, CALIBRATOR_WIDTH


def sound_calibrator(painter: QPainter, box: QRectF, lines: list[str], poles: int = 2,
                     n_left: bool = False, live: bool | None = None) -> dict:
    scale = min(box.width() * 0.9 / CALIBRATOR_WIDTH, box.height() * 0.8 / CALIBRATOR_HEIGHT)
    width, height = CALIBRATOR_WIDTH * scale, CALIBRATOR_HEIGHT * scale
    QSvgRenderer(str(CALIBRATOR)).render(painter, QRectF(
        box.center().x() - width / 2, box.top() + 20, width, height))
    return {}
