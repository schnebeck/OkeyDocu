# OkeyDocu - okeydocu/ui/template_part_forms.py
# The property forms of the component list, the check lists side by side and the page break.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout, QLabel, QSpinBox

from ..l10n import N_, tr
from ..reporting.checklist_nodes import MOST_COLUMNS

ORIENTATIONS = {"": N_("unchanged"), "portrait": N_("Portrait"), "landscape": N_("Landscape")}


class TemplatePartForms:
    def _about(self, form: QFormLayout, text: str) -> None:
        about = QLabel(text)
        about.setWordWrap(True)
        form.addRow(about)

    def _form_components(self, block: dict, form: QFormLayout) -> None:
        self._about(form, tr(
            "Every element that names a safety function, with type and serial or lot number,"
            " by the assembly it sits in. A serial number two parts carry is marked."))

    def _form_checklists(self, block: dict, form: QFormLayout) -> None:
        self._about(form, tr(
            "A test plan assigned at several elements becomes one table with a column per"
            " element. The measurements by structure leave its answers out."))
        columns = QSpinBox()
        columns.setRange(1, 20)
        columns.setValue(int(block.get("columns", MOST_COLUMNS)))

        def columns_changed(value: int) -> None:
            block["columns"] = value
            self._changed()

        columns.valueChanged.connect(columns_changed)
        form.addRow(tr("Elements per table"), columns)

    def _form_page_break(self, block: dict, form: QFormLayout) -> None:
        orientation = QComboBox()
        for key, text in ORIENTATIONS.items():
            orientation.addItem(tr(text), key)
        orientation.setCurrentIndex(max(orientation.findData(block.get("orientation", "")), 0))

        def orientation_changed() -> None:
            block["orientation"] = orientation.currentData()
            self._changed()

        orientation.currentIndexChanged.connect(orientation_changed)
        form.addRow(tr("Next page"), orientation)
        self.page_orientation = orientation
