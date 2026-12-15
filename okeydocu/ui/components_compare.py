# OkeyDocu - okeydocu/ui/components_compare.py
# Holds the components table against a list of serial numbers and takes the missing ones.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Two columns show the number of the list and how it stands against the one noted; lines of
the list no element takes stand below, as parts the tree lacks. The comparison follows every
change, so a number typed or taken shows at once whether it matches."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import QFileDialog, QMessageBox, QTableWidgetItem

from ..l10n import N_, tr
from ..serials.match import DIFFERS, NEW, NOT_IN_TREE, NOT_LISTED, SAME, compare
from ..serials.sheet import read_list
from .components_table import ASSET, COLUMNS, IDENTIFIER, SERIAL, SOURCE_COLUMN, VALUE

LISTED, STATE = N_("In the list"), N_("Comparison")
STATES = {SAME: N_("matches"), NEW: N_("missing"), DIFFERS: N_("differs"),
          NOT_LISTED: N_("not in the list"), NOT_IN_TREE: N_("not in the tree")}
TONES = {SAME: "#2e7d32", NEW: "#1565c0", DIFFERS: "#c62828", NOT_LISTED: "#6b7280",
         NOT_IN_TREE: "#c62828"}
TWICE = N_("serial number twice")
FROM_LIST = "serial list"  # where a number taken from the list was read


class ComponentsCompare:
    listed: list | None = None
    rows_of_parts = 0
    matches: list = []

    def after_load(self) -> None:
        self.rows_of_parts = self.table.rowCount()
        self.refresh_comparison()

    def compare_with_list(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self, tr("Compare with a list"), "",
            tr("Lists of serial numbers (*.xlsx *.xlsm *.csv *.txt)"))
        if not chosen:
            return
        try:
            self.listed = read_list(Path(chosen))
        except (OSError, ValueError, KeyError, IndexError) as err:
            QMessageBox.warning(self, tr("Compare with a list"),
                                tr("The list cannot be read: {error}", error=err))
            return
        if not self.listed:
            QMessageBox.information(self, tr("Compare with a list"),
                                    tr("The list names no part with a serial number."))
        self.refresh_comparison()

    def _cell(self, row: int, column: int, text: str, tone: str = "", bold: bool = False):
        item = QTableWidgetItem(text)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        if tone:
            item.setForeground(QBrush(QColor(tone)))
        if bold:
            font = QFont(item.font())
            font.setBold(True)
            item.setFont(font)
        self.table.setItem(row, column, item)

    def refresh_comparison(self) -> None:
        if self.listed is None:
            self.adopt_button.setEnabled(False)
            return
        self.loading = True
        elements = []
        for row in range(self.rows_of_parts):
            first = self.table.item(row, IDENTIFIER)
            elements.append((first.data(ASSET), first.text(),
                             self.table.item(row, SERIAL).text().strip()))
        self.matches = compare(elements, self.listed)
        listed, state = len(COLUMNS), len(COLUMNS) + 1
        self.table.setColumnCount(len(COLUMNS) + 2)
        self.table.setHorizontalHeaderItem(listed, QTableWidgetItem(tr(LISTED)))
        self.table.setHorizontalHeaderItem(state, QTableWidgetItem(tr(STATE)))
        loose = [match for match in self.matches if match.asset_id is None]
        self.table.setRowCount(self.rows_of_parts + len(loose))
        placed = iter(range(self.rows_of_parts, self.rows_of_parts + len(loose)))
        for row, match in enumerate(self.matches):
            if match.asset_id is None:
                row = next(placed)
                for column in range(len(COLUMNS)):
                    self._cell(row, column, match.designation if column == IDENTIFIER else "")
            said = tr(STATES[match.state]) + (f", {tr(TWICE)}" if match.twice else "")
            self._cell(row, listed, match.listed)
            self._cell(row, state, said, TONES[match.state], match.twice)
        self.table.resizeColumnToContents(listed)
        self.table.resizeColumnToContents(state)
        self.adopt_button.setEnabled(any(match.state == NEW for match in self.matches))
        self.loading = False

    def adopt_missing(self) -> None:
        """The number of the list goes into each part that has none yet."""
        missing = [(row, match) for row, match in enumerate(self.matches[:self.rows_of_parts])
                   if match.state == NEW]
        for row, match in missing:
            source = self.table.item(row, SOURCE_COLUMN)
            if not source.data(VALUE):
                source.setData(VALUE, FROM_LIST)
                source.setText(self.sources.get(FROM_LIST, FROM_LIST))
            self.table.item(row, SERIAL).setText(match.listed)
