# OkeyDocu - okeydocu/ui/campaign_setup.py
# The field at the left edge that shows how the campaign on screen is set up.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""How a campaign is set up is looked at now and then and changed seldom, so it does not
stand in the workspace but slides in from the edge. The settings stand in blocks, one below
the other: the name of a setting small above what is set, and at its right edge the pencil
that changes it while the campaign is open."""

from __future__ import annotations

from PySide6.QtCore import QRect, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPalette
from PySide6.QtWidgets import QHBoxLayout, QLabel, QStyle, QToolButton, QVBoxLayout, QWidget

from .board import UNIT, rule_colour
from .campaign_items import heading
from .campaign_lines import Setting
from .dashboard_card import dim
from .framed import TEXT, Framed
from .pixel_lines import LINE, rule_below


class SettingRow(QWidget):
    requested = Signal(str)

    def __init__(self, setting: Setting, ruled: bool):
        super().__init__()
        self.setting = setting
        self.ruled = ruled  # a rule parts the row from the one above it
        self.name = dim(QLabel(setting.name))
        self.value = QLabel("\n".join(setting.lines))
        self.value.setWordWrap(True)
        self.value.setTextFormat(Qt.TextFormat.PlainText)
        self.button = QToolButton()
        fallback = self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView)
        self.button.setIcon(QIcon.fromTheme("document-edit", fallback))
        self.button.setAutoRaise(True)
        self.button.setToolTip(setting.change)
        self.button.setAccessibleName(f"{setting.name}: {setting.change}")
        self.button.setVisible(bool(setting.link))
        self.button.clicked.connect(lambda: self.requested.emit(setting.link))
        words = QVBoxLayout()
        words.setSpacing(0)
        words.addWidget(self.name)
        words.addWidget(self.value)
        row = QHBoxLayout(self)
        row.setContentsMargins(TEXT, UNIT + (LINE if ruled else 0), 0, UNIT)
        row.setSpacing(UNIT)
        row.addLayout(words, 1)
        row.addWidget(self.button, 0, Qt.AlignmentFlag.AlignTop)

    def paintEvent(self, event) -> None:
        if self.ruled:
            rule_below(QPainter(self), QRect(0, 0, self.width(), LINE), rule_colour(self))


class _Block(Framed):
    """Settings that belong together, on the ground a list stands on."""

    def __init__(self, rows: list[Setting]):
        super().__init__()
        self.setBackgroundRole(QPalette.ColorRole.Base)
        self.setAutoFillBackground(True)
        self.box.setSpacing(0)
        self.rows = [SettingRow(setting, ruled=index > 0) for index, setting in enumerate(rows)]
        for row in self.rows:
            self.box.addWidget(row)


class CampaignSetup(QWidget):
    requested = Signal(str)  # the link of the setting to be changed

    def __init__(self):
        super().__init__()
        self.title = heading("", self.font().pointSize())
        self.title.setWordWrap(True)
        self.blocks: list[_Block] = []
        self.column = QVBoxLayout(self)
        self.column.setContentsMargins(0, 0, 0, 0)
        self.column.setSpacing(2 * UNIT)
        self.column.addWidget(self.title)
        self.column.addStretch(1)

    def show_settings(self, title: str, groups: list[list[Setting]]) -> None:
        self.title.setText(title)
        for block in self.blocks:
            self.column.removeWidget(block)
            block.deleteLater()
        self.blocks = [_Block(rows) for rows in groups if rows]
        for index, block in enumerate(self.blocks, 1):
            self.column.insertWidget(index, block)
            for row in block.rows:
                row.requested.connect(self.requested)

    def rows(self) -> list[SettingRow]:
        return [row for block in self.blocks for row in block.rows]

    def row(self, link_or_name: str) -> SettingRow | None:
        """The row of a setting, by what changes it or by its name."""
        return next((row for row in self.rows()
                     if link_or_name in (row.setting.link, row.setting.name)), None)
