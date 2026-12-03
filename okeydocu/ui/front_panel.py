# OkeyDocu - okeydocu/ui/front_panel.py
# The instrument's front panel as drawn: a dial that turns and parts that light up.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The knob stands where the instrument reports its dial, and where the guide wants it as long
as nothing is reported. The position wanted pulses orange around its label until the dial
serves the measurement; then the position it stands on is ringed solid green. Parts named in
`point_at` pulse, so a guide can show the socket, key or detent that comes next. A click on a
detent asks for that position. `zoom_dial` moves in on the dial and back out to the whole
panel, `zoom_parts` in on other parts, such as display and softkeys. `crop_to` shows one part
alone, such as the key block with display and softkeys, framed by its own edge and with room
around it, so it does not fill the bench.
`show_screen` puts a view on the display, its rows at the height of the softkeys."""

from __future__ import annotations

import math

from PySide6.QtCore import QEasingCurve, QRectF, QVariantAnimation, Signal
from PySide6.QtGui import QPainter, QPainterPath
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QSizePolicy, QWidget

from ..devices.guide import PanelDrawing
from ..devices.screen import Screen
from .front_panel_paint import PanelPainting
_TURN_MS = 700
_ZOOM_MS = 500
_ZOOM_MARGIN = 1.25  # of the dial's reach, around the dial when zoomed in
_PULSE_MS = 1100
_CROP_EDGE = 3.0  # drawing units kept around a part shown alone
_CROP_ROOM = 1.5  # the view around a part shown alone, against the part's size


class FrontPanel(PanelPainting, QWidget):
    position_chosen = Signal(int)
    viewed = Signal()  # the part of the panel in view changed

    def __init__(self, drawing: PanelDrawing, parent=None):
        super().__init__(parent)
        self.drawing = drawing
        self.front = QSvgRenderer(str(drawing.front), self)
        self.knob = QSvgRenderer(str(drawing.knob), self) if drawing.knob else None
        # The parts that can be put on, and those on now, such as a calibrator.
        self.attachments = {part.name: (QSvgRenderer(str(part.drawing), self), QRectF(*part.box))
                            for part in drawing.attachments}
        self.attached: tuple[str, ...] = ()
        self.target: int | None = None
        self.actual: int | None = None
        self.fits: bool | None = None
        self.pointed: tuple[str, ...] = ()
        self.screen: Screen | None = None
        self.stated = None  # what the element measured states, by feature key
        self.values: dict[str, str] = {}  # of a result that stands, by their keys
        self.angle = 0.0
        self._goal: float | None = None  # the detent angle the knob turns to, so a repeated
        # report does not start the turn again
        self.pulse = 0.0
        self._turn = QVariantAnimation(self, duration=_TURN_MS)
        self._turn.setEasingCurve(QEasingCurve.Type.OutBack)
        self._turn.valueChanged.connect(self._turned)
        self._pulse = QVariantAnimation(self, startValue=0.0, endValue=1.0, duration=_PULSE_MS)
        self._pulse.setLoopCount(-1)
        self._pulse.valueChanged.connect(self._pulsed)
        self.view = self.front.viewBoxF()
        self.crop: QRectF | None = None  # the part shown alone, in drawing units
        self._zoom = QVariantAnimation(self, duration=_ZOOM_MS)
        self._zoom.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._zoom.valueChanged.connect(self._zoomed)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(472, 240)

    # What to show -------------------------------------------------------------

    def turn_to(self, value: int | None) -> None:
        """The detent the guide asks for. Whether a report serves it is known again only with
        the next report."""
        self.target, self.fits = value, None
        self._follow()

    def show_actual(self, value: int | None, fits: bool | None = None) -> None:
        """The detent the instrument reports. `fits` says whether it serves the measurement;
        by default only the target itself does."""
        self.actual = value
        self.fits = fits
        self._follow()

    @property
    def right(self) -> bool:
        """Whether the dial as reported serves the measurement."""
        if self.actual is None:
            return False
        return self.actual == self.target if self.fits is None else self.fits

    def _follow(self) -> None:
        """The knob turns the short way round to where the dial is, or is to be."""
        shown = self.actual if self._known(self.actual) else self.target
        goal = self.drawing.angle_of(shown) if shown is not None else None
        if goal is not None and goal != self._goal:
            self._goal = goal
            delta = (goal - self.angle + 180) % 360 - 180
            self._turn.stop()
            self._turn.setStartValue(self.angle)
            self._turn.setEndValue(self.angle + delta)
            self._turn.start()
        self._pulse_if_wanted()
        self.update()

    def _known(self, value: int | None) -> bool:
        return value is not None and self.drawing.angle_of(value) is not None

    def zoom_dial(self, close: bool) -> None:
        """Close in on the dial, or show the whole panel again."""
        self.crop = None
        whole = self.front.viewBoxF()
        if close:
            reach = self.drawing.dial_reach * _ZOOM_MARGIN
            x, y = self.drawing.dial
            goal = QRectF(x - reach, y - reach, 2 * reach, 2 * reach)
        else:
            goal = whole
        self._zoom_to(goal)

    def zoom_parts(self, *ids: str) -> None:
        """Close in on the parts named, with some of the panel around them."""
        self.crop = None
        found = [self._bounds(i) for i in ids if self.front.elementExists(i)]
        if not found:
            self.zoom_dial(False)
            return
        goal = found[0]
        for bounds in found[1:]:
            goal = goal.united(bounds)
        margin = max(goal.width(), goal.height()) * (_ZOOM_MARGIN - 1)
        self._zoom_to(goal.adjusted(-margin, -margin, margin, margin))

    def crop_to(self, *ids: str) -> None:
        """Show only the parts named, with the panel's background around them."""
        found = [self._bounds(i) for i in ids if self.front.elementExists(i)]
        if not found:
            self.zoom_dial(False)
            return
        frame = found[0]
        for bounds in found[1:]:
            frame = frame.united(bounds)
        frame = frame.adjusted(-_CROP_EDGE, -_CROP_EDGE, _CROP_EDGE, _CROP_EDGE)
        grow_x = frame.width() * (_CROP_ROOM - 1) / 2
        grow_y = frame.height() * (_CROP_ROOM - 1) / 2
        self.crop = frame
        self._zoom_to(frame.adjusted(-grow_x, -grow_y, grow_x, grow_y))

    def _zoom_to(self, goal: QRectF) -> None:
        self._zoom.stop()
        self._zoom.setStartValue(QRectF(self.view))
        self._zoom.setEndValue(goal)
        self._zoom.start()

    def _zoomed(self, value) -> None:
        self.view = QRectF(value)
        self.update()
        self.viewed.emit()

    def show_screen(self, screen: Screen | None, stated=None,
                    values: dict[str, str] | None = None) -> None:
        """The view on the display, None for a dark one. `stated` fills in what a softkey row
        shows of the element measured, `values` what a result brought, as number and unit."""
        self.screen, self.stated, self.values = screen, stated, values or {}
        self.update()

    def attach(self, *names: str) -> None:
        """The parts that sit on the instrument now; others are taken off."""
        self.attached = tuple(name for name in names if name in self.attachments)
        self.update()

    def point_at(self, *ids: str) -> None:
        self.pointed = tuple(i for i in ids if self.front.elementExists(i)
                             or i in self.attached)
        self._pulse_if_wanted()
        self.update()

    def _pulse_if_wanted(self) -> None:
        """Only a panel in view pulses: a hidden one would repaint for nobody."""
        wanted = self.isVisible() and (
            bool(self.pointed) or (self._known(self.target) and not self.right))
        running = self._pulse.state() == self._pulse.State.Running
        if wanted and not running:
            self._pulse.start()
        elif not wanted and running:
            self._pulse.stop()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._pulse_if_wanted()

    def hideEvent(self, event) -> None:
        super().hideEvent(event)
        self._pulse_if_wanted()

    # Drawing ------------------------------------------------------------------

    def _turned(self, value) -> None:
        self.angle = float(value)
        self.update()

    def _pulsed(self, value) -> None:
        self.pulse = float(value)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale, corner = self._frame()
        if self.crop is not None:
            shown = QPainterPath()
            shown.addRoundedRect(self._to_widget(self.crop), 8, 8)
            painter.setClipPath(shown)
        box = self.front.viewBoxF()
        self.front.render(painter, QRectF(corner.x(), corner.y(), box.width() * scale,
                                          box.height() * scale))
        for name in self.attached:
            renderer, place = self.attachments[name]
            renderer.render(painter, self._to_widget(place))
        self._paint_screen(painter)
        self._paint_detent(painter)
        self._paint_pointed(painter)
        if self.knob is None:
            return
        centre, radius = self._dial_centre(), self.drawing.knob_radius * scale
        painter.translate(centre)
        painter.rotate(self.angle)
        self.knob.render(painter, QRectF(-radius, -radius, 2 * radius, 2 * radius))

    # Choosing a position ------------------------------------------------------

    def mousePressEvent(self, event) -> None:
        if self.knob is None:
            return
        scale, _ = self._frame()
        offset = event.position() - self._dial_centre()
        distance = math.hypot(offset.x(), offset.y())
        if distance > self.drawing.dial_reach * scale or distance < 12 * scale:
            return
        degrees = math.degrees(math.atan2(offset.x(), -offset.y()))
        value = self.drawing.value_at(degrees)
        self.turn_to(value)
        self.position_chosen.emit(value)
