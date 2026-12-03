# OkeyDocu - okeydocu/ui/front_panel_paint.py
# Where the parts of the drawn panel lie, and what is painted over the drawing.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Where the parts of the drawn panel lie in the widget, and what is painted over the drawing:
the view on the display, the ring around the detent, the glow around the parts pointed at."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from ..devices.lcd import Lcd
from .lcd_art import paint_lcd
from .screen_art import paint_screen

_POINT = QColor("#ff9f1c")
_MATCH = QColor("#3ec46d")


class PanelPainting:
    """Mixed into the front panel, which holds the drawing, the view and the states painted."""

    # Geometry -----------------------------------------------------------------

    def _frame(self) -> tuple[float, QPointF]:
        """Scale and top left corner of the drawing, so the part in view fills the widget in
        proportion, centred."""
        view = self.view
        scale = min(self.width() / view.width(), self.height() / view.height())
        corner = QPointF((self.width() - view.width() * scale) / 2 - view.x() * scale,
                         (self.height() - view.height() * scale) / 2 - view.y() * scale)
        return scale, corner

    def _to_widget(self, rect: QRectF) -> QRectF:
        scale, corner = self._frame()
        return QRectF(corner.x() + rect.x() * scale, corner.y() + rect.y() * scale,
                      rect.width() * scale, rect.height() * scale)

    def _bounds(self, element: str) -> QRectF:
        """Where a part is in the drawing; an attachment by the box it is drawn into."""
        if element in getattr(self, "attachments", {}):
            return QRectF(self.attachments[element][1])
        return self.front.transformForElement(element).mapRect(
            self.front.boundsOnElement(element))

    def part_rect(self, element: str) -> QRectF:
        """Where a part of the drawing is in the widget."""
        return self._to_widget(self._bounds(element))

    def _dial_centre(self) -> QPointF:
        return self._to_widget(QRectF(*self.drawing.dial, 0, 0)).topLeft()

    # Painted over the drawing ------------------------------------------------

    def _paint_screen(self, painter: QPainter) -> None:
        if self.screen is None or not self.front.elementExists(self.drawing.display):
            return
        if isinstance(self.screen, Lcd):  # the segment display of a hand-held meter
            paint_lcd(painter, self.part_rect(self.drawing.display), self.screen, self.values)
            return
        centres = [self.part_rect(key).center().y() for key in self.drawing.softkeys]
        paint_screen(painter, self.part_rect(self.drawing.display), centres, self.screen,
                     self.stated, self.values)

    def _paint_detent(self, painter: QPainter) -> None:
        if self.right and self.front.elementExists(f"pos-{self.actual}"):
            painter.setPen(QPen(_MATCH, 3))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(self.part_rect(f"pos-{self.actual}").adjusted(-6, -5, 6, 5),
                                    6, 6)
        elif self.target is not None and self.front.elementExists(f"pos-{self.target}"):
            self._glow(painter, f"pos-{self.target}")

    def _paint_pointed(self, painter: QPainter) -> None:
        for element in self.pointed:
            self._glow(painter, element)

    def _glow(self, painter: QPainter, element: str) -> None:
        glow = QColor(_POINT)
        glow.setAlphaF(0.35 + 0.65 * (1 - abs(2 * self.pulse - 1)))
        painter.setPen(QPen(glow, 3 + 3 * self.pulse))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        grow = 4 + 6 * self.pulse
        painter.drawRoundedRect(self.part_rect(element).adjusted(-grow, -grow, grow, grow), 8, 8)
