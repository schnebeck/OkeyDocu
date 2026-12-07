# OkeyDocu - okeydocu/ui/campaign_lines.py
# Lines of the campaign head that list what is booked into the campaign, with a link to book.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from ..campaign.areas import NOISE_EMISSION
from ..l10n import tr
from .campaign_items import SEPARATOR
from .detail_grid import Detail
from .instrument_booking import booked_label
from .site_overlays import area_text


def _booking(campaign, link: str) -> tuple:
    """A closed campaign only lists; an open one offers to book in or out."""
    return ((link, tr("Book in or out \u2026")),) if campaign["status"] == "open" else ()


def instruments_line(app, campaign) -> Detail:
    """The instruments booked, each by its name."""
    names = [booked_label(booked) for booked in app.service.instruments(campaign["id"])]
    return Detail(tr("Instruments"), SEPARATOR.join(names) or tr("by hand"),
                  actions=_booking(campaign, "instruments"))


def areas_line(app, campaign) -> Detail:
    """The inspection areas, an omitted one marked."""
    names = [tr("{area} (omitted)", area=area.title) if area.omitted else area.title
             for area in app.service.areas(campaign["id"])]
    return Detail(tr("Inspection areas"), SEPARATOR.join(names),
                  actions=_booking(campaign, "areas"))


def site_line(app, campaign) -> Detail | None:
    """Where noise is measured, with its absorption area; none while the campaign measures
    no noise."""
    if not app.service.performs(campaign["id"], NOISE_EMISSION):
        return None
    site = app.service.campaign_site(campaign["id"])
    if site is None:
        text = tr("none chosen")
    else:
        check = site["check"]
        text = site["name"] + SEPARATOR + (
            area_text(check["absorption_m2"]) if check else tr("not qualified"))
    choose = (("site", tr("Choose \u2026")),) if campaign["status"] == "open" else ()
    return Detail(tr("Measuring site"), text,
                  actions=choose + (("noise_result", tr("Result \u2026")),))
