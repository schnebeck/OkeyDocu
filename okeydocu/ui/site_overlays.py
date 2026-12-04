# OkeyDocu - okeydocu/ui/site_overlays.py
# Cards for measuring sites: qualifying one by the approximate method, choosing one for a campaign.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A site is qualified by the approximate method, the kind of room taken from the table of
EN ISO 3744, A.1, with a warning where the room is too long or too wide for it, or measured
with a reference source by the direct method of A.3.4. Either shows the absorption area it gives
at once. Choosing a site for a campaign lists the sites with their last absorption area."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QFormLayout, QLabel, QLineEdit, \
    QListWidget, QListWidgetItem

from ..campaign.acoustics import ALPHA, Room, reference_absorption
from ..l10n import tr, value_text
from .common import ROW_ID
from .overlay import Overlay

APPROXIMATE, REFERENCE = "alpha", "reference_source"


def area_text(value: float) -> str:
    return tr("A = {area} m\u00b2", area=value_text(f"{value:.1f}"))


def levels(text: str) -> list[float]:
    """The levels typed, separated by spaces or semicolons, with comma or point."""
    found = []
    for word in text.replace(";", " ").split():
        try:
            found.append(float(word.replace(",", ".")))
        except ValueError:
            return []
    return found


class SiteCheckOverlay(Overlay):
    """`room` is the site as stated; the result is `method`, `absorption`, `details` and
    `state`. The approximate method needs the kind of room; the direct method the levels of
    one source read outdoors and at the site, on the same hemisphere."""

    def __init__(self, room: Room, parent=None):
        super().__init__(tr("Qualify the site"), parent, width=680)
        self.room = room
        self.how = QComboBox()
        self.how.addItem(tr("Approximate method (EN ISO 3744, A.3.5)"), APPROXIMATE)
        self.how.addItem(tr("Reference source (EN ISO 3744, A.3.4)"), REFERENCE)
        self.how.currentIndexChanged.connect(lambda _: self._show())
        self.kind = QComboBox()
        for alpha, text in ALPHA:
            self.kind.addItem(f"{value_text(f'{alpha:.2f}')} \u2013 {tr(text)}", alpha)
        self.kind.setCurrentIndex(2)
        self.reference, self.in_situ = QLineEdit(), QLineEdit()
        for field in (self.reference, self.in_situ):
            field.setPlaceholderText(tr("levels in dB, such as 78.2 77.9 78.4"))
            field.textChanged.connect(lambda _: self._show())
        self.radius = QDoubleSpinBox()
        self.radius.setRange(1.0, 10.0)
        self.radius.setValue(2.0)
        self.radius.setSuffix(" m")
        self.radius.valueChanged.connect(lambda _: self._show())
        self.kind.currentIndexChanged.connect(lambda _: self._show())
        self.state = QLineEdit()
        self.state.setPlaceholderText(tr("such as empty, gates shut"))
        self.result = QLabel()
        self.result.setWordWrap(True)
        self.form = QFormLayout()
        self.form.addRow(tr("Method"), self.how)
        self.form.addRow(tr("Kind of room"), self.kind)
        self.form.addRow(tr("Outdoors"), self.reference)
        self.form.addRow(tr("At the site"), self.in_situ)
        self.form.addRow(tr("Radius"), self.radius)
        self.form.addRow(tr("State"), self.state)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        self.body.addWidget(self.intro)
        self.body.addLayout(self.form)
        self.body.addWidget(self.result)
        self.ok_button.setText(tr("Keep"))
        self._show()

    @property
    def method(self) -> str:
        return self.how.currentData()

    @property
    def alpha(self) -> float:
        return self.kind.currentData()

    @property
    def absorption(self) -> float | None:
        if self.method == APPROXIMATE:
            return self.room.absorption(self.alpha)
        outdoors, inside = levels(self.reference.text()), levels(self.in_situ.text())
        if not outdoors or not inside:
            return None
        return reference_absorption(inside, outdoors, self.radius.value())

    @property
    def details(self) -> dict:
        if self.method == APPROXIMATE:
            return {"alpha": self.alpha}
        return {"reference_db": levels(self.reference.text()),
                "in_situ_db": levels(self.in_situ.text()), "radius_m": self.radius.value()}

    def _show(self) -> None:
        approximate = self.method == APPROXIMATE
        for field, shown in ((self.kind, approximate), (self.reference, not approximate),
                             (self.in_situ, not approximate), (self.radius, not approximate)):
            self.form.setRowVisible(field, shown)
        self.intro.setText(tr(
            "A = \u03b1 \u00b7 area of walls, ceiling and floor; open faces count fully.")
            if approximate else tr(
            "The same steady source, the same setting, the same hemisphere: once outdoors"
            " over hard ground, once at the site. Ten positions after EN ISO 3744, table B.2."
            " A = 4S / (10^(0.1 (Lp site \u2212 Lp outdoors)) \u2212 1), S = 2\u03c0r\u00b2."))
        found = self.absorption
        text = f"<b>{area_text(found)}</b>" if found is not None else tr(
            "The site must read louder than the open air.") if not approximate and \
            levels(self.reference.text()) and levels(self.in_situ.text()) else ""
        if approximate and not self.room.proportioned():
            text += "<br>" + tr("Length or width is three times the height or more: the"
                                " approximate method does not hold here; measure the site.")
        self.result.setText(text)
        self.ok_button.setEnabled(found is not None)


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
