# OkeyDocu - okeydocu/ui/site_overlays.py
# Cards for measuring sites: qualifying one by the approximate method, choosing one for a campaign.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The approximate method takes the kind of room from the table of EN ISO 3744, A.1, and
shows the absorption area it gives at once, with a warning where the room is too long or too
wide for it. Choosing a site for a campaign lists the sites with their last absorption area."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout, QLabel, QLineEdit, QListWidget, \
    QListWidgetItem

from ..campaign.acoustics import ALPHA, Room
from ..l10n import tr, value_text
from .common import ROW_ID
from .overlay import Overlay

APPROXIMATE = "alpha"


def area_text(value: float) -> str:
    return tr("A = {area} m\u00b2", area=value_text(f"{value:.1f}"))


class SiteCheckOverlay(Overlay):
    """`room` is the site as stated; the result is `absorption`, `alpha` and `state`."""

    def __init__(self, room: Room, parent=None):
        super().__init__(tr("Qualify the site"), parent, width=640)
        self.room = room
        self.kind = QComboBox()
        for alpha, text in ALPHA:
            self.kind.addItem(f"{value_text(f'{alpha:.2f}')} \u2013 {tr(text)}", alpha)
        self.kind.setCurrentIndex(2)
        self.kind.currentIndexChanged.connect(lambda _: self._show())
        self.state = QLineEdit()
        self.state.setPlaceholderText(tr("such as empty, gates shut"))
        self.result = QLabel()
        self.result.setWordWrap(True)
        form = QFormLayout()
        form.addRow(tr("Kind of room"), self.kind)
        form.addRow(tr("State"), self.state)
        intro = QLabel(tr("Approximate method (EN ISO 3744, A.3.5): A = \u03b1 \u00b7 area of"
                          " walls, ceiling and floor; open faces count fully."))
        intro.setWordWrap(True)
        self.body.addWidget(intro)
        self.body.addLayout(form)
        self.body.addWidget(self.result)
        self.ok_button.setText(tr("Keep"))
        self._show()

    @property
    def alpha(self) -> float:
        return self.kind.currentData()

    @property
    def absorption(self) -> float:
        return self.room.absorption(self.alpha)

    def _show(self) -> None:
        text = f"<b>{area_text(self.absorption)}</b>"
        if not self.room.proportioned():
            text += "<br>" + tr("Length or width is three times the height or more: the"
                                " approximate method does not hold here; measure the site.")
        self.result.setText(text)


class SiteChoiceOverlay(Overlay):
    def __init__(self, db, chosen: int | None = None, parent=None):
        super().__init__(tr("Measuring site of the campaign"), parent, width=520)
        self.sites = QListWidget()
        for site in db.sites():
            check = db.last_site_check(site["id"])
            shown = site["name"] + (f"  \u00b7  {area_text(check['absorption_m2'])}" if check
                                    else f"  \u00b7  {tr('not qualified')}")
            item = QListWidgetItem(shown)
            item.setData(ROW_ID, site["id"])
            self.sites.addItem(item)
            if site["id"] == chosen:
                self.sites.setCurrentItem(item)
        self.sites.itemDoubleClicked.connect(lambda _: self.accept())
        hint = QLabel(tr("Sites are kept under Settings \u2192 Measuring sites."))
        hint.setWordWrap(True)
        self.body.addWidget(self.sites)
        self.body.addWidget(hint)
        self.ok_button.setText(tr("Choose"))

    @property
    def site_id(self) -> int | None:
        item = self.sites.currentItem()
        return item.data(ROW_ID) if item is not None else None
