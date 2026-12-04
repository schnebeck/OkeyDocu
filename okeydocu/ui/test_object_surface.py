# OkeyDocu - okeydocu/ui/test_object_surface.py
# The measurement surface round a machine seen from above, its microphone positions numbered.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The machine's reference box in grey, the measurement surface round it dashed, a wall it
stands against hatched. Positions on the side faces sit on the dashed line, hollow; those on
the top inside it, filled. Positions above each other share one mark with both numbers. The
lines carry the machine's reference box, measuring distance and placement as stated; without
a box the drawing shows a box of 3 x 2 x 2 m to explain the method."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from ..campaign.power_surface import CORNER, FREE, WALL, Surface
from ..l10n import tr
from .test_object_parts import INK, bold_font

MACHINE, SURFACE, WALL_INK = QColor("#cfd4da"), QColor("#e07b39"), QColor("#7d848b")


def _surface(lines: list[str]) -> Surface:
    numbers = []
    for line in lines:
        try:
            numbers.append(float(str(line).replace(",", ".").split()[0]))
        except (ValueError, IndexError):
            continue
    placement = next((line for line in lines if line in (FREE, WALL, CORNER)), FREE)
    if len(numbers) < 3:
        return Surface(3.0, 2.0, 2.0, 1.0, placement)
    return Surface(*numbers[:3], numbers[3] if len(numbers) > 3 else 1.0, placement)


def power_surface(painter: QPainter, box: QRectF, lines: list[str], poles: int = 2,
                  n_left: bool = False, live: bool | None = None) -> dict:
    surface = _surface(lines)
    left, right, back, front, _top = surface.bounds()
    room = box.adjusted(40, 40, -40, -40)
    scale = min(room.width() / (right - left + 0.6), room.height() / (front - back + 0.6))
    middle = QPointF(room.center().x() - (left + right) / 2 * scale,
                     room.center().y() - (front + back) / 2 * scale)

    def at(x: float, y: float) -> QPointF:  # metres to the drawing, front at the bottom
        return QPointF(middle.x() + x * scale, middle.y() + y * scale)

    painter.save()
    machine = QRectF(at(-surface.l1 / 2, -surface.l2 / 2), at(surface.l1 / 2, surface.l2 / 2))
    painter.setPen(QPen(INK, 1.5))
    painter.setBrush(MACHINE)
    painter.drawRect(machine)
    painter.setFont(bold_font(painter))
    painter.drawText(machine, Qt.AlignmentFlag.AlignCenter, tr("Machine"))
    painter.setPen(QPen(WALL_INK, 5))
    if surface.placement in (WALL, CORNER):
        painter.drawLine(at(left - 0.3, back), at(right + 0.3, back))
    if surface.placement == CORNER:
        painter.drawLine(at(left, back - 0.3), at(left, front + 0.3))
    painter.setPen(QPen(SURFACE, 1.6, Qt.PenStyle.DashLine))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(at(left, back), at(right, front)))
    marks: dict[tuple[float, float, bool], list[int]] = {}
    for found in surface.positions():
        marks.setdefault((round(found.x, 2), round(found.y, 2), found.face == "top"),
                         []).append(found.number)
    for (x, y, on_top), numbers in marks.items():
        point = at(x, y)
        painter.setPen(QPen(SURFACE, 2))
        painter.setBrush(SURFACE if on_top else QColor("#ffffff"))
        painter.drawEllipse(point, 6, 6)
        painter.setPen(INK)
        painter.drawText(QRectF(point.x() - 40, point.y() + 7, 80, 16),
                         Qt.AlignmentFlag.AlignCenter, "\u00b7".join(map(str, numbers)))
    painter.setPen(INK)
    painter.drawText(QRectF(box.left(), box.bottom() - 22, box.width(), 18),
                     Qt.AlignmentFlag.AlignCenter, tr("front"))
    painter.restore()
    return {}
