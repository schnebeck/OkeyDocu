# OkeyDocu - okeydocu/ui/campaign_status.py
# What the status bar says about the campaign on screen and the instrument measuring.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The state stands in the status bar, each in a segment of its own: the campaign, the role
it measures in once a task is chosen, the instrument, its clock while it asks for attention, and notes that depart from a rule without
standing in the way of ending. The main window places the segments, whatever page it shows."""

from __future__ import annotations

from PySide6.QtWidgets import QLabel

from ..campaign import task_catalog
from ..campaign.service import IMPORTED as IMPORTED_DRIVER
from ..campaign.service import NO_INSTRUMENT
from ..devices import is_manual
from ..l10n import in_language, tr
from .instrument_booking import booked_label
from .instrument_state import (
    BY_EYE,
    BY_HAND,
    CONNECTING,
    ELSEWHERE,
    IMPORTED,
    LOST,
    PAUSED,
    InstrumentState,
)
from .status_badges import ClockBadge
from .status_segments import StateLabel


class CampaignStatus:
    def _build_status(self) -> None:
        self.summary = StateLabel()
        self.role_state = StateLabel()
        self.instrument_state = StateLabel(gives_way=True)
        self.link_state: tuple[str, str] | None = None  # kind and words of the connection
        self.clock = ClockBadge()
        self.hints = StateLabel(gives_way=True)
        self.notice = QLabel()

    def _show_status(self, campaign) -> None:
        shown = self.live_id or self.campaign_id
        status = self.app.service.clock_status(shown) if shown else None
        self.clock.show_status(status)
        self.instrument_state.show_instrument(self._instrument_state(campaign))
        self._show_role(campaign)
        if campaign is None:
            self.summary.say("")
            self.hints.show_notes([])
            return
        is_open = campaign["status"] == "open"
        self.summary.say(tr("Campaign open") if is_open else tr("Campaign ended"),
                         tip="" if is_open else tr("Its record is sealed and can only be read."))
        self.hints.show_notes(self.app.service.area_departures(campaign["id"]) if is_open else [])

    def _show_role(self, campaign) -> None:
        """The role by name, with the tasks chosen behind it in the tool tip."""
        chosen = self.app.service.chosen_tasks(campaign["id"]) if campaign is not None else []
        role = task_catalog.catalogue().role(chosen[0].task.role) if chosen else None
        if role is None:
            self.role_state.say("")
            return
        self.role_state.say(tr("Role: {role}", role=in_language(role.title)),
                            tip="\n".join(in_language(found.task.title) for found in chosen))

    def _instrument_state(self, campaign) -> InstrumentState | None:
        """How the campaign on screen gets its readings; with none on screen that measures,
        what the instrument measuring elsewhere does."""
        kind, detail = self.link_state or (CONNECTING, "")
        live = self.app.service.campaign(self.live_id) if self.session is not None else None
        if campaign is not None and campaign["status"] == "open":
            if campaign["driver"] in NO_INSTRUMENT:
                return InstrumentState(IMPORTED if campaign["driver"] == IMPORTED_DRIVER
                                       else BY_HAND)
            name = self._instrument_name(campaign)
            if is_manual(campaign["driver"]):
                return InstrumentState(BY_EYE, name)
            if live is not None and live["id"] == campaign["id"]:
                return InstrumentState(kind, name, detail=detail)
            if live is None:
                return InstrumentState(PAUSED, name)
        if live is None:
            return None
        return InstrumentState(LOST if kind == LOST else ELSEWHERE, self._instrument_name(live),
                               live["title"], detail)

    def _instrument_name(self, campaign) -> str:
        booked = self.app.service.instruments(campaign["id"])
        return booked_label(booked[0]) if booked else ""
