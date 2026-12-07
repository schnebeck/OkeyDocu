# OkeyDocu - okeydocu/ui/campaign_lines.py
# How a campaign is set up, as the settings its page shows.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A campaign is set up in two respects: whom it is for, and how it is tested. Each setting
names what it is, says what is set in a line or more, and leads to where it is changed while
the campaign is open; an ended campaign only tells."""

from __future__ import annotations

from dataclasses import dataclass

from ..campaign.areas import NOISE_EMISSION
from ..l10n import tr
from .campaign_items import SEPARATOR
from .instrument_booking import booked_label
from .site_overlays import area_text

EDIT, TESTER, AREAS, SITE, INSTRUMENTS = "edit", "tester", "areas", "site", "instruments"


@dataclass(frozen=True)
class Setting:
    name: str
    lines: tuple[str, ...]
    link: str = ""  # what changes it; empty where it cannot be changed
    change: str = ""  # the words for changing it


def _instruments(app, campaign) -> tuple[str, ...]:
    names = [booked_label(booked) for booked in app.service.instruments(campaign["id"])]
    return tuple(names) or (tr("by hand"),)


def _areas(app, campaign) -> tuple[str, ...]:
    """The inspection areas, an omitted one marked."""
    return tuple(tr("{area} (omitted)", area=area.title) if area.omitted else area.title
                 for area in app.service.areas(campaign["id"]))


def _site(app, campaign) -> tuple[str, ...]:
    """Where noise is measured, with its absorption area."""
    site = app.service.campaign_site(campaign["id"])
    if site is None:
        return (tr("none chosen"),)
    check = site["check"]
    return (site["name"], area_text(check["absorption_m2"]) if check else tr("not qualified"))


def settings(app, campaign, customer, asset) -> list[list[Setting]]:
    """Whom the campaign is for, then how it is tested."""
    is_open = campaign["status"] == "open"

    def setting(name: str, lines, link: str, change: str) -> Setting:
        return Setting(name, tuple(lines), link if is_open else "", change)

    edit = tr("Change title, installation and contact person")
    booking = tr("Book in or out …")
    job = [part for part in (campaign["job_number"], campaign["contact"]) if part]
    order = [setting(tr("Customer and installation"), (customer["name"], asset["name"]),
                     EDIT, edit)]
    if job:
        order.append(setting(tr("Job") if campaign["job_number"] else tr("Contact person"),
                             (SEPARATOR.join(job),), EDIT, edit))
    test = [setting(tr("Inspector"), (campaign["tester"] or tr("Inspector missing"),),
                    TESTER, tr("Change inspector")),
            setting(tr("Inspection areas"), _areas(app, campaign), AREAS, booking)]
    if app.service.performs(campaign["id"], NOISE_EMISSION):
        test.append(setting(tr("Measuring site"), _site(app, campaign), SITE,
                            tr("Choose …")))
    test.append(setting(tr("Instruments"), _instruments(app, campaign), INSTRUMENTS, booking))
    return [order, test]
