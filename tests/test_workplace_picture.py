# OkeyDocu - tests/test_workplace_picture.py
# The picture of a workplace: the microphone points at the main source of the machine.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The reference direction of the microphone is directed at the dominant source (EN ISO 11202,
10.1). In the picture its body therefore lies on the dashed line from the source, whatever
the height of the workplace."""

import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QImage, QPainter

from okeydocu.ui.test_object_workplace import SOUND, workplace

BODY = QColor("#b9bec4")
WIDTH, HEIGHT = 700, 300


def slope(image: QImage, colour: QColor, left: float, right: float) -> float:
    """How steeply the pixels of one colour between two shares of the width run, by least
    squares; negative where they rise to the right."""
    points = [(x, y) for x in range(int(WIDTH * left), int(WIDTH * right)) for y in range(HEIGHT)
              if image.pixelColor(x, y) == colour]
    assert len(points) > 20
    mean_x = sum(x for x, _ in points) / len(points)
    mean_y = sum(y for _, y in points) / len(points)
    spread = sum((x - mean_x) ** 2 for x, _ in points)
    return sum((x - mean_x) * (y - mean_y) for x, y in points) / spread


@pytest.mark.parametrize("lines", [[], ["seated"]])
def test_the_microphone_lies_on_the_line_from_the_main_source(qapp, lines):
    image = QImage(WIDTH, HEIGHT, QImage.Format.Format_ARGB32)
    image.fill(QColor("white"))
    painter = QPainter(image)
    workplace(painter, QRectF(0, 0, WIDTH, HEIGHT), lines)
    painter.end()
    line = slope(image, SOUND, 0.45, 0.62)  # nothing but the dashed line is drawn there
    body = slope(image, BODY, 0.65, 0.85)
    assert body == pytest.approx(line, abs=0.06)


def test_a_microphone_above_the_source_is_tilted_down_to_it(qapp):
    image = QImage(WIDTH, HEIGHT, QImage.Format.Format_ARGB32)
    image.fill(QColor("white"))
    painter = QPainter(image)
    workplace(painter, QRectF(0, 0, WIDTH, HEIGHT), [])
    painter.end()
    assert slope(image, BODY, 0.65, 0.85) < -0.1
