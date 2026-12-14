# OkeyDocu - okeydocu/ui/test_object_plug.py
# The CEE plug of a machine as a test point, with the machine housing it belongs to.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The plug is seen from its contact side: a red five-pole plug for three line conductors,
a blue three-pole one for a single line conductor. The earth contact stands in the clock
position 6 h, at the nose of the collar, and the others follow in equal steps: L1, N on the
left, L3, L2 round the five-pole plug, N and L above on the three-pole one. The earth contact
is thicker and longer than the others, so that it makes contact first; a section through the
plug shows that. Beside the plug a bare metal spot on the housing, where the second probe
goes."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from ..l10n import tr
from .test_object_parts import CENTER, INK, LINE, Anchor, bold_font, metal_part

RED, BLUE = QColor("#d64534"), QColor("#2f6fbf")
PIN = QColor("#d9b84a")
FACE = 64  # radius of the plug face
NOSE = 14  # half the width of the nose on the collar
WALL = 7  # thickness of the collar where the plug is cut open


def _pins(poles: int) -> list[tuple[str, float]]:
    """Name and clock angle in degrees from the top of each contact."""
    if poles > 2:
        return [("L1", 108.0), ("L2", 36.0), ("L3", 324.0), ("N", 252.0), ("PE", 180.0)]
    return [("L", 60.0), ("N", 300.0), ("PE", 180.0)]


def _section(painter: QPainter, part: QRectF, colour: QColor) -> None:
    """The plug cut open along its axis, contacts to the left: a line contact above, the earth
    contact below, which reaches further out of the plug; a dashed line marks how far."""
    base = part.right() - 34
    painter.setPen(QPen(LINE, 1.5))
    painter.setBrush(colour)
    for edge in (part.top(), part.bottom() - WALL):
        painter.drawRect(QRectF(part.left(), edge, base - part.left(), WALL))
    painter.drawRoundedRect(QRectF(base, part.top(), 34, part.height()), 4, 4)
    painter.setPen(QPen(LINE, 1))
    painter.setBrush(PIN)
    tips = {}
    for name, level, length, thickness in (("L", 0.30, 46, 8), ("PE", 0.70, 62, 12)):
        middle = part.top() + part.height() * level
        pin = QRectF(base - length, middle - thickness / 2, length, thickness)
        painter.drawRoundedRect(pin, thickness / 2, thickness / 2)
        tips[name] = pin.left()
        painter.save()
        painter.setPen(QColor("#ffffff"))
        painter.drawText(QRectF(base, middle - 9, 34, 18), CENTER, name)
        painter.restore()
    painter.setPen(QPen(INK, 1, Qt.PenStyle.DashLine))
    inside = (part.top() + WALL + 2, part.bottom() - WALL - 2)
    for tip in tips.values():
        painter.drawLine(QPointF(tip, inside[0]), QPointF(tip, inside[1]))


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
        radius = 38
        point = QPointF(centre.x() + radius * math.sin(math.radians(angle)),
                        centre.y() - radius * math.cos(math.radians(angle)))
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
    beside = QRectF(box.left() + box.width() * 0.72, box.top() + 58, box.width() * 0.26, 36)
    painter.drawText(beside, Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap, caption)
    painter.setFont(QFont())
    _section(painter, QRectF(beside.left(), beside.bottom() + 12, 120, 64), colour)
    painter.setPen(INK)
    note = QRectF(beside.left(), beside.bottom() + 84, beside.width(), 36)
    painter.drawText(note, Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                     tr("PE: thicker and longer, first to make contact"))
    housing = QRectF(box.left() + box.width() * 0.56, box.top() + 40, box.width() * 0.14, 150)
    anchors["body"] = metal_part(painter, housing, tr("Machine housing"), tr("bare metal"))
    return anchors
