# OkeyDocu - okeydocu/ui/step_list.py
# The steps of a test plan as a numbered list.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Each step stands with the number it has in its plan, so it can be referred to by it: in a
remark, in the report, in talk. Its title wraps below its own beginning, not below the number.
A step that is settled carries its mark at the right edge; an open one carries none, its
number says enough. Steps keep a third of a line apart and take turns in their background."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRect, QSize, Qt
from PySide6.QtGui import QPainter, QPalette, QPen, QPolygonF
from PySide6.QtWidgets import (
    QListView,
    QListWidget,
    QListWidgetItem,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
)

from ..model import Verdict
from .common import ROW_ID
from .verdict_marks import paint_mark

ACTIVE, DONE, FAILED, SKIPPED = "active", "done", "failed", "skipped"
NUMBER = Qt.ItemDataRole.UserRole + 1
MARK = Qt.ItemDataRole.UserRole + 2
TITLE = Qt.ItemDataRole.UserRole + 3
PAD = 6  # between the edge of the list and what a step shows
GAP = 8  # between number, title and mark
MARK_SIZE = 14
BETWEEN = 1 / 3  # of a line, between two steps
_VERDICTS = {DONE: Verdict.PASSED, FAILED: Verdict.FAILED}


def numbered(number: int, title: str) -> str:
    """A step named as the list names it; a step outside a plan has no number."""
    return f"{number}\u2002{title}" if number else title


class _Delegate(QStyledItemDelegate):
    def _number_width(self, option) -> int:
        digits = len(str(max(option.widget.count(), 1)))
        return option.fontMetrics.horizontalAdvance("8" * digits)

    def _title_width(self, option) -> int:
        taken = 2 * PAD + self._number_width(option) + 2 * GAP + MARK_SIZE
        return max(option.widget.viewport().width() - taken, 1)

    def _pad(self, option) -> int:
        return round(option.fontMetrics.height() * BETWEEN / 2)

    def sizeHint(self, option, index) -> QSize:
        wrapped = option.fontMetrics.boundingRect(
            QRect(0, 0, self._title_width(option), 10000), Qt.TextFlag.TextWordWrap,
            index.data(TITLE) or "")
        return QSize(0, wrapped.height() + 2 * self._pad(option))

    def paint(self, painter, option, index) -> None:
        item = QStyleOptionViewItem(option)
        widget = option.widget
        widget.style().drawPrimitive(QStyle.PrimitiveElement.PE_PanelItemViewItem, item, painter,
                                     widget)
        chosen = bool(option.state & QStyle.StateFlag.State_Selected)
        group = (QPalette.ColorGroup.Normal if option.state & QStyle.StateFlag.State_Active
                 else QPalette.ColorGroup.Inactive)
        ink = option.palette.color(group, QPalette.ColorRole.HighlightedText if chosen
                                   else QPalette.ColorRole.Text)
        area = option.rect
        line = option.fontMetrics.height()
        top = area.top() + self._pad(option)
        number_width = self._number_width(option)
        painter.save()
        painter.setPen(ink)
        painter.drawText(QRect(area.left() + PAD, top, number_width, line),
                         Qt.AlignmentFlag.AlignRight, str(index.data(NUMBER) or ""))
        painter.drawText(QRect(area.left() + PAD + number_width + GAP, top,
                               self._title_width(option), area.height()),
                         Qt.TextFlag.TextWordWrap, index.data(TITLE) or "")
        painter.translate(area.right() - PAD - MARK_SIZE + 1, top + (line - MARK_SIZE) / 2)
        self._paint_mark(painter, index.data(MARK) or "", ink)
        painter.restore()

    def _paint_mark(self, painter, mark: str, ink) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if mark in _VERDICTS:
            paint_mark(painter, _VERDICTS[mark])
        elif mark == SKIPPED:
            pen = QPen(ink, 1.8)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.drawLine(QPointF(3.5, 7), QPointF(10.5, 7))
        elif mark == ACTIVE:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(ink)
            painter.drawPolygon(QPolygonF([QPointF(4, 2.5), QPointF(11, 7), QPointF(4, 11.5)]))


class StepList(QListWidget):
    def __init__(self):
        super().__init__()
        self.setItemDelegate(_Delegate(self))
        self.setAlternatingRowColors(True)
        # A step is as high as its title needs at the width the list has just now. Only a
        # list that wraps its words lays its steps out again when its width changes, as it
        # does when the scroll bar comes or goes.
        self.setResizeMode(QListView.ResizeMode.Adjust)
        self.setWordWrap(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def add_step(self, row_id: int, number: int, title: str, mark: str = "") -> None:
        item = QListWidgetItem(numbered(number, title))
        item.setToolTip(title)
        item.setData(ROW_ID, row_id)
        item.setData(NUMBER, number)
        item.setData(TITLE, title)
        item.setData(MARK, mark)
        self.addItem(item)

    def number(self, row: int) -> int:
        item = self.item(row)
        return item.data(NUMBER) if item is not None else 0

    def mark(self, row: int) -> str:
        return self.item(row).data(MARK)
