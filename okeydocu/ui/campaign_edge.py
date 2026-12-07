# OkeyDocu - okeydocu/ui/campaign_edge.py
# The fields at the left edge of the campaign page: the list of campaigns and the setup.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""What is looked at now and then waits behind a tab at the left edge and leaves the room to
the work: the list of campaigns unless it is pinned beside the pages, and how the campaign on
screen is set up."""

from __future__ import annotations

from ..l10n import tr
from .board import EDGE
from .campaign_lines import AREAS, EDIT, INSTRUMENTS, SITE, TESTER
from .campaign_setup import CampaignSetup
from .edge_drawer import EdgeDrawer
from .edge_rail import EdgeRail

LIST, SETUP = "list", "setup"  # the fields, by the key of their tab


class CampaignEdge:
    def _build_edge(self) -> None:
        self.setup = CampaignSetup()
        self.rail = EdgeRail(self)
        self.drawer = EdgeDrawer(self, self.rail)
        self.rail.add(LIST, tr("Campaigns"), "view-list-tree")
        self.rail.add(SETUP, tr("Setting up"), "configure")
        self.rail.offer(SETUP, False)
        self.rail.chosen.connect(self.drawer.toggle)
        self.rail.changed.connect(self._fit_edge)
        self.drawer.hold(SETUP, self.setup)
        self.drawer.set_active(True)
        self.setup.requested.connect(self._change_setting)
        self.pin_list(False)

    def pin_list(self, pinned: bool) -> None:
        """Pinned, the list stands beside the pages; otherwise it slides in at the edge."""
        if pinned:
            if LIST in self.drawer.fields:
                self.drawer.release(LIST)
            self.splitter.insertWidget(0, self.list)
            self.list.show()
        else:
            self.drawer.hold(LIST, self.list)
        self.rail.offer(LIST, not pinned)

    def offer_setup(self, offered: bool) -> None:
        """The tab of the setup is there while a campaign is on screen."""
        self.rail.offer(SETUP, offered)

    def _fit_edge(self) -> None:
        """The page keeps the room of the tabs free while there are any."""
        margins = self.layout().contentsMargins()
        margins.setLeft(self.rail.room() or EDGE)
        self.layout().setContentsMargins(margins)

    def _change_setting(self, link: str) -> None:
        """The field gives way to what changes the setting."""
        self.drawer.close_drawer()
        {EDIT: self.edit_campaign, TESTER: self.change_tester, AREAS: self.book_areas,
         SITE: self.choose_site, INSTRUMENTS: self.book_instruments}[link]()
