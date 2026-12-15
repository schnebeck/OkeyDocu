# l10n: de
# OkeyDocu - tests/test_components_dialog.py
# Serial numbers are typed into one table, part after part, and held against a list.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication

from okeydocu.serials.sheet import Entry
from okeydocu.ui.components_dialog import ComponentsDialog
from okeydocu.ui.components_table import IDENTIFIER, KIND, SERIAL, SOURCE_COLUMN, VALUE


def machine(app):
    db = app.db
    customer = db.add_customer("Muster AG")
    root = db.add_asset(customer, "machine", "Presse", identifier="=M1")
    cabinet = db.add_asset(customer, "control_cabinet", "Schrank", parent_id=root,
                           identifier="+S1")
    ids = [db.add_asset(customer, kind, name, parent_id=cabinet, identifier=mark)
           for kind, name, mark in (("safety_io", "F-DI", "-11A1"), ("fuse", "Sicherung", "-1F1"),
                                    ("contactor", "Schütz", "-12Q1"))]
    return root, ids


def test_the_safety_components_stand_in_the_order_of_the_tree(qtbot, app):
    root, _ = machine(app)
    dialog = ComponentsDialog(app, root)
    qtbot.addWidget(dialog)
    shown = [dialog.table.item(row, IDENTIFIER).text() for row in range(dialog.table.rowCount())]
    assert shown == ["-11A1", "-12Q1"]
    dialog.scope.setCurrentIndex(1)
    assert dialog.table.rowCount() == 4


def test_a_number_typed_is_saved_and_return_goes_on_below(qtbot, app):
    root, (relay, _, contactor) = machine(app)
    dialog = ComponentsDialog(app, root)
    qtbot.addWidget(dialog)
    dialog.table.item(0, SERIAL).setText(" SN-1 ")
    assert app.db.asset(relay)["serial_no"] == "SN-1"
    dialog.table.setCurrentCell(0, SERIAL)
    qtbot.keyClick(dialog.table, Qt.Key.Key_Return)
    assert dialog.table.currentRow() == 1


def test_lines_pasted_fill_the_column_downwards(qtbot, app):
    root, (relay, _, contactor) = machine(app)
    dialog = ComponentsDialog(app, root)
    qtbot.addWidget(dialog)
    dialog.table.setCurrentCell(0, SERIAL)
    QGuiApplication.clipboard().setText("SN-1\nSN-2\nSN-3\n")
    dialog.table.paste()
    assert [app.db.asset(i)["serial_no"] for i in (relay, contactor)] == ["SN-1", "SN-2"]
    assert not dialog.table.editable(0, KIND)


def test_the_missing_numbers_are_taken_from_the_list(qtbot, app):
    root, (relay, _, contactor) = machine(app)
    dialog = ComponentsDialog(app, root)
    qtbot.addWidget(dialog)
    dialog.listed = [Entry("-11A1", "SN-7", 1), Entry("-99A9", "SN-9", 2)]
    dialog.refresh_comparison()
    assert dialog.table.rowCount() == 3  # the line no element takes stands below
    assert dialog.table.item(2, dialog.table.columnCount() - 1).text() == "nicht im Baum"
    dialog.adopt_missing()
    assert app.db.asset(relay)["serial_no"] == "SN-7"
    assert app.db.asset_features(relay)["number_taken_from"] == "serial list"
    assert dialog.table.item(0, SOURCE_COLUMN).data(VALUE) == "serial list"
    assert dialog.table.item(0, dialog.table.columnCount() - 1).text() == "stimmt"
    assert not dialog.adopt_button.isEnabled()
