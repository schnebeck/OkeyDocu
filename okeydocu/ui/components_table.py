# OkeyDocu - okeydocu/ui/components_table.py
# A table to type serial numbers into one after the other, by hand or with a scanner.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Typing starts editing the cell, and Return goes on to the cell below, so a scanner that
ends each code with Return fills a column part by part. Several lines pasted fill the column
downwards from the current cell; copying gives the chosen cells as tab-separated lines."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemDelegate,
    QAbstractItemView,
    QComboBox,
    QStyledItemDelegate,
    QTableWidget,
)

from ..l10n import N_

VALUE = Qt.ItemDataRole.UserRole  # the stored value of a cell that shows another text
ASSET = Qt.ItemDataRole.UserRole + 1  # the element a cell belongs to
SAFETY_FUNCTION, LOT, SOURCE = "safety_function", "lot", "number_taken_from"
COLUMNS = (N_("Identifier"), N_("Designation"), N_("Element kind"), N_("Manufacturer"), N_("Type"),
           N_("Serial number"), N_("Lot"), N_("Number taken from"))
IDENTIFIER, NAME, KIND, MAKER, TYPE, SERIAL, LOT_COLUMN, SOURCE_COLUMN = range(len(COLUMNS))
FIELDS = {IDENTIFIER: "identifier", NAME: "name", MAKER: "manufacturer", TYPE: "type",
          SERIAL: "serial_no"}
FEATURES = {LOT_COLUMN: LOT, SOURCE_COLUMN: SOURCE}


class ChoiceDelegate(QStyledItemDelegate):
    """A column whose cells take one value of a list, shown in the current language."""

    def __init__(self, offered: list[tuple[str, str]], parent=None):
        super().__init__(parent)
        self.offered = offered  # value and text

    def createEditor(self, parent, option, index):
        box = QComboBox(parent)
        for value, text in self.offered:
            box.addItem(text, value)
        return box

    def setEditorData(self, editor, index):
        editor.setCurrentIndex(max(editor.findData(index.data(VALUE) or ""), 0))

    def setModelData(self, editor, model, index):
        model.setData(index, editor.currentData(), VALUE)
        model.setData(index, editor.currentText(), Qt.ItemDataRole.DisplayRole)


class ComponentsTable(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setEditTriggers(QAbstractItemView.EditTrigger.AnyKeyPressed
                             | QAbstractItemView.EditTrigger.DoubleClicked
                             | QAbstractItemView.EditTrigger.EditKeyPressed)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setAlternatingRowColors(True)
        self.verticalHeader().setVisible(False)

    def editable(self, row: int, column: int) -> bool:
        item = self.item(row, column)
        return item is not None and bool(item.flags() & Qt.ItemFlag.ItemIsEditable)

    def closeEditor(self, editor, hint) -> None:
        super().closeEditor(editor, hint)
        if hint == QAbstractItemDelegate.EndEditHint.SubmitModelCache:
            self.step_down()

    def keyPressEvent(self, event) -> None:
        if event.matches(QKeySequence.StandardKey.Paste):
            self.paste()
        elif event.matches(QKeySequence.StandardKey.Copy):
            self.copy()
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and \
                self.state() != QAbstractItemView.State.EditingState:
            self.step_down()
        else:
            super().keyPressEvent(event)

    def step_down(self) -> None:
        """The next cell below in the same column that takes a value."""
        row, column = self.currentRow() + 1, self.currentColumn()
        while row < self.rowCount() and not self.editable(row, column):
            row += 1
        if row < self.rowCount():
            self.setCurrentCell(row, column)

    def paste(self) -> None:
        lines = [line.split("\t")[0].strip()
                 for line in QGuiApplication.clipboard().text().splitlines()]
        row, column = self.currentRow(), self.currentColumn()
        for text in lines:
            while row < self.rowCount() and not self.editable(row, column):
                row += 1
            if row >= self.rowCount() or column < 0:
                break
            if self.itemDelegateForColumn(column) is None:
                self.item(row, column).setText(text)
            row += 1

    def copy(self) -> None:
        chosen = sorted((index.row(), index.column()) for index in self.selectedIndexes())
        rows: dict[int, list[str]] = {}
        for row, column in chosen:
            item = self.item(row, column)
            rows.setdefault(row, []).append(item.text() if item else "")
        QGuiApplication.clipboard().setText("\n".join("\t".join(cells)
                                                      for cells in rows.values()))
