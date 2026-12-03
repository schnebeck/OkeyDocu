# OkeyDocu - okeydocu/ui/instrument_info.py
# What is known of one instrument, with its picture.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The instrument's picture beside what is known of it: model, name, serial number, firmware
and the dates of its calibration. Only shown, not edited here."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QFormLayout, QHBoxLayout, QLabel

from ..devices import driver_info
from ..l10n import day, tr
from .instrument_pictures import instrument_icon
from .overlay import Overlay

PICTURE = QSize(120, 160)


def short_name(booked) -> str:
    """Model and the name its owner gave it, without the serial number standing beside it."""
    who, info = booked.identity, driver_info(booked.driver)
    model = tr(who.model) if who is not None and who.model else \
        (tr(info.label) if info else booked.driver)
    return f"{model} {who.name}" if who is not None and who.name else model


class InstrumentInfoOverlay(Overlay):
    def __init__(self, booked, parent=None):
        super().__init__(short_name(booked), parent)
        who = booked.identity
        picture = QLabel()
        picture.setPixmap(instrument_icon(booked.driver, PICTURE).pixmap(PICTURE))
        picture.setAlignment(Qt.AlignmentFlag.AlignTop)
        form = QFormLayout()
        info = driver_info(booked.driver)
        for label, value in ((tr("Name"), who.name if who else ""),
                             (tr("Class"), tr(info.accuracy) if info and info.accuracy else ""),
                             (tr("Serial number"), who.serial_no if who else ""),
                             (tr("Firmware"), who.firmware if who else ""),
                             (tr("Calibrated on"), day(who.calibrated_on) if who else ""),
                             (tr("Recalibration due"),
                              day(who.recalibration_due) if who else "")):
            if value:
                form.addRow(label, QLabel(value))
        row = QHBoxLayout()
        row.addWidget(picture)
        row.addLayout(form, 1)
        self.body.addLayout(row)
        self.cancel_button.hide()
        self.ok_button.setText(tr("Close"))
