# OkeyDocu - okeydocu/campaign/site_choice.py
# The site a campaign measures noise at: chosen from the sites known, kept as a copy.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The campaign keeps the site as it stood when chosen: its size, open faces and the last
qualification with its absorption area. Choosing again takes the site as it stands now; once
the campaign is closed, the copy is sealed with it."""

from __future__ import annotations

import json

from .acoustics import Room


def site_copy(db, site_id: int) -> dict:
    site = db.site(site_id)
    check = db.last_site_check(site_id)
    return {
        "id": site["id"], "name": site["name"], "length_m": site["length_m"],
        "width_m": site["width_m"], "height_m": site["height_m"],
        "open_faces": [face for face in site["open_faces"].split(",") if face],
        "check": None if check is None else {
            "made_at": check["made_at"], "method": check["method"], "state": check["state"],
            "absorption_m2": check["absorption_m2"], "tester": check["tester"],
            "details": json.loads(check["details_json"])},
    }


def room_of(copy: dict) -> Room:
    return Room(copy["length_m"], copy["width_m"], copy["height_m"],
                tuple(copy["open_faces"]))


class SiteChoiceMixin:
    """Mixed into the campaign service, which has `db`."""

    def choose_site(self, campaign_id: int, site_id: int) -> None:
        copy = json.dumps(site_copy(self.db, site_id), ensure_ascii=False, sort_keys=True)
        self.db.execute("INSERT INTO campaign_site (campaign_id, site_json) VALUES (?, ?)"
                        " ON CONFLICT(campaign_id) DO UPDATE SET site_json=excluded.site_json",
                        campaign_id, copy)

    def drop_site(self, campaign_id: int) -> None:
        self.db.execute("DELETE FROM campaign_site WHERE campaign_id=?", campaign_id)

    def campaign_site(self, campaign_id: int) -> dict | None:
        row = self.db.one("SELECT site_json FROM campaign_site WHERE campaign_id=?", campaign_id)
        return json.loads(row["site_json"]) if row else None

    def site_absorption(self, campaign_id: int) -> float | None:
        """The absorption area A of the campaign's site, where it was qualified."""
        copy = self.campaign_site(campaign_id)
        return copy["check"]["absorption_m2"] if copy and copy["check"] else None
