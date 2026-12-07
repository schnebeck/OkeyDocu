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
gives the height of the microphone above the floor, 1.55 m, or above the seat, 0.80 m, where
the workplace states a seated posture; an arrow the distance d to the source.
No probe goes anywhere, so it names no terminal."""

from __future__ import annotations

from math import atan2, degrees

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen

from ..l10n import tr, value_text
from .test_object_parts import INK, bold_font

MACHINE, SOUND, GHOST, TRIPOD = QColor("#cfd4da"), QColor("#e07b39"), QColor("#9aa3ad"), \
    QColor("#3d4248")
STANDING_HEIGHT_M = 1.55
SEAT_M, SEATED_M = 0.45, 0.80  # height of the seat above the floor, microphone above the seat
SEATED = "seated"
HOLD = 16  # from the capsule of the microphone along its axis to where the tripod holds it


def _arrow_head(painter: QPainter, tip: QPointF, back: QPointF) -> None:
    unit = _towards(back, tip)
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


def _operator(painter: QPainter, x: float, floor: float, head_y: float,
              seat_y: float | None = None) -> None:
    """The operator outlined only: the reading is taken without them. Seated, the body ends
    on the seat and the legs reach forward."""
    painter.setPen(QPen(GHOST, 1.6, Qt.PenStyle.DashLine))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    size = (floor - head_y) / 7.5 if seat_y is None else (floor - head_y) / 6
    painter.drawEllipse(QPointF(x, head_y), size, size * 1.15)
    hips = seat_y if seat_y is not None else floor - (floor - head_y) * 0.45
    body = QPainterPath(QPointF(x - size * 1.6, head_y + size * 1.6))
    body.lineTo(QPointF(x + size * 1.6, head_y + size * 1.6))
    body.lineTo(QPointF(x + size * 1.1, hips))
    if seat_y is None:
        body.lineTo(QPointF(x + size * 0.9, floor))
        body.moveTo(QPointF(x - size * 0.9, floor))
    else:  # thighs forward to the machine, shins down to the floor
        body.lineTo(QPointF(x - size * 4.5, hips))
        body.lineTo(QPointF(x - size * 4.5, floor))
        body.moveTo(QPointF(x - size * 3.0, floor))
        body.lineTo(QPointF(x - size * 3.0, hips + size * 1.2))
    body.lineTo(QPointF(x - size * 1.1, hips))
    body.lineTo(QPointF(x - size * 1.6, head_y + size * 1.6))
    painter.drawPath(body)


def _seat(painter: QPainter, x: float, floor: float, seat_y: float) -> None:
    painter.setPen(QPen(TRIPOD, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(x - 24, seat_y), QPointF(x + 24, seat_y))
    for spread in (-18, 18):
        painter.drawLine(QPointF(x + spread * 0.6, seat_y), QPointF(x + spread, floor))


def _towards(start: QPointF, end: QPointF) -> QPointF:
    """The step of length one from `start` to `end`."""
    direction = end - start
    length = max((direction.x() ** 2 + direction.y() ** 2) ** 0.5, 1.0)
    return QPointF(direction.x() / length, direction.y() / length)


def _tripod(painter: QPainter, x: float, floor: float, mic_y: float,
            source: QPointF) -> QPointF:
    """The microphone points at the source (EN ISO 11202, 10.1): its capsule stands at the
    height measured, its axis lies on the line from the source, and the tripod holds it
    where that line passes over the post."""
    microphone = QPointF(x - HOLD, mic_y)
    away = _towards(source, microphone)
    held = microphone + away * HOLD
    painter.setPen(QPen(TRIPOD, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    foot = floor - (floor - mic_y) * 0.28
    painter.drawLine(QPointF(x, held.y() + 6), QPointF(x, foot))
    for spread in (-26, 0, 26):
        painter.drawLine(QPointF(x, foot), QPointF(x + spread, floor))
    painter.save()
    painter.translate(microphone)
    painter.rotate(degrees(atan2(away.y(), away.x())))
    painter.setPen(QPen(INK, 1.2))
    painter.setBrush(QColor("#b9bec4"))
    painter.drawRoundedRect(QRectF(-4, -4, 26, 8), 3, 3)
    painter.setBrush(QColor("#454a50"))
    painter.drawEllipse(QPointF(0, 0), 7, 7)  # the windscreen
    painter.restore()
    return microphone


def workplace(painter: QPainter, box: QRectF, lines: list[str], poles: int = 2,
              n_left: bool = False, live: bool | None = None) -> dict:
    """`lines` carry the posture of the workplace; seated, the measure starts at the seat."""
    painter.save()
    floor = box.bottom() - 16
    metre = box.height() * 0.62 / STANDING_HEIGHT_M
    seated = SEATED in lines
    painter.setPen(QPen(INK, 2))
    painter.drawLine(QPointF(box.left() + 4, floor), QPointF(box.right() - 4, floor))
    source = _machine(painter, floor, box)
    x = box.left() + box.width() * 0.74
    seat_y = floor - SEAT_M * metre if seated else None
    mic_y = floor - (SEAT_M + SEATED_M if seated else STANDING_HEIGHT_M) * metre
    if seat_y is not None:
        _seat(painter, x + 18, floor, seat_y)
    _operator(painter, x + 10, floor, mic_y, seat_y)
    microphone = _tripod(painter, x, floor, mic_y, source)
    painter.setPen(QPen(SOUND, 1.6, Qt.PenStyle.DashLine))
    reach = _towards(source, microphone)
    painter.drawLine(source + reach * 12, microphone - reach * 10)
    _arrow_head(painter, microphone - reach * 10, source)
    painter.setPen(INK)
    painter.setFont(bold_font(painter))
    middle = (source + microphone) / 2
    painter.drawText(QRectF(middle.x() - 20, middle.y() - 26, 40, 20),
                     Qt.AlignmentFlag.AlignCenter, "d")
    base = seat_y if seat_y is not None else floor
    _measure(painter, box.right() - 18, base, mic_y, microphone.x() + 24,
             SEATED_M if seated else STANDING_HEIGHT_M)
    painter.restore()
    return {}


def _measure(painter: QPainter, x: float, base: float, top: float, from_x: float,
             metres: float) -> None:
    """A dimension line from the floor, or the seat, up to the microphone."""
    painter.setPen(QPen(INK, 1.2))
    painter.drawLine(QPointF(x, base), QPointF(x, top))
    _arrow_head(painter, QPointF(x, top), QPointF(x, base))
    _arrow_head(painter, QPointF(x, base), QPointF(x, top))
    painter.drawLine(QPointF(from_x, top), QPointF(x + 6, top))
    painter.drawLine(QPointF(x - 30, base), QPointF(x + 6, base))
    painter.save()
    painter.translate(x - 6, (base + top) / 2)
    painter.rotate(-90)
    painter.drawText(QRectF(-50, -18, 100, 16), Qt.AlignmentFlag.AlignCenter,
                     f"{value_text(f'{metres:.2f}')} m")
    painter.restore()
