# OkeyDocu - okeydocu/ui/edge_rail.py
# Tabs standing on the left edge of a page, one for each field that slides in from there.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A field that waits out of sight needs something in sight that says it is there. Each field
of the edge has a tab: its picture and, turned upwards, its name. The tab of the field on
show takes the ground of that field and so reads as its handle. A tab is there only while
its field has something to show; without any tab the rail takes no room."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPalette
from PySide6.QtWidgets import QWidget

from .board import EDGE, UNIT, rule_colour
from .pixel_lines import frame

WIDTH = 24
PICTURE = 16
PAD = 2 * UNIT  # above the picture and below the name


class EdgeTab(QWidget):
    clicked = Signal()

    def __init__(self, rail: QWidget, key: str, text: str, icon: str):
        super().__init__(rail)
        self.key, self.text = key, text
        self.icon = QIcon.fromTheme(icon)
        self.active = False  # its field is on show
        self.setToolTip(text)
        self.setAccessibleName(text)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.resize(WIDTH, 2 * PAD + PICTURE + UNIT + self.fontMetrics().horizontalAdvance(text))

    def set_active(self, active: bool) -> None:
        if active != self.active:
            self.active = active
            self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        palette = self.palette()
        if self.active:
            # Open towards the field at its right: the frame runs out of the tab.
            painter.fillRect(self.rect(), palette.color(QPalette.ColorRole.Base))
            frame(painter, self.rect().adjusted(0, 0, 2, 0), rule_colour(self))
        elif self.underMouse():
            painter.fillRect(self.rect(), palette.color(QPalette.ColorRole.Midlight))
        self.icon.paint(painter, QRect((WIDTH - PICTURE) // 2, PAD, PICTURE, PICTURE))
        painter.setPen(palette.color(QPalette.ColorRole.WindowText))
        painter.translate(0, self.height())
        painter.rotate(-90)
        painter.drawText(QRect(PAD, 0, self.height() - 2 * PAD - PICTURE - UNIT, WIDTH),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, self.text)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(
                event.position().toPoint()):
            self.clicked.emit()


class EdgeRail(QWidget):
    chosen = Signal(str)  # the key of the tab clicked
    changed = Signal()  # tabs came or went: the page makes or takes the room

    def __init__(self, page: QWidget):
        super().__init__(page)
        self.tabs: dict[str, EdgeTab] = {}
        self.shown: dict[str, bool] = {}
        self.move(0, EDGE)
        self.hide()

    def add(self, key: str, text: str, icon: str) -> EdgeTab:
        tab = self.tabs[key] = EdgeTab(self, key, text, icon)
        tab.clicked.connect(lambda: self.chosen.emit(key))
        self.shown[key] = True
        tab.show()
        self._arrange()
        return tab

    def offer(self, key: str, offered: bool) -> None:
        """A tab is there while its field has something to show."""
        if self.shown[key] != offered:
            self.shown[key] = offered
            self.tabs[key].setVisible(offered)
            self._arrange()

    def keys(self) -> list[str]:
        return [key for key in self.tabs if self.shown[key]]

    def room(self) -> int:
        """The width the page keeps free at its left edge."""
        return WIDTH + UNIT if self.keys() else 0

    def show_open(self, key: str | None) -> None:
        for name, tab in self.tabs.items():
            tab.set_active(name == key)

    def key_at(self, point: QPoint) -> str | None:
        """The tab under a point of the page."""
        tab = self.childAt(self.mapFromParent(point)) if self.isVisible() else None
        return tab.key if isinstance(tab, EdgeTab) else None

    def _arrange(self) -> None:
        top = 0
        for key in self.keys():
            self.tabs[key].move(0, top)
            top += self.tabs[key].height() + UNIT
        self.resize(WIDTH, max(top - UNIT, 0))
        self.setVisible(top > 0)
        self.changed.emit()
