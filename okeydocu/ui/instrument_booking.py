# OkeyDocu - okeydocu/ui/instrument_booking.py
# The instruments of one campaign: book one in beside the others, book one out.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Above, the instruments booked into the campaign: one is chosen to measure with, shown in
bold, and one leaves only while none of the campaign's readings came from it. The campaign's
own instrument stays: it leaves with the campaign's link to it, never from here. Below, the
instruments known here that can be booked in, narrowed by what is typed; several are added at
once, picked with Ctrl or Shift. A campaign with a simulated instrument is offered the
simulated ones too."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QPushButton,
)

from ..campaign.instruments import InstrumentInUse
from ..campaign.records import MANUAL
from ..devices import DeviceError, FoundInstrument, available_drivers, driver_info, \
    find_instruments, is_manual, is_simulated
from ..l10n import tr
from .instrument_pictures import instrument_icon
from .overlay import Overlay

PICTURE = QSize(14, 18)
SLOT = Qt.ItemDataRole.UserRole


def booked_label(booked) -> str:
    """The instrument by the name its owner gave it, else by model and serial number."""
    info = driver_info(booked.driver)
    name = tr(info.label) if info else booked.driver
    who = booked.identity
    if who is None:
        return name
    if who.name:
        return f"{name} {who.name}"
    # A simulated instrument's model is an English source text.
    return f"{tr(who.model)} ({who.serial_no})" if who.model else name


class InstrumentBookingOverlay(Overlay):
    """`chooser`, where given, is the field that names the instrument to measure with."""

    def __init__(self, app, campaign_id: int, parent=None, chooser=None):
        super().__init__(tr("Instruments of the campaign"), parent, width=640)
        self.app, self.campaign_id, self.chooser = app, campaign_id, chooser
        self.changed = False
        self.booked = self._list(110)
        self.booked.currentRowChanged.connect(lambda _: self._update())
        self.booked.itemDoubleClicked.connect(lambda _: self.choose())
        self.choose_button = QPushButton(tr("Choose"))
        self.choose_button.clicked.connect(self.choose)
        self.release_button = QPushButton(tr("Book out"))
        self.release_button.clicked.connect(self.release)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Search \u2026"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._filter)
        self.offered = self._list(150)
        self.offered.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.offered.itemSelectionChanged.connect(self._update)
        self.offered.itemDoubleClicked.connect(lambda _: self.book())
        self.book_button = QPushButton(tr("Add"))
        self.book_button.clicked.connect(self.book)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.ok_button.setText(tr("Back"))
        self.cancel_button.hide()
        self.body.addWidget(QLabel(f"<b>{tr('Booked')}</b>"))
        self.body.addWidget(self.booked)
        self.body.addLayout(self._buttons(self.choose_button, self.release_button))
        self.body.addWidget(QLabel(f"<b>{tr('Available')}</b>"))
        self.body.addWidget(self.search)
        self.body.addWidget(self.offered)
        self.body.addLayout(self._buttons(self.book_button))
        self.body.addWidget(self.status)
        self.refresh()

    @staticmethod
    def _list(height: int) -> QListWidget:
        shown = QListWidget()
        shown.setMinimumHeight(height)
        shown.setIconSize(PICTURE)
        return shown

    @staticmethod
    def _buttons(*buttons) -> QHBoxLayout:
        row = QHBoxLayout()
        row.addStretch()
        for button in buttons:
            row.addWidget(button)
        return row

    def _offers(self) -> list[FoundInstrument]:
        offers = [found for found in find_instruments(companions=True)
                  if driver_info(found.key).companion or driver_info(found.key).manual]
        if is_simulated(self.app.service.campaign(self.campaign_id)["driver"]):
            offers += [FoundInstrument(info.key, tr(info.label)) for info in available_drivers()
                       if info.simulated and info.companion]
        taken = {booked.identity.serial_no for booked in self.instruments() if booked.identity}
        return [found for found in offers if found.port not in taken or not found.port]

    def instruments(self):
        return self.app.service.instruments(self.campaign_id)

    def refresh(self) -> None:
        chosen = self.chooser.slot if self.chooser is not None else None
        marked = self.booked.currentItem()
        marked = marked.data(SLOT) if marked is not None else None
        self.booked.clear()
        for booked in self.instruments():
            item = QListWidgetItem(instrument_icon(booked.driver, PICTURE), booked_label(booked))
            item.setData(SLOT, booked.slot)
            font = item.font()
            font.setBold(booked.slot == chosen)
            item.setFont(font)
            self.booked.addItem(item)
            if booked.slot == marked:
                self.booked.setCurrentItem(item)
        self.offered.clear()
        for found in self._offers():
            item = QListWidgetItem(instrument_icon(found.key, PICTURE), found.label)
            item.setData(SLOT, found)
            self.offered.addItem(item)
        self._filter(self.search.text())
        self._update()

    def _filter(self, typed: str) -> None:
        words = typed.casefold().split()
        for row in range(self.offered.count()):
            item = self.offered.item(row)
            item.setHidden(not all(word in item.text().casefold() for word in words))

    def _leaves(self, slot) -> bool:
        """Any instrument booked beside; the campaign's own only if it is read by eye, as no
        connection hangs on it."""
        if slot is None:
            return False
        return bool(slot) or is_manual(self.app.service.campaign(self.campaign_id)["driver"])

    def _update(self) -> None:
        item = self.booked.currentItem()
        slot = item.data(SLOT) if item is not None else None
        guides = item is not None and bool(getattr(driver_info(
            next(b.driver for b in self.instruments() if b.slot == slot)), "guided", ()))
        self.choose_button.setVisible(self.chooser is not None)
        self.choose_button.setEnabled(guides)
        self.release_button.setEnabled(self._leaves(slot))
        if self._leaves(slot) and self.app.service.has_readings(self.campaign_id, slot):
            self.release_button.setEnabled(False)
            self.release_button.setToolTip(tr("It has measured in this campaign."))
        else:
            self.release_button.setToolTip("")
        self.book_button.setEnabled(bool(self.offered.selectedItems()))

    def choose(self) -> None:
        item = self.booked.currentItem()
        if item is None or self.chooser is None or not self.choose_button.isEnabled():
            return
        self.chooser.choose(item.data(SLOT))
        self.changed = True
        self.refresh()

    def book(self) -> None:
        names = []
        for item in self.offered.selectedItems():
            found = item.data(SLOT)
            info = driver_info(found.key)
            try:
                identity = info.identity_of(found.port) if info.identity_of else None
            except DeviceError as error:
                self.status.setText(tr(str(error)))
                continue
            # A meter read by eye may carry a campaign by hand as its own; any other beside.
            own = info.manual and not info.companion \
                and self.app.service.campaign(self.campaign_id)["driver"] == MANUAL
            self.app.service.book(self.campaign_id, found.key, identity, beside=not own)
            names.append(found.label)
        if names:
            self.changed = True
            self.status.setText(tr("Booked in: {name}", name=", ".join(names)))
        self.refresh()

    def release(self) -> None:
        item = self.booked.currentItem()
        if item is None or not self._leaves(item.data(SLOT)):
            return
        try:
            self.app.service.release(self.campaign_id, item.data(SLOT))
        except InstrumentInUse as error:
            self.status.setText(str(error))
            return
        self.changed = True
        self.status.setText(tr("Booked out: {name}", name=item.text()))
        self.refresh()
