# OkeyDocu - okeydocu/ui/test_object_workplace.py
# The workplace a noise reading is taken at: the machine, its main source, the microphone set.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drawn after no maker's picture: the machine on the left with its main source sending out
sound, on the right the microphone on its tripod where the operator's head would be, the
operator only outlined, as the reading is taken without them (EN ISO 11202, 10). A measure
gives the height of the microphone above the floor, an arrow the distance d to the source.
No probe goes anywhere, so it names no terminal."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen

from ..l10n import tr, value_text
from .test_object_parts import INK, bold_font

MACHINE, SOUND, GHOST, TRIPOD = QColor("#cfd4da"), QColor("#e07b39"), QColor("#9aa3ad"), \
    QColor("#3d4248")
STANDING_HEIGHT_M = 1.55


def _arrow_head(painter: QPainter, tip: QPointF, back: QPointF) -> None:
    direction = tip - back
    length = max((direction.x() ** 2 + direction.y() ** 2) ** 0.5, 1.0)
    unit = QPointF(direction.x() / length, direction.y() / length)
    side = QPointF(-unit.y(), unit.x())
    head = QPainterPath(tip)
    head.lineTo(tip - unit * 9 + side * 4.5)
    head.lineTo(tip - unit * 9 - side * 4.5)
    head.closeSubpath()
    painter.fillPath(head, painter.pen().color())


def _machine(painter: QPainter, floor: float, box: QRectF) -> QPointF:
    """The machine and its main source; returns where the source is."""
    body = QRectF(box.left() + box.width() * 0.04, floor - box.height() * 0.62,
                  box.width() * 0.34, box.height() * 0.62)
    painter.setPen(QPen(INK, 1.5))
    painter.setBrush(MACHINE)
    painter.drawRoundedRect(body, 6, 6)
    source = QPointF(body.right() - body.width() * 0.22, body.top() + body.height() * 0.35)
    painter.setBrush(SOUND)
    painter.drawEllipse(source, 7, 7)
    painter.setPen(QPen(SOUND, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for radius in (16, 26, 36):
        painter.drawArc(QRectF(source.x() - radius, source.y() - radius, 2 * radius,
                               2 * radius), -50 * 16, 100 * 16)
    painter.setPen(INK)
    painter.setFont(bold_font(painter))
    painter.drawText(QRectF(body.left(), body.bottom() - 28, body.width(), 22),
                     Qt.AlignmentFlag.AlignCenter, tr("Machine"))
    painter.drawText(QRectF(body.left(), source.y() + 14, body.width() * 0.9, 20),
                     Qt.AlignmentFlag.AlignRight, tr("Main source"))
    return source


def _operator(painter: QPainter, x: float, floor: float, head_y: float) -> None:
    """The operator outlined only: the reading is taken without them."""
    painter.setPen(QPen(GHOST, 1.6, Qt.PenStyle.DashLine))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    size = (floor - head_y) / 7.5
    painter.drawEllipse(QPointF(x, head_y), size, size * 1.15)
    body = QPainterPath(QPointF(x - size * 1.6, head_y + size * 1.6))
    body.lineTo(QPointF(x + size * 1.6, head_y + size * 1.6))
    body.lineTo(QPointF(x + size * 1.1, floor - (floor - head_y) * 0.45))
    body.lineTo(QPointF(x + size * 0.9, floor))
    body.moveTo(QPointF(x - size * 0.9, floor))
    body.lineTo(QPointF(x - size * 1.1, floor - (floor - head_y) * 0.45))
    body.lineTo(QPointF(x - size * 1.6, head_y + size * 1.6))
    painter.drawPath(body)


def _tripod(painter: QPainter, x: float, floor: float, mic_y: float) -> QPointF:
    painter.setPen(QPen(TRIPOD, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    foot = floor - (floor - mic_y) * 0.28
    painter.drawLine(QPointF(x, mic_y + 10), QPointF(x, foot))
    for spread in (-26, 0, 26):
        painter.drawLine(QPointF(x, foot), QPointF(x + spread, floor))
    microphone = QPointF(x - 16, mic_y)
    painter.setPen(QPen(INK, 1.2))
    painter.setBrush(QColor("#b9bec4"))
    painter.drawRoundedRect(QRectF(microphone.x() - 4, mic_y - 4, 26, 8), 3, 3)
    painter.setBrush(QColor("#454a50"))
    painter.drawEllipse(microphone, 7, 7)  # the windscreen
    return microphone


def workplace(painter: QPainter, box: QRectF, lines: list[str], poles: int = 2,
              n_left: bool = False, live: bool | None = None) -> dict:
    painter.save()
    floor = box.bottom() - 16
    painter.setPen(QPen(INK, 2))
    painter.drawLine(QPointF(box.left() + 4, floor), QPointF(box.right() - 4, floor))
    source = _machine(painter, floor, box)
    mic_y = floor - box.height() * 0.62
    x = box.left() + box.width() * 0.74
    _operator(painter, x + 10, floor, mic_y)
    microphone = _tripod(painter, x, floor, mic_y)
    painter.setPen(QPen(SOUND, 1.6, Qt.PenStyle.DashLine))
    painter.drawLine(source + QPointF(12, 0), microphone - QPointF(10, 0))
    _arrow_head(painter, microphone - QPointF(10, 0), source)
    painter.setPen(INK)
    painter.setFont(bold_font(painter))
    middle = (source + microphone) / 2
    painter.drawText(QRectF(middle.x() - 20, middle.y() - 26, 40, 20),
                     Qt.AlignmentFlag.AlignCenter, "d")
    measure_x = box.right() - 18
    painter.setPen(QPen(INK, 1.2))
    painter.drawLine(QPointF(measure_x, floor), QPointF(measure_x, mic_y))
    _arrow_head(painter, QPointF(measure_x, mic_y), QPointF(measure_x, floor))
    _arrow_head(painter, QPointF(measure_x, floor), QPointF(measure_x, mic_y))
    painter.drawLine(QPointF(microphone.x() + 24, mic_y), QPointF(measure_x + 6, mic_y))
    height = f"{value_text(f'{STANDING_HEIGHT_M:.2f}')} m"
    painter.save()
    painter.translate(measure_x - 6, (floor + mic_y) / 2)
    painter.rotate(-90)
    painter.drawText(QRectF(-50, -18, 100, 16), Qt.AlignmentFlag.AlignCenter, height)
    painter.restore()
    painter.restore()
    return {}
