# OkeyDocu - okeydocu/ui/campaign_lines.py
# Lines of the campaign head that list what is booked into the campaign, with a link to book.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from html import escape

from ..l10n import tr
from .campaign_items import SEPARATOR
from .instrument_booking import booked_label


def _with_link(campaign, text: str, link: str) -> str:
    """A closed campaign only lists; an open one offers to book in or out."""
    if campaign["status"] != "open":
        return text
    return f'{text} \u00b7 <a href="{link}">{escape(tr("Book in or out \u2026"))}</a>'


def instruments_line(app, campaign) -> str:
    """The instruments booked, each by its name."""
    names = [booked_label(booked) for booked in app.service.instruments(campaign["id"])]
    return _with_link(campaign, escape(SEPARATOR.join(names)) or escape(tr("by hand")),
                      "instruments")


def areas_line(app, campaign) -> str:
    """The inspection areas, an omitted one marked."""
    names = [tr("{area} (omitted)", area=area.title) if area.omitted else area.title
             for area in app.service.areas(campaign["id"])]
    return _with_link(campaign, escape(SEPARATOR.join(names)), "areas")
