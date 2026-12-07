# OkeyDocu - okeydocu/ui/edge_drawer.py
# A panel that slides in from the left window edge while the mouse is there.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QEvent, QPoint, QPropertyAnimation, Qt, QTimer
from PySide6.QtGui import QColor, QCursor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QVBoxLayout,
    QWidget,
)

from .board import EDGE, UNIT
from .edge_rail import EdgeRail

LEAVE_POLLS = 4  # polls away from the drawer before it goes, so a quick slip keeps it
POLL_MS = 90


class EdgeDrawer(QFrame):
    """Lies over the left of the page and shows one of its fields: while the mouse is on
    the tab of the field, at the edge or on the field itself, or, asked for by a click on
    the tab or by a key, until it is sent away the same way or with Escape.

    The pointer is polled rather than tracked: tracking would need every widget below
    to report its moves. A maximised window starts at the screen edge, so pushing the
    mouse against the edge is enough to find it.
    """

    def __init__(self, page: QWidget, rail: EdgeRail, width: int = 320):
        super().__init__(page)
        self.page = page
        self.rail = rail
        self.fields: dict[str, QWidget] = {}
        self.key: str | None = None  # the field on show, or shown last
        self.held = False  # asked for by a click or a key: it stays until sent away
        self.active = False
        self.closing = False
        self._away = 0
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setAutoFillBackground(True)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(3, 0)
        shadow.setColor(QColor(0, 0, 0, 90))
        self.setGraphicsEffect(shadow)
        self.column = QVBoxLayout(self)
        self.column.setContentsMargins(EDGE, EDGE, EDGE, EDGE)
        self.resize(width, page.height())
        self.hide()
        self.timer = QTimer(self, interval=POLL_MS)
        self.timer.timeout.connect(self._poll)
        self.motion = QPropertyAnimation(self, b"pos", self)
        self.motion.setDuration(140)
        self.motion.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.motion.finished.connect(self._settled)
        page.installEventFilter(self)
        rail.changed.connect(self._follow_tabs)

    def hold(self, key: str, widget: QWidget) -> None:
        """The field of the tab `key`; only the one asked for is on show."""
        self.fields[key] = widget
        self.column.addWidget(widget)
        widget.setVisible(key == self.key)

    def release(self, key: str) -> QWidget:
        """Gives a field away, such as a list that is pinned beside the pages."""
        widget = self.fields.pop(key)
        self.column.removeWidget(widget)
        if self.key == key:
            self.close_drawer()
        return widget

    def set_active(self, on: bool) -> None:
        self.active = on
        if on:
            self.timer.start()
        else:
            self.timer.stop()
            self.motion.stop()
            self.hide()
            self.rail.show_open(None)

    def shown(self, key: str | None = None) -> bool:
        return self.isVisible() and not self.closing and key in (None, self.key)

    def toggle(self, key: str) -> None:
        """A click or a key: a field that only looked in stays, one that stays goes."""
        if key not in self.rail.keys():
            return
        if self.shown(key) and self.held:
            self.close_drawer()
            return
        self.open(key)
        self.held = self.shown(key)

    def open(self, key: str | None = None) -> None:
        """Shows the field asked for, else the one shown last, else the first there is."""
        offered = [name for name in self.rail.keys() if name in self.fields]
        key = key if key in offered else self.key if self.key in offered else None
        key = key or next(iter(offered), None)
        if not self.active or key is None or self.shown(key):
            return
        self.key = key
        for name, widget in self.fields.items():
            widget.setVisible(name == key)
        self.rail.show_open(key)
        self._fit()
        self.closing, self._away = False, 0
        if not self.isVisible():
            self.move(-self.width(), 0)
            self.show()
        self.raise_()
        self.rail.raise_()
        self._slide(self._left())

    def close_drawer(self) -> None:
        if self.shown():
            self.closing = True
            self.held = False
            self.rail.show_open(None)
            self._slide(-self.width())

    def react(self, point: QPoint, buttons_free: bool = True) -> None:
        """Where the mouse is, in the page's coordinates, opens or closes the drawer: a tab
        opens its field, the bare edge the field shown last."""
        if not self.active:
            return
        within = 0 <= point.y() < self.page.height()
        tab = self.rail.key_at(point)
        if self.held:
            return
        if not self.shown() or (tab is not None and tab != self.key):
            if buttons_free and within and (tab is not None or 0 <= point.x() < EDGE // 2):
                self.open(tab)
            return
        near = self.geometry().adjusted(-self._left(), 0, 2 * EDGE, 0).contains(point)
        self._away = 0 if near else self._away + 1
        if self._away >= LEAVE_POLLS:
            self.close_drawer()

    def _follow_tabs(self) -> None:
        """A field whose tab is withdrawn has nothing to show."""
        if self.shown() and self.key not in self.rail.keys():
            self.close_drawer()

    def _left(self) -> int:
        """Where the field comes to rest: at the tabs, its frame under their edge."""
        return max(self.rail.room() - UNIT - 1, 0)

    def _poll(self) -> None:
        # A menu opened from the drawer or a dialog keeps everything as it is.
        if (not self.page.window().isActiveWindow() or QApplication.activePopupWidget()
                or QApplication.activeModalWidget() or not self.page.isVisible()):
            return
        free = QApplication.mouseButtons() == Qt.MouseButton.NoButton
        self.react(self.page.mapFromGlobal(QCursor.pos()), free)

    def _slide(self, x: int) -> None:
        self.motion.stop()
        self.motion.setStartValue(self.pos())
        self.motion.setEndValue(QPoint(x, 0))
        self.motion.start()

    def _settled(self) -> None:
        if self.closing:
            self.hide()
            self.closing = False

    def _fit(self) -> None:
        self.resize(self.width(), self.page.height())

    def eventFilter(self, watched, event) -> bool:
        if watched is self.page and event.type() == QEvent.Type.Resize:
            self._fit()
        return False

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.close_drawer()
            return
        super().keyPressEvent(event)
