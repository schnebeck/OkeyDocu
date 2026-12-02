# OkeyDocu - okeydocu/ui/instrument_register.py
# Registering a meter read by eye: what it cannot tell of itself is typed in once.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Serial number, a name, and the dates of its calibration certificate; the report names them
as it names those an instrument reports. A meter registered again under its serial number
takes the new entries, so a recalibration is entered the same way."""

from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QCheckBox, QDateEdit, QFormLayout, QHBoxLayout, QLabel, QLineEdit

from ..devices import DeviceError
from ..l10n import tr
from ..model import DeviceIdentity
from .overlay import Overlay


def _date_field(value) -> tuple[QCheckBox, QDateEdit]:
    known = QCheckBox(tr("known"))
    edit = QDateEdit()
    edit.setCalendarPopup(True)
    edit.setDisplayFormat("dd.MM.yyyy")
    edit.setDate(QDate(value.year, value.month, value.day) if value else QDate.currentDate())
    known.setChecked(value is not None)
    edit.setEnabled(value is not None)
    known.toggled.connect(edit.setEnabled)
    return known, edit


class RegistrationOverlay(Overlay):
    def __init__(self, info, parent=None, identity: DeviceIdentity | None = None):
        super().__init__(tr("Register {instrument}", instrument=tr(info.label)), parent)
        self.info, self.found = info, None
        self.serial = QLineEdit(identity.serial_no if identity else "")
        self.serial.setReadOnly(identity is not None)
        self.name = QLineEdit(identity.name if identity else "")
        self.name.setMaxLength(30)
        self.calibrated = _date_field(identity.calibrated_on if identity else None)
        self.due = _date_field(identity.recalibration_due if identity else None)
        intro = QLabel(tr("The meter is read by eye and tells nothing of itself: type in what"
                          " its type plate and its calibration certificate say."))
        intro.setWordWrap(True)
        self.status = QLabel()
        self.status.setWordWrap(True)
        form = QFormLayout()
        form.addRow(tr("Serial number"), self.serial)
        form.addRow(tr("Name"), self.name)
        for label, (known, edit) in ((tr("Calibrated on"), self.calibrated),
                                     (tr("Recalibration due"), self.due)):
            row = QHBoxLayout()
            row.addWidget(known)
            row.addWidget(edit, 1)
            form.addRow(label, row)
        self.ok_button.setText(tr("Register"))
        self.body.addWidget(intro)
        self.body.addLayout(form)
        self.body.addWidget(self.status)

    def first_field(self):
        return self.name if self.serial.isReadOnly() else self.serial

    @staticmethod
    def _day(field):
        known, edit = field
        return edit.date().toPython() if known.isChecked() else None

    def accept(self) -> None:
        identity = DeviceIdentity("", "", self.serial.text().strip(),
                                  calibrated_on=self._day(self.calibrated),
                                  recalibration_due=self._day(self.due),
                                  name=self.name.text().strip())
        try:
            self.found = self.info.registration.save(identity)
        except DeviceError as error:
            self.status.setText(tr(str(error)))
            return
        super().accept()
