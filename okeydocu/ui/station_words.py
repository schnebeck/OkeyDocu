# OkeyDocu - okeydocu/ui/station_words.py
# The words of a station of the guided measurement, scrolled where they need more room.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A station says what to set, what the element lets expect and what the test rests on. On a
low window that is more than the column holds, so the words stand in a scroll area: nothing is
cut off, and the keys below keep their place."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QLabel, QScrollArea


class StationWords(QScrollArea):
    """Rich text that wraps to the width of the column; used like the label it holds."""

    linkActivated = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.label.setTextFormat(Qt.TextFormat.RichText)
        self.label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.label.linkActivated.connect(self.linkActivated)
        self.setWidget(self.label)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # The words stand on the panel around them, not on a ground of their own.
        self.viewport().setAutoFillBackground(False)
        self.label.setAutoFillBackground(False)

    def setText(self, text: str) -> None:
        self.label.setText(text)

    def text(self) -> str:
        return self.label.text()

    def to_top(self) -> None:
        self.verticalScrollBar().setValue(0)
