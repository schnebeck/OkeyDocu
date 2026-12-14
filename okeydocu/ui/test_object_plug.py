# OkeyDocu - okeydocu/ui/test_object_plug.py
# The CEE plug of a machine as a test point, with the machine housing it belongs to.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The plug is seen from its contact side: a red five-pole plug for three line conductors,
a blue three-pole one for a single line conductor. The earth contact stands in the clock
position 6 h, at the nose of the collar, thicker than the others, which follow in equal
steps: L1, N on the left, L3, L2 round the five-pole plug, N and L above on the three-pole
one. The caption stands at the plug, and the name of the test point begins above it where
the caption begins; further right a bare metal spot on the housing, where the second probe
goes."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from ..l10n import tr
from .test_object_parts import CENTER, INK, LINE, TITLE, Anchor, bold_font, metal_part

RED, BLUE = QColor("#d64534"), QColor("#2f6fbf")
PIN = QColor("#d9b84a")
FACE = 64  # radius of the plug face
NOSE = 14  # half the width of the nose on the collar
RING = 38  # radius of the circle the contacts stand on
WRAPPED = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextWordWrap


def _pins(poles: int) -> list[tuple[str, float]]:
    """Name and clock angle in degrees from the top of each contact."""
    if poles > 2:
        return [("L1", 108.0), ("L2", 36.0), ("L3", 324.0), ("N", 252.0), ("PE", 180.0)]
    return [("L", 60.0), ("N", 300.0), ("PE", 180.0)]


def cee_plug(painter: QPainter, box: QRectF, lines: list[str], poles: int = 4,
             n_left: bool = False, live: bool = True) -> dict[str, Anchor]:
    centre = QPointF(box.left() + box.width() * 0.40, box.top() + 44 + FACE + 10)
    colour = RED if poles > 2 else BLUE
    painter.setPen(QPen(LINE, 1.5))
    painter.setBrush(colour)
    nose = QRectF(centre.x() - NOSE, centre.y() + FACE, 2 * NOSE, 20)
    painter.drawRoundedRect(nose, 4, 4)
    painter.drawEllipse(centre, FACE + 10, FACE + 10)
    painter.setBrush(QColor("#2c3037"))
    painter.drawEllipse(centre, FACE - 4, FACE - 4)
    anchors = {}
    for name, angle in _pins(poles):
        point = QPointF(centre.x() + RING * math.sin(math.radians(angle)),
                        centre.y() - RING * math.cos(math.radians(angle)))
        size = 10 if name == "PE" else 7
        painter.setPen(QPen(LINE, 1))
        painter.setBrush(PIN)
        painter.drawEllipse(point, size, size)
        painter.setPen(QColor("#ffffff"))
        label = QPointF(centre.x() + 58 * math.sin(math.radians(angle)) - 12,
                        centre.y() - 54 * math.cos(math.radians(angle)) - 8)
        if name == "PE":  # its probe comes from below, the label stands beside the contact
            label = QPointF(point.x() - 40, point.y() - 8)
        painter.drawText(QRectF(label, label + QPointF(24, 16)), CENTER, name)
        if name == "PE":
            anchors["pe_pin"] = Anchor(QPointF(point.x(), point.y() + size - 2), 1)
        elif name in ("L", "L1"):  # its probe comes from the half of the plug the contact is in
            side = 1 if point.y() > centre.y() else -1
            anchors["l_pin"] = Anchor(QPointF(point.x(), point.y() + side * (size - 2)), side)
    painter.setPen(INK)
    painter.setFont(bold_font(painter))
    caption = " · ".join([tr("CEE plug, contact side"), *lines[:1]])
    housing = QRectF(box.left() + box.width() * 0.84, box.top() + 40, box.width() * 0.14, 150)
    beside = QRectF(QPointF(centre.x() + FACE + 26, centre.y() - 18),
                    QPointF(housing.left() - 12, centre.y() + 18))
    painter.drawText(beside, WRAPPED, caption)
    painter.setFont(QFont())
    anchors[TITLE] = Anchor(QPointF(beside.left(), box.top()), 0)
    anchors["body"] = metal_part(painter, housing, tr("Machine housing"), tr("bare metal"))
    return anchors
