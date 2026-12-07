# OkeyDocu - okeydocu/ui/detail_grid.py
# Details of a thing in columns: a line each, its name dimmed, what can be done at the edge.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Each column is a small table of three parts: the names of the details, dimmed and as wide
as the widest; what they say, on one line and cut where the room ends; and, at the right edge,
the links that change a detail. The columns share the width in fixed parts, whatever they
say, so their edges stay where they are from one campaign to the next. A column always keeps
room for the same number of lines, so the grid is always as high."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QWidget

from .board import UNIT
from .dashboard_card import dim
from .elided_label import ElidedLink

NAME_GAP = 4 * UNIT  # between the names of the lines and what they say
COLUMN_GAP = 8 * UNIT  # between two columns
ACTION_GAP = "&nbsp;" * 4  # between two links at the edge of a line
# A link shows by its colour alone, like the text that leads somewhere.
LINK = '<a href="{link}" style="text-decoration:none">{words}</a>'


@dataclass(frozen=True)
class Detail:
    """One line. `link` makes the text itself lead somewhere; `actions` are pairs of a link
    and its words, shown at the right edge of the line."""

    name: str
    text: str
    link: str = ""
    actions: tuple[tuple[str, str], ...] = ()


class _Value(ElidedLink):
    """What a detail says: plain text, or a link while it leads somewhere."""

    link = ""

    def lead(self, link: str) -> None:
        self.link = link
        if link:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            self.unsetCursor()

    def colour(self, painter) -> None:
        if self.link:
            super().colour(painter)


class _Column(QWidget):
    activated = Signal(str)

    def __init__(self, lines: int):
        super().__init__()
        # The share of the width is given by the grid, not asked for by the texts.
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(NAME_GAP)
        grid.setVerticalSpacing(0)
        grid.setColumnStretch(1, 1)
        self.rows = []
        for line in range(lines):
            name, value, actions = dim(QLabel()), _Value(), QLabel()
            actions.setTextFormat(Qt.TextFormat.RichText)
            actions.linkActivated.connect(self.activated)
            value.clicked.connect(lambda value=value: value.link and
                                  self.activated.emit(value.link))
            grid.addWidget(name, line, 0)
            grid.addWidget(value, line, 1)
            grid.addWidget(actions, line, 2, Qt.AlignmentFlag.AlignRight)
            grid.setRowMinimumHeight(line, name.sizeHint().height())
            self.rows.append((name, value, actions))

    def show_details(self, details: list[Detail]) -> None:
        grid = self.layout()
        for index, (name, value, actions) in enumerate(self.rows):
            detail = details[index] if index < len(details) else Detail("", "")
            name.setText(detail.name)
            value.setText(detail.text)
            value.lead(detail.link)
            actions.setText(ACTION_GAP.join(LINK.format(link=link, words=words)
                                            for link, words in detail.actions))
            actions.setVisible(bool(detail.actions))
            # A line without links gives their room to what it says.
            grid.removeWidget(value)
            grid.addWidget(value, index, 1, 1, 1 if detail.actions else 2)


class DetailGrid(QWidget):
    """Columns of details, each given its share of the width by `shares`."""

    linkActivated = Signal(str)

    def __init__(self, lines: int, shares: tuple[int, ...]):
        super().__init__()
        self.shown: list[list[Detail]] = []
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(COLUMN_GAP)
        self.columns = [_Column(lines) for _ in shares]
        for column, share in zip(self.columns, shares):
            column.activated.connect(self.linkActivated)
            row.addWidget(column, share)

    def show_details(self, *columns: list[Detail]) -> None:
        self.shown = [list(details) for details in columns]
        for column, details in zip(self.columns, self.shown):
            column.show_details(details)

    def details(self) -> list[Detail]:
        """All lines on show, column by column."""
        return [detail for column in self.shown for detail in column]

    def text(self) -> str:
        """What the grid says, a line each."""
        return "\n".join(f"{detail.name}: {detail.text}" for detail in self.details())

    def links(self) -> list[str]:
        """Where the grid leads: the links of the texts and those at the edges."""
        found = []
        for detail in self.details():
            found += [detail.link] if detail.link else []
            found += [link for link, _ in detail.actions]
        return found
