# OkeyDocu - okeydocu/ui/station_read.py
# The last station of a meter read by eye: its figures typed in and stored.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The figures go out like a reading pushed by an instrument (`sensor_read`), so the campaign
files them as this meter's, at the element chosen. The form stays open for the next reading at
the same test point, such as the next pair of conductors; the drawn display shows the figures
of the last one. A meter read by eye reports no dial either: a click on the drawn dial says
where the tester has turned it."""

from __future__ import annotations

from datetime import datetime
from html import escape

from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from ..campaign.conductor_limit import conductor_limit
from ..devices import LiveReading
from ..devices.base import SelectorPosition
from ..devices.guide import Station
from ..l10n import tr
from ..reporting.language import value_text
from ..vocabulary import result_markup
from .read_form import ReadForm


class ReadStation:
    """Mixed into the measuring window, which declares the signal `sensor_read`."""

    manual = False

    def _read_setup(self, info) -> None:
        self.manual = bool(info and info.manual)
        self.info_guides = info
        self.read_panel = QWidget()
        column = QVBoxLayout(self.read_panel)
        column.setContentsMargins(0, 0, 0, 0)
        self.read_intro = QLabel()
        self.read_intro.setWordWrap(True)
        self.read_form = ReadForm()
        self.take_read = QPushButton(tr("Store reading"))
        self.take_read.setDefault(False)
        self.take_read.clicked.connect(self._store_read)
        self.read_done = QLabel()
        self.read_done.setWordWrap(True)
        column.addWidget(self.read_intro)
        column.addWidget(self.read_form)
        column.addWidget(self.take_read)
        column.addWidget(self.read_done)
        column.addStretch(1)
        if self.manual and self.bench:
            self.bench.panel.position_chosen.connect(self._turned_by_hand)

    def _enter_read(self, station: Station) -> None:
        self.read_intro.setText("<p>" + escape(tr(
            "Type in what the display shows, as it shows it; where it shows its range"
            " exceeded, write \">\" before the number.")) + "</p>")
        self.read_done.setText("")
        self.read_form.show_readouts(self.guide.readout, self._proposed_limits())

    def _proposed_limits(self) -> dict[str, str]:
        """Limits the element gives: a protective conductor's by its length and cross-section,
        where that limit binds."""
        found = conductor_limit(self.place.stated) if self.guide.function == "rlo" else None
        return {"rlo": f"{found.value:.2f}\u03a9"} if found and found.binding else {}

    def _store_read(self) -> None:
        taken = self.read_form.measurement(self.guide.function)
        if taken is None:
            return
        self.sensor_read.emit(LiveReading(taken, datetime.now()))
        shown = "  ".join(f"{result_markup(result.key)} "
                          f"{escape(value_text(result.quantity.raw))}" for result in taken.results)
        stored = escape(tr("Stored: {values}", values="@@")).replace("@@", shown)
        self.read_done.setText("<p><b>" + stored + "</b></p><p>" + escape(tr(
            "Type in the next reading at this test point, or go on.")) + "</p>")
        self.read_form.clear()

    def _set_by_going_on(self) -> None:
        """Going on from the dial of a meter that reports nothing says the switch is set."""
        if self.position is None or not self.guide.served_at(self.position.value):
            self._turned_by_hand(self.guide.selector)

    def _turned_by_hand(self, value: int) -> None:
        """The tester says where they turned the switch of a meter that reports nothing."""
        served = frozenset(guide.function for guide in self._manual_guides()
                           if guide.served_at(value))
        label = next((guide.selector_label for guide in self._manual_guides()
                      if guide.selector == value), "")
        self.show_selector(SelectorPosition(label, served, value))

    def _manual_guides(self):
        info = self.info_guides
        return [info.guide(function) for function in info.guided] if info else []

