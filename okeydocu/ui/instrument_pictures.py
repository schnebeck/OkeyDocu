# OkeyDocu - okeydocu/ui/instrument_pictures.py
# A small picture of an instrument, to tell it by sight in a list.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""An instrument with a front panel drawing is shown by that drawing, its knob in place, scaled
into the box with its proportions kept. One without, such as a sensor, by a small sensor of its
own: a rounded case with a display. The pictures are cached by drawing and size."""

from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer

from ..devices import driver_info

SCALE = 2  # pixels per logical pixel, sharp on fine screens too
CASE, SCREEN, EDGE = QColor("#e9ecef"), QColor("#c9d6c3"), QColor("#5f666d")


def instrument_icon(driver: str, size: QSize) -> QIcon:
    return QIcon(instrument_picture(driver, size.width(), size.height()))


@lru_cache(maxsize=32)
def instrument_picture(driver: str, width: int, height: int) -> QPixmap:
    pixmap = QPixmap(width * SCALE, height * SCALE)
    pixmap.setDevicePixelRatio(SCALE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    info = driver_info(driver)
    drawing = info.panel if info is not None else None
    if drawing is not None:
        _paint_panel(painter, drawing, QRectF(0, 0, width, height))
    else:
        _paint_sensor(painter, QRectF(0, 0, width, height))
    painter.end()
    return pixmap


def _paint_panel(painter: QPainter, drawing, box: QRectF) -> None:
    front = QSvgRenderer(str(drawing.front))
    view = front.viewBoxF()
    scale = min(box.width() / view.width(), box.height() / view.height())
    left = box.left() + (box.width() - view.width() * scale) / 2
    top = box.top() + (box.height() - view.height() * scale) / 2
    front.render(painter, QRectF(left, top, view.width() * scale, view.height() * scale))
    if drawing.knob is None:
        return
    knob = QSvgRenderer(str(drawing.knob))
    radius = drawing.knob_radius * scale
    painter.translate(left + drawing.dial[0] * scale, top + drawing.dial[1] * scale)
    painter.rotate(drawing.angle_of(drawing.value_at(0)) or 0.0)
    knob.render(painter, QRectF(-radius, -radius, 2 * radius, 2 * radius))


def _paint_sensor(painter: QPainter, box: QRectF) -> None:
    side = min(box.width(), box.height()) * 0.8
    case = QRectF(box.center().x() - side / 2, box.center().y() - side / 2, side, side)
    painter.setPen(QPen(EDGE, 1.2))
    painter.setBrush(CASE)
    painter.drawRoundedRect(case, side * 0.16, side * 0.16)
    painter.setBrush(SCREEN)
    painter.drawRect(case.adjusted(side * 0.15, side * 0.15, -side * 0.15, -side * 0.35))
