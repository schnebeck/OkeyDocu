# OkeyDocu - okeydocu/ui/sites_page.py
# Settings for the measuring sites of noise measurement: size, open faces and qualifications.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A site is a hall, a room or a bay between walls, measured once and used by every campaign
that measures there. Its size and open faces are stored as typed; each qualification is kept
with method, date, state and absorption area, the newest counting."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtWidgets import QCheckBox, QDoubleSpinBox, QFormLayout, QHBoxLayout, QLineEdit, \
    QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QWidget

from ..campaign.acoustics import FACES, Room
from ..l10n import N_, tr
from .board import GutterSplitter
from .campaign_items import heading
from .common import ROW_ID, AppContext
from .site_overlays import APPROXIMATE, SiteCheckOverlay, area_text

FACE_NAMES = {"top": N_("ceiling"), "front": N_("front"), "back": N_("back"),
              "left": N_("left"), "right": N_("right")}
METHODS = {APPROXIMATE: N_("approximate method"), "reference_source": N_("reference source")}


def _metres() -> QDoubleSpinBox:
    field = QDoubleSpinBox()
    field.setRange(0.5, 500.0)
    field.setDecimals(2)
    field.setSuffix(" m")
    return field


class SitesPage(QWidget):
    def __init__(self, app: AppContext):
        super().__init__()
        self.app = app
        self.list = QListWidget()
        self.list.currentItemChanged.connect(lambda item, _: self._show(item))
        add = QPushButton(tr("New site"))
        add.clicked.connect(self._add)
        self.remove_button = QPushButton(tr("Delete"))
        self.remove_button.clicked.connect(self._remove)
        left = QWidget()
        column = QVBoxLayout(left)
        column.setContentsMargins(0, 0, 0, 0)
        column.addWidget(heading(tr("Measuring sites"), 11))
        column.addWidget(self.list, 1)
        row = QHBoxLayout()
        row.addWidget(add)
        row.addWidget(self.remove_button)
        column.addLayout(row)
        self.name = QLineEdit()
        self.length, self.width, self.height = _metres(), _metres(), _metres()
        self.faces = {face: QCheckBox(tr(FACE_NAMES[face])) for face in FACES}
        self.note = QLineEdit()
        for field in (self.name, self.note):
            field.editingFinished.connect(self._save)
        for field in (self.length, self.width, self.height):
            field.editingFinished.connect(self._save)
        for box in self.faces.values():
            box.toggled.connect(lambda _: self._save())
        self.checks = QListWidget()
        self.check_button = QPushButton(tr("Qualify \u2026"))
        self.check_button.clicked.connect(self._qualify)
        open_row = QHBoxLayout()
        for box in self.faces.values():
            open_row.addWidget(box)
        open_row.addStretch(1)
        form = QFormLayout()
        form.addRow(tr("Name"), self.name)
        form.addRow(tr("Length"), self.length)
        form.addRow(tr("Width"), self.width)
        form.addRow(tr("Height"), self.height)
        form.addRow(tr("Open faces"), open_row)
        form.addRow(tr("Note"), self.note)
        form.addRow(tr("Qualifications"), self.checks)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.check_button)
        right = QWidget()
        right_column = QVBoxLayout(right)
        right_column.addLayout(form)
        right_column.addLayout(buttons)
        right_column.addStretch(1)
        split = GutterSplitter()
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(1, 1)
        outer = QVBoxLayout(self)
        outer.addWidget(split)
        self.site_id: int | None = None
        self.refresh()

    def refresh(self, chosen: int | None = None) -> None:
        self.list.blockSignals(True)
        self.list.clear()
        for site in self.app.db.sites():
            item = QListWidgetItem(site["name"])
            item.setData(ROW_ID, site["id"])
            self.list.addItem(item)
            if site["id"] == chosen:
                self.list.setCurrentItem(item)
        self.list.blockSignals(False)
        if self.list.currentItem() is None and self.list.count():
            self.list.setCurrentRow(0)
        self._show(self.list.currentItem())

    def _show(self, item) -> None:
        self.site_id = item.data(ROW_ID) if item is not None else None
        site = self.app.db.site(self.site_id) if self.site_id else None
        widgets = (self.name, self.length, self.width, self.height, self.note,
                   *self.faces.values())
        for widget in widgets:
            widget.blockSignals(True)
            widget.setEnabled(site is not None)
        self.name.setText(site["name"] if site else "")
        for field, column in ((self.length, "length_m"), (self.width, "width_m"),
                              (self.height, "height_m")):
            field.setValue(site[column] if site else 1.0)
        opened = site["open_faces"].split(",") if site else []
        for face, box in self.faces.items():
            box.setChecked(face in opened)
        self.note.setText(site["note"] if site else "")
        for widget in widgets:
            widget.blockSignals(False)
        self.checks.clear()
        for check in self.app.db.site_checks(self.site_id) if site else ():
            day = datetime.fromisoformat(check["made_at"]).strftime("%d.%m.%Y")
            state = f", {check['state']}" if check["state"] else ""
            self.checks.addItem(f"{day}  {area_text(check['absorption_m2'])}  "
                                f"({tr(METHODS.get(check['method'], check['method']))}{state})")
        self.check_button.setEnabled(site is not None)
        self.remove_button.setEnabled(site is not None)

    def room(self) -> Room:
        return Room(self.length.value(), self.width.value(), self.height.value(),
                    tuple(face for face, box in self.faces.items() if box.isChecked()))

    def _save(self) -> None:
        if self.site_id is None or not self.name.text().strip():
            return
        room = self.room()
        self.app.db.save_site(self.name.text().strip(), room.length, room.width, room.height,
                              room.open_faces, self.note.text().strip(), self.site_id)
        item = self.list.currentItem()
        if item is not None:
            item.setText(self.name.text().strip())

    def _add(self) -> None:
        names = {site["name"] for site in self.app.db.sites()}
        name, number = tr("New site"), 2
        while name in names:
            name, number = f"{tr('New site')} {number}", number + 1
        self.refresh(self.app.db.save_site(name, 6.0, 6.0, 3.0))

    def _remove(self) -> None:
        if self.site_id is not None:
            self.app.db.delete_site(self.site_id)
            self.refresh()

    def _qualify(self) -> None:
        if self.site_id is None:
            return
        card = SiteCheckOverlay(self.room(), self.window())
        if card.exec():
            self.app.db.add_site_check(self.site_id, APPROXIMATE, card.absorption,
                                       card.state.text().strip(),
                                       details={"alpha": card.alpha})
            self._show(self.list.currentItem())
