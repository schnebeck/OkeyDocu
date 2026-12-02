# OkeyDocu - okeydocu/ui/instrument_menu.py
# The menu of the instruments: book, choose the one to measure with, and what it can do.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""At the top, what concerns the instruments as a whole: booking them in or out, the instrument
to measure with, picked from those booked or searched for, and setting them up. Below, set off
by a head with its name and serial number, the instrument measured with and what can be done
with that one instrument: its info with picture and calibration dates, its documents. Reading
the memory, setting the clock and the clock offset concern the instrument connected; for
another instrument, or one read by eye, they stand disabled. The menu is drawn anew each time
it opens."""

from __future__ import annotations

from PySide6.QtCore import QSize
from PySide6.QtGui import QAction, QActionGroup, QCursor, QPalette
from PySide6.QtWidgets import QLabel, QMenu, QVBoxLayout, QWidget, QWidgetAction

from ..devices import driver_info
from ..l10n import tr
from .instrument_booking import booked_label
from .instrument_choice import offered_of
from .instrument_documents_menu import DocumentsMenu
from .instrument_info import InstrumentInfoOverlay, short_name
from .instrument_pictures import instrument_icon

MENU_PICTURE = QSize(14, 18)


class InstrumentMenu:
    def __init__(self, menu: QMenu, page, set_up):
        self.menu, self.page = menu, page
        self.book_action = menu.addAction(tr("Book in or out \u2026"))
        self.book_action.setToolTip(page.instruments_action.toolTip())
        self.book_action.triggered.connect(page.instruments_action.trigger)
        self.choose_menu = menu.addMenu(tr("Measure with"))
        self.group = QActionGroup(self.choose_menu)
        self.set_up_action = menu.addAction(tr("Set up instruments \u2026"))
        self.set_up_action.triggered.connect(set_up)
        menu.addSeparator()
        self.head = QWidgetAction(menu)
        self.head.setDefaultWidget(self._head_widget())
        menu.addAction(self.head)
        self.info_action = menu.addAction(tr("Info \u2026"))
        self.info_action.triggered.connect(self._info)
        self.current = None
        self.own = [self._proxy(page.fetch_action), self._proxy(page.clock_action)]
        self.documents = DocumentsMenu(menu)
        menu.addMenu(self.documents)
        menu.addSeparator()
        self.own.append(self._proxy(page.offset_action))  # a fallback, so it stands last
        menu.aboutToShow.connect(self._refresh)

    @property
    def chooser(self):
        return self.page.free.starter.chooser

    def _proxy(self, action: QAction) -> QAction:
        """The campaign's own action, offered here for the instrument connected only."""
        proxy = self.menu.addAction(action.text())
        proxy.setToolTip(action.toolTip())
        proxy.triggered.connect(action.trigger)
        proxy.setData(action)
        return proxy

    def _head_widget(self) -> QWidget:
        widget = QWidget()
        words = QVBoxLayout(widget)
        words.setContentsMargins(10, 4, 10, 4)
        words.setSpacing(0)
        self.name = QLabel()
        font = self.name.font()
        font.setBold(True)
        self.name.setFont(font)
        self.detail = QLabel()
        self.detail.setEnabled(False)  # the serial number, in the muted colour
        words.addWidget(self.name)
        words.addWidget(self.detail)
        widget.setAutoFillBackground(True)
        widget.setBackgroundRole(QPalette.ColorRole.AlternateBase)
        return widget

    def _booked(self) -> list:
        campaign_id = getattr(self.page, "campaign_id", None)
        return self.page.app.service.instruments(campaign_id) if campaign_id else []

    def measured_with(self):
        """The instrument booked that is measured with, else the first booked; None."""
        booked = self._booked()
        slots = [entry.slot for entry in booked]
        chosen = self.chooser.slot if self.chooser.slot in slots else (slots[0] if slots else 0)
        return next((entry for entry in booked if entry.slot == chosen), None)

    def _refresh(self) -> None:
        booked = self._booked()
        current = self.measured_with()
        chosen = current.slot if current is not None else 0
        self.book_action.setEnabled(self.page.instruments_action.isEnabled())
        self._list_choice(booked, chosen)
        self._show_head(current)
        who = current.identity if current is not None else None
        self.documents.show_instrument(current.driver if current else None,
                                       who.serial_no if who else None)
        info = driver_info(current.driver) if current is not None else None
        connected = current is not None and current.slot == 0 and not (info and info.manual)
        for proxy in self.own:
            proxy.setEnabled(connected and proxy.data().isEnabled())

    def _list_choice(self, booked: list, chosen: int) -> None:
        self.choose_menu.clear()
        listed = offered_of(self.page.app.service, self.page.campaign_id) if booked else []
        offered = {entry.slot for entry in listed}
        for entry in booked:
            action = self.choose_menu.addAction(
                instrument_icon(entry.driver, MENU_PICTURE), booked_label(entry))
            action.setCheckable(True)
            action.setChecked(entry.slot == chosen)
            action.setEnabled(entry.slot in offered)  # one without guides is not measured with
            action.triggered.connect(lambda _=False, slot=entry.slot: self.chooser.choose(slot))
            self.group.addAction(action)
        self.choose_menu.addSeparator()
        search = self.choose_menu.addAction(tr("Search instrument \u2026"))
        search.setEnabled(len(offered) > 1)
        search.triggered.connect(lambda: self._search(listed))
        self.choose_menu.setEnabled(bool(booked))

    def _search(self, listed: list) -> None:
        """Below the field where it shows, else below the menu bar's right end."""
        if self.chooser.isVisible():
            self.chooser.click()
            return
        bar = self.menu.parentWidget()
        corner = bar.mapToGlobal(bar.rect().bottomLeft()) if bar is not None else QCursor.pos()
        self.chooser.open_search(listed, corner.x() + 420, corner.y())

    def _show_head(self, current) -> None:
        self._fill_head(current)
        widget = self.head.defaultWidget()
        widget.adjustSize()
        widget.setMinimumWidth(widget.sizeHint().width())
        # The menu measures an action's widget when the action changes, not its text.
        self.head.setVisible(False)
        self.head.setVisible(True)

    def _fill_head(self, current) -> None:
        self.current = current
        self.info_action.setEnabled(current is not None)
        if current is None:
            open_one = getattr(self.page, "campaign_id", None)
            self.name.setText(tr("No instrument") if open_one else tr("No campaign"))
            self.detail.setText("")
            return
        self.name.setText(short_name(current))
        who = current.identity
        self.detail.setText(who.serial_no if who is not None else "")

    def _info(self) -> None:
        if self.current is not None:
            # Over the main window: the menu, a window of its own, is gone once clicked.
            InstrumentInfoOverlay(self.current, self.page.window()).exec()
