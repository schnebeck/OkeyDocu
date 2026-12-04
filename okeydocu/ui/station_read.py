# OkeyDocu - okeydocu/ui/station_read.py
# The last station of a meter read by eye: its figures typed in and stored.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The figures go out like a reading pushed by an instrument (`sensor_read`), so the campaign
files them as this meter's, at the element chosen. The form stays open for the next reading at
the same test point: where the guide goes pair by pair of conductors, the next pair still open
is offered, and once none is, where to measure next. The drawn display shows the figures of
the last one. A meter read by eye reports no dial either: a click on the drawn dial says
where the tester has turned it."""

from __future__ import annotations

from datetime import datetime
from html import escape

from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from ..campaign.conductor_limit import conductor_limit
from ..campaign.noise_checks import operating_states
from ..campaign.power_surface import surface_of
from ..campaign.line_conductors import LINE_CONDUCTORS, Conductors
from ..campaign.winding_limits import winding_limits
from ..devices import LiveReading
from ..devices.base import SelectorPosition
from ..devices.guide import Station
from ..l10n import tr
from ..model import CONDUCTOR, POSITION
from ..reporting.language import value_text
from ..vocabulary import result_markup
from .read_form import ReadForm
from .station_texts import further_text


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
        self.read_paths: set[str] = set()  # the pairs stored in this run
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
        self.read_form.show_readouts(self.guide.readout, self._proposed_limits(),
                                     self._paths(), self._states(),
                                     POSITION if self.guide.positions else CONDUCTOR)
        self.read_form.tick(self.read_paths)

    def _states(self) -> list[str] | None:
        """The operating states typed in so far in this campaign, where the guide asks one."""
        if not self.guide.asks_state:
            return None
        return operating_states(self.app.service, self.campaign_id)

    def _paths(self) -> tuple[str, ...]:
        """The pairs of the guide the test point has the conductors for; the numbers of the
        microphone positions where the guide goes round a measurement surface."""
        if self.guide.positions:
            return tuple(str(found.number)
                         for found in surface_of(self.place.stated).positions())
        stated = self.place.stated(LINE_CONDUCTORS)
        there = Conductors(int(stated) if stated in ("1", "3") else None, self.place.has_n)
        return tuple(path for path in self.guide.paths if not there.lacks(path))

    def _proposed_limits(self) -> dict[str, str]:
        """Limits the element gives: a protective conductor's by its length and cross-section,
        where that limit binds; a machine winding's after IEC 60034-27-4."""
        limits = winding_limits(self.place.kind, self.place.stated)
        found = conductor_limit(self.place.stated) if self.guide.function == "rlo" else None
        if found and found.binding:
            limits["rlo"] = f"{found.value:.2f}\u03a9"
        return limits

    def _store_read(self) -> None:
        taken = self.read_form.measurement(self.guide.function)
        if taken is None:
            return
        self.sensor_read.emit(LiveReading(taken, datetime.now()))
        path = next((parameter.value for parameter in taken.parameters
                     if parameter.key == self.read_form.path_key), "")
        shown = "  ".join(f"{result_markup(result.key)} "
                          f"{escape(value_text(result.quantity.raw))}" for result in taken.results)
        shown += f" ({escape(path)})" if path else ""
        stored = escape(tr("Stored: {values}", values="@@")).replace("@@", shown)
        if path:
            self.read_paths.add(path)
        following = self.read_form.tick(self.read_paths)
        if following:
            then = tr("Next: position {pair}. Move the microphone, measure, read off.",
                      pair=following) if self.guide.positions else \
                tr("Next: {pair}. Move the probes, measure, read off.", pair=following)
        elif path:
            then = tr("All positions measured.") if self.guide.positions else \
                tr("All pairs measured.")
        else:
            then = tr("Next reading here, or go on.")
        further = further_text(self.guide.function) if not following else ""
        self.read_done.setText(f"<p><b>{stored}</b></p><p>{escape(then)}</p>{further}")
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

