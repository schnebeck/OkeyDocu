# OkeyDocu - okeydocu/ui/area_booking.py
# The inspection areas of one campaign: book one in, omit one with a reason, book one out.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Built like the card of the instruments: above, the areas booked, an omitted one in grey
with its reason; below, the areas still to be had. Booking out leaves no trace and asks
nothing; omitting keeps the area in the record, so a line below asks for the reason first.
An omitted area is taken up again with a click. An area leaves, or is omitted, only while
nothing of the campaign was measured in it."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, \
    QPushButton, QSizePolicy, QWidget

from ..campaign.areas import AREAS, AreaInUse, area_title
from ..l10n import N_, tr
from .overlay import Overlay

KEY = Qt.ItemDataRole.UserRole


class AreaBookingOverlay(Overlay):

    def __init__(self, app, campaign_id: int, parent=None):
        super().__init__(tr("Inspection areas of the campaign"), parent, width=640)
        self.app, self.campaign_id = app, campaign_id
        self.changed = False
        self.booked = self._list(len(AREAS))
        self.booked.currentRowChanged.connect(lambda _: self.drop())
        self.omit_button = QPushButton(tr("Omit \u2026"))
        self.omit_button.clicked.connect(self.ask)
        self.resume_button = QPushButton(tr("Take up"))
        self.resume_button.clicked.connect(self.resume)
        self.release_button = QPushButton(tr("Book out"))
        self.release_button.clicked.connect(self.release)
        # Asked for only once the area is to be omitted: why, in a line of its own.
        self.asking = QWidget()
        self.question = QLabel()
        self.reason = QLineEdit()
        self.reason.textChanged.connect(lambda _: self._update())
        self.reason.returnPressed.connect(self.omit)
        self.apply_button = QPushButton(tr("Apply"))
        self.apply_button.clicked.connect(self.omit)
        self.drop_button = QPushButton(tr("Cancel"))
        self.drop_button.clicked.connect(self.drop)
        line = QHBoxLayout(self.asking)
        line.setContentsMargins(0, 0, 0, 0)
        line.addWidget(self.question)
        line.addWidget(self.reason, 1)
        line.addWidget(self.apply_button)
        line.addWidget(self.drop_button)
        self.asking.hide()
        self.offered = self._list(len(AREAS) - 1)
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
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(self.omit_button)
        row.addWidget(self.resume_button)
        row.addWidget(self.release_button)
        self.body.addLayout(row)
        self.body.addWidget(self.asking)
        self.body.addWidget(QLabel(f"<b>{tr('Available')}</b>"))
        self.body.addWidget(self.offered)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(self.book_button)
        self.body.addLayout(row)
        self.body.addWidget(self.status)
        self.refresh()

    @staticmethod
    def _list(rows: int) -> QListWidget:
        """As high as `rows` lines; the areas are few."""
        shown = QListWidget()
        line = shown.fontMetrics().height() + 6
        shown.setFixedHeight(rows * line + 2 * shown.frameWidth() + 4)
        return shown

    def _service(self):
        return self.app.service

    def refresh(self) -> None:
        marked = self._current()
        self.booked.clear()
        grey = self.palette().color(QPalette.ColorRole.PlaceholderText)
        for area in self._service().areas(self.campaign_id):
            text = area.title
            if area.omitted:
                text = tr("{area} \u2013 omitted: {reason}", area=area.title,
                          reason=area.omitted_reason)
            item = QListWidgetItem(text)
            item.setData(KEY, area.key)
            if area.omitted:
                item.setForeground(grey)
            self.booked.addItem(item)
            if area.key == marked:
                self.booked.setCurrentItem(item)
        if self.booked.currentItem() is None and self.booked.count():
            self.booked.setCurrentRow(0)
        taken = {area.key for area in self._service().areas(self.campaign_id)}
        self.offered.clear()
        for key in AREAS:
            if key not in taken:
                item = QListWidgetItem(area_title(key))
                item.setData(KEY, key)
                self.offered.addItem(item)
        self._update()

    def _current(self) -> str | None:
        item = self.booked.currentItem()
        return item.data(KEY) if item is not None else None

    def _update(self) -> None:
        key = self._current()
        area = self._service().area(self.campaign_id, key) if key else None
        holds = bool(key) and self._service().holds(self.campaign_id, key)
        last = self.booked.count() <= 1
        asking = self.asking.isVisible()
        self.omit_button.setVisible(area is not None and not area.omitted)
        self.omit_button.setEnabled(not holds and not asking)
        self.apply_button.setEnabled(bool(self.reason.text().strip()))
        self.resume_button.setVisible(area is not None and area.omitted)
        self.release_button.setEnabled(area is not None and not holds and not last
                                       and not asking)
        why = tr("Something was measured in it.") if holds else ""
        self.omit_button.setToolTip(why)
        self.release_button.setToolTip(why)
        self.book_button.setEnabled(bool(self.offered.selectedItems()))

    def _act(self, action, done: str, *args) -> None:
        key = self._current()
        if key is None:
            return
        try:
            action(self.campaign_id, key, *args)
        except (AreaInUse, ValueError) as error:
            self.status.setText(str(error))
            return
        self.changed = True
        self.status.setText(tr(done, name=area_title(key)))
        self.reason.clear()
        self.refresh()

    def ask(self) -> None:
        key = self._current()
        if key is None:
            return
        self.question.setText(tr("Why is {area} omitted?", area=area_title(key)))
        self.reason.clear()
        self.asking.show()
        self.reason.setFocus()
        self._update()

    def drop(self) -> None:
        self.asking.hide()
        self.reason.clear()
        self._update()

    def omit(self) -> None:
        if self.asking.isVisible() and self.apply_button.isEnabled():
            self.asking.hide()
            self._act(self._service().omit_area, N_("Omitted: {name}"), self.reason.text())

    def resume(self) -> None:
        self._act(self._service().resume_area, N_("Taken up: {name}"))

    def release(self) -> None:
        self._act(self._service().release_area, N_("Booked out: {name}"))

    def book(self) -> None:
        names = []
        for item in self.offered.selectedItems():
            self._service().book_area(self.campaign_id, item.data(KEY))
            names.append(item.text())
        if names:
            self.changed = True
            self.status.setText(tr("Booked in: {name}", name=", ".join(names)))
        self.refresh()
