# OkeyDocu - okeydocu/ui/instrument_choice.py
# The instrument to measure with, chosen by search among those booked into the campaign.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The field shows the instrument chosen, by its picture and its name. A click opens a search
over the instruments booked into the campaign: each with its picture, its name and the
measurements it guides through. What is typed is looked for in all of it, so an instrument is
found by its name, maker, model or serial number, by being a sensor or read by eye, or by a
measurement it can take, such as "insulation"; what was typed then chooses that measurement
too."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QLineEdit, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout,
)

from ..devices import driver_info
from ..l10n import tr
from .board import row_height
from .common import function_short
from .instrument_booking import booked_label
from .instrument_pictures import instrument_icon

FIELD_PICTURE = QSize(14, 18)  # in the field, beside the name, within a button's height
LIST_PICTURE = QSize(72, 56)  # in the list, to be told by sight, wide panel or tall meter
SLOT = Qt.ItemDataRole.UserRole


@dataclass(frozen=True)
class Offered:
    slot: int  # 0: the campaign's own instrument
    driver: str
    name: str  # as the campaign head names it
    measurements: tuple[str, ...]  # titles of its guides, translated
    symbols: tuple[str, ...]  # the same, short, as the list shows them
    words: tuple[str, ...] = ()  # further words it is found by: maker, model, serial, kind

    def matches(self, typed: str) -> bool:
        wanted = typed.casefold().split()
        found = " ".join((self.name, *self.measurements, *self.words)).casefold()
        return all(word in found for word in wanted)


class InstrumentSearch(QFrame):
    """The popup: a search line above the instruments that match it."""
    picked = Signal(int)  # the slot

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Popup)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.offered: list[Offered] = []
        self.typed = QLineEdit()
        self.typed.setPlaceholderText(tr("Name, model, kind or measurement"))
        self.typed.setClearButtonEnabled(True)
        self.typed.textChanged.connect(self._filter)
        self.typed.returnPressed.connect(self._take_first)
        self.found = QListWidget()
        self.found.setIconSize(LIST_PICTURE)
        self.found.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.found.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.found.setSpacing(2)
        self.found.itemActivated.connect(self._take)
        self.found.itemClicked.connect(self._take)
        box = QVBoxLayout(self)
        box.setContentsMargins(6, 6, 6, 6)
        box.addWidget(self.typed)
        box.addWidget(self.found)

    def show_offered(self, offered: list[Offered], chosen: int) -> None:
        self.offered = offered
        self.typed.clear()
        self._filter("")
        for row in range(self.found.count()):
            if self.found.item(row).data(SLOT) == chosen:
                self.found.setCurrentRow(row)
        self.typed.setFocus()

    def _filter(self, typed: str) -> None:
        self.found.clear()
        for entry in self.offered:
            if entry.matches(typed):
                item = QListWidgetItem(instrument_icon(entry.driver, LIST_PICTURE),
                                       f"{entry.name}\n{'  '.join(entry.symbols)}")
                item.setData(SLOT, entry.slot)
                item.setToolTip(", ".join(entry.measurements))
                self.found.addItem(item)
        if self.found.count():
            self.found.setCurrentRow(0)

    def _take_first(self) -> None:
        item = self.found.currentItem()
        if item is not None:
            self._take(item)

    def _take(self, item: QListWidgetItem) -> None:
        self.hide()
        self.picked.emit(item.data(SLOT))

    def wanted(self) -> str:
        """What was typed, where it names a measurement rather than the instrument."""
        return self.typed.text().strip()


class InstrumentChoice(QPushButton):
    """The field; `chosen` tells the slot of the instrument picked."""
    chosen = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setIconSize(FIELD_PICTURE)
        self.setFixedHeight(row_height())  # the row below the head keeps its height
        self.setToolTip(tr("The instrument to measure with: click to search the instruments"
                           " booked into the campaign."))
        self.offered: list[Offered] = []
        self.slot = 0
        self.wanted = ""  # a measurement searched for, to be chosen with the instrument
        self.search = InstrumentSearch(self)
        self.search.picked.connect(lambda slot: self.choose(slot, self.search.wanted()))
        self.clicked.connect(self._open)
        self.hide()

    def show_offered(self, offered: list[Offered], slot: int) -> None:
        """Shown wherever an instrument guides, so it is always clear which one measures.
        While nothing is offered, such as with measuring paused, the choice is kept."""
        self.offered = offered
        self.setVisible(bool(offered))
        if not offered:
            return
        self._show(slot if any(entry.slot == slot for entry in offered) else offered[0].slot)

    def choose(self, slot: int, wanted: str = "") -> None:
        """`wanted` is a measurement searched for, to be chosen with the instrument."""
        self.wanted = wanted
        if slot != self.slot or self.wanted:
            self._show(slot)
            self.chosen.emit(slot)

    def _show(self, slot: int) -> None:
        self.slot = slot
        entry = next((entry for entry in self.offered if entry.slot == slot), None)
        self.setIcon(instrument_icon(entry.driver, FIELD_PICTURE) if entry else self.icon())
        self.setText(f"{entry.name} \u25be" if entry else "")

    def _open(self) -> None:
        corner = self.mapToGlobal(self.rect().bottomRight())
        self.open_search(self.offered, corner.x(), corner.y())

    def open_search(self, offered: list[Offered], right: int, top: int) -> None:
        """The search below and left of a point, such as the field's corner or a menu's."""
        self.search.show_offered(offered, self.slot)
        width = max(self.width(), 420)
        self.search.setFixedSize(width, min(110 + 64 * len(offered), 480))
        self.search.move(right - width, top)
        self.search.show()


def offered_of(service, campaign_id: int) -> list[Offered]:
    """Every instrument booked that guides through a measurement, whatever the campaign is
    doing, as the instruments menu lists them."""
    named = named_instruments(service, campaign_id)
    offered = []
    for booked in service.instruments(campaign_id):
        info = driver_info(booked.driver)
        if info is None or not info.guided:
            continue
        offered.append(Offered(
            booked.slot, booked.driver, named[booked.slot][0],
            tuple(tr(info.guide(function).title) for function in info.guided),
            tuple(function_short(function) for function in info.guided),
            named[booked.slot][1]))
    return offered


def named_instruments(service, campaign_id: int) -> dict[int, tuple[str, tuple[str, ...]]]:
    """By slot, the name of each instrument booked and the words it is found by."""
    named = {}
    for booked in service.instruments(campaign_id):
        info, who = driver_info(booked.driver), booked.identity
        words = [who.manufacturer, tr(who.model), who.serial_no, who.name] if who else []
        if info is not None and info.enrolment is not None:
            words.append(tr("Sensor"))
        if info is not None and info.manual:
            words.append(tr("read by eye"))
        named[booked.slot] = (booked_label(booked), tuple(word for word in words if word))
    return named
