# OkeyDocu - okeydocu/ui/guide_starter.py
# Choosing the next measurement to be guided through, while measuring without a plan.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Where more than one instrument is booked, the instrument to measure with is chosen first,
by search; offered are then the measurements its driver has a guide for, each kept with the
slot of its instrument. The first of a kind in a campaign is guided through all stations;
once one is there, a repeat passes by what stays as it was."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QPushButton, QSizePolicy, QWidget

from ..devices import driver_info
from ..l10n import N_, tr
from .board import UNIT
from .button_width import widest
from .dial_icons import BADGE, dial_icon
from .common import function_short
from .instrument_choice import InstrumentChoice, Offered
from .primary import primary
from .step_list import numbered

LEAST = 16  # characters of a name the choice keeps in view when room is short
FIRST, REPEAT = N_("Guided measurement …"), N_("Guided repeat …")
SLOT = Qt.ItemDataRole.UserRole + 1  # the booked instrument of a guide, 0 the campaign's own

class GuideStarter(QWidget):
    requested = Signal(str)  # the function to be guided through

    def __init__(self, parent=None):
        super().__init__(parent)
        self.info = None
        self.beside: tuple[tuple[int, str], ...] = ()  # slot and driver of instruments beside
        self.measured: set[str] = set()
        self.numbers: dict[str, int] = {}  # the place of a function in the task it is due for
        self.choice = QComboBox()
        self.choice.setIconSize(BADGE)
        # The choice is as wide as its longest name and gives way to a short one; its list
        # stays as wide as the longest.
        self.choice.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.choice.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.choice.setMinimumWidth(BADGE.width() + 40
                                    + self.choice.fontMetrics().averageCharWidth() * LEAST)
        self.choice.currentIndexChanged.connect(lambda _: self._label())
        self.sources: list = []  # slot and DriverInfo of each instrument with guides
        self.chooser = InstrumentChoice()  # placed by the row in front of the starter
        self.chooser.chosen.connect(lambda _: self._fill())
        self.button = primary(QPushButton())  # the step to take next in its row
        self.button.clicked.connect(self._request)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * UNIT)
        row.addWidget(self.choice)
        row.addWidget(self.button)
        self.hide()

    def show_campaign(self, driver: str, measured: set[str],
                      beside: tuple[tuple[int, str], ...] = (),
                      named: dict[int, tuple[str, tuple[str, ...]]] | None = None) -> None:
        """`driver` is the key of the instrument measuring, empty without one; `measured` the
        functions the campaign has readings of; `beside` slot and driver of each instrument
        booked beside it; `named` by slot the name of each instrument and further words it is
        found by."""
        info = driver_info(driver) if driver else None
        self.measured = measured
        own = ((0, info),) if info is not None else ()
        self.sources = [(slot, info_of) for slot, info_of in
                        own + tuple((slot, driver_info(key)) for slot, key in beside)
                        if info_of is not None and info_of.guided]
        keys = {0: driver, **dict(beside)}
        named = named or {}
        self.chooser.show_offered(
            [Offered(slot, keys[slot], named.get(slot, (tr(info_of.label), ()))[0],
                     tuple(tr(info_of.guide(function).title) for function in info_of.guided),
                     tuple(function_short(function) for function in info_of.guided),
                     named.get(slot, ("", ()))[1])
             for slot, info_of in self.sources], self.chooser.slot)
        if info is not self.info or beside != self.beside:
            self.info, self.beside = info, beside
            self._fill()
        self.setVisible(self.choice.count() > 0)
        self._label()

    def _fill(self) -> None:
        """The measurements of the instrument chosen, each kept with its slot."""
        kept = self.choice.currentData()
        self.choice.blockSignals(True)
        self.choice.clear()
        for slot, info_of in self.sources:
            if slot != self.chooser.slot:
                continue
            for function in info_of.guided:
                guide = info_of.guide(function)
                self.choice.addItem(dial_icon(info_of.panel, guide.selector),
                                    numbered(self.numbers.get(function, 0), tr(guide.title)),
                                    function)
                self.choice.setItemData(self.choice.count() - 1, slot, SLOT)
        self.choice.view().setMinimumWidth(self.choice.sizeHint().width())
        wanted = self.chooser.wanted.casefold()
        searched = next((index for index in range(self.choice.count()) if wanted
                         and wanted in self.choice.itemText(index).casefold()), -1)
        self.choice.setCurrentIndex(searched if searched >= 0 else
                                    max(self.choice.findData(kept), 0))
        self.choice.blockSignals(False)
        self._label()

    def number(self, numbers: dict[str, int]) -> None:
        """Each function named stands with its number, as the task of the campaign lists it."""
        if numbers != self.numbers:
            self.numbers = numbers
            self._fill()

    def choose(self, function: str) -> None:
        index = self.choice.findData(function)
        if index >= 0:
            self.choice.setCurrentIndex(index)

    def title_of(self, function: str) -> str:
        """What the guide of an instrument booked calls the function; nothing without one."""
        guide = self.guide_of(function)
        return tr(guide.title) if guide is not None else ""

    def follow(self, position) -> None:
        """The switch stands on a position one of the guides serves: the guide that leads to
        this very position is chosen, else the first whose function it produces."""
        functions = [self.choice.itemData(index) for index in range(self.choice.count())
                     if not self.choice.itemData(index, SLOT)]
        own = [function for function in functions
               if self.info.guide(function).selector == position.value]
        served = own or [function for function in functions if function in position.functions]
        if served:
            self.choice.setCurrentIndex(self.choice.findData(served[0]))

    def slot_of(self, function: str) -> int:
        """The slot of the instrument chosen where it guides through `function`, else of the
        first instrument that does, such as for a point of an inspection plan."""
        index = self.choice.findData(function)
        if index >= 0:
            return self.choice.itemData(index, SLOT) or 0
        return next((slot for slot, info in self.sources if function in info.guided), 0)

    def guide_of(self, function: str):
        slot = self.slot_of(function)
        info = dict(self.sources).get(slot)
        return info.guide(function) if info is not None else None

    def is_first(self, function: str) -> bool:
        guide = self.guide_of(function)
        return guide is not None and not any(guide.ended_by(f) for f in self.measured)

    def _label(self) -> None:
        function = self.choice.currentData()
        first = function is not None and self.is_first(function)
        # Wide enough for either text, so the choice beside it keeps its width.
        self.button.setFixedWidth(widest(self.button, (tr(FIRST), tr(REPEAT))))
        self.button.setText(tr(FIRST) if first else tr(REPEAT))
        self.button.setToolTip(tr("Leads through the first measurement of this kind step by"
                                  " step.") if first else
                               tr("Leads through the next measurement of this kind, passing"
                                  " by what stays as it was."))

    def _request(self) -> None:
        if self.choice.currentData() is not None:
            self.requested.emit(self.choice.currentData())
