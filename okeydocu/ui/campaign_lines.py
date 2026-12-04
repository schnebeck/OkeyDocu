# OkeyDocu - okeydocu/ui/campaign_lines.py
# Lines of the campaign head that list what is booked into the campaign, with a link to book.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from html import escape

from ..campaign.areas import NOISE_EMISSION
from ..l10n import tr
from .campaign_items import SEPARATOR
from .instrument_booking import booked_label
from .site_overlays import area_text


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


def site_line(app, campaign) -> str:
    """Where noise is measured, with its absorption area; empty while the campaign measures
    no noise."""
    if not app.service.performs(campaign["id"], NOISE_EMISSION):
        return ""
    site = app.service.campaign_site(campaign["id"])
    if site is None:
        text = escape(tr("none chosen"))
    else:
        check = site["check"]
        text = escape(site["name"]) + " \u00b7 " + escape(
            area_text(check["absorption_m2"]) if check else tr("not qualified"))
    result = f' \u00b7 <a href="noise_result">{escape(tr("Result \u2026"))}</a>'
    if campaign["status"] != "open":
        return text + result
    return f'{text} \u00b7 <a href="site">{escape(tr("Choose \u2026"))}</a>' + result
