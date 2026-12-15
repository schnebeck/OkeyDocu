# OkeyDocu - okeydocu/ui/components_dialog.py
# The parts below an element as one table: designation, type and serial number of each.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Serial numbers are typed part by part, in the order of the tree, without opening each
element. What is typed is saved at once. Safety components are those whose kind offers a
safety function or that name one; the table shows them unless all elements are asked for."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QTableWidgetItem,
    QVBoxLayout,
)

from ..l10n import tr
from .components_compare import ComponentsCompare
from .components_table import (
    ASSET,
    COLUMNS,
    FEATURES,
    FIELDS,
    IDENTIFIER,
    KIND,
    LOT,
    LOT_COLUMN,
    MAKER,
    NAME,
    SAFETY_FUNCTION,
    SERIAL,
    SOURCE,
    SOURCE_COLUMN,
    TYPE,
    VALUE,
    ChoiceDelegate,
    ComponentsTable,
)
from .kind_catalog import KindCatalog



class ComponentsDialog(ComponentsCompare, QDialog):
    def __init__(self, app, root_id: int, parent=None):
        super().__init__(parent)
        self.app, self.root_id = app, root_id
        self.catalog = KindCatalog(app.db)
        self.loading = False
        root = app.db.asset(root_id)
        self.setWindowTitle(tr("Components \u2013 {name}", name=root["name"]))
        self.resize(1100, 640)
        self.scope = QComboBox()
        self.scope.addItem(tr("Safety components"), True)
        self.scope.addItem(tr("All elements"), False)
        self.scope.currentIndexChanged.connect(self.load)
        compare = QPushButton(tr("Compare with a list \u2026"))
        compare.clicked.connect(self.compare_with_list)
        self.adopt_button = QPushButton(tr("Take the missing numbers"))
        self.adopt_button.clicked.connect(self.adopt_missing)
        self.adopt_button.setEnabled(False)
        bar = QHBoxLayout()
        for widget in (self.scope, compare, self.adopt_button):
            bar.addWidget(widget)
        bar.addStretch(1)
        self.table = ComponentsTable(self)
        self.table.itemChanged.connect(self.save)
        source = app.db.choice_lists().get("number_source")
        offered = [("", "")] + ([(value, source.shown(value)) for value in source.offered]
                                if source is not None else [])
        self.sources = dict(offered)
        self.table.setItemDelegateForColumn(SOURCE_COLUMN, ChoiceDelegate(offered, self.table))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(bar)
        layout.addWidget(self.table, 1)
        layout.addWidget(buttons)
        self.load()

    def parts(self) -> list:
        """The elements below the root, in the order of the tree."""
        rows = self.app.db.assets(self.app.db.asset(self.root_id)["customer_id"])
        below: dict[int | None, list] = {}
        for row in rows:
            below.setdefault(row["parent_id"], []).append(row)
        found = []

        def visit(parent: int) -> None:
            for row in below.get(parent, ()):
                found.append(row)
                visit(row["id"])

        visit(self.root_id)
        if not self.scope.currentData():
            return found
        safe = {kind.key for kind in self.app.db.kinds()
                if any(feature.key == SAFETY_FUNCTION for feature in kind.features)}
        return [row for row in found if row["kind"] in safe
                or self.app.db.asset_features(row["id"]).get(SAFETY_FUNCTION)]

    def load(self) -> None:
        self.loading = True
        self.table.clear()
        self.table.setColumnCount(len(COLUMNS))
        self.table.setHorizontalHeaderLabels([tr(text) for text in COLUMNS])
        parts = self.parts()
        self.table.setRowCount(len(parts))
        labels = self.app.db.kind_labels()
        for number, row in enumerate(parts):
            features = self.app.db.asset_features(row["id"])
            texts = {IDENTIFIER: row["identifier"], NAME: row["name"],
                     KIND: labels.get(row["kind"], row["kind"]), MAKER: row["manufacturer"],
                     TYPE: row["type"], SERIAL: row["serial_no"],
                     LOT_COLUMN: features.get(LOT, ""),
                     SOURCE_COLUMN: self.sources.get(features.get(SOURCE, ""),
                                                     features.get(SOURCE, ""))}
            for column, text in texts.items():
                item = QTableWidgetItem(text or "")
                item.setData(ASSET, row["id"])
                if column == KIND:
                    item.setIcon(self.catalog.icon(row["kind"]))
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if column == SOURCE_COLUMN:
                    item.setData(VALUE, features.get(SOURCE, ""))
                self.table.setItem(number, column, item)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.resizeColumnsToContents()
        header.setStretchLastSection(True)
        self.loading = False
        self.after_load()

    def save(self, item: QTableWidgetItem) -> None:
        """What was typed goes into the element at once."""
        asset_id = item.data(ASSET)
        if self.loading or asset_id is None:
            return
        column = item.column()
        db = self.app.db
        if column in FIELDS:
            row = dict(db.asset(asset_id))
            row[FIELDS[column]] = item.text().strip()
            db.update_asset(asset_id, row["kind"], row["name"], row["identifier"],
                            row["manufacturer"], row["type"], row["serial_no"], row["comment"],
                            row["basis"])
        elif column in FEATURES:
            value = item.data(VALUE) if column == SOURCE_COLUMN else item.text()
            db.set_asset_features(asset_id, {**db.asset_features(asset_id),
                                             FEATURES[column]: (value or "").strip()})
        self.refresh_comparison()
