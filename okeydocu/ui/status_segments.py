# OkeyDocu - okeydocu/ui/status_segments.py
# The status bar in segments: one thing in each, a rule between two of them.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""States and notes stand at the foot of the window, each in a segment of its own: the
campaign, its instrument, the clock, what is to be noted. A segment with nothing to say is
not there, and neither is the rule before it, so no rule ever begins or ends the row."""

from __future__ import annotations

from html import escape

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QHBoxLayout, QWidget

from .board import UNIT, rule_colour
from .elided_label import FadingLabel
from .instrument_state import InstrumentState

NOTE = "#d35400"
MARK = '<span style="color:{colour}">{mark}</span>&nbsp;'
BETWEEN = "&nbsp;&nbsp;&nbsp;"  # two notes in one segment


class _Rule(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedWidth(1)

    def paintEvent(self, event) -> None:
        inset = self.height() // 5
        QPainter(self).fillRect(0, inset, 1, self.height() - 2 * inset, rule_colour(self))


class Segments(QWidget):
    def __init__(self):
        super().__init__()
        self.pairs: list[tuple[_Rule, QWidget]] = []
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(2 * UNIT)

    def add(self, widget: QWidget) -> None:
        rule = _Rule()
        self.pairs.append((rule, widget))
        self.row.addWidget(rule)
        self.row.addWidget(widget)
        widget.installEventFilter(self)
        self._settle()

    def shown(self) -> list[QWidget]:
        return [widget for _, widget in self.pairs if not widget.isHidden()]

    def eventFilter(self, watched, event) -> bool:
        if event.type() in (QEvent.Type.ShowToParent, QEvent.Type.HideToParent):
            self._settle()
        return False

    def _settle(self) -> None:
        first = True
        for rule, widget in self.pairs:
            rule.setVisible(not widget.isHidden() and not first)
            first = first and widget.isHidden()


class StateLabel(FadingLabel):
    """Something said in a few words, with the sentence behind them in the tool tip. One
    that gives way is cut before it widens the window."""

    def __init__(self, gives_way: bool = False):
        super().__init__()
        self.setTextFormat(Qt.TextFormat.RichText)
        if gives_way:
            self.setMinimumWidth(1)
        self.said = ""  # the words alone
        self.hide()

    def say(self, text: str, colour: str = "", mark: str = "\u25cf", tip: str = "") -> None:
        self.said = text
        lamp = MARK.format(colour=colour, mark=mark) if colour else ""
        self.setText(lamp + escape(text))
        self.setToolTip(tip)
        self.setVisible(bool(text))

    def show_instrument(self, state: InstrumentState | None) -> None:
        if state is None:
            self.say("")
        else:
            self.say(state.text, state.mark, tip=state.explanation)

    def show_notes(self, notes: list[str]) -> None:
        """What departs from the rule without standing in the way of ending."""
        self.said = "\n".join(notes)
        lamp = MARK.format(colour=NOTE, mark="\u25b2")
        self.setText(BETWEEN.join(lamp + escape(note) for note in notes))
        self.setToolTip("")
        self.setVisible(bool(notes))
